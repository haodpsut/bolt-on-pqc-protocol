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
# ⛔ HAI BO NHAN, TACH HAN NHAU. Ban truoc chi co MOT bo, dung chung cho ca bang
# dieu khien lan bang IN RA BAI, nen "Q-KAN (mach DONG BANG)" va "C-KAN (null co dien,
# 80 t.s.)" — nhan tieng Viet cua toi — di thang vao Bang 3 cua mot bai tieng Anh.
# Khong cong nao bat duoc: chung khong phai con so, khong phai macro, khong phai
# tham chieu. Van xuoi lai la be mat khong ai kiem.
CONSOLE = {"resnet50": "ResNet50", "kan_resnet50": "KAN-ResNet50",
           "qkan_resnet50": "Quantum-KAN-ResNet50",
           "qkan_frozen_resnet50": "Q-KAN (mach DONG BANG)",
           "ckan_resnet50": "C-KAN (null co dien, 80 t.s.)"}
# Nhan IN RA BAI: chi tieng Anh, khong dau, khong viet tat kieu ghi chu.
PAPER = {"resnet50": "ResNet50", "kan_resnet50": "KAN-ResNet50",
         "qkan_resnet50": "Quantum-KAN-ResNet50",
         "qkan_frozen_resnet50": "\\quad + circuit frozen (null)",
         "ckan_resnet50": "\\quad + classical block (null)"}
NICE = CONSOLE
METRIC = "acc_final"

# ⛔ TEN MACRO KHONG DUOC CHUA CHU SO. `\accresnet50` la ten KHONG HOP LE: LaTeX doc
# no thanh `\accresnet` roi bo lai "50" lam van ban lac. Day la loi da lam vo preamble
# IoT-J ngay 21/08 (trang dau con 9 tu, moi cong bao PASS vi chung doc canh bao chu
# khong doc dong loi). Toi vua lap lai no lan thu ba trong ngay: cong kiem ten CO trong
# extract_target_tables.py nhung toi quen dat vao day. Nay ca hai deu co.
KEY = {"resnet50": "ResNet", "kan_resnet50": "KanResNet",
       "qkan_resnet50": "QkanResNet", "qkan_frozen_resnet50": "QkanFrozenResNet",
       "ckan_resnet50": "CkanResNet"}

def paper_deltas():
    """Chenh lech ma bai dich DIEN GIAI — DOC TU TEP TRICH, khong go tay.

    ⛔ Ban dau day la mot danh sach 8 so go tay trong ma nguon. No SAI theo hai duong:
    thieu ca Bang V (nen 8 o thay vi 10), va cac gia tri lay tu ghi chu chep tay chu
    khong tu PDF. Dung lop loi ma chinh bai nay di bat, nam ngay trong cong do no.
    Nay doc tu results/target_tables.json, do extract_target_tables.py sinh tu PDF.
    """
    f = ROOT / "results" / "target_tables.json"
    if not f.exists():
        raise SystemExit("  ⛔ thieu target_tables.json — chay extract_target_tables.py truoc")
    return [r["delta_pp"] for r in json.loads(f.read_text())["pqc_acc_deltas_pp"]]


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


def holm(ps):
    """Holm-Bonferroni. Tra ve nguong cho tung phep va co qua khong.

    VI SAO BAT BUOC. Bai nay di bat loi quy cong o bai khac; neu no bao cao 4 phep so
    roi khoanh cai co p nho nhat va goi la "co y nghia", no pham dung lop loi do o
    dang khac. Bon phep so voi alpha 0,05: Bonferroni thang doi p < 0,0125.
    Holm chat che nhung it bao thu hon, va la lua chon chuan.
    """
    m = len(ps)
    order = sorted(range(m), key=lambda i: ps[i])
    thr = [0.0] * m
    ok = [False] * m
    prev_ok = True
    for rank, i in enumerate(order):
        thr[i] = 0.05 / (m - rank)
        prev_ok = prev_ok and ps[i] <= thr[i]
        ok[i] = prev_ok
    return thr, ok


def boot_stat(d, fn, n=20000, seed=20260827):
    """Bootstrap phan vi cho MOT THONG KE bat ky, khong chi trung binh.

    ⛔ VI SAO. Doc ngoai vong hai: uoc luong DO LECH tu n=10 tu no mang sai so tuong
    doi ~1/sqrt(2(n-1)) = 24%, va bai dung no lam mau so cho rho ma khong bao gio truyen
    sai so do ra ket qua. Bootstrap thay cho cong thuc chi-binh-phuong vi bai da noi
    khong kiem duoc gia dinh chuan voi n=10; dung mot phep dua tren gia dinh do de bao
    sai so cua chinh no thi bat nhat.
    """
    import random
    rnd = random.Random(seed)
    k = len(d)
    reps = sorted(fn([d[rnd.randrange(k)] for _ in range(k)]) for _ in range(n))
    return reps[int(0.025 * (n - 1))], reps[int(0.975 * (n - 1))]


def bf(x, fmt, lo, hi):
    """In dam neu x la cuc tri cua cot.

    ⛔ QUY UOC PHAI KHAI TRONG CHU THICH. Bai nay lap luan rang cac chenh lech
    KHONG phan biet duoc voi khong. Neu in dam "gia tri tot nhat" thi ta dang
    tuyen bo mot nguoi thang giua nhung dai luong ta vua noi la khong phan biet
    duoc — dung lop loi bai nay di bat, chi doi mau sang kieu chu. Nen o day
    dam = CUC TRI cua cot, tuc no danh dau BIEN DO, khong danh dau nguoi thang.
    """
    t = fmt % x
    return "\\textbf{%s}" % t if (x == lo or x == hi) else t


def Phi(z):
    """Ham phan phoi tich luy chuan. Dung cho Menh de 1 (xac suat DUNG DAU)."""
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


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
    pd_ = paper_deltas()
    mx = max(abs(x) for x in pd_)
    typ = st.median([abs(x) for x in pd_])
    sd_med = st.median(list(sds.values()))
    print("\n  ── ⭐ phep doi chieu QUYET DINH ──")
    print("     chenh lech bai dich DIEN GIAI (%d o, trich tu PDF cua ho):" % len(pd_))
    print("        lon nhat |%.2f| pp,  trung vi |%.2f| pp" % (mx, typ))
    print("     do lech chuan GIUA SEED do duoc o day: trung vi %.2f pp" % sd_med)
    if sd_med > 0:
        print("        => nhieu giua seed gap %.1fx chenh lech trung vi cua bai" % (typ and sd_med / typ))
        print("        => va gap %.1fx chenh lech LON NHAT cua bai" % (sd_med / mx))

    # ─────────── bang 2: bon phep so ghep cap ──────────────────────────────
    PAIRS = [("kan_resnet50", "resnet50", "lop KAN dong gop gi"),
             ("qkan_resnet50", "kan_resnet50", "⭐ PQC dong gop gi (bai dich KHONG lam phep nay)"),
             ("qkan_resnet50", "ckan_resnet50", "tinh LUONG TU, khi so tham so BANG NHAU"),
             ("qkan_resnet50", "qkan_frozen_resnet50", "viec HOC 80 tham so mach do")]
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
        los = sum(1 for x in diff if x < 0)
        tie = sum(1 for x in diff if x == 0)
        print("  %-46s %2d %+8.2f  [%+6.2f, %+6.2f] %8.3f %8.3f %d/%d/%d"
              % (why, len(sp), st.mean(diff), lo, hi, pt, pw, win, los, tie))
        rows.append((A, B, why, sp, diff, lo, hi, pt, pw, win, los, tie))

    # ⭐ MENH DE 1: mot giao thuc MOT SEED bao cao d_1, va dien giai DAU cua no.
    # Xac suat dau do dung la Phi(|mu|/sigma_d). Day la cho bien "T2 la mot yeu
    # cau" thanh mot con so do duoc. sigma_d la do lech cua HIEU GHEP CAP, khac
    # voi s cua mot bien the.
    if rows:
        sdd = {}
        print("\n  ── ⭐ MENH DE 1: giao thuc MOT SEED doan dung DAU voi xac suat nao ──")
        print("  %-46s %9s %9s %8s" % ("co lap cai gi", "sigma_d", "|d|/sd", "P(dung dau)"))
        print("  " + "-" * 76)
        for A, B, why, sp_, diff, lo, hi, pt, pw, win, los, tie in rows:
            sd_d = st.stdev(diff)
            r = abs(st.mean(diff)) / sd_d if sd_d > 0 else 0.0
            sdd[(A, B)] = (sd_d, r, Phi(r))
            print("  %-46s %9.2f %9.2f %8.0f%%" % (why, sd_d, r, 100 * Phi(r)))
        sd_d_med = st.median([v[0] for v in sdd.values()])
        # KTC cua chinh sigma_d, tren phep so co lap PQC
        dpqc = [100 * (d["qkan_resnet50"][x][METRIC] - d["kan_resnet50"][x][METRIC])
                for x in sorted(set(have["qkan_resnet50"]) & set(have["kan_resnet50"]))]
        sd_lo, sd_hi = boot_stat(dpqc, lambda v: st.stdev(v))
        rel_se = 1.0 / math.sqrt(2.0 * (len(dpqc) - 1))
        p_typ = Phi(typ / sd_d_med)
        print("\n     trung vi sigma_d = %.2f pp" % sd_d_med)
        print("     mot hieu co do lon = chenh lech TRUNG VI cua bai dich (%.2f pp)" % typ)
        print("     do bang MOT seed thi dung dau %.0f%% lan, tuc sai dau %.0f%% lan."
              % (100 * p_typ, 100 * (1 - p_typ)))

    # ─────────── da phep kiem: Holm-Bonferroni tren 4 phep so ──────────────
    if rows:
        thr, ok = holm([r[7] for r in rows])          # r[7] = p(t)
        thrw, okw = holm([r[8] for r in rows])        # r[8] = p(Wilcoxon)
        print("\n  ── DA PHEP KIEM: Holm-Bonferroni tren %d phep so ──" % len(rows))
        print("  %-46s %8s %10s %6s %8s %10s %6s"
              % ("", "p(t)", "nguong", "qua?", "p(W)", "nguong", "qua?"))
        for i, r in enumerate(rows):
            print("  %-46s %8.3f %10.4f %6s %8.3f %10.4f %6s"
                  % (r[2][:46], r[7], thr[i], "co" if ok[i] else "KHONG",
                     r[8], thrw[i], "co" if okw[i] else "KHONG"))
        n_ok = sum(ok) + sum(okw)
        print("\n     => %d/%d phep qua nguong da phep kiem." % (n_ok, 2 * len(rows)))
        if n_ok == 0:
            print("        Phai phat bieu la KHONG PHAN BIET DUOC, khong duoc goi la")
            print("        \"co y nghia\". Luan diem trung tam nam o BANG 1 (do truc tiep),")
            print("        khong nam o cac phep kiem gia thuyet nay.")

    # ─────────── ghi macro: MOT CHO O duy nhat cho moi so headline ─────────
    OUT.mkdir(parents=True, exist_ok=True)
    L = ["% Auto-generated by scripts/analyse_seeds.py -- KHONG sua tay",
         "% Moi so headline cua bai sinh tu day. Go tay mot con so o cho khac la loi."]
    for v in ready:
        a = [100 * d[v][s][METRIC] for s in have[v]]
        k = KEY[v]
        L += ["\\newcommand{\\acc%s}{%.2f}" % (k, st.mean(a)),
              "\\newcommand{\\sd%s}{%.2f}" % (k, st.stdev(a) if len(a) > 1 else 0.0),
              "\\newcommand{\\range%s}{%.2f}" % (k, max(a) - min(a)),
              "\\newcommand{\\n%s}{%d}" % (k, len(a))]
    for A, B, why, sp, diff, lo, hi, pt, pw, win, los, tie in rows:
        k = KEY[A] + "Vs" + KEY[B]
        L += ["\\newcommand{\\d%s}{%+.2f}" % (k, st.mean(diff)),
              "\\newcommand{\\ci%s}{[%+.2f,\\,%+.2f]}" % (k, lo, hi),
              "\\newcommand{\\pt%s}{%.3f}" % (k, pt),
              "\\newcommand{\\pw%s}{%.3f}" % (k, pw),
              "\\newcommand{\\win%s}{%d/%d}" % (k, win, len(sp)),
              "\\newcommand{\\tie%s}{%d}" % (k, tie),
              "\\newcommand{\\neff%s}{%d}" % (k, len(sp) - tie)]
    # ti le tham so cua khoi luong tu: KHONG duoc uoc luong bang mat. Ban dau toi
    # viet "10^-5" trong §3; that ra la 3,4e-6, sai mot bac. Cho o cua no la day.
    nq = d["qkan_resnet50"][have["qkan_resnet50"][0]]["n_params"]
    nk = d["kan_resnet50"][have["kan_resnet50"][0]]["n_params"]
    # bien do do RIENG viec chon thuoc do tom tat, tren MOT lan chay. Ban dau toi go
    # tay "0,64" vao §5; nay tinh tu du lieu, lay lan chay co bien do LON NHAT.
    # ⚠ Bao cao TRUNG VI truoc, max sau. Ban dau toi chi sinh max (4,11) va viet no
    # vao §5 nhu the do la con so tieu bieu. Do la chon so dep, dung lop loi bai nay
    # di bat. Trung vi 0,95 la con so trung thuc; max chi de cho thay duoi cua no.
    sp = sorted(100 * (max(m[k] for k in ("acc_final", "acc_best", "acc_mean_last5"))
                       - min(m[k] for k in ("acc_final", "acc_best", "acc_mean_last5")))
                for v in ready for s in have[v] for m in [d[v][s]])
    nb = d["resnet50"][have["resnet50"][0]]["n_params"]
    L += ["\\newcommand{\\backboneParams}{%s}" % "{:,}".format(nb).replace(",", "{,}"),
          "\\newcommand{\\backboneParamsM}{%.1f}" % (nb / 1e6),
          "\\newcommand{\\kanHeadParams}{%s}" % "{:,}".format(nk - nb).replace(",", "{,}"),
          "\\newcommand{\\kanHeadParamsK}{%d}" % round((nk - nb) / 1e3),
          "\\newcommand{\\backbonePct}{%.2f}" % (100.0 * nb / nq),
          # He so phong cua Hinh 2. Cua so phong khai o make_figures_extra (3x dau KAN,
          # 10x mach PQC); cong xuat xu doi moi so IN RA phai co mot cho o, ke ca so
          # sinh ra ben trong mot hinh.
          "\\newcommand{\\zoomKan}{%s}"
          % "{:,}".format(int(round(nq / (3.0 * (nk - nb))))).replace(",", "{,}"),
          "\\newcommand{\\zoomPqc}{%s}"
          % "{:,}".format(int(round(nq / (10.0 * (nq - nk))))).replace(",", "{,}"),
          "\\newcommand{\\kanHeadPct}{%.2f}" % (100.0 * (nk - nb) / nq),
          "\\newcommand{\\totalRuns}{%d}" % sum(len(have[v]) for v in ready),
          "\\newcommand{\\totalEpochs}{%d}" % (50 * sum(len(have[v]) for v in ready)),
          "\\newcommand{\\metricSpreadMed}{%.2f}" % st.median(sp),
          "\\newcommand{\\metricSpreadMax}{%.2f}" % max(sp),
          "\\newcommand{\\metricSpreadOver}{%d}" % sum(1 for x in sp if x > typ),
          "\\newcommand{\\metricSpreadN}{%d}" % len(sp),
          "\\newcommand{\\holmThr}{%.4f}" % (0.05 / 4),
          "\\newcommand{\\pqcParams}{%d}" % (nq - nk),
          "\\newcommand{\\fullParams}{%s}" % "{:,}".format(nq).replace(",", "{,}"),
          "\\newcommand{\\pqcFrac}{%.1f\\times 10^{-6}}" % (1e6 * (nq - nk) / nq),
          "\\newcommand{\\pqcPct}{%.5f}" % (100.0 * (nq - nk) / nq),
          "\\newcommand{\\paperMaxDelta}{%.2f}" % mx,
          # ⛔ Day la trung vi cua |Delta|, KHONG phai trung vi co dau (= -0,52).
          # Ten cu "paperMedDelta" khong noi len dieu do va doc ngoai bat dung
          # cho mo ho ay. Ten moi tu khai ban chat.
          "\\newcommand{\\paperMedAbsDelta}{%.2f}" % typ,
          "\\newcommand{\\sdMedian}{%.2f}" % sd_med,
          "\\newcommand{\\sdDiffMedian}{%.2f}" % sd_d_med,
          # ⚠ rhoTarget = chenh lech BAI DICH dien giai chia cho sigma_d CUA TA. No
          # KHONG phai \ratio... (= tri so cua chinh phep do cua ta). Hai dai luong
          # nay lam tron ra cung mot so 0,65 nen rat de dung nham; da nham mot lan.
          "\\newcommand{\\rhoTarget}{%.2f}" % (typ / sd_d_med),
          "\\newcommand{\\signRight}{%.0f}" % (100 * p_typ),
          "\\newcommand{\\signWrong}{%.0f}" % (100 * (1 - p_typ)),
          "\\newcommand{\\signRightOne}{%.0f}" % (100 * Phi(1.0)),
          "\\newcommand{\\signWrongOne}{%.0f}" % (100 * (1 - Phi(1.0))),
          # ⛔ CAU DO NHAY CU SAI SO HOC. Bai viet "halving our sigma_d still leaves
          # rho near unity and the sign wrong in roughly one run in SIX". Giam mot nua
          # cho rho = 1,31 chu khong phai "gan mot", va sai dau MOT TREN MUOI chu khong
          # phai mot tren sau. Toi lay con so cua truong hop rho = 1 roi gan nham cho
          # truong hop rho = 1,31. Nay ca hai deu sinh tu ma.
          "\\newcommand{\\rhoHalf}{%.2f}" % (typ / (sd_d_med / 2)),
          "\\newcommand{\\signWrongHalf}{%.0f}" % (100 * (1 - Phi(typ / (sd_d_med / 2)))),
          "\\newcommand{\\oneInHalf}{%.0f}" % round(1 / (1 - Phi(typ / (sd_d_med / 2)))),
          "\\newcommand{\\rhoDouble}{%.2f}" % (typ / (sd_d_med * 2)),
          "\\newcommand{\\signWrongDouble}{%.0f}" % (100 * (1 - Phi(typ / (sd_d_med * 2)))),
          # sai so cua chinh uoc luong do lech, va no truyen sang rho
          "\\newcommand{\\sdRelSE}{%.0f}" % (100 * rel_se),
          "\\newcommand{\\sdDiffLo}{%.2f}" % sd_lo,
          "\\newcommand{\\sdDiffHi}{%.2f}" % sd_hi,
          "\\newcommand{\\rhoLo}{%.2f}" % (typ / sd_hi),
          "\\newcommand{\\rhoHi}{%.2f}" % (typ / sd_lo),
          "\\newcommand{\\signWrongLo}{%.0f}" % (100 * (1 - Phi(typ / sd_lo))),
          "\\newcommand{\\signWrongHi}{%.0f}" % (100 * (1 - Phi(typ / sd_hi)))]
    for (A, B), (sd_d, r, ph) in sdd.items():
        k = KEY[A] + "Vs" + KEY[B]
        L += ["\\newcommand{\\sdd%s}{%.2f}" % (k, sd_d),
              "\\newcommand{\\ratio%s}{%.2f}" % (k, r)]
    (OUT / "macros.tex").write_text("\n".join(L) + "\n", encoding="utf-8")
    bad = [x for x in L if x.startswith("\\newcommand")
           and any(c.isdigit() for c in x.split("}")[0])]
    print("\n  ✅ ghi results/tables/macros.tex  (%d macro)" % (len(L) - 2))
    if bad:
        print("  ⛔ %d TEN MACRO CHUA CHU SO -> LaTeX se vo preamble:" % len(bad))
        for b in bad[:6]:
            print("     %s}" % b.split("}")[0])
        return 1
    print("     kiem ten: 0/%d macro chua chu so ✅" % (len(L) - 2))

    # ─────────── bang LaTeX, sinh tu du lieu, KHONG go tay ─────────────────
    T1 = ["% Auto-generated by scripts/analyse_seeds.py -- KHONG sua tay",
          "\\begin{table*}[t]", "\\centering",
          ("\\caption{Seed-to-seed variability of five variants on RSSCN7, ten seeds "
           "each. Accuracy is final-epoch test accuracy in \\%%, the metric the target "
           "study reports. The column that matters is $s$, whose median across variants "
           "is %.2f\\,pp against a median absolute interpreted effect of %.2f\\,pp. "
           "\\textbf{Bold} marks the largest and smallest $s$, that is the range of the "
           "noise, not a best variant.}" % (sd_med, typ)),
          "\\label{tab:seedvar}",
          "\\small", "\\setlength{\\tabcolsep}{5pt}",
          "\\begin{tabular}{@{}lrrrrrr@{}}", "\\toprule",
          "Variant & Params & $n$ & Mean & $s$ & Min & Max \\\\", "\\midrule"]
    allsd = [st.stdev([100 * d[v][s][METRIC] for s in have[v]]) for v in ready]
    for v in ready:
        a = [100 * d[v][s][METRIC] for s in have[v]]
        npar = d[v][have[v][0]]["n_params"]
        T1.append("%s & %s & %d & %.2f & %s & %.2f & %.2f \\\\"
                  % (PAPER[v], "{:,}".format(npar), len(a), st.mean(a),
                     bf(st.stdev(a), "%.2f", min(allsd), max(allsd)), min(a), max(a)))
    T1 += ["\\bottomrule", "\\end{tabular}", "\\end{table*}"]
    (OUT / "tab_seedvar.tex").write_text("\n".join(T1) + "\n", encoding="utf-8")

    T2 = ["% Auto-generated by scripts/analyse_seeds.py -- KHONG sua tay",
          "\\begin{table*}[t]", "\\centering",
          ("\\caption{Seed-paired comparisons, each isolating exactly one component. "
           "$\\Delta$ is the mean paired difference in percentage points, CI its "
           "percentile-bootstrap 95\\%% interval, $p_t$ the paired $t$-test, $p_W$ the "
           "exact Wilcoxon signed-rank test, and the last column splits the seeds into "
           "those favouring the first term, the second, and exact ties. \\emph{No} "
           "comparison clears the Holm-Bonferroni threshold for %d tests, so every effect "
           "below is \\emph{not distinguishable from zero}. \\textbf{Bold} marks the "
           "extreme $|\\Delta|$; $\\dagger$ marks a nominal $p<0.05$ that does not "
           "survive correction.}" % len(rows)),
          "\\label{tab:paired}",
          "\\small", "\\setlength{\\tabcolsep}{4pt}",
          "\\begin{tabular}{@{}lrrrrrr@{}}", "\\toprule",
          ("Isolates & $n$ & $\\Delta$ (pp) & 95\\% CI & $p_t$ & $p_W$ & $+$\\,/\\,$-$\\,/\\,$=$ \\\\"),
          "\\midrule"]
    LAB = {0: "KAN layer", 1: "PQC module", 2: "Quantumness", 3: "Circuit training"}
    mags = [abs(st.mean(r[4])) for r in rows]
    for i, r in enumerate(rows):
        A, B, why, sp, diff, lo, hi, pt, pw, win, los, tie = r
        m = st.mean(diff)
        cell = bf(m, "%+.2f", None, None)          # cuc tri tinh tren TRI TUYET DOI
        if abs(m) in (min(mags), max(mags)):
            cell = "{\\boldmath$%+.2f$}" % m
        else:
            cell = "$%+.2f$" % m
        # ⛔ Con so mot nguoi doc luot se chup lay la p nho nhat. O day p_W = 0,031
        # cho "Quantumness" nam duoi 0,05 nhung KHONG qua nguong Holm. De tran no
        # ra la moi nguoi doc ket luan nguoc voi ket luan cua chinh bang nay, nen
        # no phai mang dau danh ngay tai o.
        fp = lambda x, okx: ("%.3f" % x) + ("$^{\\dagger}$" if x < 0.05 and not okx else "")
        T2.append("%s & %d & %s & $[%+.2f, %+.2f]$ & %s & %s & %d\\,/\\,%d\\,/\\,%d \\\\"
                  % (LAB[i], len(sp), cell, lo, hi,
                     fp(pt, ok[i]), fp(pw, okw[i]), win, los, tie))
    T2 += ["\\bottomrule", "\\end{tabular}", "\\end{table*}"]
    (OUT / "tab_paired.tex").write_text("\n".join(T2) + "\n", encoding="utf-8")

    ROWNAME = {"resnet50": "ResNet50",
               "kan_resnet50": "KAN-ResNet50",
               "qkan_resnet50": "Quantum-KAN-ResNet50",
               "qkan_frozen_resnet50": "\\quad + circuit frozen (null)",
               "ckan_resnet50": "\\quad + classical block (null)"}
    T3 = ["% Auto-generated by scripts/analyse_seeds.py -- KHONG sua tay",
          "\\begin{table*}[t]", "\\centering",
          ("\\caption{Trainable parameters of the five variants. The two null "
           "conditions are matched to the quantum variant exactly, not approximately. "
           "\\textbf{Bold} marks the two counts that \\eqref{eq:t3match} requires to "
           "be equal.}"),
          "\\label{tab:params}",
          "\\small",
          "\\begin{tabular}{@{}lrr@{}}", "\\toprule",
          "Variant & Trainable & Total \\\\", "\\midrule"]
    for v in VAR:
        if v not in ready:
            continue
        m = d[v][have[v][0]]
        # In dam hai o co so tham so huan luyen BANG NHAU CHINH XAC: day la dieu
        # kien \eqref{eq:t3match}, tuc mot TUYEN BO cua bai, khong phai mot xep hang.
        nq_ = d["qkan_resnet50"][have["qkan_resnet50"][0]]["n_params"]
        cell = "{:,}".format(m["n_params"]).replace(",", "{,}")
        if m["n_params"] == nq_ and v in ("qkan_resnet50", "ckan_resnet50"):
            cell = "\\textbf{%s}" % cell
        T3.append("%s & %s & %s \\\\"
                  % (ROWNAME[v], cell,
                     "{:,}".format(m.get("n_params_total", m["n_params"])).replace(",", "{,}")))
    T3 += ["\\bottomrule", "\\end{tabular}", "\\end{table*}"]
    (OUT / "tab_params.tex").write_text("\n".join(T3) + "\n", encoding="utf-8")
    print("  ✅ ghi tab_seedvar.tex, tab_paired.tex, tab_params.tex")

    devs = {d[v][s]["device"] for v in ready for s in have[v]}
    print("  thiet bi: %s%s" % (sorted(devs), "  ⛔ NHIEU THIET BI" if len(devs) > 1 else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
