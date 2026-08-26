"""CONG: chu thich hinh co mo ta DUNG cai hinh ve khong.

⛔ VI SAO CO TEP NAY — mot loi that, 25/08/2026.
Toi ve fig_budget bang truc LOG, viet chu thich "on a logarithmic axis", roi doi hinh
sang truc TUYEN TINH vi truc log gay loi dung. Chu thich thi KHONG doi. Ban thao in ra
mot hinh truc tuyen tinh kem mot cau noi no la truc log, va:
  - cong dung ban thao bao PASS (khong co loi LaTeX)
  - cong xuat xu con so bao PASS (moi so van tu macro)
  - cong hinh-ve bao PASS (font nhung du)
Khong cong nao doc CHU THICH, vi chu thich la van xuoi. Day dung lop loi da ghi:
"README cua artifact cung la be mat tuyen bo" — chu thich hinh cung vay.

CACH KIEM. Bo sinh hinh ghi ra mot ban khai (figures/manifest.json) noi ro tung hinh
co MAY BANG va truc thuoc loai gi. Cong doi chieu ban khai do voi chu thich:
  1. so bang trong ban khai  ==  so nhan (a)/(b)/(c) trong chu thich
  2. chu thich noi "logarithmic"/"log scale"  <=>  ban khai co truc log
  3. chu thich noi "linear scale"             <=>  ban khai KHONG co truc log

Day khong phai phep kiem day du: khong cong nao doc hieu duoc ca cau van. No chi bat
lop loi cu the vua xay ra, va do la ly do dung de mot cong ton tai.
"""
from __future__ import annotations
import json
import re
import sys
from pathlib import Path

import argparse

_A = argparse.ArgumentParser(description=__doc__.splitlines()[0])
_A.add_argument("--sections", required=True, help="thu muc chua cac tep .tex cua muc")
_A.add_argument("--manifest", required=True, help="figures/manifest.json")
ARGS = _A.parse_args()
SEC = Path(ARGS.sections)
MAN = Path(ARGS.manifest)


def captions():
    """Tra ve {nhan: chu thich} cho moi \\begin{figure} trong cac muc."""
    out = {}
    for f in sorted(SEC.glob("*.tex")):
        s = f.read_text(encoding="utf-8")
        for m in re.finditer(r"\\begin\{figure\*?\}(.*?)\\end\{figure\*?\}", s, re.S):
            blk = m.group(1)
            lab = re.search(r"\\label\{(fig:[^}]*)\}", blk)
            cap = re.search(r"\\caption\{(.*)\}\s*\\label", blk, re.S)
            if lab and cap:
                out[lab.group(1)] = " ".join(cap.group(1).split())
    return out


def main():
    if not MAN.exists():
        print("  ⛔ chua co %s — chay make_figures*.py truoc" % MAN.name)
        return 1
    man = json.loads(MAN.read_text())
    caps = captions()

    print("=" * 80)
    print("  CONG: chu thich hinh co khop CAI HINH VE khong")
    print("=" * 80)
    print("\n  %-14s %6s %6s  %-10s %s" % ("hinh", "bang", "khai", "truc", "trang thai"))
    print("  " + "-" * 66)

    bad, checked = [], 0
    for key, info in sorted(man.items()):
        lab = "fig:" + key.replace("fig_", "")
        cap = caps.get(lab)
        if cap is None:
            print("  %-14s %6s %6s  %-10s ⛔ khong tim thay chu thich (%s)"
                  % (key, info["panels"], "-", info["xscale"], lab))
            bad.append(key)
            continue
        checked += 1
        n_cap = len(set(re.findall(r"\\textbf\{\(([a-c])\)\}", cap)))
        says_log = bool(re.search(r"logarithmic|log scale|log axis", cap, re.I))
        says_lin = bool(re.search(r"linear scale|linear axis", cap, re.I))
        is_log = "log" in (info["xscale"], info["yscale"])
        errs = []
        if info["panels"] > 1 and n_cap != info["panels"]:
            errs.append("chu thich danh dau %d bang, hinh co %d" % (n_cap, info["panels"]))
        # ⚠ BAO DONG GIA da gap 25/08: chu thich viet "on a logarithmic axis ... on a
        # linear axis the module would be narrower than the rule that draws it", tuc
        # noi DUNG loai truc va chi NHAC den loai kia de giai thich vi sao khong dung.
        # Luat cu bat ca cau co chu "linear" nen keu nham. Nay chi keu khi chu thich
        # nhac DUY NHAT mot loai va loai do khac voi hinh.
        if says_log and says_lin:
            pass                       # nhac ca hai: dang so sanh, khong ket luan duoc
        elif says_log and not is_log:
            errs.append("chu thich noi LOG, hinh dung truc %s" % info["xscale"])
        elif says_lin and is_log:
            errs.append("chu thich noi LINEAR, hinh dung truc log")
        print("  %-14s %6d %6d  %-10s %s"
              % (key, info["panels"], n_cap, info["xscale"],
                 "ok" if not errs else "⛔ " + "; ".join(errs)))
        if errs:
            bad.append(key)

    # ── ⛔ LOP LOI: CHU THICH HUA MOT THUOC TINH BAN IN KHONG CO ───────────
    # 25/08/2026. Toi sinh bang co "\\textbf{$-0.98$}" va viet vao chu thich
    # "Bold marks the largest and smallest". Ban in KHONG co chu dam nao, vi
    # \textbf{$...$} la mot lenh VO HIEU: che do toan tu dat lai phong, nen
    # \textbf o ngoai khong voi toi duoc. Phai dung {\boldmath$...$}.
    # Ba cong bao PASS: dung ban thao (khong loi LaTeX), xuat xu so (moi so van
    # tu macro), chu thich (chi kiem truc va so bang con). Ket qua la mot chu
    # thich NOI DOI ve chinh bang cua no, va Hao la nguoi doc ra.
    # Hai phep kiem duoi day chan ca hai chieu: idiom vo hieu, va loi hua rong.
    src = {f.name: f.read_text(encoding="utf-8") for f in sorted(SEC.glob("*.tex"))}
    tabsrc = {}
    for d in (SEC, SEC.parent.parent / "repo" / "results" / "tables"):
        if d.exists():
            for f in sorted(d.glob("*.tex")):
                tabsrc[str(f)] = f.read_text(encoding="utf-8")

    dead, promised = [], []
    for name, txt in tabsrc.items():
        for m in re.finditer(r"\\(textbf|textit|emph)\{\s*\$", txt):
            dead.append((name, txt[m.start():m.start() + 34].replace("\n", " ")))
        for m in re.finditer(r"\\begin\{(table|figure)\*?\}(.*?)\\end\{\1\*?\}",
                             txt, re.S):
            blk = m.group(2)
            cm = re.search(r"\\caption\{(.*?)\}?\s*\\label", blk, re.S)
            if not cm:
                continue
            cap, body = cm.group(1), blk[cm.end():]
            if re.search(r"\\textbf\{Bold\}|\bBold(face)? marks\b", cap, re.I):
                if not re.search(r"\\textbf\{|\\boldmath|\\bm\{|\\mathbf\{", body):
                    promised.append(name)

    print("\n  ── chu thich hua thuoc tinh BAN IN co that khong ──")
    print("     lenh nhan manh VO HIEU (\\textbf{$...$}): %d" % len(dead))
    for n, frag in dead[:6]:
        print("        ⛔ %s: %s" % (Path(n).name, frag))
    print("     chu thich hua 'Bold' ma than bang khong co: %d" % len(promised))
    for n in promised[:6]:
        print("        ⛔ %s" % Path(n).name)
    bad += [n for n, _ in dead] + promised

    extra = sorted(set(caps) - {"fig:" + k.replace("fig_", "") for k in man})
    if extra:
        print("\n  hinh co chu thich nhung KHONG co trong ban khai (ve tay, vd TikZ):")
        for e in extra:
            print("     %s  — cong nay khong kiem duoc, phai soi bang mat" % e)

    print("\n  da kiem %d hinh sinh tu du lieu, %d hinh ve tay khong kiem duoc"
          % (checked, len(extra)))
    # Thong bao phai noi DUNG cai gi hong. Ban truoc in "N hinh lech chu thich"
    # cho ca cac ca BANG, tuc chinh cong nay mo ta sai phat hien cua no.
    print("  => %s" % ("FAIL: %d cho (%d hinh lech chu thich, %d lenh nhan manh vo "
                       "hieu, %d loi hua 'Bold' rong)"
                       % (len(bad), len(bad) - len(dead) - len(promised),
                          len(dead), len(promised))
                       if bad else "PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
