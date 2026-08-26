"""CONG: moi con so IN RA trong PDF co xuat xu kiem duoc khong.

VI SAO. Bai nay lap luan rang mot con so khong co cho o thi khong kiem duoc. Neu chinh
no chua mot con so go tay, phan bien chi can tim ra mot cai la ca luan diem yeu han.
Ban IoT-J do duoc 216/442 con so (49%) la go tay, va do la loi KIEN TRUC: khong cong
nao bat duoc vi moi cong deu hoi "con so nay co dung khong" chu khong hoi "con so nay
tu dau ra".

CACH KIEM. Boc moi so tu VAN BAN CUA PDF (khong phai tu nguon .tex, vi nguon co macro
con PDF co gia tri THAT). Moi so phai roi vao mot trong bon nhom:

  1  gia tri cua mot MACRO sinh tu du lieu           (macros.tex, target_macros.tex, ...)
  2  o cua mot BANG sinh tu du lieu                  (tab_*.tex)
  3  HANG SO GIAO THUC da khai tuong minh o duoi     (50 epoch, batch 32, 8 qubit, ...)
  4  so cau truc: so muc, so bang, nam thang, so trang

Cai gi khong roi vao bon nhom do la CHUA CO XUAT XU va phai xu ly: hoac cho no mot
macro, hoac khai no vao HANG SO GIAO THUC neu no that su la hang so.

⚠ Cong nay CO THE BAO DONG GIA (mot so trung voi so trang chang han). Nen no in ra
DANH SACH de doc mat, va chi FAIL khi co so khong giai thich duoc. Do tu le bao dong
gia la bat buoc: xem so tay, mot ngay bay ca bat nham.
"""
from __future__ import annotations
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PDF = ROOT.parent / "paper" / "main.pdf"
TBL = ROOT / "results" / "tables"

# HANG SO GIAO THUC — khai tuong minh, moi cai kem ly do. Them vao day la mot quyet
# dinh co y thuc, khong phai cach lam im lang cho cong het keu.
PROTOCOL = {
    "8": "so qubit (bai dich khai)",
    "10": "so lop PQC (bai dich khai)",
    "50": "so epoch (bai dich khai)",
    "32": "batch size (bai dich khai)",
    "5": "patience cua ReduceLROnPlateau (bai dich khai)",
    "0.1": "he so giam lr (bai dich khai)",
    "80": "phan tram tap huan luyen, va cung la so tham so PQC",
    "20": "phan tram tap kiem tra",
    "224": "kich thuoc cat anh (LUA CHON CUA TA, da khai trong §4)",
    "256": "kich thuoc thu nho, va so bien do cua 8 qubit (LUA CHON CUA TA)",
    "255": "can tren cua tong trong cong thuc ma hoa bien do: 2^8 - 1",
    "2800": "so anh RSSCN7",
    "7": "so lop RSSCN7",
    "400": "so anh moi lop RSSCN7",
    "2048": "so chieu dac trung ResNet50",
    "9": "so lop rang buoc trong ansatz 152 tham so",
    "6": "so quyet dinh bai dich khong khai",
    "3": "so phep thu cua giao thuc",
    "2": "so dieu kien null; va so GPU",
    "4": "so phep so ghep cap; va so phep thu xac minh mo phong",
    "1": "so may dung de chay",
    "0.05": "muc alpha",
    "1811.04968": "arXiv id", "2404.19756": "arXiv id", "2407.11075": "arXiv id",
    "4090": "ten model GPU (RTX 4090), khong phai mot phep do",
}

# Lan chay dau bat 21 so, va CA 21 deu la bao dong gia: 20 so muc (3.1, 4.2, ...) va
# ten model GPU. Ti le bao dong gia 100%. So tay ghi: siet cong thi PHAI DO ti le bat
# nham, vi mot cong keu suot se bi bo qua y het mot cong im lang. Nen cong nay tu in
# ti le bat nham cua chinh no.
SECTION_NUM = re.compile(r"^(?:[1-9]|10)\.\d{1,2}$")


def macro_values():
    vals = {}
    for f in TBL.glob("*macros*.tex"):
        for m in re.finditer(r"\\newcommand\{\\([A-Za-z]+)\}\{(.*)\}", f.read_text(encoding="utf-8")):
            for n in re.findall(r"\d+(?:[.,]\d+)?", m.group(2)):
                vals.setdefault(n.replace(",", ""), []).append(m.group(1))
    return vals


def bib_values():
    """Moi so xuat hien trong refs.bib la SO CUA NGUOI KHAC: nam, tap, so trang, DOI.

    ⚠ Phep cat "moi thu sau chu References" khong du. O bo cuc hai cot, pdftotext doc
    theo cot nen thu tu van ban khong con la thu tu trang, va vai muc tham khao lot len
    truoc cho cat. Lay thang tu refs.bib thi khong phu thuoc bo cuc.
    """
    f = ROOT.parent / "paper" / "refs.bib"
    if not f.exists():
        return {}
    out = {}
    for n in re.findall(r"\d+(?:\.\d+)?", f.read_text(encoding="utf-8")):
        out.setdefault(n.lstrip("0") or "0", []).append("refs.bib")
    return out


def tick_values():
    """Nhan VACH TRUC do bo sinh hinh khai ra. Chung la vach chia do, khong phai con
    so duoc TUYEN BO, nen khong doi hoi mot macro. Nhung chung phai duoc KHAI, khong
    duoc mac dinh bo qua: bo qua im lang thi mot so go tay trong hinh se lot."""
    import json as _j
    f = ROOT.parent / "paper" / "figures" / "manifest.json"
    if not f.exists():
        return {}
    out = {}
    for k, v in _j.loads(f.read_text()).items():
        for s in v.get("ticklabels", []):
            for n in re.findall(r"\d+(?:\.\d+)?", s):
                out.setdefault(n, []).append(k)
            # ⚠ pdftotext doc "10^{2}" thanh "102": chi so tren bi NOI LIEN vao co so.
            # Manifest giu dang goc nen khong khop, va nam nhan vach truc log bi bao
            # la so vo chu. Dang ky ca dang da noi lien.
            m = re.match(r"^\s*10\^\{?(-?\d+)\}?\s*$", s)
            if m:
                out.setdefault("10" + m.group(1).lstrip("-"), []).append(k)
    return out


def table_values():
    vals = {}
    for f in TBL.glob("tab_*.tex"):
        for n in re.findall(r"\d+(?:[.,]\d+)?", f.read_text(encoding="utf-8")):
            vals.setdefault(n.replace(",", "").replace("{", ""), []).append(f.name)
    return vals


def main():
    if not PDF.exists():
        print("  ⛔ chua co main.pdf")
        return 1
    txt = subprocess.run(["pdftotext", str(PDF), "-"], capture_output=True, text=True).stdout
    # Bo danh muc tham khao: so o do la trang/tap/nam/DOI cua NGUOI KHAC, khong phai
    # tuyen bo cua bai nay.
    # ⚠ Phep cat theo chu "References" TRUOT khi doi sang bo cuc hai cot: pdftotext
    # doc theo cot nen thu tu van ban khong con la thu tu trang, va "References" co the
    # khong con la muc cuoi cung trong chuoi tra ve. Nen ngoai phep cat, con phai xoa
    # HAN cac mau DOI, vi chung nhan dien duoc doc lap voi vi tri.
    cut = txt.rfind("References")
    body = txt[:cut] if cut > 0 else txt
    body = re.sub(r"10\.\d{4,}\s*/\s*[^\s,;)]+", " ", body)     # DOI
    body = re.sub(r"arXiv:\s*\d{4}\.\d{4,}", " ", body)          # ma arXiv

    mv, tv, kv, bv = macro_values(), table_values(), tick_values(), bib_values()
    seen, unknown, waved = {}, {}, {}
    for n in re.findall(r"(?<![\w.])\d+(?:\.\d+)?(?![\w])", body):
        k = n.lstrip("0") or "0"
        seen[k] = seen.get(k, 0) + 1
        if k in mv or n in mv:
            continue
        if k in tv or n in tv:
            continue
        if k in PROTOCOL or n in PROTOCOL:
            continue
        if k in kv or n in kv:            # nhan vach truc, da khai trong manifest
            continue
        if k in bv or n in bv:            # so thu muc cua nguoi khac (refs.bib)
            continue
        if re.fullmatch(r"\d{1,2}", k) and int(k) <= 30:
            # ⚠ LO HONG CO TUYEN BO. Luat nay cho lot MOI so nguyen nho vi khong phan
            # biet duoc "Table 3" voi mot con so ket qua go tay bang 3. Cong KHONG
            # kiem chung. In ra de nguoi doc biet pham vi that cua no, thay vi de no
            # thanh mot vung mu im lang — mot cong bo qua N don vi ma khong noi la mot
            # cong noi doi ve do phu cua chinh no.
            waved[k] = waved.get(k, 0) + 1
            continue
        if re.fullmatch(r"(19|20)\d\d", k):                    # nam
            continue
        if SECTION_NUM.match(k):                               # so muc: 3.1, 4.2, ...
            continue
        unknown[k] = unknown.get(k, 0) + 1

    print("=" * 78)
    print("  CONG: xuat xu cua moi con so IN RA trong PDF")
    print("=" * 78)
    print("\n  so PHAN BIET trong than bai : %d" % len(seen))
    print("  tong lan xuat hien          : %d" % sum(seen.values()))
    print("  giai thich duoc bang macro  : %d" % sum(1 for k in seen if k in mv))
    print("  giai thich duoc bang bang   : %d" % sum(1 for k in seen if k in tv and k not in mv))
    print("  hang so giao thuc da khai   : %d" % sum(1 for k in seen if k in PROTOCOL))
    print("  so thu muc (refs.bib)       : %d" % sum(1 for k in seen if k in bv
                                                     and k not in mv and k not in tv))
    print("  nhan vach truc (da khai)    : %d" % sum(1 for k in seen if k in kv
                                                     and k not in mv and k not in tv))
    print("  ⛔ CHUA CO XUAT XU           : %d" % len(unknown))
    print("\n  ⚠ DO PHU THAT CUA CONG NAY:")
    print("     %d so nguyen nho (<=30) duoc BO QUA khong kiem: %s"
          % (len(waved), ", ".join(sorted(waved, key=lambda x: int(x)))))
    print("     Cong khong phan biet duoc \"Table 3\" voi mot ket qua go tay bang 3.")
    print("     %d/%d so phan biet (%d%%) THUC SU duoc kiem."
          % (len(seen) - len(waved), len(seen), 100 * (len(seen) - len(waved)) // len(seen)))
    if unknown:
        print("\n  danh sach (doc mat, co the co bao dong gia):")
        for k, c in sorted(unknown.items(), key=lambda x: -x[1])[:25]:
            print("     %-14s xuat hien %d lan" % (k, c))
        print("\n  Xu ly: cho no mot macro, hoac khai vao PROTOCOL neu that su la hang so.")
    print()
    print("  => %s" % ("FAIL: %d so chua co xuat xu" % len(unknown) if unknown else "PASS"))
    return 1 if unknown else 0


if __name__ == "__main__":
    sys.exit(main())
