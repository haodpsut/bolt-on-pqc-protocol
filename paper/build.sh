#!/bin/bash
# Dung ban thao VA kiem. Cong doc DONG LOI THAT, khong doc canh bao.
#
# VI SAO. Ngay 21/08 ban IoT-J co ten macro chua chu so (\sensGrid10), day la ten
# KHONG HOP LE trong LaTeX. Preamble vo, trang dau con 9 tu, va MOI CONG bao PASS,
# vi chung dem canh bao overfull chu khong doc dong bat dau bang "! ". Bai suyt duoc
# dong goi va gui di o trang thai do.
#
# BON PHEP KIEM, moi cai la mot lop loi da tung xay ra that:
#   1  dong "! "            loi LaTeX that su
#   2  so tu trang dau      preamble vo thi trang dau gan nhu rong
#   3  macro CHUA DINH NGHIA thuong la ket qua chua chay hoac ten go sai
#   4  tham chieu treo      \ref khong tro toi dau
set -u
cd "$(dirname "$0")"
# ⚠ main.log chua ten tac gia co dau (Solja\v{c}i\'{c}). Voi locale UTF-8, grep va awk
# cua macOS gap byte do thi bo dem VA TRA VE CHUOI RONG, nen cong in "tran khung: "
# thay vi mot con so — tuc no im lang thay vi keu. Ep locale byte de dem dung.
export LC_ALL=C
LOG=build.log

latexmk -pdf -interaction=nonstopmode main.tex > "$LOG" 2>&1
rc=$?

echo "========================================================================"
echo "  CONG DUNG BAN THAO"
echo "========================================================================"

fail=0

# 1. dong loi that
errs=$(grep -c '^! ' "$LOG" || true)
echo "  [1] dong loi LaTeX (^! )        %s" | sed "s/%s/$errs/"
if [ "$errs" -gt 0 ]; then
  fail=1
  grep -n '^! ' "$LOG" | head -8 | sed 's/^/      /'
fi

# 2. so tu trang dau
if [ -f main.pdf ]; then
  w=$(pdftotext -f 1 -l 1 main.pdf - 2>/dev/null | wc -w | tr -d ' ')
  echo "  [2] so tu trang 1               $w"
  if [ "$w" -lt 60 ]; then
    echo "      ⛔ trang dau qua it chu -> preamble co the da vo"
    fail=1
  fi
  p=$(pdfinfo main.pdf 2>/dev/null | awk '/^Pages/{print $2}')
  echo "      so trang: $p"
else
  echo "  [2] ⛔ KHONG SINH RA main.pdf"
  fail=1
fi

# ⚠ TU DAY XUONG DOC main.log CHU KHONG DOC build.log.
# build.log gop MOI luot dung. Luot DAU TIEN luon co tham chieu va trich dan treo, vi
# bibtex chua chay. Dem tren build.log la dem ca cac luot trung gian: cong bao 10 tham
# chieu treo trong khi ban cuoi cung sach hoan toan. Bao dong gia cung te nhu bo sot.
# main.log la log cua luot pdflatex CUOI, tuc trang thai that su cua ban dang co.
FIN=main.log

# 3. macro chua dinh nghia
und=$(grep -c 'Undefined control sequence' "$FIN" || true)
echo "  [3] macro chua dinh nghia       $und"
if [ "$und" -gt 0 ]; then
  fail=1
  grep -A1 'Undefined control sequence' "$LOG" | head -6 | sed 's/^/      /'
fi

# 4. tham chieu treo
ref=$(grep -c 'LaTeX Warning: Reference .* undefined' "$FIN" || true)
cit=$(grep -c 'Citation .* undefined' "$FIN" || true)
echo "  [4] tham chieu treo             $ref   trich dan treo: $cit"
# ⛔ TRUOC 25/08 hai con so nay chi duoc IN, khong lam cong FAIL. Cong bao PASS trong
# khi bai co 15 trich dan treo va danh muc tham khao rong. Dung lop loi da ghi trong
# so tay: cong in ra roi tu tin la da kiem. In KHONG phai kiem.
if [ "$ref" -gt 0 ] || [ "$cit" -gt 0 ]; then
  fail=1
  grep -oE "(Reference|Citation) [^ ]+ undefined" "$FIN" | sort -u | head -8 | sed "s/^/      /"
fi

# 5. tran khung. Nguong 10pt (~3,5mm) la muc bat dau NHIN THAY tren trang in.
# Duoi nguong do moi tai lieu LaTeX deu co vai cho; bat het la bao dong gia.
ov=$(grep -c 'Overfull' "$FIN" || true)
worst=$(grep -oE 'Overfull .hbox \(([0-9.]+)pt' "$FIN" | grep -oE '[0-9.]+' | sort -rn | head -1)
worst=${worst:-0}
echo "  [5] tran khung                   $ov cho, nang nhat ${worst}pt"
if [ "$(echo "$worst > 10" | bc -l 2>/dev/null || echo 0)" = "1" ]; then
  fail=1
  grep -A2 "Overfull .hbox (${worst}" "$FIN" | head -4 | sed 's/^/      /'
fi

# 6. chat luong muc tham khao: bibtex keu thieu truong
bw=$(grep -c '^Warning--' main.blg 2>/dev/null) || bw=0
echo "  [6] canh bao bibtex             $bw"
if [ "$bw" -gt 0 ]; then
  grep '^Warning--' main.blg | head -5 | sed 's/^/      /'
  echo "      (khong lam FAIL, nhung phai sach truoc khi nop)"
fi

echo
if [ "$fail" -eq 0 ]; then
  echo "  => PASS"
else
  echo "  => FAIL  (xem $LOG)"
fi
exit $fail
