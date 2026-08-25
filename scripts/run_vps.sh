#!/bin/bash
# Chay ca 50 lan tren VPS: 2 x RTX 4090, 4 luong song song (2 luong moi GPU).
#
# VI SAO CHUYEN TU MAC SANG DAY. Do 24/08: Mac M5 cho 40,7 s/epoch va 3,6% so epoch bi
# DUNG (toi 1227 giay) vi swap o 87%. RTX 4090 cho **7 s/epoch** va may co 125 GB RAM
# nen khong co swap. Nhanh 5,8 lan, cong voi 4 luong song song.
#     Mac:  38 gio        VPS: khoang 1,5 gio
#
# ⚠ VA VI SAO PHAI CHAY LAI CA 50, KHONG GIU 4 LAN DA CHAY TREN MAC.
# Luat da ghi: MOI SO CUA MOT BAI PHAI TU MOT MAY. Ngay 17/08 cung script cung seed cho
# 0,1198 tren Linux va 0,1140 tren Mac; moi cot khac trung khit, chi cot di qua torch
# lech. Tron hai may vao mot bang la tu tao ra mot bien nhieu khong ai khai.
# Bon lan chay Mac duoc giu lai duoi tag `mac__` de DO chinh khoang cach do, va do la
# so lieu that cho phan noi ve tinh tai lap.
#
# CHIA VIEC: danh sach 50 viec xep theo SEED truoc. Luong i nhan viec co (chi so % 4 == i),
# GPU = i % 2. Nhu vay ca nam bien the cua mot seed deu khoi dong gan nhau, dung giua
# chung van con bo ghep cap.
set -u
cd "$(dirname "$0")/.."
source /home/daipv/miniconda3/etc/profile.d/conda.sh
conda activate fedkan-ids
export OMP_NUM_THREADS=4          # 4 tien trinh tren 80 nhan; mac dinh moi cai mo 80 luong

SEEDS="101 102 103 104 105 106 107 108 109 110"
VARIANTS="resnet50 kan_resnet50 qkan_resnet50 qkan_frozen_resnet50 ckan_resnet50"
NW=4

mkdir -p results/runs logs
JOBS=()
for s in $SEEDS; do for v in $VARIANTS; do JOBS+=("$v $s"); done; done

worker() {
  local i=$1 gpu=$(( $1 % 2 )) n=0
  for ((k=i; k<${#JOBS[@]}; k+=NW)); do
    set -- ${JOBS[$k]}
    n=$((n+1))
    echo "[luong $i gpu $gpu] $1 seed $2  $(date '+%T')" >> logs/w$i.log
    CUDA_VISIBLE_DEVICES=$gpu python scripts/train.py \
      --variant "$1" --seed "$2" --tag main >> logs/w$i.log 2>&1 \
      || echo "  ⛔ LOI: $1 seed $2" >> logs/w$i.log
  done
  echo "[luong $i] xong $n viec $(date '+%T')" >> logs/w$i.log
}

echo "=== bat dau $(date '+%F %T'), ${#JOBS[@]} viec, $NW luong, 2 GPU ===" > logs/main.log
for ((i=0; i<NW; i++)); do worker $i & done
wait

# --- va lo hong: quet du 50 to hop, chay lai cai nao thieu -------------------
miss=0
for s in $SEEDS; do for v in $VARIANTS; do
  if [ ! -f "results/runs/main__${v}__lr0.001__seed${s}/metrics.json" ]; then
    miss=$((miss+1)); rm -rf "results/runs/main__${v}__lr0.001__seed${s}"
    echo "[va $miss] $v seed $s" >> logs/main.log
    CUDA_VISIBLE_DEVICES=0 python scripts/train.py --variant "$v" --seed "$s" --tag main >> logs/main.log 2>&1
  fi
done; done
echo "=== xong $(date '+%F %T'), va $miss lo hong ===" >> logs/main.log
