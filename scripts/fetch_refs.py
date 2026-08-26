"""Tra cuu tham khao tu Crossref/arXiv va SINH refs.bib. Khong go tay mot ten nao.

⛔ VI SAO PHAI THE. Layer-2 da bat ba muc BIA trong bib do chinh toi soan tay:
  florez2025    tieu de hoan toan khac, va toi viet ten "Miguel" thay vi "Roberto"
  slattery2023  toi bia tac gia thu sau la "Sadiq, M."; that ra la "Wild, Stefan M."
  kancritique   toi de trong truong tac gia; that ra co 4 nguoi
Ba lan bia tren bay muc soan tay. Ti le do khong chap nhan duoc, va cach chua khong
phai "can than hon" ma la KHONG GO TAY NUA.

Cach lam: cho truoc TIEU DE (thu duy nhat toi go), tra Crossref, va lay NGUYEN VAN
sieu du lieu no tra ve. Neu tieu de tra ve khong khop du gan tieu de tim, muc do bi
BO chu khong doan. Muc nao khong co ban ghi Crossref thi tra arXiv.

Chay:  ./.venv/bin/python scripts/fetch_refs.py  ->  ghi paper/refs_auto.bib
"""
from __future__ import annotations
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parents[1].parent / "paper" / "refs_auto.bib"
UA = "paperlab/1.0 (mailto:haodp.sut@gmail.com)"

# (khoa bib, tieu de de tra). Tieu de la thu DUY NHAT go tay; moi truong khac lay tu
# ban ghi nha xuat ban.
WANTED = [
    # ── kien truc va xuong song ──────────────────────────────────────────
    ("resnet",        "Deep Residual Learning for Image Recognition", None),
    ("swin",          "Swin Transformer: Hierarchical Vision Transformer using Shifted Windows", None),
    ("imagenet",      "ImageNet Large Scale Visual Recognition Challenge", None),
    ("adam",          "Adam: A Method for Stochastic Optimization", None),
    ("batchnorm",     "Batch Normalization: Accelerating Deep Network Training by Reducing Internal Covariate Shift", None),
    # ── hoc may luong tu: nen tang ───────────────────────────────────────
    ("biamonte",      "Quantum machine learning", 2017),
    ("schuld2019",    "Quantum machine learning in feature Hilbert spaces", None),
    ("havlicek",      "Supervised learning with quantum-enhanced feature spaces", None),
    ("cerezo",        "Variational quantum algorithms", 2021),
    ("benedetti",     "Parameterized quantum circuits as machine learning models", None),
    ("preskill",      "Quantum Computing in the NISQ era and beyond", None),
    # ── kha nang huan luyen va gioi han ──────────────────────────────────
    ("mcclean",       "Barren plateaus in quantum neural network training landscapes", None),
    ("cerezocost",    "Cost function dependent barren plateaus in shallow parametrized quantum circuits", None),
    ("holmes",        "Connecting ansatz expressibility to gradient magnitudes and barren plateaus", None),
    ("schuldkill",    "Is quantum advantage the right goal for quantum machine learning?", None),
    # ── danh gia phe phan QML ────────────────────────────────────────────
    ("bowles",        "Better than classical? The subtle art of benchmarking quantum machine learning models", None),
    ("huang",         "Power of data in quantum machine learning", None),
    ("schreiber",     "Classical surrogates for quantum learning models", None),
    ("kubler",        "The Inductive Bias of Quantum Kernels", None),
    # ── Kolmogorov-Arnold ────────────────────────────────────────────────
    ("kanreview",     "A Comprehensive Survey on Kolmogorov Arnold Networks", None),
    ("kanpointnet",   "Kolmogorov-Arnold PointNet: Deep learning for prediction of fluid fields on irregular geometries", None),
    ("kanconv",       "Convolutional Kolmogorov-Arnold Networks", None),
    # ── phuong phap danh gia, tai lap, ngau nhien ────────────────────────
    ("bouthillier",   "Accounting for Variance in Machine Learning Benchmarks", None),
    ("picard",        "Torch.manual_seed(3407) is all you need", None),
    ("melis",         "On the State of the Art of Evaluation in Neural Language Models", None),
    ("lucic",         "Are GANs Created Equal? A Large-Scale Study", None),
    ("dodge",         "Show Your Work: Improved Reporting of Experimental Results", None),
    ("gundersen",     "State of the Art: Reproducibility in Artificial Intelligence", None),
    ("pineau",        "Improving Reproducibility in Machine Learning Research", None),
    ("sculley",       "Winner's Curse? On Pace, Progress, and Empirical Rigor", None),
    # ── thong ke ─────────────────────────────────────────────────────────
    ("holm",          "A Simple Sequentially Rejective Multiple Test Procedure", None),
    ("demsar",        "Statistical Comparisons of Classifiers over Multiple Data Sets", None),
    ("efron",         "Bootstrap Methods: Another Look at the Jackknife", None),
    ("benavoli",      "Time for a Change: a Tutorial for Comparing Multiple Classifiers Through Bayesian Analysis", None),
    # ── 6G / cam bien, cho phan boi canh ─────────────────────────────────
    ("deepsense",     "DeepSense 6G: A Large-Scale Real-World Multi-Modal Sensing and Communication Dataset", None),
]

# ⛔ NGUONG 0,55 QUA LONG: lan chay dau, `kanconv` khop CUNG MOT DOI voi `kanreview`
# o sim 0,67, tuc script DOAN thay vi bao khong tim thay. Do dung khiem khuyet L2-6a
# ma pipeline da ghi: "mot phep tra cuu khong dinh danh duoc phai NOI THE, khong duoc
# doan". Nay 0,75 va CHAN TRUNG DOI.
MIN_SIM = 0.75

# ⛔ VA 0,75 VAN CHUA DU. Hai muc lot qua o lan chay thu hai, ca hai deu la dang tinh vi
# hon: tieu de trung gan nhu hoan toan nhung LA BAI KHAC.
#   biamonte  tim "Quantum machine learning" (Biamonte, Nature 2017)
#             -> Crossref tra ve Usman, arXiv 2025. Tieu de y het, bai khac han.
#   cerezo    tra ve mot chuong sach 2025 KHONG CO TAC GIA NAO.
# Do tuong dong tieu de KHONG PHAI dinh danh. Hai rang buoc them:
#   1. muc khong co tac gia thi BO — mot bai bao khong the khong co tac gia
#   2. neu khai NAM thi nam tra ve phai nam trong +/- 1
def acceptable(it, year_hint):
    if not [a for a in it.get("author", []) if a.get("family")]:
        return False, "khong co tac gia"
    if year_hint:
        y = it.get("issued", {}).get("date-parts", [[None]])[0][0]
        if not y or abs(int(y) - year_hint) > 1:
            return False, "nam %s khac nam khai %d" % (y, year_hint)
    return True, ""


def norm(s):
    return set(re.findall(r"[a-z0-9]+", s.lower()))


def sim(a, b):
    A, B = norm(a), norm(b)
    return len(A & B) / max(1, len(A | B))


def crossref(title):
    q = urllib.parse.urlencode({"query.bibliographic": title, "rows": 3})
    req = urllib.request.Request("https://api.crossref.org/works?" + q,
                                 headers={"User-Agent": UA})
    try:
        d = json.loads(urllib.request.urlopen(req, timeout=25).read())
    except Exception:
        return None
    best, bs = None, 0.0
    for it in d.get("message", {}).get("items", []):
        t = (it.get("title") or [""])[0]
        s = sim(title, t)
        if s > bs:
            best, bs = it, s
    return (best, bs) if best else None


def bibentry(key, it):
    au = it.get("author", [])
    names = " and ".join("%s, %s" % (a.get("family", "?"), a.get("given", ""))
                         for a in au if a.get("family"))
    ty = it.get("type", "")
    kind = "inproceedings" if "proceedings" in ty else "article"
    F = [("author", names),
         ("title", "{%s}" % (it.get("title") or [""])[0]),
         ("booktitle" if kind == "inproceedings" else "journal",
          (it.get("container-title") or [""])[0]),
         ("volume", it.get("volume", "")),
         ("number", it.get("issue", "")),
         ("pages", it.get("page", "")),
         ("year", str(it.get("issued", {}).get("date-parts", [[""]])[0][0] or "")),
         ("doi", it.get("DOI", ""))]
    body = "".join("  %-10s = {%s},\n" % (k, v) for k, v in F if v)
    return "@%s{%s,\n%s}\n" % (kind, key, body.rstrip(",\n") + "\n")


def arxiv(title, year_hint=None):
    """Duong tra du phong: arXiv dang ky qua DataCite nen Crossref khong co."""
    q = urllib.parse.urlencode({"search_query": 'ti:"%s"' % title, "max_results": 1})
    try:
        raw = urllib.request.urlopen(
            urllib.request.Request("https://export.arxiv.org/api/query?" + q,
                                   headers={"User-Agent": UA}), timeout=25).read()
    except Exception:
        return None
    import xml.etree.ElementTree as ET
    ns = {"a": "http://www.w3.org/2005/Atom"}
    e = ET.fromstring(raw).find("a:entry", ns)
    if e is None:
        return None
    t2 = " ".join(e.find("a:title", ns).text.split())
    if sim(title, t2) < MIN_SIM:
        return None
    au = [a.find("a:name", ns).text for a in e.findall("a:author", ns)]
    if not au:
        return None
    aid = e.find("a:id", ns).text.rsplit("/", 1)[1].split("v")[0]
    yr = e.find("a:published", ns).text[:4]
    # ⛔ RANG BUOC NAM PHAI AP CHO CA HAI DUONG. Toi vua vao no cho duong Crossref roi
    # de duong arXiv trong, va `biamonte` lot qua dung cho do: tim Biamonte 2017 ma
    # nhan ve Usman 2025, tieu de y het. Vá mot duong ma de duong kia ho thi chua vá.
    if year_hint and abs(int(yr) - year_hint) > 1:
        return None
    return (t2, au, aid, yr)


def arxiv_bib(key, t2, au, aid, yr):
    names = " and ".join(
        ("%s, %s" % (n.rsplit(" ", 1)[1], n.rsplit(" ", 1)[0])) if " " in n else n
        for n in au[:8])
    if len(au) > 8:
        names += " and others"
    return ("@article{%s,\n  author     = {%s},\n  title      = {{%s}},\n"
            "  journal    = {arXiv:%s},\n  year       = {%s}\n}\n"
            % (key, names, t2, aid, yr))


def main():
    got, miss, seen = [], [], {}
    for entry in WANTED:
        key, title = entry[0], entry[1]
        yh = entry[2] if len(entry) > 2 else None
        r = crossref(title)
        time.sleep(0.35)                       # lich su voi API cong cong
        if r and r[1] >= MIN_SIM:
            it, s = r
            ok, why = acceptable(it, yh)
            if not ok:
                print("  ⛔ %-14s bo: %s" % (key, why))
                miss.append((key, title, s))
                continue
            doi = it.get("DOI", "")
            if doi in seen:                    # CHAN TRUNG: hai khoa cung mot DOI
                print("  ⛔ %-14s trung DOI voi %s -> bo" % (key, seen[doi]))
                miss.append((key, title, s))
                continue
            seen[doi] = key
            got.append(bibentry(key, it))
            print("  ✅ %-14s sim %.2f  %s" % (key, s, doi))
            continue
        a = arxiv(title, yh)
        time.sleep(0.35)
        if a:
            got.append(arxiv_bib(key, *a))
            print("  ✅ %-14s arXiv:%s" % (key, a[2]))
            continue
        miss.append((key, title, r[1] if r else 0.0))
        print("  ⛔ %-14s khong khop (sim %.2f)" % (key, r[1] if r else 0.0))

    hdr = ("%% Sinh tu dong boi scripts/fetch_refs.py — sieu du lieu lay NGUYEN VAN tu\n"
           "%% Crossref. Tieu de la thu DUY NHAT duoc go tay; moi truong khac do nha\n"
           "%% xuat ban dang ky. Xem docstring de biet vi sao khong con soan tay nua.\n\n")
    OUT.write_text(hdr + "\n".join(got), encoding="utf-8")
    print("\n  ghi %s: %d muc, %d khong tim duoc" % (OUT.name, len(got), len(miss)))
    for k, t, s in miss:
        print("     thieu: %-14s %s" % (k, t[:56]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
