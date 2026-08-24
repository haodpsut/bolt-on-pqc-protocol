#!/bin/bash
# PHEP DO A: do lech chuan giua seed cua ba bien the tren RSSCN7.
#
# THU TU CHAY LA CO CHU DICH: theo SEED truoc, bien the sau.
# Nhu vay sau moi ~1,7 gio ta co DU BA bien the cua mot seed, tuc mot bo ghep cap
# hoan chinh. Neu phai dung giua chung thi du lieu van phan tich duoc. Neu chay theo
# bien the truoc thi dung giua chung se co 10 seed cua resnet50 va 0 cua qkan —
# khong so sanh duoc gi.
#
# train.py bo qua run da co metrics.json, nen script nay chay lai duoc an toan.
set -u
cd "$(dirname "$0")/.."
PY=./.venv/bin/python
SEEDS="101 102 103 104 105 106 107 108 109 110"
VARIANTS="resnet50 kan_resnet50 qkan_resnet50"
LOG=results/sweep.log
echo "=== bat dau $(date '+%F %T') ===" >> $LOG
n=0
for s in $SEEDS; do
  for v in $VARIANTS; do
    n=$((n+1))
    echo "[$n/30] $v seed $s  $(date '+%T')" >> $LOG
    $PY scripts/train.py --variant "$v" --seed "$s" --tag main >> $LOG 2>&1
    if [ $? -ne 0 ]; then echo "  ⛔ LOI o $v seed $s" >> $LOG; fi
  done
done
echo "=== xong $(date '+%F %T') ===" >> $LOG
