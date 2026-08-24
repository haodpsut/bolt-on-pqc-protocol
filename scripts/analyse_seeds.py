"""Phan tich sweep: bien thien giua seed, va bon phep so ghep cap.

DON VI PHAN TICH = SEED. Khai tuong minh vi lop loi da tung phong p-value len hai
bac: dem lap don vi khong doc lap. Moi seed cho DUNG MOT con so cho moi bien the
(do chinh xac o epoch cuoi), n = 10, va moi phep so deu GHEP CAP theo seed — cung
seed nghia la cung phep chia 80/20, cung thu tu du lieu, nen chenh lech khong con
bi nhieu cua phep chia lam ban.

BON PHEP SO, moi cai co lap DUNG MOT thu:
    kan  - resnet50      lop KAN dong gop gi
    qkan - kan           ⭐ PHEP SO DUY NHAT CO LAP DUOC PQC. Bai dich KHONG lam
                            phep nay, no so qkan voi resnet50 TRAN, nen chuoi
                            ablation dut va hieu ung bi gan nham cho PQC
    qkan - ckan          "tinh luong tu" dong gop gi, khi so tham so BANG NHAU
    qkan - qkan_frozen   viec HOC 152 tham so do dong gop gi

THUOC DO HEADLINE: acc_final (epoch cuoi), khai truoc khi nhin so, vi do la thu bai
dich bao cao. Hai thuoc do kia in kem de kiem tinh ben, khong de chon lai.
"""
from __future__ import annotations
import json
import math
import statistics as st
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "results" / "runs"
OUT = ROOT / "results" / "tables"

VAR = ["resnet50", "kan_resnet50", "qkan_resnet50",
       "qkan_frozen_resnet50", "ckan_resnet50"]
NICE = {"resnet50": "ResNet50", "kan_resnet50": "KAN-ResNet50",
        "qkan_resnet50": "Quantum-KAN-ResNet50",
        "qkan_frozen_resnet50": "Q-KAN (mach DONG BANG)",
        "ckan_resnet50": "C-KAN (null co dien, 152 t.s.)"}
METRIC = "acc_final"

# Chenh lech ma bai dich DIEN GIAI, tu Bang III va IV cua chinh ho (don vi pp).
PAPER_DELTAS = [-1.09, 0.00, -0.86, -1.74, -3.69, -0.08, -0.18, 1.07]


def load():
    d = {v: {} for v in VAR}
    for p in sorted(RUNS.glob("main__*/metrics.json")):
        m = json.loads(p.read_text())
        if m["variant"] in d:
            d[m["variant"]][m["seed"]] = m
    return d


# ─────────────────────── thong ke, khong phu thuoc scipy ────────────────────
def paired_p(diffs):
    n = len(diffs)
    if n < 2:
        return float("nan")
    s = st.stdev(diffs)
    if s == 0:
        return float("nan")
    t = abs(st.mean(diffs)) / (s / n ** 0.5)
    df, x = n - 1, (n - 1) / ((n - 1) + t * t)

    def betacf(a, b, x):
        c, dd = 1.0, 1.0 - (a + b) * x / (a + 1.0)
        dd = 1.0 / (dd if abs(dd) > 1e-300 else 1e-300)
        h = dd
        for m in range(1, 300):
            m2 = 2 * m
            aa = m * (b - m) * x / ((a - 1.0 + m2) * (a + m2))
            dd = 1.0 / (1.0 + aa * dd if abs(1.0 + aa * dd) > 1e-300 else 1e-300)
            c = 1.0 + aa / c
            h *= dd * c
            aa = -(a + m) * (a + b + m) * x / ((a + m2) * (a + 1.0 + m2))
            dd = 1.0 / (1.0 + aa * dd if abs(1.0 + aa * dd) > 1e-300 else 1e-300)
            c = 1.0 + aa / c
            de = dd * c
            h *= de
            if abs(de - 1.0) < 3e-16:
                break
        return h

    def betai(a, b, x):
        if x <= 0:
            return 0.0
        if x >= 1:
            return 1.0
        lb = (math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
              + a * math.log(x) + b * math.log(1 - x))
        if x < (a + 1) / (a + b + 2):
            return math.exp(lb) * betacf(a, b, x) / a
        return 1.0 - math.exp(lb) * betacf(b, a, 1 - x) / b

    return betai(df / 2.0, 0.5, x)


def boot_ci(d, n=20000, seed=20260824):
    """Bootstrap phan vi. LCG lay bit CAO: bit thap cua LCG co chu ky rat ngan."""
    s, N, out = seed, len(d), []
    for _ in range(n):
        acc = 0.0
        for _ in range(N):
            s = (1103515245 * s + 12345) % (1 << 31)
            acc += d[(s >> 16) % N]
        out.append(acc / N)
    out.sort()
    return out[int(0.025 * n)], out[int(0.975 * n)]


def wilcoxon_p(d):
    """Kiem dau-hang ghep cap, phan bo CHINH XAC. n<=10 nen liet ke duoc het."""
    d = [x for x in d if x != 0]
    n = len(d)
    if n == 0:
        return float("nan")
    order = sorted(range(n), key=lambda i: abs(d[i]))
    rank = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and abs(d[order[j + 1]]) == abs(d[order[i]]):
            j += 1
        r = (i + j) / 2.0 + 1
        for k in range(i, j + 1):
            rank[order[k]] = r
        i = j + 1
    W = sum(rank[i] for i in range(n) if d[i] > 0)
    tot = sum(rank)
    cnt = 0
    for mask in range(1 << n):
        s = sum(rank[i] for i in range(n) if mask >> i & 1)
        if s <= min(W, tot - W) + 1e-9 or s >= max(W, tot - W) - 1e-9:
            cnt += 1
    return min(1.0, cnt / (1 << n))


def main():
    d = load()
    have = {v: sorted(d[v]) for v in VAR}
    print("=" * 88)
    print("  PHEP DO A + B: bien thien giua seed tren RSSCN7  (don vi phan tich = SEED)")
    print("=" * 88)
    print("\n  do phu:")
    for v in VAR:
        print("     %-32s %2d seed  %s" % (NICE[v], len(have[v]),
                                           have[v] if have[v] else "(chua co)"))

    ready = [v for v in VAR if len(have[v]) >= 2]
    if len(ready) < 2:
        print("\n  chua du du lieu de phan tich.")
        return 0

    # ─────────── bang 1: bien thien giua seed cho tung bien the ────────────
    print("\n  ── bang 1: MOT bien the, NHIEU seed ──")
    print("  %-32s %2s %8s %7s %8s %8s %8s" %
          ("bien the", "n", "TB", "do lech", "min", "max", "bien do"))
    print("  " + "-" * 82)
    sds = {}
    for v in ready:
        a = [100 * d[v][s][METRIC] for s in have[v]]
        sd = st.stdev(a) if len(a) > 1 else 0.0
        sds[v] = sd
        print("  %-32s %2d %8.2f %7.2f %8.2f %8.2f %8.2f"
              % (NICE[v], len(a), st.mean(a), sd, min(a), max(a), max(a) - min(a)))

    # ─────────── ⭐ doi chieu voi chenh lech bai dich dien giai ─────────────
    mx = max(abs(x) for x in PAPER_DELTAS)
    typ = st.median([abs(x) for x in PAPER_DELTAS])
    sd_med = st.median(list(sds.values()))
    print("\n  ── ⭐ phep doi chieu QUYET DINH ──")
    print("     chenh lech bai dich DIEN GIAI (8 o, tu Bang III+IV cua ho):")
    print("        lon nhat |%.2f| pp,  trung vi |%.2f| pp" % (mx, typ))
    print("     do lech chuan GIUA SEED do duoc o day: trung vi %.2f pp" % sd_med)
    if sd_med > 0:
        print("        => nhieu giua seed gap %.1fx chenh lech trung vi cua bai" % (typ and sd_med / typ))
        print("        => va gap %.1fx chenh lech LON NHAT cua bai" % (sd_med / mx))

    # ─────────── bang 2: bon phep so ghep cap ──────────────────────────────
    PAIRS = [("kan_resnet50", "resnet50", "lop KAN dong gop gi"),
             ("qkan_resnet50", "kan_resnet50", "⭐ PQC dong gop gi (bai dich KHONG lam phep nay)"),
             ("qkan_resnet50", "ckan_resnet50", "tinh LUONG TU, khi so t.s. bang nhau"),
             ("qkan_resnet50", "qkan_frozen_resnet50", "viec HOC 152 t.s. do")]
    print("\n  ── bang 2: phep so GHEP CAP theo seed ──")
    print("  %-46s %2s %8s %18s %8s %8s %6s" %
          ("co lap cai gi", "n", "hieu", "KTC 95%", "p(t)", "p(W)", "thang"))
    print("  " + "-" * 104)
    rows = []
    for A, B, why in PAIRS:
        sp = sorted(set(have[A]) & set(have[B]))
        if len(sp) < 2:
            print("  %-46s -- chua du seed chung (%d)" % (why, len(sp)))
            continue
        diff = [100 * (d[A][s][METRIC] - d[B][s][METRIC]) for s in sp]
        lo, hi = boot_ci(diff)
        pt, pw = paired_p(diff), wilcoxon_p(diff)
        win = sum(1 for x in diff if x > 0)
        print("  %-46s %2d %+8.2f  [%+6.2f, %+6.2f] %8.3f %8.3f %3d/%d"
              % (why, len(sp), st.mean(diff), lo, hi, pt, pw, win, len(sp)))
        rows.append((A, B, why, sp, diff, lo, hi, pt, pw, win))

    # ─────────── ghi macro: MOT CHO O duy nhat cho moi so headline ─────────
    OUT.mkdir(parents=True, exist_ok=True)
    L = ["% Auto-generated by scripts/analyse_seeds.py -- KHONG sua tay",
         "% Moi so headline cua bai sinh tu day. Go tay mot con so o cho khac la loi."]
    for v in ready:
        a = [100 * d[v][s][METRIC] for s in have[v]]
        k = v.replace("_", "")
        L += ["\\newcommand{\\acc%s}{%.2f}" % (k, st.mean(a)),
              "\\newcommand{\\sd%s}{%.2f}" % (k, st.stdev(a) if len(a) > 1 else 0.0),
              "\\newcommand{\\range%s}{%.2f}" % (k, max(a) - min(a)),
              "\\newcommand{\\n%s}{%d}" % (k, len(a))]
    for A, B, why, sp, diff, lo, hi, pt, pw, win in rows:
        k = A.replace("_", "") + "V" + B.replace("_", "")
        L += ["\\newcommand{\\d%s}{%+.2f}" % (k, st.mean(diff)),
              "\\newcommand{\\ci%s}{[%+.2f,\\,%+.2f]}" % (k, lo, hi),
              "\\newcommand{\\pt%s}{%.3f}" % (k, pt),
              "\\newcommand{\\pw%s}{%.3f}" % (k, pw),
              "\\newcommand{\\win%s}{%d/%d}" % (k, win, len(sp))]
    L += ["\\newcommand{\\paperMaxDelta}{%.2f}" % mx,
          "\\newcommand{\\paperMedDelta}{%.2f}" % typ,
          "\\newcommand{\\sdMedian}{%.2f}" % sd_med]
    (OUT / "macros.tex").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n  ✅ ghi results/tables/macros.tex  (%d macro)" % len(L))

    devs = {d[v][s]["device"] for v in ready for s in have[v]}
    print("  thiet bi: %s%s" % (sorted(devs), "  ⛔ NHIEU THIET BI" if len(devs) > 1 else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
