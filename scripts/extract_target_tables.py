"""Trich Bang III, IV, V cua bai dich TU PDF, va tinh moi hieu so tu do.

⛔ VI SAO TEP NAY TON TAI — mot loi that, cua chinh toi, ngay 24/08/2026.
Ghi chu buoc 0 chep TAY so tham so tu bang cua bai dich va ghi "+152". Toi da dung
con so do de suy nguoc ra ansatz, viet ca mot khoi mo phong 152 tham so, cho no qua
bon cong kiem, va MOI CONG DEU BAO PASS — vi moi cong chi hoi "cai dat co khop dac
ta khong", khong cong nao hoi "dac ta co khop BAI GOC khong".

Trich tu dong moi lo ra: 23.518.923 -> 23.519.003 = **+80**, khong phai 152. Con so
152 la co that nhung o BANG KHAC (Bang IV, DeepSense).

Day dung lop loi da ghi trong so tay: so headline phai co MOT CHO O. Cho o cua moi
con so thuoc bai dich la tep nay. Go tay mot con so cua ho o bat ky cho nao khac deu
la loi, ke ca trong ghi chu.

⭐ VA CHINH VIEC TRICH TU DONG LAI SINH RA MOT PHAT HIEN:
hieu `Quantum-KAN-X` tru `KAN-X` KHONG NHU NHAU giua cac bang cua chinh ho:
    Bang III (RSSCN7)    +80        Bang V (GenSC-6G)   +80        Bang IV (DeepSense) +152
trong khi bai mo ta DUY NHAT mot mo-dun 8 qubit 10 lop dung chung cho moi thi nghiem.
Bang tham so cua ho ngu y HAI mach khac nhau. Bai khong khai su khac biet nay o dau.
"""
from __future__ import annotations
import json
import math
import re
import statistics as st
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PDF = ROOT.parent / "target-paper-TNSE-2026.pdf"

MODELS = ["ResNet50", "KAN-ResNet50", "Quantum-KAN-ResNet50",
          "SwinT", "KAN-SwinT", "Quantum-KAN-SwinT"]
# Bang -> (nhan bo du lieu, chi so cot DO CHINH XAC TREN TAP KIEM TRA, ten cot).
#
# ⛔ PHAI KHAI TUNG BANG. Ba bang co ba bo cot KHAC NHAU va cot dau tien KHONG phai
# lucnao cung la do chinh xac kiem tra:
#     Bang III  Parameter | Accuracy | Precision | Recall | F1 | Loss      -> cot 0
#     Bang IV   Parameter | Top-1 | Top-2 | Top-3 | Loss                   -> cot 0
#     Bang V    Parameter | Training | Validation | Test | Training Loss   -> cot 2  ⭐
# Lan chay dau tien toi lay cot 0 cho ca ba, tuc lay do chinh xac HUAN LUYEN cho
# Bang V, va no cho hieu +1,05 / -0,55 thay vi +7,24 / -2,15 that su. Cung lop loi
# nhu vu "+152": mot chi so cot sai khong lam chuong trinh do, no chi lam so sai.
TABLES = {"III": ("RSSCN7", 0, "Accuracy"),
          "IV": ("DeepSense 6G", 0, "Top-1"),
          "V": ("GenSC-6G", 2, "Test")}
LINE = re.compile(
    r"^\s*(Quantum-KAN-ResNet50|Quantum-KAN-SwinT|KAN-ResNet50|KAN-SwinT|ResNet50|SwinT)"
    r"\s+([\d,]{7,})\s+(.*)$")


def binom_two(k, n, p=0.5):
    """Phep thu nhi thuc HAI PHIA, cach cong xac suat cua moi ket cuc khong-nhieu-kha-
    nang-hon ket cuc quan sat. Viet tay de khong keo them scipy vao artifact."""
    pr = [math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(n + 1)]
    obs = pr[k]
    return min(1.0, sum(x for x in pr if x <= obs + 1e-12))


def main():
    if not PDF.exists():
        print("  ⛔ khong thay %s" % PDF)
        return 1
    txt = subprocess.run(["pdftotext", "-layout", str(PDF), "-"],
                         capture_output=True, text=True).stdout
    lines = txt.splitlines()

    # vi tri moi TABLE n
    marks = []
    for i, L in enumerate(lines):
        m = re.match(r"\s*TABLE ([IVX]+)\s*$", L)
        if m:
            marks.append((i, m.group(1)))
    marks.append((len(lines), "END"))

    out, flags = {}, []
    for k in range(len(marks) - 1):
        i, num = marks[k]
        if num not in TABLES:
            continue
        blk = lines[i:marks[k + 1][0]]
        rows = []
        for L in blk:
            m = LINE.match(L)
            if not m:
                continue
            nums = re.findall(r"\d\.\d+", m.group(3))
            rows.append({"model": m.group(1),
                         "params": int(m.group(2).replace(",", "")),
                         "metrics": [float(x) for x in nums]})
        if rows:
            nm, col, cn = TABLES[num]
            out.setdefault(num, {"dataset": nm, "acc_col": col,
                                 "acc_col_name": cn, "rows": []})["rows"] += rows

    print("=" * 84)
    print("  TRICH BANG CUA BAI DICH TU PDF  (khong go tay mot con so nao)")
    print("=" * 84)

    deltas, alld = {}, []
    for num in ("III", "IV", "V"):
        if num not in out:
            print("\n  ⛔ khong doc duoc Bang %s" % num)
            flags.append("thieu Bang %s" % num)
            continue
        rows = out[num]["rows"]
        col = out[num]["acc_col"]
        print("\n  ── Bang %s: %s  (%d dong, cot do chinh xac = \"%s\") ──"
              % (num, out[num]["dataset"], len(rows), out[num]["acc_col_name"]))
        by = {}
        for r in rows:
            by.setdefault(r["model"], []).append(r)
        for m in MODELS:
            for r in by.get(m, []):
                print("     %-24s %12s   %s" % (m, "{:,}".format(r["params"]),
                                                " ".join("%.4f" % x for x in r["metrics"][:4])))
        # hieu so, tinh RIENG cho tung khoi (Bang IV co ba kich ban)
        for bb, kan, q in (("ResNet50", "KAN-ResNet50", "Quantum-KAN-ResNet50"),
                           ("SwinT", "KAN-SwinT", "Quantum-KAN-SwinT")):
            if kan not in by or q not in by:
                continue
            for a, b in zip(by[kan], by[q]):
                dp = b["params"] - a["params"]
                deltas.setdefault(dp, []).append("Bang %s / %s" % (num, bb))
        # hieu do chinh xac: PQC dong gop gi khi so DUNG xuong song
        print("     hieu do chinh xac Quantum-KAN-X tru KAN-X (pp), phep so DUY NHAT co lap PQC:")
        for bb, kan, q in (("ResNet50", "KAN-ResNet50", "Quantum-KAN-ResNet50"),
                           ("SwinT", "KAN-SwinT", "Quantum-KAN-SwinT")):
            if kan not in by or q not in by:
                continue
            for a, b in zip(by[kan], by[q]):
                if len(a["metrics"]) > col and len(b["metrics"]) > col:
                    d = 100 * (b["metrics"][col] - a["metrics"][col])
                    alld.append((num, bb, d))
                    print("        %-10s %+6.2f" % (bb, d))

    # ⭐ CONG: hieu tham so cua mo-dun luong tu co NHAT QUAN khong
    print("\n" + "=" * 84)
    print("  ⭐ CONG: mo-dun PQC them BAO NHIEU tham so — co nhat quan giua cac bang khong")
    print("=" * 84)
    for dp in sorted(deltas):
        print("     +%-4d  <-  %s" % (dp, ", ".join(deltas[dp])))
    if len(deltas) > 1:
        print("\n  ⛔ KHONG NHAT QUAN: bai mo ta DUY NHAT mot mo-dun 8 qubit 10 lop,")
        print("     nhung bang tham so cua chinh ho ngu y %d mach khac nhau: %s"
              % (len(deltas), sorted(deltas)))
        print("     +80 = 10 lop x 8 qubit x 1 goc quay, rang buoc KHONG tham so")
        print("     +152 = 80 + 9 x 8, tuc rang buoc CO tham so")
        print("     Bai khong khai su khac biet nay o dau. => PHAT HIEN, khong phai loi cua ta.")
    else:
        print("\n  ✅ nhat quan: %d tham so o moi bang" % list(deltas)[0])

    neg = sum(1 for _, _, d in alld if d < 0)
    zer = sum(1 for _, _, d in alld if d == 0)
    pos = sum(1 for _, _, d in alld if d > 0)
    print("\n" + "=" * 84)
    print("  ⭐ TONG: PQC dong gop gi, tren TAT CA %d o co lap duoc no" % len(alld))
    print("=" * 84)
    print("     AM %d o · BANG 0 %d o · DUONG %d o" % (neg, zer, pos))
    print("     bien do: tu %+.2f den %+.2f pp"
          % (min(d for _, _, d in alld), max(d for _, _, d in alld)))
    print("     Cau tong ket cua bai: PQC \"further boosts accuracy\".")
    print("     Bai so Quantum-KAN-X voi xuong song TRAN, khong so voi KAN-X.")

    # ── macro cho LaTeX: CHO O DUY NHAT cua so bai dich trong ban thao ──────
    # ⚠ TEN MACRO KHONG DUOC CHUA CHU SO. `\\sensGrid10` la ten KHONG HOP LE trong
    # LaTeX; no lam vo preamble IoT-J, trang dau con 9 tu, va MOI CONG bao PASS vi
    # chung doc canh bao chu khong doc dong loi. Dung chu thay so.
    W = {0: "Zero", 1: "One", 2: "Two", 3: "Three", 4: "Four", 5: "Five",
         6: "Six", 7: "Seven", 8: "Eight", 9: "Nine", 10: "Ten"}
    tbl = {"III": "Rsscn", "IV": "Deepsense", "V": "Gensc"}
    M = ["% Auto-generated by scripts/extract_target_tables.py -- KHONG sua tay",
         "% Moi con so THUOC BAI DICH trong ban thao sinh tu day.",
         "\\newcommand{\\tgtCells}{%d}" % len(alld),
         "\\newcommand{\\tgtNeg}{%d}" % neg,
         "\\newcommand{\\tgtZero}{%d}" % zer,
         "\\newcommand{\\tgtPos}{%d}" % pos,
         "\\newcommand{\\tgtMinDelta}{%+.2f}" % min(d for _, _, d in alld),
         "\\newcommand{\\tgtMaxDelta}{%+.2f}" % max(d for _, _, d in alld),
         # ⛔ HAI TRUNG VI, VA BAI PHAI NOI RO DUNG CAI NAO.
         # Doc ngoai 26/08 (Claude Max, Major Revision, y kien 2): con so 1,08 chay
         # khap bai ma "khong rut ra duoc tu bang nao"; ai tinh trung vi cua Bang 2 se
         # ra -0,52. Dung. 1,08 la trung vi cua TRI TUYET DOI, -0,52 la trung vi CO
         # DAU. Ban truoc chi in mot cai va goi no la "the median PQC effect", tuc
         # nhan mo ho va phep tinh khong tai lap duoc tu bang. Nay in CA HAI.
         "\\newcommand{\\tgtMedSigned}{%+.2f}" % st.median([d for _, _, d in alld]),
         "\\newcommand{\\tgtMedAbs}{%.2f}" % st.median([abs(d) for _, _, d in alld]),
         # ⛔ PHEP THU MA CHINH BAI NAY DANG LE PHAI TU AP CHO MINH.
         # Doc ngoai y kien 3: "7 am / 1 khong / 2 duong" la tieu de cua muc T1, nhung
         # duoi gia thuyet dau ngau nhien thi ti le do KHONG khac ngau nhien:
         # nhi thuc hai phia, n=10, k=7 => p = 0,344. Bai di bat nguoi khac vi dien
         # giai chenh lech khong phan biet duoc voi nhieu, ma chinh no lai de mot ti le
         # khong phan biet duoc voi tung dong xu o ngay tieu de. Phai IN ra.
         "\\newcommand{\\tgtSignP}{%.3f}" % binom_two(neg, len(alld)),
         "\\newcommand{\\tgtSignN}{%d}" % len(alld)]
    for dp in sorted(deltas):
        M.append("\\newcommand{\\tgtPqcParams%s}{%d}"
                 % ("Small" if dp == min(deltas) else "Large", dp))
    # ⛔ HIEU giua hai so dem = so tham so cua vong rang buoc CO THAM SO. Toi da GO TAY
    # "72" vao hinh mach va vao §4.2 ("adds 72"), va cong xuat xu bat dung no. 72 khong
    # phai hang so: no la 152 - 80, tuc no doi neu bang cua bai dich duoc trich lai.
    # Moi so IN RA phai co mot cho o, ke ca so nam ben trong mot hinh ve tay.
    if len(deltas) >= 2:
        M.append("\\newcommand{\\tgtEntParams}{%d}" % (max(deltas) - min(deltas)))
    seen = {}
    for num, bb, d in alld:
        k = tbl[num] + bb.replace("50", "")
        seen[k] = seen.get(k, 0) + 1
        M.append("\\newcommand{\\tgtD%s%s}{%+.2f}" % (k, W[seen[k]], d))
    (ROOT / "results" / "tables").mkdir(parents=True, exist_ok=True)
    (ROOT / "results" / "tables" / "target_macros.tex").write_text(
        "\n".join(M) + "\n", encoding="utf-8")

    # ── bang T1: moi o cua bai dich, hieu KHI SO DUNG XUONG SONG ───────────
    # Bang nay la CHO NEO cua dong gop T1 trong phan mo dau. Cong check_logic_chain
    # doi moi \item o Contributions phai tro toi mot \ref{tab:} hoac mot macro; neu
    # khong co bang nay thi dong gop T1 lo lung, va do la loi da bat duoc 2/5 dong gop
    # o ban IoT-J.
    DS = {"III": "RSSCN7", "IV": "DeepSense 6G", "V": "GenSC-6G"}
    T = ["% Auto-generated by scripts/extract_target_tables.py -- KHONG sua tay",
         "\\begin{table}[t]", "\\centering",
         ("\\caption{The PQC effect in the target study, recomputed against the correct "
          "baseline. Each row is one (task, backbone) cell; $\\Delta$ is "
          "\\textsc{Quantum-KAN-}$X$ minus \\textsc{KAN-}$X$, the only difference that "
          "isolates the quantum module. All values are arithmetic on the study's own "
          "published tables; no re-execution is involved. The study compares against the "
          "bare backbone instead, which moves the KAN layer and the PQC together. "
          "\\textbf{Bold} marks the largest and the smallest cell: for the same module, "
          "the study's own numbers span %.2f\\,pp and disagree in sign. The last three "
          "rows are computed from the cells above so that every figure quoted in the "
          "text is derivable here: note that the signed and absolute medians differ in "
          "sign as well as magnitude, and that the sign split alone does not differ "
          "from chance.}"
          % (max(x for _, _, x in alld) - min(x for _, _, x in alld))),
         "\\label{tab:target}",
         "\\small",
         "\\begin{tabular}{@{}llr@{}}", "\\toprule",
         "Task & Backbone & $\\Delta$ (pp) \\\\", "\\midrule"]
    prev = None
    for num, bb, dd in alld:
        nm = DS[num] if num != prev else ""
        prev = num
        # Dam = CUC TRI cua cot, khong phai "gia tri tot nhat". Bang nay dang cho
        # thay cac o cua chinh bai dich TRAI DAU va trai nhau toi %.1f pp; danh dau
        # hai dau mut lam thay bien do do ngay lap tuc.
        lo, hi = min(x for _, _, x in alld), max(x for _, _, x in alld)
        cell = ("{\\boldmath$%+.2f$}" if dd in (lo, hi) else "$%+.2f$") % dd
        T.append("%s & %s & %s \\\\" % (nm, bb, cell))
    T += ["\\midrule",
          "\\multicolumn{2}{@{}l}{negative / zero / positive} & %d\\,/\\,%d\\,/\\,%d \\\\"
          % (neg, zer, pos),
          "\\multicolumn{2}{@{}l}{two-sided binomial $p$} & %.3f \\\\"
          % binom_two(neg, len(alld)),
          "\\multicolumn{2}{@{}l}{median of $\\Delta$ (signed)} & $%+.2f$ \\\\"
          % st.median([d for _, _, d in alld]),
          "\\multicolumn{2}{@{}l}{median of $|\\Delta|$} & %.2f \\\\"
          % st.median([abs(d) for _, _, d in alld]),
          "\\bottomrule", "\\end{tabular}", "\\end{table}"]
    (ROOT / "results" / "tables" / "tab_target.tex").write_text(
        "\n".join(T) + "\n", encoding="utf-8")
    print("  ✅ ghi results/tables/tab_target.tex (%d o)" % len(alld))
    bad = [m for m in M if m.startswith("\\newcommand") and
           any(c.isdigit() for c in m.split("}")[0])]
    print("\n  ✅ ghi results/tables/target_macros.tex  (%d macro)" % (len(M) - 2))
    if bad:
        print("  ⛔ %d ten macro CHUA CHU SO, LaTeX se vo preamble:" % len(bad))
        for b in bad[:5]:
            print("     %s" % b.split("}")[0] + "}")
        return 1
    print("     kiem ten: 0/%d macro chua chu so ✅" % (len(M) - 2))

    # ── ⭐ quy hieu ung ra SO ANH KIEM TRA ──────────────────────────────────
    # RSSCN7 co 2.800 anh; bai khai chia 80/20 nen tap kiem tra co 560 anh, tuc mot
    # anh doi nhan = 0,179 pp. Day la don vi TU NHIEN cua bai toan, va no lam ro cai
    # ma don vi phan tram che di. Kiem duoc: 4/6 gia tri cua Bang III roi dung vao
    # luoi 1/560 trong sai so 0,03 anh, nen cach quy nay khong phai suy dien.
    NTEST = 560
    b3 = {r["model"]: r["metrics"][0] for r in out["III"]["rows"]}
    print("\n" + "=" * 84)
    print("  ⭐ HIEU UNG QUY RA SO ANH (RSSCN7: %d anh kiem tra, 1 anh = %.3f pp)"
          % (NTEST, 100.0 / NTEST))
    print("=" * 84)
    imgs = {}
    for bb, kan, q in (("ResNet50", "KAN-ResNet50", "Quantum-KAN-ResNet50"),
                       ("SwinT", "KAN-SwinT", "Quantum-KAN-SwinT")):
        if kan in b3 and q in b3:
            n = (b3[q] - b3[kan]) * NTEST
            imgs[bb] = n
            print("     PQC tren %-10s %+6.2f pp  =  %+5.2f anh" % (bb, 100*(b3[q]-b3[kan]), n))
    M += ["\\newcommand{\\tgtNtest}{%d}" % NTEST,
          "\\newcommand{\\tgtOneImage}{%.3f}" % (100.0 / NTEST)]
    for bb, n in imgs.items():
        M.append("\\newcommand{\\tgtImg%s}{%.0f}" % (bb.replace("50", ""), abs(round(n))))
    (ROOT / "results" / "tables" / "target_macros.tex").write_text(
        "\n".join(M) + "\n", encoding="utf-8")

    # ── bang T1: moi o cua bai dich, hieu KHI SO DUNG XUONG SONG ───────────
    # Bang nay la CHO NEO cua dong gop T1 trong phan mo dau. Cong check_logic_chain
    # doi moi \item o Contributions phai tro toi mot \ref{tab:} hoac mot macro; neu
    # khong co bang nay thi dong gop T1 lo lung, va do la loi da bat duoc 2/5 dong gop
    # o ban IoT-J.
    DS = {"III": "RSSCN7", "IV": "DeepSense 6G", "V": "GenSC-6G"}
    T = ["% Auto-generated by scripts/extract_target_tables.py -- KHONG sua tay",
         "\\begin{table}[t]", "\\centering",
         ("\\caption{The PQC effect in the target study, recomputed against the correct "
          "baseline. Each row is one (task, backbone) cell; $\\Delta$ is "
          "\\textsc{Quantum-KAN-}$X$ minus \\textsc{KAN-}$X$, the only difference that "
          "isolates the quantum module. All values are arithmetic on the study's own "
          "published tables; no re-execution is involved. The study compares against the "
          "bare backbone instead, which moves the KAN layer and the PQC together. "
          "\\textbf{Bold} marks the largest and the smallest cell: for the same module, "
          "the study's own numbers span %.2f\\,pp and disagree in sign. The last three "
          "rows are computed from the cells above so that every figure quoted in the "
          "text is derivable here: note that the signed and absolute medians differ in "
          "sign as well as magnitude, and that the sign split alone does not differ "
          "from chance.}"
          % (max(x for _, _, x in alld) - min(x for _, _, x in alld))),
         "\\label{tab:target}",
         "\\small",
         "\\begin{tabular}{@{}llr@{}}", "\\toprule",
         "Task & Backbone & $\\Delta$ (pp) \\\\", "\\midrule"]
    prev = None
    for num, bb, dd in alld:
        nm = DS[num] if num != prev else ""
        prev = num
        # Dam = CUC TRI cua cot, khong phai "gia tri tot nhat". Bang nay dang cho
        # thay cac o cua chinh bai dich TRAI DAU va trai nhau toi %.1f pp; danh dau
        # hai dau mut lam thay bien do do ngay lap tuc.
        lo, hi = min(x for _, _, x in alld), max(x for _, _, x in alld)
        cell = ("{\\boldmath$%+.2f$}" if dd in (lo, hi) else "$%+.2f$") % dd
        T.append("%s & %s & %s \\\\" % (nm, bb, cell))
    T += ["\\midrule",
          "\\multicolumn{2}{@{}l}{negative / zero / positive} & %d\\,/\\,%d\\,/\\,%d \\\\"
          % (neg, zer, pos),
          "\\multicolumn{2}{@{}l}{two-sided binomial $p$} & %.3f \\\\"
          % binom_two(neg, len(alld)),
          "\\multicolumn{2}{@{}l}{median of $\\Delta$ (signed)} & $%+.2f$ \\\\"
          % st.median([d for _, _, d in alld]),
          "\\multicolumn{2}{@{}l}{median of $|\\Delta|$} & %.2f \\\\"
          % st.median([abs(d) for _, _, d in alld]),
          "\\bottomrule", "\\end{tabular}", "\\end{table}"]
    (ROOT / "results" / "tables" / "tab_target.tex").write_text(
        "\n".join(T) + "\n", encoding="utf-8")
    print("  ✅ ghi results/tables/tab_target.tex (%d o)" % len(alld))

    (ROOT / "results").mkdir(parents=True, exist_ok=True)
    (ROOT / "results" / "target_tables.json").write_text(
        json.dumps({"tables": out,
                    "pqc_param_deltas": {str(k): v for k, v in deltas.items()},
                    "pqc_acc_deltas_pp": [{"table": a, "backbone": b, "delta_pp": round(d, 2)}
                                          for a, b, d in alld],
                    "summary": {"n_cells": len(alld), "negative": neg,
                                "zero": zer, "positive": pos}},
                   indent=2, ensure_ascii=False), encoding="utf-8")
    print("\n  ✅ ghi results/target_tables.json — CHO O DUY NHAT cua moi so thuoc bai dich")
    return 1 if flags else 0


if __name__ == "__main__":
    sys.exit(main())
