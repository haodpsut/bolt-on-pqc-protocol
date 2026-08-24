"""Lap chi muc RSSCN7 tu snapshot HuggingFace, KHONG chep lai anh.

VI SAO RSSCN7 chu khong phai DeepSense. Ke hoach buoc 0 de nghi DeepSense SC-6 vi
re nhat. Nhung DeepSense 6G doi dang ky, con RSSCN7 co san tren HuggingFace, VA
RSSCN7 la noi con so HEADLINE cua bai dich nam: 86,96% cua Quantum-KAN-SwinT, con
so duy nhat vao abstract. No cung la o DUY NHAT trong tam o ma PQC thang (+1,07 pp).

Do variance giua seed o day danh THANG vao tuyen bo trung tam.

CHU Y ve cau truc bo du lieu. `load_dataset` tra ve DUY NHAT cot `image`, khong co
cot nhan — nhan nam trong TEN THU MUC cua snapshot (aGrass, bField, ...). Lan dau
tôi doc `ds.features['label'].names` va no nem AttributeError. Ghi lai vi day dung
lop loi pipeline hay bat: gia dinh ve HINH DANG du lieu ma khong kiem trong khi
`load_dataset` van chay tron tru va tra ve 2.801 dong.

`thumbnail.png` o goc snapshot KHONG phai anh du lieu; day la ly do dem ra 2.801
chu khong phai 2.800. Script loai no bang cach chi quet cap thu muc `data/<lop>/`.
"""
from __future__ import annotations
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    from datasets import load_dataset
    from PIL import Image

    load_dataset("blanchon/RSSCN7", split="train")          # dam bao da tai ve
    hub = Path.home() / ".cache/huggingface/hub/datasets--blanchon--RSSCN7/snapshots"
    snaps = sorted(hub.glob("*/data"))
    if not snaps:
        print("  ⛔ khong thay thu muc data/ trong snapshot")
        return 1
    data = snaps[0]

    rows, counts, sizes = [], {}, set()
    for d in sorted(p for p in data.iterdir() if p.is_dir()):
        fs = sorted(list(d.glob("*.jpg")) + list(d.glob("*.png")))
        for f in fs:
            rows.append({"path": str(f), "label": d.name})
        counts[d.name] = len(fs)
        with Image.open(fs[0]) as im:
            sizes.add(im.size)

    classes = sorted(counts)
    man = {
        "source": "huggingface:blanchon/RSSCN7",
        "snapshot_dir": str(data),
        "n_images": len(rows),
        "n_classes": len(classes),
        "classes": classes,
        "per_class": counts,
        "native_size_sample": sorted("%dx%d" % s for s in sizes),
        "excluded": "thumbnail.png o goc snapshot, khong phai anh du lieu",
        "input_size_we_chose": 224,
        "note": ("Bai dich KHONG khai co anh dau vao. 224x224 la lua chon cua CHUNG TOI "
                 "(chuan ResNet50/ImageNet), phai khai trong bai nhu mot bien tu quyet."),
    }
    (ROOT / "results").mkdir(parents=True, exist_ok=True)
    (ROOT / "results" / "data_manifest.json").write_text(
        json.dumps(man, indent=2, ensure_ascii=False), encoding="utf-8")
    (ROOT / "results" / "rsscn7_index.json").write_text(
        json.dumps(rows), encoding="utf-8")

    print("  ✅ %d anh / %d lop" % (len(rows), len(classes)))
    print("     co goc: %s -> ta dung 224x224 (LUA CHON CUA TA, bai khong khai)" % man["native_size_sample"])
    for k in classes:
        print("     %-14s %d" % (k, counts[k]))
    bad = [k for k, v in counts.items() if v != 400]
    if bad:
        print("  ⛔ lop khong du 400 anh: %s" % bad)
        return 1
    print("     moi lop dung 400 anh, tong 2.800 — khop mo ta chinh thuc")
    return 0


if __name__ == "__main__":
    sys.exit(main())
