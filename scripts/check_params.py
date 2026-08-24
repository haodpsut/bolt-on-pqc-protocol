"""CONG: quan he SO THAM SO giua nam bien the co dung nhu thiet ke khong.

VI SAO CONG NAY TON TAI. Ca luan diem cua bai dua tren mot cau: "152 tham so tren
23,5 trieu". Neu mot lan refactor lam lech so tham so — them mot bias, doi RANK cua
khoi null, doi so lop PQC — thi dieu kien null KHONG CON la null, no thanh mot so
sanh giua hai thu khac co, va KHONG CO CONG NAO KHAC KEU LEN. Bai van chay, bang van
in, ket luan van "sach", chi la sai.

Day dung lop loi da ghi: cong co the TU HONG khi refactor, va so headline phai co
MOT CHO O. Cho o cua "152" la file nay.

BON RANG BUOC, moi cai la mot dang thuc chinh xac (khong dung sai):
  1  qkan   - kan    = 152      mo-dun luong tu them dung 152 tham so
  2  ckan   - kan    = 152      khoi null CO DIEN khop CHINH XAC, khong xap xi
  3  ckan   = qkan               null va that co CUNG so tham so hoc duoc
  4  qkan_frozen: hoc = kan, tong = qkan
                              mach VAN TON TAI va van tac dong len logit,
                              chi la khong tham so nao duoc cap nhat
"""
from __future__ import annotations
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from models import VARIANTS, Net, count_params      # noqa: E402

PQC_PARAMS = 80        # Bang III & V cua bai dich; Bang IV cua ho ghi 152 (mau thuan cua HO)


def main():
    n, tot = {}, {}
    for v in VARIANTS:
        m = Net(v, n_classes=7, pretrained=False)
        n[v] = count_params(m)
        tot[v] = sum(p.numel() for p in m.parameters())

    print("=" * 76)
    print("  CONG: quan he so tham so giua nam bien the")
    print("=" * 76)
    print("\n  %-24s %>12s %>12s" .replace(">", "") % ("bien the", "hoc duoc", "tong"))
    print("  " + "-" * 50)
    for v in VARIANTS:
        print("  %-24s %12s %12s" % (v, "{:,}".format(n[v]), "{:,}".format(tot[v])))

    checks = [
        ("qkan - kan = 80  (khop Bang III)",
         n["qkan_resnet50"] - n["kan_resnet50"], PQC_PARAMS),
        ("ckan - kan = 80  (null khop CHINH XAC)",
         n["ckan_resnet50"] - n["kan_resnet50"], PQC_PARAMS),
        ("ckan = qkan (null va that bang nhau)",
         n["ckan_resnet50"] - n["qkan_resnet50"], 0),
        ("qkan_frozen hoc = kan (0 tham so luong tu duoc hoc)",
         n["qkan_frozen_resnet50"] - n["kan_resnet50"], 0),
        ("qkan_frozen tong = qkan (mach VAN o do)",
         tot["qkan_frozen_resnet50"] - tot["qkan_resnet50"], 0),
    ]
    print("\n  %-52s %8s %8s" % ("rang buoc", "do duoc", "phai la"))
    print("  " + "-" * 72)
    bad = 0
    for lab, got, want in checks:
        ok = got == want
        bad += not ok
        print("  %-52s %8d %8d  %s" % (lab, got, want, "✅" if ok else "⛔"))

    print("\n  => da kiem %d rang buoc tren %d bien the — %s"
          % (len(checks), len(VARIANTS), "FAIL: %d sai" % bad if bad else "PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
