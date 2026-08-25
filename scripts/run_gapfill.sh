#!/bin/bash
# Luot VA LO HONG: chay lai moi to hop (bien the, seed) chua co metrics.json.
#
# VI SAO CAN. 24/08 luc 20:12 toi giet `resnet50 seed 102` giua chung vi no dang chay
# duoi phien ban mmap cham 10 lan. run_sweep.sh la vong lap tuyen tinh, no KHONG quay
# lai, nen o do thanh mot lo hong. Neu khong co luot nay thi phan tich se chay tren 9
# seed cho mot bien the va 10 cho hai bien the kia, tuc cac phep so GHEP CAP am tham
# mat mot cap ma khong ai keu.
#
# Day dung lop loi da ghi: "kiem 0 don vi khong phai la sach" — mot bo du lieu THIEU
# van cho ra bang dep, chi la it dong hon.
#
# train.py bo qua run da xong nen luot nay an toan chay lai bao nhieu lan cung duoc.
set -u
cd "$(dirname "$0")/.."
PY=./.venv/bin/python
LOG=results/sweep.log

while pgrep -f "scripts/run_sweep.sh" > /dev/null || pgrep -f "scripts/run_null.sh" > /dev/null; do
  sleep 60
done

echo "=== va lo hong bat dau $(date '+%F %T') ===" >> $LOG
miss=0
for s in 101 102 103 104 105 106 107 108 109 110; do
  for v in resnet50 kan_resnet50 qkan_resnet50 qkan_frozen_resnet50 ckan_resnet50; do
    if [ ! -f "results/runs/main__${v}__lr0.001__seed${s}/metrics.json" ]; then
      miss=$((miss+1))
      echo "[va $miss] $v seed $s  $(date '+%T')" >> $LOG
      rm -rf "results/runs/main__${v}__lr0.001__seed${s}"
      $PY scripts/train.py --variant "$v" --seed "$s" --tag main >> $LOG 2>&1
    fi
  done
done
echo "=== va lo hong xong, $miss run $(date '+%F %T') ===" >> $LOG
