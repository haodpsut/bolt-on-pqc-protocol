"""Bon hinh BO SUNG, moi hinh chong mot luan diem hien CHUA CO hinh nao do.

VI SAO THEM. Ban thao co ba hinh; Hao chi ra do la it so voi chuan tap chi. Nhung them
hinh cho du so la lam day, nen moi hinh o day phai gan voi mot cau TRONG BAI ma hien
chi co chu:

  fig_budget   §1 noi mo-dun luong tu la 3,4e-6 tong tham so. Do la tien de cua ca bai
               va chua co hinh nao. Thang log cho thay khoang cach that.
  fig_curves   §4 khai giao thuc 50 epoch + ReduceLROnPlateau. Duong hoi tu cho thay
               giao thuc do CHAY DUNG, va cho thay vi sao chon thuoc do lai quan trong.
  fig_metric   §5 noi chon thuoc do dich so toi 4,11 pp. Cau do hien khong co hinh.
  fig_paired   §5 noi cac phep so DOI DAU giua cac seed. Forest plot chi cho thay
               trung binh; hinh nay cho thay TUNG SEED, tuc cho thay dau khong on dinh.

Moi hinh deu: xuat .pgf (LaTeX tu sap chu), mau doc tu dph-figstyle.tex, vai tro ma
hoa bang net/hinh dang chu khong chi bang mau.
"""
from __future__ import annotations
import csv
import json
import re
import statistics as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import figstyle as FST     # MOT cho o cho mau, co chu, do day net, kho

import matplotlib
matplotlib.use("pgf")
import matplotlib.pyplot as plt          # noqa: E402

# KHO CHU CUA TAI LIEU do bang \the\textwidth: 390 pt = 5,40 inch.
# Ve dung kho do va KHONG dung \resizebox: phong hinh lam co chu trong
# hinh khac than bai, tuc pha dung thu vua bo cong suc di sua.
ROOT = Path(__file__).resolve().parents[1]
# nt: ghi vao paper/figures khi co ban thao, khong thi vao results/figures cua kho.
_P = ROOT.parent / "paper" / "figures"
OUT = _P if _P.exists() else (ROOT / "results" / "figures")
STYLE = OUT / "dph-figstyle.tex"

P = FST.palette()
A, B, C, D, E, GRAY = (P["dphA"], P["dphB"], P["dphC"], P["dphD"], P["dphE"], P["dphGray"])

plt.rcParams.update(FST.rcparams([ROOT / "results" / "tables" / f for f in
             ("macros.tex", "target_macros.tex", "verify_macros.tex", "machine_macros.tex")]))

# ⚠ matplotlib chay MOT tien trinh LaTeX RIENG de do kich thuoc chu. Trong tien trinh
# do, macro cua ban thao chua ton tai, nen "\\fullParams" lam no chet voi
# "Undefined control sequence" va KHONG sinh ra hinh nao. Nap dung cac tep macro vao
# preamble cua pgf, bang duong dan TUYET DOI vi matplotlib chay LaTeX trong thu muc tam.
plt.rcParams["pgf.preamble"] = FST.pgf_preamble(ROOT)

# KHO THAT o che do HAI COT, do bang \the\columnwidth / \the\textwidth:
#   mot cot 3,49 inch  |  hai cot 7,22 inch
# Ban truoc ve MOI hinh o 5,3 inch: khong trung kho nao, nen tran cot va de
# len chu thich hinh ben canh. Moi hinh nay khai dung kho cua no.
FIGW = FST.FIGW

VAR = ["resnet50", "kan_resnet50", "qkan_resnet50",
       "qkan_frozen_resnet50", "ckan_resnet50"]
SHORT = {"resnet50": "ResNet50", "kan_resnet50": "KAN", "qkan_resnet50": "Q-KAN",
         "qkan_frozen_resnet50": "Q-KAN$_{\\mathrm{fr}}$", "ckan_resnet50": "C-KAN"}
# ⛔ BAN TRUOC TO NAM BIEN THE BANG NAM MAU: GRAY, A, C, D, B. Do la dung bang mau
# NGU NGHIA nhu bang mau PHAN LOAI, va no khong chi xau ma con SAI Y:
# quy uoc ghi dphB = "phan CHAY DUOC", dphC = "phan HONG". Toi to `ckan` (null co dien)
# XANH LA va `qkan` (luong tu) CAM, tuc nhet san mot phan quyet vao mau, trong khi ca
# bai lap luan rang CHUA phan biet duoc hai cai do.
#
# Nay: bien the la bien PHAN LOAI, khong co ngu nghia tot/xau, nen dung MOT mau (dphA)
# va phan biet bang NET — dung nguyen tac cua chinh figure-kit. Rieng xuong song tran
# de mau xam vi no la MOC THAM CHIEU, khong phai mot bien the ngang hang.
LS = {"resnet50": "-", "kan_resnet50": "--", "qkan_resnet50": "-.",
      "qkan_frozen_resnet50": (0, (1, 1.2)), "ckan_resnet50": (0, (4, 1, 1, 1))}
COL = {"resnet50": GRAY, "kan_resnet50": A, "qkan_resnet50": A,
       "qkan_frozen_resnet50": A, "ckan_resnet50": A}


def runs_meta():
    d = {v: {} for v in VAR}
    for p in sorted((ROOT / "results" / "runs").glob("main__*/metrics.json")):
        m = json.loads(p.read_text())
        if m["variant"] in d:
            d[m["variant"]][m["seed"]] = m
    return d


def curves():
    d = {v: {} for v in VAR}
    for p in sorted((ROOT / "results" / "runs").glob("main__*/per_epoch.csv")):
        nm = p.parent.name
        v = next((x for x in sorted(VAR, key=len, reverse=True)
                  if nm.startswith("main__" + x + "__")), None)
        if v is None:
            continue
        s = int(nm.rsplit("seed", 1)[1])
        d[v][s] = [100 * float(r["test_acc"]) for r in csv.DictReader(open(p))]
    return d


# ─────────────────── 1. ngan sach tham so ───────────────────────────────────
def fig_budget(meta):
    """Lollipop truc LOG: ba thanh phan cach nhau MAY BAC DO LON.

    (Sua lan sau. Nam lan truoc, ba y tuong, deu hong:)
      1-2  truc log dang THANH -> pgf sinh phep doi -491 inch va pdflatex chet; va
           thanh tren truc log ngu y DIEN TICH, lam khoi 80 tham so trong dang ke
      3-5  thang phong dan -> doc duoc, nhung van la thanh, van cong kenh, va van
           phai giai thich bang chu thich moi hieu

    NGHI LAI TU DAU. Thong diep la mot TI SO 1 : 295.464, tuc chuyen BAC DO LON, khong
    phai chuyen dien tich. Thanh ngang ngu y dien tich nen luon thua o day. Lollipop
    (cuong + cham) ngu y VI TRI TREN MOT THANG, dung dieu can noi, va truc log la cach
    doc bac do lon tu nhien nhat.

    Chong lai phan bac "truc log lam thu nho trong to": cot phai in THANG ti le phan
    tram tren tong. Nguoi doc co ca hai thong tin, moi cai o dang no doc tot nhat.
    """
    q = meta["qkan_resnet50"][sorted(meta["qkan_resnet50"])[0]]["n_params"]
    k = meta["kan_resnet50"][sorted(meta["kan_resnet50"])[0]]["n_params"]
    r = meta["resnet50"][sorted(meta["resnet50"])[0]]["n_params"]
    rows = [("ResNet50 backbone", r, GRAY, r"$\backboneParams$", r"$\backbonePct$\%"),
            ("KAN head", k - r, A, r"$\kanHeadParams$", r"$\kanHeadPct$\%"),
            ("PQC module", q - k, C, r"$\pqcParams$", r"$\pqcPct$\%")]

    fig, ax = plt.subplots(figsize=(FIGW["fig_budget"], 1.55))
    for i, (nm, n, col, cnt, pct) in enumerate(rows):
        y = len(rows) - 1 - i
        ax.plot([10, n], [y, y], color=col, lw=FST.LW["data"], solid_capstyle="butt",
                zorder=2)
        ax.plot([n], [y], marker="o", ms=FST.MS["summary"], color=col, zorder=3)
        ax.text(n * 1.45, y, cnt, va="center", ha="left",
                fontsize=FST.FS["note"], color=col)
        ax.text(1.02, y, pct, transform=ax.get_yaxis_transform(), va="center",
                ha="left", fontsize=FST.FS["note"], color=col)

    ax.set_xscale("log")
    ax.set_xlim(10, 3e9)                      # gioi han va vach DAT TAY: de mac dinh
    ax.set_xticks([1e2, 1e3, 1e4, 1e5, 1e6, 1e7])   # thi pgf sinh toa do khong lo
    ax.set_xticklabels([r"$10^{%d}$" % e for e in (2, 3, 4, 5, 6, 7)])
    ax.set_ylim(-0.6, len(rows) - 0.05)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows][::-1])
    ax.set_xlabel("trainable parameters (logarithmic axis)")
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", color=GRAY, lw=FST.LW['grid'], ls=":", zorder=0)
    ax.set_axisbelow(True)
    # nhan cot phai: dat trong khung truc, khong tren dinh (ban truoc bi cat mat dong
    # dau vi no nam ngoai vung ve va matplotlib khong noi rong khung cho no)
    ax.text(1.02, len(rows) - 0.15, "share of total",
            transform=ax.get_yaxis_transform(), va="bottom", ha="left",
            fontsize=FST.FS["note"], color=GRAY)
    fig.subplots_adjust(left=0.19, right=0.86, top=0.99, bottom=0.30)

    declare("fig_budget", fig)
    fig.savefig(OUT / "fig_budget.pgf")
    plt.close(fig)


# ─────────────────── 2. duong hoi tu ────────────────────────────────────────
def fig_curves(cv):
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(FIGW['fig_curves'], 2.7),
                                  gridspec_kw={"width_ratios": [1.5, 1]})
    # MOT dai bao duy nhat, tren TOAN BO 50 lan chay. Ban truoc ve nam dai min-max
    # chong len nhau va chung thanh mot dam mo khong doc duoc gi.
    allr = [cv[v][s] for v in VAR for s in sorted(cv[v])]
    n = min(len(x) for x in allr)
    ep = list(range(1, n + 1))
    ax.fill_between(ep, [min(x[e] for x in allr) for e in range(n)],
                    [max(x[e] for x in allr) for e in range(n)],
                    color=GRAY, alpha=0.13, linewidth=0,
                    label="min--max, all %d runs" % len(allr))
    means = {}
    for v in VAR:
        M = [cv[v][s] for s in sorted(cv[v])]
        means[v] = [st.mean(x[e] for x in M) for e in range(n)]
        ax.plot(ep, means[v], ls=LS[v], color=COL[v], lw=FST.LW['data'], label=SHORT[v])
        ax2.plot(ep, means[v], ls=LS[v], color=COL[v], lw=FST.LW['data'])
    ax.set_xlabel("epoch")
    ax.set_ylabel("test accuracy (\\%)")
    ax.set_ylim(55, 100)
    ax.legend(frameon=False, loc="lower right", ncol=2, handlelength=2.4,
              labelspacing=0.25, columnspacing=1.0)
    ax.set_title("(a) mean over 10 seeds; band $=$ min--max",
                 fontsize=FST.FS['panel'], color=GRAY, loc="left")
    # ⛔ Gioi han truc ban truoc go cung 93,0-95,2 va CAT CUT cac duong: chung tut
    # xuong duoi roi bien mat, de lai nhung mau dut doan trong nhu loi ve. Nay tinh
    # tu chinh du lieu cua doan duoc phong to, cong le hai ben.
    lo2 = min(means[v][e] for v in VAR for e in range(34, n))
    hi2 = max(means[v][e] for v in VAR for e in range(34, n))
    pad = 0.12 * (hi2 - lo2)
    ax2.set_xlim(35, 50)
    ax2.set_ylim(lo2 - pad, hi2 + pad)
    ax2.set_xlabel("epoch")
    ax2.set_title("(b) final 15 epochs, enlarged", fontsize=FST.FS['panel'], color=GRAY, loc="left")
    fig.tight_layout()
    declare("fig_curves", fig)
    fig.savefig(OUT / "fig_curves.pgf")
    plt.close(fig)


# ─────────────────── 3. do nhay theo THUOC DO ───────────────────────────────
def fig_metric(meta, med_effect):
    fig, ax = plt.subplots(figsize=(FIGW['fig_metric'], 2.6))
    sp = []
    for i, v in enumerate(VAR):
        for s in sorted(meta[v]):
            m = meta[v][s]
            three = [100 * m[k] for k in ("acc_final", "acc_best", "acc_mean_last5")]
            sp.append(max(three) - min(three))
            ax.plot([i], [max(three) - min(three)], marker="o", ms=FST.MS['point'],
                    mfc="white", mec=A, mew=0.8)
    ax.axhline(med_effect, color=C, lw=FST.LW['accent'], ls="--")
    ax.text(len(VAR) - 0.55, med_effect + 0.12,
            "median effect the study interprets (%.2f pp)" % med_effect,
            fontsize=FST.FS['note'], color=C, ha="right", va="bottom")
    ax.axhline(st.median(sp), color=GRAY, lw=FST.LW['rule'], ls=":")
    # ⛔ HAI DUONG KE CACH NHAU 0,13 pp, va ban truoc dat CA HAI nhan o phia TREN
    # duong cua no. Nhan xam bi chinh duong dut mau cam gach ngang qua, va hai nhan
    # de len nhau. Bat duoc khi doi font than bai (chu rong them mot chut), nhung no
    # da chat cho tu truoc: khoang cach hai duong nho hon chieu cao mot dong chu.
    # Nhan xam xuong DUOI duong cua no; nhan cam giu o tren. Khong bao gio dat hai
    # nhan cung phia khi hai duong gan hon mot dong chu.
    # Va can PHAI cung phia voi cot du lieu: dat o -0,42 thi chu de len chinh cac
    # vong tron cua ResNet50 va KAN. Canh phai, cung mep voi nhan cam.
    ax.text(len(VAR) - 0.55, st.median(sp) - 0.06,
            "median spread (%.2f pp)" % st.median(sp),
            fontsize=FST.FS['note'], color=GRAY, ha="right", va="top")
    ax.set_xticks(range(len(VAR)))
    ax.set_xticklabels([SHORT[v] for v in VAR], fontsize=FST.FS['panel'])
    ax.set_ylabel("spread across the three\nsummary metrics (pp)")
    ax.set_xlim(-0.5, len(VAR) - 0.5)
    n_over = sum(1 for x in sp if x > med_effect)
    ax.set_title("%d of %d runs spread further than the interpreted effect"
                 % (n_over, len(sp)), fontsize=FST.FS['panel'], color=GRAY, loc="left")
    fig.tight_layout()
    declare("fig_metric", fig)
    fig.savefig(OUT / "fig_metric.pgf")
    plt.close(fig)


# ─────────────────── 4. hieu GHEP CAP tung seed ─────────────────────────────
def fig_paired(meta):
    PAIRS = [("kan_resnet50", "resnet50", "KAN layer"),
             ("qkan_resnet50", "kan_resnet50", "PQC module"),
             ("qkan_resnet50", "ckan_resnet50", "quantumness"),
             ("qkan_resnet50", "qkan_frozen_resnet50", "circuit training")]
    fig, ax = plt.subplots(figsize=(FIGW['fig_paired'], 2.7))
    yy = list(range(len(PAIRS)))[::-1]
    for k, (a1, b1, lb) in zip(yy, PAIRS):
        sp = sorted(set(meta[a1]) & set(meta[b1]))
        dif = [100 * (meta[a1][s]["acc_final"] - meta[b1][s]["acc_final"]) for s in sp]
        for j, dv in enumerate(dif):
            ax.plot([dv], [k + (j - (len(dif) - 1) / 2) * 0.045],
                    marker="o", ms=FST.MS['point'], mfc="white",
                    mec=(B if dv > 0 else C if dv < 0 else GRAY), mew=0.9)
        ax.plot([st.mean(dif)], [k], marker="D", ms=FST.MS['summary'], color=A, zorder=5)
        ax.text(2.45, k, "%d$+$ / %d$-$" % (sum(1 for x in dif if x > 0),
                                            sum(1 for x in dif if x < 0)),
                va="center", ha="right", fontsize=FST.FS['note'], color=GRAY)
    ax.axvline(0, color="black", lw=FST.LW['rule'])
    ax.set_yticks(yy)
    ax.set_yticklabels([p[2] for p in PAIRS], fontsize=FST.FS['axis'])
    ax.set_xlabel("per-seed paired difference (pp)")
    ax.set_xlim(-3.6, 2.6)
    ax.set_title("open circles: one seed each; diamond: mean",
                 fontsize=FST.FS['panel'], color=GRAY, loc="left")
    fig.tight_layout()
    declare("fig_paired", fig)
    fig.savefig(OUT / "fig_paired.pgf")
    plt.close(fig)



def declare(name, fig):
    """Ghi ban khai cho mot hinh: so bang va loai truc. Cong check_captions doc no.

    Ban khai nay ton tai vi 25/08 mot chu thich noi "logarithmic axis" trong khi hinh
    da doi sang truc tuyen tinh, va KHONG cong nao bat duoc: chu thich la van xuoi nen
    moi cong deu di qua no. Metadata cua hinh phai co mot cho o kiem duoc, y nhu con so.
    """
    import json as _j
    f = OUT / "manifest.json"
    m = _j.loads(f.read_text()) if f.exists() else {}
    axes = fig.get_axes()
    ticks = []
    for a in axes:
        for lab in a.get_xticklabels() + a.get_yticklabels():
            s = lab.get_text().replace("$", "").replace("\\", "").strip()
            if s:
                ticks.append(s)
    m[name] = {"panels": len(axes),
               "xscale": axes[0].get_xscale() if axes else "?",
               "yscale": axes[0].get_yscale() if axes else "?",
               # nhan vach truc la VACH CHIA DO, khong phai con so duoc tuyen bo.
               # Khai o day de cong xuat xu phan biet duoc chung voi so go tay.
               "ticklabels": sorted(set(ticks))}
    f.write_text(_j.dumps(m, indent=2, sort_keys=True))

def main():
    meta, cv = runs_meta(), curves()
    if min(len(meta[v]) for v in VAR) < 2:
        print("  ⛔ chua du du lieu")
        return 1
    tgt = json.loads((ROOT / "results" / "target_tables.json").read_text())
    med = st.median([abs(r["delta_pp"]) for r in tgt["pqc_acc_deltas_pp"]])

    fig_budget(meta)
    fig_curves(cv)
    fig_metric(meta, med)
    fig_paired(meta)
    for f in ("fig_budget", "fig_curves", "fig_metric", "fig_paired"):
        print("  ✅ %s.pgf  (%.0f kB)" % (f, (OUT / (f + ".pgf")).stat().st_size / 1e3))
    return 0


if __name__ == "__main__":
    sys.exit(main())
