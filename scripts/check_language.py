"""CONG: co chuoi TIENG VIET nao lot vao hien vat in ra bai khong.

⛔ VI SAO — mot loi that, 25/08/2026. Bo sinh bang dung MOT bo nhan cho ca bang dieu
khien lan bang in ra bai, nen "Q-KAN (mach DONG BANG)" va "C-KAN (null co dien, 80
t.s.)" di thang vao Bang 3 cua mot ban thao tieng Anh, va in ra PDF.

Khong cong nao bat duoc, vi chung khong phai con so, khong phai macro, khong phai
tham chieu. Day la lop loi da ghi: van xuoi la be mat tuyen bo ma khong ai kiem.

Cach kiem: quet moi tep .tex SINH TU DU LIEU (bang + macro) va van ban PDF, tim tu
tieng Viet khong dau hay gap trong ghi chu cua chinh minh. Danh sach tu co chu dich
de it bao dong gia: chi nhung tu KHONG phai tu tieng Anh.
"""
from __future__ import annotations
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Tu tieng Viet khong dau, chon nhung tu KHONG trung voi tu tieng Anh nao.
VI = re.compile(r"\b(mach|khong|duoc|cua|nhung|bien the|dong bang|co dien|cong|"
                r"bang chung|thu nghiem|ket qua|so sanh|gia tri|hinh|chu thich|"
                r"tuyen bo|xuat xu|tham so|hien vat|luong tu)\b", re.I)


def scan(txt, where, hits):
    for m in VI.finditer(txt):
        ln = txt[:m.start()].count("\n") + 1
        seg = txt.splitlines()[ln - 1] if ln - 1 < len(txt.splitlines()) else ""
        if seg.lstrip().startswith("%"):        # chu thich LaTeX: khong vao ban in
            continue
        hits.append((where, ln, m.group(0), seg.strip()[:64]))


def main():
    hits = []
    tex = sorted((ROOT / "results" / "tables").glob("*.tex"))
    for f in tex:
        scan(f.read_text(encoding="utf-8"), f.name, hits)
    pdf = ROOT.parent / "paper" / "main.pdf"
    npdf = 0
    if pdf.exists():
        txt = subprocess.run(["pdftotext", str(pdf), "-"],
                             capture_output=True, text=True).stdout
        before = len(hits)
        scan(txt, "main.pdf", hits)
        npdf = len(hits) - before

    print("=" * 74)
    print("  CONG: chuoi tieng Viet trong hien vat IN RA BAI")
    print("=" * 74)
    print("\n  da quet %d tep .tex sinh tu du lieu + van ban PDF" % len(tex))
    if hits:
        print("\n  ⛔ %d cho:" % len(hits))
        for w, ln, word, seg in hits[:20]:
            print("     %-22s dong %-5d %-12s %s" % (w, ln, word, seg))
    print("\n  => %s" % ("FAIL: %d chuoi tieng Viet (trong do %d o PDF)"
                         % (len(hits), npdf) if hits else "PASS"))
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
