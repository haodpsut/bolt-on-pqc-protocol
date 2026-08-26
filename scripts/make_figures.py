"""Sinh hai hinh KET QUA tu du lieu, xuat .pgf de LaTeX TU SAP CHU.

⛔ BAN TRUOC SAI HAI CHO, ca hai deu vi pham figure-kit CUA CHINH PIPELINE ma toi da
doc truoc khi ve:

  1. FONT KHONG KHOP THAN BAI. Ban truoc xuat PDF tu matplotlib, nen chu trong hinh la
     DejaVuSans con than bai la SFRM/CMR (Computer Modern). Do bang `pdffonts`. Day
     dung thu figure-kit sinh ra de chong: "9 tac gia, 4 cong cu ve, font khong khop".
     ⚠ Va cong check_figure_quality.py BAO OK, vi no hoi "font co NHUNG khong" chu
     khong hoi "font co KHOP THAN BAI khong". Cong chay dung, cau hoi thieu mot ve.
  2. GO MA MAU THANG VAO HINH. README ghi ro: "mot bang mau duy nhat, khai trong
     dph-figstyle.tex, KHONG BAO GIO go ma mau thang vao hinh". Toi da chep sau ma HEX
     vao day. Nay doc TU dph-figstyle.tex: doi mau o mot cho la doi ca ba hinh.

CACH SUA. Xuat dinh dang .pgf thay vi .pdf. LaTeX doc no luc dung ban thao va sap chu
bang font CUA TAI LIEU, nen font khop 100% va co chu cung khop. Do la loi the ma nguoi
ve TikZ co san; nay hinh matplotlib cung co.

HAI HINH, moi hinh HAI BANG de du chi tiet:
  fig_t1  (a) 10 o cua bai dich, hieu khi so DUNG xuong song
          (b) cung 10 o quy ra SO ANH kiem tra, ke luoi moi anh mot vach
  fig_t2  (a) tung seed mot cham, 5 bien the, dai +/- s, kem thanh so sanh
          (b) forest plot: 4 phep so ghep cap, uoc luong diem + KTC bootstrap
"""
from __future__ import annotations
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
from matplotlib.lines import Line2D      # noqa: E402

# KHO CHU CUA TAI LIEU do bang \the\textwidth: 390 pt = 5,40 inch.
# Ve dung kho do va KHONG dung \resizebox: phong hinh lam co chu trong
# hinh khac than bai, tuc pha dung thu vua bo cong suc di sua.
ROOT = Path(__file__).resolve().parents[1]
# nt: ghi vao paper/figures khi co ban thao, khong thi vao results/figures cua kho.
_P = ROOT.parent / "paper" / "figures"
OUT = _P if _P.exists() else (ROOT / "results" / "figures")
STYLE = OUT / "dph-figstyle.tex"
NTEST = 560


def palette():
    """Doc bang mau TU dph-figstyle.tex. Khong go ma mau vao tep nay."""
    c = dict(re.findall(r"\\definecolor\{(\w+)\}\{HTML\}\{(\w{6})\}",
                        STYLE.read_text(encoding="utf-8")))
    if not c:
        raise SystemExit("  ⛔ khong doc duoc mau tu %s" % STYLE)
    return {k: "#" + v for k, v in c.items()}


P = FST.palette()
A, B, C, GRAY = P["dphA"], P["dphB"], P["dphC"], P["dphGray"]

plt.rcParams.update(FST.rcparams([ROOT / "results" / "tables" / f for f in
             ("macros.tex", "target_macros.tex", "verify_macros.tex", "machine_macros.tex")]))

# ⚠ matplotlib chay MOT tien trinh LaTeX RIENG de do kich thuoc chu. Trong tien trinh
# do, macro cua ban thao chua ton tai, nen "\\fullParams" lam no chet voi
# "Undefined control sequence" va KHONG sinh ra hinh nao. Nap dung cac tep macro vao
# preamble cua pgf, bang duong dan TUYET DOI vi matplotlib chay LaTeX trong thu muc tam.
_MACROS = [OUT.parent.parent / "repo" / "results" / "tables" / f
           for f in ("macros.tex", "target_macros.tex", "verify_macros.tex",
                     "machine_macros.tex")]
plt.rcParams["pgf.preamble"] = "\n".join(
    ["\\providecommand{\\mathdefault}[1]{#1}"]
    + ["\\input{%s}" % m.resolve().as_posix() for m in _MACROS if m.exists()])

# KHO THAT o che do HAI COT, do bang \the\columnwidth / \the\textwidth:
#   mot cot 3,49 inch  |  hai cot 7,22 inch
# Ban truoc ve MOI hinh o 5,3 inch: khong trung kho nao, nen tran cot va de
# len chu thich hinh ben canh. Moi hinh nay khai dung kho cua no.
FIGW = FST.FIGW

VAR = ["resnet50", "kan_resnet50", "qkan_resnet50",
       "qkan_frozen_resnet50", "ckan_resnet50"]
SHORT = {"resnet50": "ResNet50", "kan_resnet50": "KAN", "qkan_resnet50": "Q-KAN",
         "qkan_frozen_resnet50": "Q-KAN$_{\\mathrm{fr}}$", "ckan_resnet50": "C-KAN"}


def load_runs():
    d = {v: {} for v in VAR}
    for p in sorted((ROOT / "results" / "runs").glob("main__*/metrics.json")):
        m = json.loads(p.read_text())
        if m["variant"] in d:
            d[m["variant"]][m["seed"]] = 100 * m["acc_final"]
    return d


# ═══════════════════════════ T1 ═════════════════════════════════════════════
def fig_t1(tgt):
    lab = {"III": "RSSCN7", "IV": "DeepSense", "V": "GenSC-6G"}
    SC = ["SC-6", "SC-8", "SC-9"]
    names, vals, seen = [], [], {}
    for r in tgt["pqc_acc_deltas_pp"]:
        k = (r["table"], r["backbone"])
        i = seen.get(k, 0)
        seen[k] = i + 1
        bb = r["backbone"].replace("50", "")
        nm = "%s / %s" % (lab[r["table"]], bb)
        if r["table"] == "IV":
            nm = "%s %s / %s" % (lab[r["table"]], SC[i], bb)
        names.append(nm)
        vals.append(r["delta_pp"])
    y = list(range(len(vals)))[::-1]

    # ⛔ BAN TRUOC CO HAI BANG, va bang (b) SAI: no quy MOI o ra so anh bang cach chia
    # cho 560, tuc co tap kiem tra cua RSSCN7, roi ap ca cho DeepSense va GenSC-6G ma
    # ta KHONG BIET co tap kiem tra cua chung. Thanh GenSC (+7,24 pp) khi do thanh
    # +40 anh va bi cat cut o mep hinh. Mot phep quy doi ap sai pham vi thi con te hon
    # khong quy doi.
    # Nay: MOT bang, va so anh chi ghi o hai dong RSSCN7, la noi bai dich CO khai
    # 2.800 anh va chia 80/20 nen suy ra duoc 560.
    fig, ax = plt.subplots(figsize=(FIGW['fig_t1'], 3.4))
    for yi, v, nm in zip(y, vals, names):
        if v == 0:
            ax.plot([0], [yi], marker="|", ms=FST.MS['tick'], color=GRAY, mew=1.4)
            ax.text(0.15, yi, "$0.00$", va="center", fontsize=FST.FS['note'], color=GRAY)
            continue
        # ⛔ Ban truoc: am = CAM (dphC = "phan HONG"), duong = XANH LA (dphB = "phan
        # CHAY DUOC"). Do la nhet mot phan quyet vao mau, trong khi ca bai lap luan
        # rang chua ket luan duoc chieu nao. Nay MOT mau trung tinh; dau doc bang
        # HUONG thanh va bang gach cheo, ca hai deu song sot khi in xam.
        ax.barh(yi, v, height=0.6, color=A,
                hatch=("///" if v < 0 else None), edgecolor="white", linewidth=0.5)
        if nm.startswith("RSSCN7"):
            n = v * NTEST / 100.0
            ax.text(v + (0.18 if v > 0 else -0.18), yi,
                    "$%+.0f$ image%s" % (n, "" if abs(round(n)) == 1 else "s"),
                    va="center", ha="left" if v > 0 else "right",
                    fontsize=FST.FS['note'], color=GRAY)
    ax.axvline(0, color="black", linewidth=0.8)
    ax.set_yticks(y)
    ax.set_yticklabels(names)
    ax.set_xlabel("PQC effect vs KAN-$X$ (pp)")
    ax.set_xlim(-4.6, 8.6)
    ax.set_title("%d negative, %d zero, %d positive"
                 % (tgt["summary"]["negative"], tgt["summary"]["zero"],
                    tgt["summary"]["positive"]), fontsize=FST.FS['panel'], color=GRAY, loc="left")
    # ⛔ Legend da bi BO. No nam o goc duoi-phai va thanh +7,24 pp CHAY XUYEN QUA no.
    # Huong thanh (trai/phai cua vach 0) va gach cheo da ma hoa dau day du roi, nen chu
    # giai chi lam them muc ma khong them thong tin. Chu thich hinh noi ro y nghia
    # gach cheo.
    ax.set_xlim(-4.4, 8.2)
    ax.text(1.0, -0.235,
            "RSSCN7 rows annotated in test images ($%d$ images, $1$ image $=%.3f$ pp);\n"
            "the other tasks do not report their test-set size."
            % (NTEST, 100.0 / NTEST),
            transform=ax.transAxes, ha="right", va="top", fontsize=FST.FS['note'], color=GRAY)

    fig.tight_layout()
    declare("fig_t1", fig)
    fig.savefig(OUT / "fig_t1.pgf")
    plt.close(fig)


# ═══════════════════════════ T2 + T3 ════════════════════════════════════════
def fig_t2(runs, med_effect, pairs):
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(FIGW['fig_t2'], 3.1),
                                  gridspec_kw={"width_ratios": [1.3, 1]})

    for i, v in enumerate(VAR):
        seeds = sorted(runs[v])
        ys = [runs[v][s] for s in seeds]
        # jitter TAT DINH theo chi so seed, khong dung so ngau nhien: hinh phai sinh
        # lai giong het byte (phep thu null cua ban thao doi dieu do)
        xs = [i + (k - (len(seeds) - 1) / 2) * 0.05 for k in range(len(seeds))]
        m, s = st.mean(ys), st.stdev(ys)
        ax.add_patch(plt.Rectangle((i - 0.26, m - s), 0.52, 2 * s,
                                   facecolor=A, alpha=0.10, edgecolor="none", zorder=0))
        ax.plot(xs, ys, ls="", marker="o", ms=FST.MS['point'], mfc="white", mec=A, mew=0.8, zorder=3)
        ax.plot([i - 0.26, i + 0.26], [m, m], color=A, lw=FST.LW['accent'], zorder=4)
        ax.text(i, 89.5, "$s{=}%.2f$" % s, ha="center", fontsize=FST.FS['note'], color=A)

    # ⚠ Ban truoc dat thanh so sanh o TRONG vung du lieu (x = n-0.42) nen chu chu
    # thich de len cot C-KAN. Nay day han ra NGOAI cot cuoi va noi xlim tuong ung.
    xr, base = len(VAR) + 0.30, 92.4
    ax.plot([xr, xr], [base, base + med_effect], color=C, lw=FST.LW['accent'], solid_capstyle="butt")
    for yy in (base, base + med_effect):
        ax.plot([xr - 0.08, xr + 0.08], [yy, yy], color=C, lw=FST.LW['data'])
    ax.text(xr, base + med_effect + 0.35,
            "median\neffect the\nstudy\ninterprets\n(%.2f pp)" % med_effect,
            fontsize=FST.FS['note'], color=C, ha="center", va="bottom", linespacing=1.15)
    ax.set_xticks(range(len(VAR)))
    ax.set_xticklabels([SHORT[v] for v in VAR], fontsize=FST.FS['note'])
    ax.set_ylabel("Final-epoch test accuracy (\\%)")
    ax.set_xlim(-0.5, len(VAR) + 0.72)
    ax.set_ylim(89.2, 96.4)
    ax.set_title("(a) ten seeds each; band $=\\pm s$", fontsize=FST.FS['panel'], color=GRAY, loc="left")

    yy = list(range(len(pairs)))[::-1]
    for k, (lb, dv, lo, hi, win, n) in zip(yy, pairs):
        ax2.plot([lo, hi], [k, k], color=A, lw=FST.LW['accent'], solid_capstyle="butt")
        for e in (lo, hi):
            ax2.plot([e, e], [k - 0.12, k + 0.12], color=A, lw=FST.LW['rule'])
        ax2.plot([dv], [k], marker="D", ms=FST.MS['summary'], color=A)
        ax2.text(1.72, k, "%d/%d" % (win, n), va="center", ha="right",
                 fontsize=FST.FS['note'], color=GRAY)
    ax2.axvline(0, color="black", lw=FST.LW['rule'])
    ax2.set_yticks(yy)
    ax2.set_yticklabels([p[0] for p in pairs], fontsize=FST.FS['panel'])
    ax2.set_xlabel("paired difference (pp)")
    ax2.set_xlim(-2.7, 1.8)
    ax2.set_title("(b) each isolates one component", fontsize=FST.FS['panel'], color=GRAY, loc="left")

    fig.tight_layout()
    declare("fig_t2", fig)
    fig.savefig(OUT / "fig_t2.pgf")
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
    OUT.mkdir(parents=True, exist_ok=True)
    tgt = json.loads((ROOT / "results" / "target_tables.json").read_text())
    runs = load_runs()
    if min(len(runs[v]) for v in VAR) < 2:
        print("  ⛔ chua du du lieu")
        return 1
    med = st.median([abs(r["delta_pp"]) for r in tgt["pqc_acc_deltas_pp"]])

    # doc ket qua ghep cap TU macros.tex: mot cho o duy nhat, khong tinh lai o day
    mac = dict(re.findall(r"\\newcommand\{\\(\w+)\}\{([^}]*)\}",
                          (ROOT / "results" / "tables" / "macros.tex").read_text()))

    def grab(key, lb):
        lo, hi = [float(x) for x in re.findall(r"[-+]?\d+\.\d+", mac["ci" + key])]
        w, n = mac["win" + key].split("/")
        return (lb, float(mac["d" + key]), lo, hi, int(w), int(n))

    pairs = [grab("KanResNetVsResNet", "KAN layer"),
             grab("QkanResNetVsKanResNet", "PQC module"),
             grab("QkanResNetVsCkanResNet", "quantumness"),
             grab("QkanResNetVsQkanFrozenResNet", "circuit training")]

    fig_t1(tgt)
    fig_t2(runs, med, pairs)
    for f in ("fig_t1.pgf", "fig_t2.pgf"):
        print("  ✅ %s  (%.0f kB)" % (f, (OUT / f).stat().st_size / 1e3))
    print("     .pgf: LaTeX tu sap chu => font KHOP than bai")
    print("     mau doc tu dph-figstyle.tex, khong go vao ma nguon")
    return 0


if __name__ == "__main__":
    sys.exit(main())
