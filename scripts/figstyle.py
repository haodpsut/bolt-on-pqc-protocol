"""MOT CHO O duy nhat cho kieu ve hinh: mau, co chu, do day net, co diem, kho.

⛔ VI SAO — do duoc, 25/08/2026. Kiem sau khi Hao noi "check dong bo cac hinh":
    7 co chu khac nhau   6.2 6.5 6.6 6.8 7 7.5 8
    7 do day net         0.7 0.8 1.0 1.1 1.4 1.6 2.4
    5 co diem            3 3.2 4 4.5 8
Do la go tuy hung tung cho, khong phai mot he. Nguoi doc khong goi ten duoc nhung
nhin ra ngay: bay hinh trong nhu bay nguoi ve.

Day dung lop loi ma bang mau da bi bat truoc do (go ma HEX thang vao hinh), chi khac
la o chieu KIEU CHU thay vi chieu MAU. Cach chua giong nhau: mot cho o, ten goi thay
cho con so, va moi hinh goi ten chu khong go so.

⚠ Mau KHONG khai o day. Chung doc tu paper/figures/dph-figstyle.tex, la tep dung
CHUNG voi hinh TikZ. Neu khai lai o day thi hinh matplotlib va hinh TikZ se troi khoi
nhau lan nua.
"""
from __future__ import annotations
import re
from pathlib import Path

# Uu tien thu muc paper (khi chay trong cay lam viec co ban thao), neu khong co thi
# dung ban VENDOR trong chinh kho: figures/dph-figstyle.tex. Hai ban la MOT tep, va
# scripts/check_vendored.py bat neu chung lech nhau.
_PAPER = Path(__file__).resolve().parents[1].parent / "paper" / "figures"
_VENDOR = Path(__file__).resolve().parents[1] / "figures"
_HERE = _PAPER if (_PAPER / "dph-figstyle.tex").exists() else _VENDOR
STYLE_TEX = _HERE / "dph-figstyle.tex"


def palette():
    """Doc bang mau TU dph-figstyle.tex. Khong go ma mau vao ma nguon Python."""
    c = dict(re.findall(r"\\definecolor\{(\w+)\}\{HTML\}\{(\w{6})\}",
                        STYLE_TEX.read_text(encoding="utf-8")))
    if not c:
        raise SystemExit("  ⛔ khong doc duoc mau tu %s" % STYLE_TEX)
    return {k: "#" + v for k, v in c.items()}


# ── THANG CO CHU. Bon bac, khong hon. Moi bac co mot vai tro. ───────────────
FS = {
    "axis":  8.0,    # ten truc
    "tick":  7.0,    # nhan vach truc (CM khong co 7,5: xin 7,5 se bi thay bang 7)
    "panel": 7.0,    # tieu de bang (a)/(b)  (nt)
    "note":  6.5,    # chu thich trong hinh, nhan diem, gia tri
}

# ── THANG DO DAY NET. Ba bac. ──────────────────────────────────────────────
LW = {
    "data":   1.1,   # duong du lieu chinh
    "rule":   0.8,   # vach 0, duong luoi, vien
    "accent": 1.8,   # thu can noi bat: vach trung binh, thanh so sanh
    "grid":   0.3,   # duong luoi mo
}

# ── THANG CO DIEM. Hai bac. ────────────────────────────────────────────────
MS = {
    "point": 3.2,    # mot quan sat (mot seed)
    "summary": 4.2,  # mot tom tat (trung binh, uoc luong diem)
    "tick":    8.0,  # dau gach doc danh dau mot gia tri chinh xac bang 0
}

# ── KHO HINH. Do bang \the\textwidth cua LOP DANG DUNG, khong lay theo tri nho. ──
#
# ⛔ CA THAT 26/08/2026. Doi venue Neurocomputing -> QMI tuc doi lop elsarticle (HAI
# cot, hai-cot rong 7,22 in) -> sn-jnl (MOT cot, rong 372 pt = 5,17 in). Cac tep .pgf
# mang kho CO DINH tu matplotlib, nen sau khi doi lop CA BON hinh rong deu tran dung
# 141,11743 pt. Bon so tran GIONG HET NHAU la dau hieu mot nguyen nhan HE THONG chu
# khong phai bon loi rieng le: 7,10 in - 5,17 in = 1,93 in = 139 pt.
#
# Bai hoc: kho hinh la mot rang buoc cua LOP TAI LIEU. Doi lop thi phai SINH LAI hinh,
# khong duoc \resizebox de vá (phong hinh lam co chu trong hinh khac than bai, va
# `check_figure_quality` bat dung cai do).
#
# Do bang \the\columnwidth va \the\textwidth cua CHINH lop dang dung:
#   sn-jnl [sn-mathphys,NameDate]        MOT cot : textwidth 372,00 pt = 5,167 in
#   sn-jnl [sn-mathphys,NameDate,iicol]  HAI cot : columnwidth 216,24 pt = 3,003 in
#                                                  textwidth   455,24 pt = 6,323 in
#   + geometry khop BAN IN QMI            HAI cot : columnwidth 238,24 pt = 3,309 in
#                                                  textwidth   493,28 pt = 6,851 in
# Ve o 3,25 / 6,80 in de chua le lam tron va vien cua .pgf.
W1, W2 = 3.25, 6.70

FIGW = {
    "fig_t1":     W2,   # 10 dong nhan dai
    "fig_t2":     W2,   # hai bang
    "fig_curves": W2,   # hai bang
    "fig_budget": W2,   # thang phong dan
    "fig_metric": W1,
    "fig_paired": W1,
}


def rcparams(macro_files):
    """rcParams dung chung. macro_files: cac tep .tex nap vao preamble cua pgf.

    matplotlib chay MOT tien trinh LaTeX RIENG de do kich thuoc chu; trong do macro
    cua ban thao chua ton tai, nen phai nap chung vao day bang duong dan TUYET DOI.
    """
    pre = ["\\providecommand{\\mathdefault}[1]{#1}"]
    pre += ["\\input{%s}" % Path(m).resolve().as_posix()
            for m in macro_files if Path(m).exists()]
    return {
        "pgf.texsystem": "pdflatex",
        "pgf.rcfonts": False,          # de LaTeX quyet dinh font
        "pgf.preamble": "\n".join(pre),
        "font.family": "serif",
        "font.size": FS["note"],
        "axes.labelsize": FS["axis"],
        "axes.titlesize": FS["panel"],
        "xtick.labelsize": FS["tick"],
        "ytick.labelsize": FS["tick"],
        "legend.fontsize": FS["note"],
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.linewidth": LW["rule"],
        "xtick.major.width": LW["rule"],
        "ytick.major.width": LW["rule"],
        "lines.linewidth": LW["data"],
    }


# ── PREAMBLE cho .pgf ───────────────────────────────────────────────────────
# ⛔ HAI CA THAT, deu chi lo ra khi chay tu CLONE SACH, 26/08/2026.
#
# (1) Ban truoc nap macro bang \input{<duong dan TUYET DOI>}, vi matplotlib chay mot
#     tien trinh LaTeX rieng trong thu muc TAM nen duong dan tuong doi khong tro dung.
#     He qua: moi tep .pgf mang nguyen duong dan thu muc nha cua may sinh ra no. Hai
#     may khac nhau cho hai tep .pgf khac nhau => phep thu null "byte y het" chi dung
#     TREN MOT MAY, va no am tham dua duong dan cuc bo vao artifact cong bo.
#
# (2) Duong dan do lai duoc dung tu OUT.parent.parent/"repo"/... , tuc no gia dinh
#     cay thu muc CUA BAN THAO. Trong clone thi khong co, `m.exists()` tra False,
#     macro khong duoc nap, va pdflatex chet o make_figures_extra vi \fullParams.
#
# Cach dung: NOI TUYEN dinh nghia macro thang vao preamble. Khong duong dan, khong gia
# dinh cay thu muc, va .pgf giong het byte tren may bat ky. Dung \providecommand chu
# khong \newcommand vi ban thao cung nap chinh cac macro do.
def pgf_preamble(root):
    """root = goc kho artifact (chua results/tables/)."""
    import re
    # ⛔ Phai khai CUNG font voi than bai. Neu khong, matplotlib do be rong chu bang
    # Computer Modern roi LaTeX in ra bang Times: chu dung font nhung SAI CHO.
    out = ["\\usepackage{newtxtext,newtxmath}",
           "\\providecommand{\\mathdefault}[1]{#1}"]
    for f in ("macros.tex", "target_macros.tex", "verify_macros.tex", "machine_macros.tex"):
        p = Path(root) / "results" / "tables" / f
        if not p.exists():
            continue
        for m in re.finditer(r"^\\newcommand\{\\(\w+)\}\{(.*)\}\s*$",
                             p.read_text(encoding="utf-8"), re.M):
            out.append("\\providecommand{\\%s}{%s}" % (m.group(1), m.group(2)))
    return "\n".join(out)
