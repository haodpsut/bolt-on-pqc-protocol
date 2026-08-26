"""CONG: ban VENDOR trong kho co con giong ban goc trong paper/ khong.

⛔ VI SAO. figures/dph-figstyle.tex ton tai HAI ban: mot trong ban thao, mot trong kho
artifact de kho tu dung duoc. Hai ban roi nhau thi hinh sinh tu clone se KHAC mau/kieu
so voi hinh in trong bai, va khong ai phat hien duoc vi ca hai deu chay tot.
"""
from __future__ import annotations
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAIRS = [(ROOT.parent / "paper" / "figures" / "dph-figstyle.tex",
          ROOT / "figures" / "dph-figstyle.tex")]


def h(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()[:12]


def main():
    bad = 0
    print("  CONG: ban vendor con khop ban goc khong")
    for a, b in PAIRS:
        if not a.exists():
            print("  SKIP  %s -- khong co ban thao canh kho, khong kiem duoc" % b.name)
            continue
        ok = h(a) == h(b)
        bad += 0 if ok else 1
        print("  %-5s %-22s %s vs %s" % ("ok" if ok else "⛔", b.name, h(a), h(b)))
    print("  => %s" % ("FAIL: %d tep lech" % bad if bad else "PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
