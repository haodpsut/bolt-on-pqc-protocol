"""Mot lan chay: mot bien the, mot seed, tren RSSCN7. Ghi log THO ra dia.

GIAO THUC, bam theo dung nhung gi bai dich CO khai:
    50 epoch · Adam · lr 1e-3 · batch 32 · ReduceLROnPlateau(he so 0,1, kien nhan 5)
    chia 80/20, seed co dinh

SEED CHI PHOI BA THU, va day la diem quan trong nhat cua ca bai:
    (1) phep chia 80/20   (2) khoi tao dau phan loai   (3) thu tu + cat/lat ngau nhien
Bai dich dung "a fixed random seed", tuc DUNG MOT gia tri, va bao cao MOT con so.
Ta chay 10 seed va do do lech chuan. Neu do lech chuan cung bac voi cac chenh lech
0,18-1,07 pp ma bai dich dien giai, thi TOAN BO thu tu trong bai nam trong nhieu.

Bai hoc IoT-J da ap o day: seed chi phoi CA phep chia lan khoi tao, nen moi seed la
mot phep danh gia doc lap that su, khong phai chi doi hat giong khoi tao.

GHI LOG THO. per_epoch.csv giu nguyen tung epoch, khong tom tat truoc. Ba thuoc do
(epoch cuoi, tot nhat, trung binh 5 epoch cuoi) deu duoc ghi de KHONG phai chay lai
khi doi thuoc do, nhung thuoc do HEADLINE khai TRUOC la EPOCH CUOI, vi do la thu bai
dich bao cao. Khai truoc de khong chon thuoc do sau khi da nhin so.

Chay:  ./.venv/bin/python scripts/train.py --variant kan_resnet50 --seed 101
"""
from __future__ import annotations
import argparse
import csv
import json
import platform
import random
import sys
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn

sys.path.insert(0, str(Path(__file__).resolve().parent))
from models import VARIANTS, Net, count_params        # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
CROP, FULL = 224, 256
MEAN = torch.tensor([0.485, 0.456, 0.406]).view(1, 3, 1, 1)
STD = torch.tensor([0.229, 0.224, 0.225]).view(1, 3, 1, 1)


def split_80_20(labels, classes, seed):
    """Chia PHAN TANG theo lop, 80/20, do seed chi phoi hoan toan."""
    rng = random.Random(seed)
    tr, te = [], []
    for c in classes:
        g = [i for i, L in enumerate(labels) if L == c]
        rng.shuffle(g)
        k = int(round(0.8 * len(g)))
        tr += g[:k]
        te += g[k:]
    rng.shuffle(tr)
    return tr, te


def make_batch(X, idx, train, gen, dev, mean, std):
    """uint8 (B,3,256,256) -> float chuan hoa (B,3,224,224), tang cuong TREN thiet bi."""
    xb = X[idx].to(dev).float().div_(255.0)
    B = xb.shape[0]
    if train:
        off = torch.randint(0, FULL - CROP + 1, (B, 2), generator=gen)
        out = torch.stack([xb[k, :, off[k, 0]:off[k, 0] + CROP,
                              off[k, 1]:off[k, 1] + CROP] for k in range(B)])
        fl = torch.rand(B, generator=gen) < 0.5
        if fl.any():
            out[fl.to(dev)] = out[fl.to(dev)].flip(-1)
    else:
        o = (FULL - CROP) // 2
        out = xb[:, :, o:o + CROP, o:o + CROP]
    return (out - mean) / std


@torch.no_grad()
def evaluate(model, X, y, idx, dev, mean, std, bs=64):
    model.eval()
    ok = 0
    for i in range(0, len(idx), bs):
        b = idx[i:i + bs]
        p = model(make_batch(X, b, False, None, dev, mean, std)).argmax(1).cpu()
        ok += (p == y[b]).sum().item()
    return ok / len(idx)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", required=True, choices=list(VARIANTS))
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--epochs", type=int, default=50)
    ap.add_argument("--batch", type=int, default=32)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--tag", default="main")
    ap.add_argument("--no-pretrained", action="store_true")
    a = ap.parse_args()

    out = ROOT / "results" / "runs" / ("%s__%s__lr%g__seed%d"
                                       % (a.tag, a.variant, a.lr, a.seed))
    if (out / "metrics.json").exists():
        print("  bo qua, da co: %s" % out.name)
        return 0
    out.mkdir(parents=True, exist_ok=True)

    torch.manual_seed(a.seed)
    np.random.seed(a.seed)
    random.seed(a.seed)
    gen = torch.Generator()
    gen.manual_seed(a.seed)

    dev = ("mps" if torch.backends.mps.is_available()
           else "cuda" if torch.cuda.is_available() else "cpu")
    mean, std = MEAN.to(dev), STD.to(dev)

    # ⛔ DA THU mmap=True LUC 17:10 VA DA DAO LAI LUC 20:12. GHI LAI DE KHONG THU LAI.
    #
    # Trieu chung: 2 trong 150 epoch mat 1024s va 754s thay vi 41s (bao page-in, swap
    # dang o 87%). Toi doi sang anh xa bo nho de bo 551 MB thuong tru moi lan chay.
    # Toi CO kiem 200 anh ngau nhien va chung khop tung byte, nen phep doi la DUNG VE
    # DU LIEU. Nhung toi KHONG DO TOC DO truoc khi doi.
    #
    # Ket qua do duoc: mmap lam MOI epoch mat 418s thay vi 41s — cham deu 10 lan, vi
    # moi lo du lieu truy cap NGAU NHIEN vao 2.800 anh nen sinh doc dia lien tuc. Doi
    # ~30 phut mat rai rac lay ~5,8 gio mat deu. Tinh ra la doi 44 phut/lan chay lay
    # 348 phut/lan chay.
    #
    # BAI HOC: "dung ve du lieu" khong ket luan duoc gi ve chi phi. Phep kiem toi chay
    # (khop tung byte) tra loi dung cau hoi no duoc hoi, va cau do khong phai cau quan
    # trong. Nap vao RAM va chiu vai lan dung la lua chon dung.
    c = torch.load(ROOT / "results" / "rsscn7_256.pt")
    X, y, classes, labels = c["X"], c["y"], c["classes"], c["labels"]
    tr, te = split_80_20(labels, classes, a.seed)
    tr_t, te_t = torch.tensor(tr), torch.tensor(te)

    model = Net(a.variant, n_classes=len(classes),
                pretrained=not a.no_pretrained).to(dev)
    npar = count_params(model)
    npar_all = sum(p.numel() for p in model.parameters())
    opt = torch.optim.Adam([p for p in model.parameters() if p.requires_grad], lr=a.lr)
    sched = torch.optim.lr_scheduler.ReduceLROnPlateau(opt, factor=0.1, patience=5)
    lossf = nn.CrossEntropyLoss()

    print("  %s | seed %d | %s | %d hoc / %d tong | train %d / test %d"
          % (a.variant, a.seed, dev, npar, npar_all, len(tr), len(te)))

    t0 = time.time()
    hist = []
    with open(out / "per_epoch.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["epoch", "train_loss", "test_acc", "lr", "sec"])
        for ep in range(1, a.epochs + 1):
            model.train()
            perm = tr_t[torch.randperm(len(tr_t), generator=gen)]
            tl = nb = 0
            te0 = time.time()
            for i in range(0, len(perm), a.batch):
                b = perm[i:i + a.batch]
                xb = make_batch(X, b, True, gen, dev, mean, std)
                opt.zero_grad()
                loss = lossf(model(xb), y[b].to(dev))
                loss.backward()
                opt.step()
                tl += loss.item()
                nb += 1
            acc = evaluate(model, X, y, te_t, dev, mean, std)
            sched.step(tl / nb)
            hist.append(acc)
            w.writerow([ep, "%.6f" % (tl / nb), "%.6f" % acc,
                        "%.3e" % opt.param_groups[0]["lr"], "%.1f" % (time.time() - te0)])
            f.flush()
            if ep % 10 == 0 or ep == 1:
                print("     ep %2d  loss %.4f  acc %.4f  (%.0fs)"
                      % (ep, tl / nb, acc, time.time() - te0))

    tail = hist[-5:]
    m = {
        "variant": a.variant, "seed": a.seed, "tag": a.tag,
        "device": dev, "n_params": npar, "n_params_total": npar_all,
        "epochs": a.epochs, "batch": a.batch, "lr": a.lr,
        "pretrained": not a.no_pretrained,
        "img_size": CROP, "cache_size": FULL,
        "n_train": len(tr), "n_test": len(te), "classes": classes,
        "acc_final": hist[-1],                  # ⭐ THUOC DO HEADLINE (bai dich bao cao cai nay)
        "acc_best": max(hist),
        "acc_mean_last5": sum(tail) / len(tail),
        "wall_sec": round(time.time() - t0, 1),
        "torch": torch.__version__, "platform": platform.platform(),
    }
    (out / "metrics.json").write_text(json.dumps(m, indent=2), encoding="utf-8")
    print("     => cuoi %.4f | tot nhat %.4f | tb5cuoi %.4f | %.0fs"
          % (m["acc_final"], m["acc_best"], m["acc_mean_last5"], m["wall_sec"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
