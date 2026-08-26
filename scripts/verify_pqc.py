"""CONG: mo phong luong tu cua ta co DUNG khong — doi chieu CAI DAT DOC LAP.

VI SAO CONG NAY TON TAI. Luat da ghi: kiem noi bo chi chung minh NHAT QUAN, khong
chung minh DUNG. Neu mach cua ta sai thi moi con so cua bai kiem toan sai theo, va
khong cong noi bo nao keu — ket qua van "on dinh", van "tai lap duoc", chi la sai.
Voi mot bai di kiem toan nguoi khac ve tinh chat chat che, day la cho khong duoc ho.

BON PHEP THU, tang dan do manh:
  1. tinh unita      U^dag U = I           (tinh chat toan hoc, khong can thu vien)
  2. bao toan chuan  ||psi_out|| = 1
  3. ca bang tay     mach mot qubit, mot cong, so voi cong thuc dong kin
  4. ⭐ PennyLane    CAI DAT DOC LAP, cung tham so, so tung gia tri ky vong

Phep 4 la phep quyet dinh. Ba phep dau ta tu viet nen chung chia chung moi gia dinh
sai neu co. PennyLane do nguoi khac viet, dung quy uoc rieng, nen no bat duoc ca loi
QUY UOC (thu tu qubit, dau goc quay) ma ba phep dau mu hoan toan.
"""
from __future__ import annotations
import math
import sys
from pathlib import Path

import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from models import DIM, N_QUBITS, N_ROT_LAYERS, PQCHead, count_params   # noqa: E402

TOL = 1e-5
# Bang III & V cua bai dich ngu y 80 tham so, Bang IV ngu y 152. Mau thuan la CUA HO;
# ta cai ca hai va kiem ca hai. RSSCN7 dung dang "cnot" (80).
EXPECT = {"cnot": 80, "crz": 152}


def build_unitary(pqc):
    """Dung U bang cach cho TOAN BO co so tinh toan chay qua mach."""
    eye = torch.eye(DIM)
    re, im = eye.clone(), torch.zeros_like(eye)
    for L in range(pqc.n_rot):
        M = pqc._ry_layer(pqc.theta[L])
        re, im = re @ M.T, im @ M.T
        if L < pqc.n_rot - 1:
            if pqc.ent == "cnot":
                re, im = re[:, pqc.cnot_inv], im[:, pqc.cnot_inv]
            else:
                cr, ci = pqc._crz_layer_phase(pqc.phi[L])
                re, im = re * cr - im * ci, re * ci + im * cr
    return torch.complex(re, im).T          # cot j = anh cua vector co so j


def check_one(ent, fails):
    torch.manual_seed(0)
    pqc = PQCHead(entangler=ent)
    print("\n" + "-" * 78)
    print("  ANSATZ \"%s\"  (bai dich ngu y %d tham so)" % (ent, EXPECT[ent]))
    print("-" * 78)

    n = count_params(pqc)
    ok = n == EXPECT[ent]
    print("  [0] so tham so           %d   %s" % (n, "✅" if ok else "⛔"))
    if not ok:
        fails.append("%s: so tham so %d != %d" % (ent, n, EXPECT[ent]))
    return pqc


def main():
    fails = []
    print("=" * 78)
    print("  CONG: mo phong PQC 8 qubit, doi chieu cai dat doc lap")
    print("=" * 78)
    pqc = check_one("cnot", fails)
    check_one("crz", fails)
    print("\n" + "-" * 78)
    print("  BA PHEP THU SAU chay tren ansatz \"cnot\" (dang dung cho RSSCN7)")
    print("-" * 78)

    U = build_unitary(pqc)
    err = (U.conj().T @ U - torch.eye(DIM, dtype=U.dtype)).abs().max().item()
    print("  [1] tinh unita           ||U^dag U - I||_max = %.2e  %s"
          % (err, "✅" if err < TOL else "⛔"))
    if err >= TOL:
        fails.append("khong unita: %.2e" % err)

    amps = torch.randn(16, DIM)
    amps = amps / amps.norm(dim=-1, keepdim=True)
    re, im = amps, torch.zeros_like(amps)
    for L in range(pqc.n_rot):
        M = pqc._ry_layer(pqc.theta[L])
        re, im = re @ M.T, im @ M.T
        if L < pqc.n_rot - 1:
            re, im = re[:, pqc.cnot_inv], im[:, pqc.cnot_inv]
    nrm = (re * re + im * im).sum(-1)
    e2 = (nrm - 1).abs().max().item()
    print("  [2] bao toan chuan       max|  ||psi||^2 - 1  | = %.2e  %s"
          % (e2, "✅" if e2 < TOL else "⛔"))
    if e2 >= TOL:
        fails.append("khong bao toan chuan: %.2e" % e2)

    # [3] mot qubit, mot cong RY(t) len |0>: <Z> = cos(t), tinh dong kin
    small = PQCHead(n_qubits=1, n_rot=1, entangler="cnot")
    t = 0.7
    with torch.no_grad():
        small.theta.fill_(t)
    a = torch.tensor([[1.0, 0.0]])
    got = small(a)[0, 0].item()
    want = math.cos(t)
    e3 = abs(got - want)
    print("  [3] ca dong kin RY(0,7)  <Z> = %.6f, cong thuc cos(t) = %.6f  %s"
          % (got, want, "✅" if e3 < TOL else "⛔"))
    if e3 >= TOL:
        fails.append("ca dong kin lech %.2e" % e3)

    # [4] ⭐ PennyLane, cai dat DOC LAP
    print("\n  [4] doi chieu PennyLane (cai dat DOC LAP)")
    try:
        import pennylane as qml
    except ImportError:
        print("      ⛔ CHUA CAI pennylane -> phep thu QUYET DINH chua chay.")
        print("         cai: ./.venv/bin/pip install pennylane")
        fails.append("PennyLane chua cai, phep thu quyet dinh chua chay")
        qml = None

    if qml is not None:
        th = pqc.theta.detach().numpy()
        dev = qml.device("default.qubit", wires=N_QUBITS)

        @qml.qnode(dev)
        def circ(vec):
            qml.StatePrep(vec, wires=range(N_QUBITS))
            for L in range(N_ROT_LAYERS):
                for q in range(N_QUBITS):
                    qml.RY(th[L, q], wires=q)
                if L < N_ROT_LAYERS - 1:
                    for q in range(N_QUBITS):
                        qml.CNOT(wires=[q, (q + 1) % N_QUBITS])
            return [qml.expval(qml.PauliZ(q)) for q in range(N_QUBITS)]

        torch.manual_seed(1)
        x = torch.randn(4, DIM)
        x = x / x.norm(dim=-1, keepdim=True)
        mine = pqc(x).detach()
        worst, wi = 0.0, -1
        for i in range(x.shape[0]):
            ref = torch.tensor([float(v) for v in circ(x[i].numpy())])
            d = (mine[i] - ref).abs().max().item()
            if d > worst:
                worst, wi = d, i
            print("      mau %d  lech max = %.2e" % (i, d))
        print("      => lech lon nhat %.2e (mau %d)  %s"
              % (worst, wi, "✅" if worst < 1e-4 else "⛔"))
        if worst >= 1e-4:
            fails.append("lech PennyLane %.2e" % worst)
            print("      mine:", [round(v, 6) for v in mine[wi].tolist()])
            print("      qml :", [round(float(v), 6) for v in circ(x[wi].numpy())])

    # ── sinh macro NGAY TAI DAY, khong de mot lenh shell ngoai lam viec do ──
    # Phep thu null 25/08 bat duoc: verify_macros.tex la hien vat DUY NHAT khong do
    # mot script nao sinh ra; toi go mot lenh tai cho de viet no. Sinh lai lan sau ra
    # dong chu thich khac, nen tep lech md5 du GIA TRI khong doi. Mot hien vat khong
    # co script sinh ra thi khong tai lap duoc, du noi dung no dung.
    #
    # ⚠ Va gia tri nay KHONG on dinh o chu so cuoi: no la ket qua so sanh dau phay
    # dong o thang 1e-7, thu tu rut gon cua BLAS doi giua cac lan chay. Nen ta in mot
    # CAN TREN lam tron len, khong in gia tri tho.
    ub = 10 ** math.ceil(math.log10(worst)) if worst > 0 else 1e-9
    (ROOT / "results" / "tables").mkdir(parents=True, exist_ok=True)
    (ROOT / "results" / "tables" / "verify_macros.tex").write_text(
        "%% Auto-generated by scripts/verify_pqc.py -- KHONG sua tay\n"
        "%% Can TREN lam tron len, vi chu so cuoi cua phep so o thang 1e-7 khong on dinh.\n"
        "\\newcommand{\\pennylaneDev}{10^{%d}}\n" % round(math.log10(ub)),
        encoding="utf-8")
    print("     -> ghi results/tables/verify_macros.tex, can tren 10^%d"
          % round(math.log10(ub)))

    print("\n  => %s" % ("FAIL: " + "; ".join(fails) if fails else "PASS, ca bon phep thu"))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
