#!/bin/bash
# PHEP DO B: hai dieu kien null cho khoi luong tu, 10 seed moi cai.
#
#   B1  qkan_frozen  mach VAN tac dong len logit, nhung 152 tham so KHONG duoc hoc
#   B2  ckan         thay mach bang khoi CO DIEN dung 152 tham so hoc duoc
#
# Sau occupied-check 24/08, day la phan TRUNG TAM cua bai chu khong con la phu luc:
# ket luan "luong tu khong hon co dien" da bi chiem nhieu phia, con dieu kien null
# cho lop kien truc gan-them ti hon thi chua ai lam.
#
# Doi sweep chinh xong roi moi chay, vi ca hai deu dung chung MOT GPU.
set -u
cd "$(dirname "$0")/.."
PY=./.venv/bin/python
LOG=results/sweep.log

while pgrep -f "scripts/run_sweep.sh" > /dev/null; do sleep 60; done

echo "=== null bat dau $(date '+%F %T') ===" >> $LOG
n=0
for s in 101 102 103 104 105 106 107 108 109 110; do
  for v in qkan_frozen_resnet50 ckan_resnet50; do
    n=$((n+1))
    echo "[null $n/20] $v seed $s  $(date '+%T')" >> $LOG
    $PY scripts/train.py --variant "$v" --seed "$s" --tag main >> $LOG 2>&1
    if [ $? -ne 0 ]; then echo "  ⛔ LOI o $v seed $s" >> $LOG; fi
  done
done
echo "=== null xong $(date '+%F %T') ===" >> $LOG
