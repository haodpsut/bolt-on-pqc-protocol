"""CONG: bai co THIEU thu dang le phai co khong.

⛔ VI SAO CO TEP NAY. Hao hoi thang: "vi sao paper nay viet bi thieu sot nhieu vay?"
Cau tra lo dung la: MOI CONG TOI DUNG DEU KIEM THU DANG CO CO DUNG KHONG. Khong cong
nao hoi THU DANG LE PHAI CO MA CHUA CO.

Bang chung, bon lan, deu do Hao chi ra chu khong do cong nao:
    0 hinh          (den luc Hao hoi "sao khong co figure nao")
    §8b chua xong   (tien le cung dang bai o venue, treo tu dau)
    9 tham khao     (bai dich cung dong co 49)
    0 cong thuc     (bai dich co 9 cong thuc danh so)
Bon cai cung MOT lop loi: cong bat SAI, khong cong nao bat THIEU.

CACH KIEM. Mot tep khai NGUONG, doi chieu voi bai. Nguong khong duoc bia: chung lay tu
BAI DICH (cung dong, cung loai venue) va tu chinh cau truc bai nay can co. Moi nguong
kem mot dong ly do, de nguoi doc biet no tu dau ra chu khong phai mot con so tuy tien.

⚠ Cong nay KHONG bao dam bai du tot. No chi bat cai VANG MAT dem duoc. Nhung lop loi
"vang mat" truoc day khong co cong nao ca, nen tu 0 len mot cong dem duoc la buoc that.
"""
from __future__ import annotations
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT.parent / "paper"
TARGET = ROOT.parent / "target-paper-TNSE-2026.pdf"

# ── NGUONG, moi cai kem NGUON. Khong con so nao o day la tuy tien. ──────────
NORMS = [
    ("references", 30,
     "bai dich cung dong (TNSE 2026) co 49; 30 la san toi thieu cho mot bai tap chi"),
    ("display_equations", 3,
     "bai dich co 9 cong thuc danh so. Bai nay lap luan ve UOC LUONG va PHEP SO, "
     "nen ba phep thu T1/T2/T3 phai duoc phat bieu hinh thuc, khong chi bang van xuoi"),
    ("figures", 4, "mot bai tap chi thuong 4-8 hinh"),
    ("tables", 2, "toi thieu: mot bang tham so, mot bang ket qua"),
    ("sections", 6, "Intro / Related / Method / Setup / Results / Discussion / Concl"),
]


def counts():
    sec = sorted((PAPER / "sections").glob("*.tex"))
    body = "\n".join(f.read_text(encoding="utf-8") for f in sec)
    # bo chu thich LaTeX: chung khong vao ban in
    body_nc = "\n".join(l for l in body.splitlines() if not l.lstrip().startswith("%"))
    bib = (PAPER / "refs.bib").read_text(encoding="utf-8")
    return {
        "references": len(re.findall(r"^@\w+\{", bib, re.M)),
        "display_equations": len(re.findall(
            r"\\begin\{(equation|align|gather|eqnarray)\*?\}", body_nc)),
        "figures": len(re.findall(r"\\label\{fig:", body_nc)),
        "tables": len(re.findall(r"\\label\{tab:", body_nc))
        + len(re.findall(r"tables/tab_\w+\}", body_nc)),
        "sections": len(re.findall(r"^\\section\{", body_nc, re.M)),
    }


def target_counts():
    if not TARGET.exists():
        return {}
    t = subprocess.run(["pdftotext", "-layout", str(TARGET), "-"],
                       capture_output=True, text=True).stdout
    return {"references": len(re.findall(r"^\s*\[\d+\]", t, re.M)),
            "display_equations": len(re.findall(r"\(\d{1,2}\)\s*$", t, re.M))}


def main():
    c, tg = counts(), target_counts()
    print("=" * 78)
    print("  CONG: bai co THIEU thu dang le phai co khong")
    print("=" * 78)
    print("\n  %-20s %7s %8s %8s  %s"
          % ("hang muc", "co", "nguong", "bai dich", ""))
    print("  " + "-" * 74)
    bad = []
    for key, need, why in NORMS:
        have = c[key]
        ok = have >= need
        bad += [] if ok else [(key, have, need, why)]
        print("  %-20s %7d %8d %8s  %s"
              % (key, have, need, tg.get(key, "-"), "ok" if ok else "⛔ THIEU"))
    if bad:
        print("\n  %d hang muc chua dat, kem ly do cua nguong:" % len(bad))
        for key, have, need, why in bad:
            print("     %s: co %d, can >= %d" % (key, have, need))
            print("        %s" % why)
    print()
    print("  ⚠ Cong nay chi dem cai VANG MAT dem duoc. No khong noi duoc bai co TOT")
    print("     khong, va khong thay duoc doc ngoai.")
    print("  => %s" % ("FAIL: thieu %d hang muc" % len(bad) if bad else "PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
