"""Giai ma 2.800 anh MOT LAN, thu nho ve 256x256 uint8, cat vao mot tensor.

VI SAO. Do thu 2 epoch: 52 giay/epoch, tuc 30 lan chay = 22 gio. Nut that KHONG
phai GPU ma la giai ma JPEG 400x400 lap lai o MOI epoch cho MOI lan chay: cung
2.800 anh do bi giai ma 50 x 30 = 1.500 lan.

Giai ma mot lan, giu uint8 trong RAM: 2800 x 3 x 256 x 256 = 550 MB, vua thoai mai
trong 16 GB. Sau do cat cung / lat anh lam THANG tren thiet bi, khong qua DataLoader.

Luu y ve tinh trung thuc: buoc thu nho nay dung Image.resize(256, BILINEAR) mot lan,
roi cat ngau nhien 224 khi huan luyen. Khac voi RandomResizedCrop tren anh goc 400
o cho no thu hep khong gian cat. Day la LUA CHON DANH DOI toc do lay do phu tang
cuong, va phai khai trong bai. No ap DONG DEU cho ca ba bien the nen khong the tao
loi the cho ben nao.
"""
from __future__ import annotations
import json
import sys
from pathlib import Path

import torch
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SIZE = 256


def main():
    rows = json.loads((ROOT / "results" / "rsscn7_index.json").read_text())
    classes = sorted({r["label"] for r in rows})
    cmap = {c: i for i, c in enumerate(classes)}

    X = torch.empty(len(rows), 3, SIZE, SIZE, dtype=torch.uint8)
    y = torch.empty(len(rows), dtype=torch.long)
    for i, r in enumerate(rows):
        with Image.open(r["path"]) as im:
            im = im.convert("RGB").resize((SIZE, SIZE), Image.BILINEAR)
            X[i] = torch.from_numpy(
                __import__("numpy").asarray(im).copy()).permute(2, 0, 1)
        y[i] = cmap[r["label"]]
        if (i + 1) % 700 == 0:
            print("     %d/%d" % (i + 1, len(rows)))

    out = ROOT / "results" / "rsscn7_256.pt"
    torch.save({"X": X, "y": y, "classes": classes,
                "labels": [r["label"] for r in rows]}, out)
    mb = out.stat().st_size / 1e6
    print("  ✅ %s  %d anh  %.0f MB" % (out.name, len(rows), mb))
    print("     lop: %s" % classes)
    return 0


if __name__ == "__main__":
    sys.exit(main())
