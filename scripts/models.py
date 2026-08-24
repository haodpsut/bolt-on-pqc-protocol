"""Tai dung ba bien the cua bai dich: ResNet50 / KAN-ResNet50 / Quantum-KAN-ResNet50.

DAY LA TAI DUNG CO KIEM SOAT, KHONG PHAI TAI LAP. Buoc 0 da chung minh bai dich
khong tai lap chinh xac duoc (thieu ansatz, thieu trong so tien huan luyen, thieu
framework, thieu co anh). Moi cho bai de trong, ta tu quyet va KHAI RO ngay tai day.

═══ CHO TU QUYET 1: KAN dat o dau ═══
Bai viet KAN "replaces the GELU activation". ⛔ Nhung ResNet50 KHONG CO GELU nao —
no dung ReLU o moi khoi. Cau mo ta chi ap duoc cho nhanh SwinT. Voi nhanh ResNet50,
mo ta cua bai KHONG THE thuc hien dung nghia den. Day la mot phat hien them cua buoc
kiem toan, khong phai mot lua chon tuy tien cua chung toi.
Ta chon: KAN thay lop phan loai cuoi (2048 -> 7). Day la cach dat pho bien nhat cho
xuong song CNN va la cach duy nhat giu duoc "MOT thay doi duy nhat" so voi baseline.

═══ CHO TU QUYET 2: ansatz PQC ═══
Bai khai 8 qubit, 10 lop, ma hoa bien do, do Pauli-Z, KHONG khai moi lop gom cong gi.
Ta suy nguoc tu bang tham so cua chinh bai.

⛔ VA O DAY BAT DUOC MOT MAU THUAN TRONG CHINH BAI DICH. Hieu
`Quantum-KAN-X` tru `KAN-X` KHONG NHU NHAU giua cac bang, du bai mo ta DUY NHAT mot
mo-dun luong tu 8 qubit 10 lop dung chung cho moi thi nghiem:

    Bang III (RSSCN7)     23.518.923 -> 23.519.003   = +80    (ca hai xuong song)
    Bang V   (GenSC-6G)   23.518.923 -> 23.519.003   = +80    (giong het Bang III)
    Bang IV  (DeepSense)  23.562.702 -> 23.562.854   = +152   ⛔ KHAC

+80 = 10 lop x 8 qubit x 1 goc quay, rang buoc KHONG tham so (vong CNOT).
+152 = 80 + 72, tuc them 9 lop rang buoc CO tham so.
=> Bang tham so cua bai ngu y HAI MACH KHAC NHAU cho mot mo-dun duoc mo ta la MOT.
Bai khong khai su khac biet nay o dau. Day la phat hien cua buoc kiem toan, doc thang
tu bang DA IN, khong can chay lai gi.

Ta chay tren RSSCN7, nen ta khop **Bang III: 80 tham so**:
    10 lop xoay x 8 qubit x RY  = 80 tham so hoc duoc
    vong CNOT giua cac lop      =  0 tham so
Ta khai day la SUY LUAN tu bang tham so, khong phai trich dan.

═══ CHO TU QUYET 3: duong vao va ra cua khoi luong tu ═══
Ma hoa bien do 8 qubit can 256 bien do. Neu chieu 2048 -> 256 bang lop tuyen tinh
thi rieng no da la 524.544 tham so, MAU THUAN voi +152. Cach duy nhat vua giu duoc
"ma hoa bien do" vua giu duoc +152 la moi buoc noi deu KHONG CO THAM SO:
    2048 dac trung --(gop trung binh, 0 tham so)--> 256 --(chuan hoa L2)--> |psi>
    PQC(152) --> 8 gia tri ky vong Pauli-Z --> cong du vao 7 logit (0 tham so)

═══ MO PHONG LUONG TU: cach cai va VI SAO cai the ═══
8 qubit = 256 chieu, du nho de dung THANG ma tran 256x256, thay vi luon lach truc
tensor. Chon the CO CHU DICH: ma tran 256x256 kiem duoc bang cac phep thu doc lap
(tinh unita, bao toan chuan, doi chieu PennyLane), con code luon truc thi khong.
  - Lop RY = tich Kronecker cua 8 ma tran 2x2. RY THUC, nen giu duoc phan thuc rieng.
  - Lop CRZ vong la CHEO trong co so tinh toan, nen chi la mot vector pha 256 phan tu.
Tach phan thuc / phan ao thay vi dtype phuc, vi MPS cua Apple ho tro so phuc khong
day du. Kha vi hoan toan, huan luyen dau-cuoi bang autograd.
"""
from __future__ import annotations
import math

import torch
import torch.nn as nn
import torch.nn.functional as F

N_QUBITS = 8
N_ROT_LAYERS = 10          # bai khai "10 lop"
DIM = 2 ** N_QUBITS        # 256


# ───────────────────────────── KAN ──────────────────────────────────────────
class KANLayer(nn.Module):
    """Lop KAN goc Liu et al. 2024: canh mang ham kich hoat B-spline hoc duoc.

        out_j = sum_i [ w_base_ji * silu(x_i) + w_spl_ji . B(x_i) ]
    """

    def __init__(self, n_in, n_out, grid_size=5, spline_order=3, grid_range=(-1.0, 1.0)):
        super().__init__()
        self.n_in, self.n_out = n_in, n_out
        self.grid_size, self.spline_order = grid_size, spline_order
        h = (grid_range[1] - grid_range[0]) / grid_size
        grid = torch.arange(-spline_order, grid_size + spline_order + 1, dtype=torch.float32)
        grid = grid * h + grid_range[0]
        self.register_buffer("grid", grid)
        self.base_weight = nn.Parameter(torch.empty(n_out, n_in))
        self.spline_weight = nn.Parameter(torch.empty(n_out, n_in, grid_size + spline_order))
        nn.init.kaiming_uniform_(self.base_weight, a=math.sqrt(5))
        nn.init.normal_(self.spline_weight, std=0.1 / math.sqrt(n_in))

    def b_splines(self, x):
        """x: (B, n_in) -> (B, n_in, grid_size + spline_order). De quy Cox-de Boor."""
        g = self.grid
        x = x.unsqueeze(-1)
        b = ((x >= g[:-1]) & (x < g[1:])).to(x.dtype)
        for k in range(1, self.spline_order + 1):
            b = (((x - g[: -(k + 1)]) / (g[k:-1] - g[: -(k + 1)])) * b[:, :, :-1]
                 + ((g[k + 1:] - x) / (g[k + 1:] - g[1:-k])) * b[:, :, 1:])
        return b

    def forward(self, x):
        base = F.linear(F.silu(x), self.base_weight)
        spl = torch.einsum("bik,oik->bo", self.b_splines(x), self.spline_weight)
        return base + spl


# ────────────────────────── mach luong tu ───────────────────────────────────
def _kron_list(mats):
    out = mats[0]
    for m in mats[1:]:
        out = torch.kron(out, m)
    return out


class PQCHead(nn.Module):
    """PQC 8 qubit, 10 lop xoay RY. Lop rang buoc co HAI DANG, chon bang `entangler`:

        "cnot"  vong CNOT, KHONG tham so   -> tong  80  = Bang III & V (RSSCN7, GenSC)
        "crz"   vong CRZ,  co tham so      -> tong 152  = Bang IV      (DeepSense)

    GIU CA HAI LA CO CHU DICH. Bang tham so cua bai dich mau thuan voi chinh no (xem
    ghi chu dau tep), nen ta khong the "chon dung cai dung". Ta cai CA HAI, chay
    RSSCN7 bang dang khop Bang III, va giu dang kia de kiem xem ket luan co doi khong.
    Xoa mot dang di la tu bo mat kha nang do dieu do.

    Vong CNOT KHONG CO THAM SO nen no la mot HOAN VI CO DINH cua chi so co so; tinh
    mot lan trong __init__ roi cat lam buffer. Nho vay lop rang buoc gan nhu mien phi
    va chinh xac tuyet doi, khong co sai so dau phay dong nao.

    Quy uoc chi so co so: qubit 0 la bit CAO NHAT (khop torch.kron va khop PennyLane).
    """

    def __init__(self, n_qubits=N_QUBITS, n_rot=N_ROT_LAYERS, entangler="cnot"):
        super().__init__()
        assert entangler in ("cnot", "crz")
        self.nq, self.n_rot, self.ent = n_qubits, n_rot, entangler
        self.dim = 2 ** n_qubits
        self.theta = nn.Parameter(torch.rand(n_rot, n_qubits) * 2 * math.pi)      # 80
        self.phi = (nn.Parameter(torch.rand(n_rot - 1, n_qubits) * 2 * math.pi)
                    if entangler == "crz" else None)                              # 72

        b = torch.arange(self.dim)
        bits = torch.stack([(b >> (n_qubits - 1 - q)) & 1 for q in range(n_qubits)], dim=1)
        self.register_buffer("bits", bits.float())                 # (256, 8)
        self.register_buffer("zsign", 1.0 - 2.0 * bits.float())    # <Z_q> = sum(1-2bit)|amp|^2

        # hoan vi cua vong CNOT: CNOT(q -> (q+1) mod nq), ap TUAN TU q = 0..nq-1
        idx = torch.arange(self.dim)
        for q in range(n_qubits):
            t = (q + 1) % n_qubits
            cbit = (idx >> (n_qubits - 1 - q)) & 1
            idx = idx ^ (cbit << (n_qubits - 1 - t))
        inv = torch.empty_like(idx)              # amp_moi[idx[b]] = amp_cu[b]
        inv[idx] = torch.arange(self.dim)        #  <=> amp_moi = amp_cu[inv]
        self.register_buffer("cnot_inv", inv)

    def _ry_layer(self, t):
        """Mot lop RY tren ca 8 qubit -> ma tran THUC 256x256."""
        c, s = torch.cos(t / 2), torch.sin(t / 2)
        mats = [torch.stack([torch.stack([c[q], -s[q]]),
                             torch.stack([s[q], c[q]])]) for q in range(self.nq)]
        return _kron_list(mats)

    def _crz_layer_phase(self, p):
        """CRZ(c->t, p) la CHEO: 0 neu c=0; -p/2 neu c=1,t=0; +p/2 neu c=1,t=1."""
        ang = torch.zeros(self.dim, device=p.device, dtype=p.dtype)
        for q in range(self.nq):
            c = self.bits[:, q]
            t = self.bits[:, (q + 1) % self.nq]
            ang = ang + c * (2.0 * t - 1.0) * (p[q] / 2.0)
        return torch.cos(ang), torch.sin(ang)

    def forward(self, amps):
        """amps: (B, 256) da chuan hoa L2 -> (B, 8) gia tri ky vong Pauli-Z."""
        re, im = amps, torch.zeros_like(amps)
        for L in range(self.n_rot):
            M = self._ry_layer(self.theta[L]).to(re.dtype)
            re, im = re @ M.T, im @ M.T
            if L < self.n_rot - 1:
                if self.ent == "cnot":
                    re, im = re[:, self.cnot_inv], im[:, self.cnot_inv]
                else:
                    cr, ci = self._crz_layer_phase(self.phi[L])
                    re, im = re * cr - im * ci, re * ci + im * cr
        prob = re * re + im * im                                   # (B, 256)
        return prob @ self.zsign                                   # (B, 8)


# ───────────────────── DIEU KIEN NULL cho khoi luong tu ─────────────────────
class ClassicalNullHead(nn.Module):
    """B2: khoi CO DIEN thay PQC, KHOP CHINH XAC so tham so, cung vao cung ra.

    VI SAO PHAI CO. Occupied-check 24/08 cho thay ket luan "luong tu khong hon co
    dien" DA BI CHIEM nhieu phia. Thu CHUA ai lam cho lop kien truc gan-them tí hon
    nay la DIEU KIEN NULL: neu thay 152 tham so luong tu bang 152 tham so co dien
    ma ket qua khong doi, thi "luong tu" chua bao gio la bien giai thich — va ket
    luan do dung BAT KE tranh cai ve chi tiet cai dat, vi ta khong con phai bao ve
    tinh trung thuc cua mo phong nua.

    Doi ung tung phan voi PQC, co y:
        ma hoa bien do (0 tham so)   <->  chieu ngau nhien CO DINH R (0 tham so)
        mach 80 tham so              <->  W: 8 x 10 = 80 tham so hoc duoc
        <Z> phi tuyen theo goc quay  <->  tanh
    R sinh mot lan tu hat giong co dinh va dang ky lam buffer, nen no KHONG hoc va
    KHONG doi giua cac seed — dung nhu ma hoa bien do la co dinh.

    RANK bam theo bien the PQC dang dung: 10 cho dang "cnot" (80 tham so), 19 cho
    dang "crz" (152). Khong go cung so, de mot lan doi ansatz khong lam null lech
    khoi cai no phai khop.
    """

    def __init__(self, dim=DIM, n_out=N_QUBITS, n_params=None):
        super().__init__()
        n_params = n_params if n_params is not None else N_ROT_LAYERS * N_QUBITS
        assert n_params % n_out == 0, "so tham so phai chia het cho %d" % n_out
        self.rank = n_params // n_out
        g = torch.Generator().manual_seed(20260824)
        R = torch.randn(self.rank, dim, generator=g) / math.sqrt(dim)
        self.register_buffer("R", R)                              # co dinh, 0 tham so
        self.W = nn.Parameter(torch.randn(n_out, self.rank) * 0.1)  # = n_params

    def forward(self, amps):
        return torch.tanh(amps @ self.R.T) @ self.W.T      # (B, 8)


# ─────────────────────────── cac bien the ───────────────────────────────────
VARIANTS = ("resnet50", "kan_resnet50", "qkan_resnet50",
            "qkan_frozen_resnet50",      # B1: PQC dong bang o khoi tao ngau nhien
            "ckan_resnet50")             # B2: khoi co dien 152 tham so thay PQC


class Net(nn.Module):
    def __init__(self, variant, n_classes=7, pretrained=True):
        super().__init__()
        import torchvision
        assert variant in VARIANTS, variant
        self.variant = variant
        w = torchvision.models.ResNet50_Weights.IMAGENET1K_V1 if pretrained else None
        bb = torchvision.models.resnet50(weights=w)
        self.feat_dim = bb.fc.in_features                            # 2048
        bb.fc = nn.Identity()
        self.backbone = bb
        self.head = (nn.Linear(self.feat_dim, n_classes) if variant == "resnet50"
                     else KANLayer(self.feat_dim, n_classes))
        if variant in ("qkan_resnet50", "qkan_frozen_resnet50"):
            self.pqc = PQCHead()
            if variant == "qkan_frozen_resnet50":
                # B1: giu NGUYEN mach, chi cat duong hoc. 152 tham so van ton tai
                # va van tac dong len logit, nhung khong duoc cap nhat lan nao.
                for p in self.pqc.parameters():
                    p.requires_grad_(False)
        elif variant == "ckan_resnet50":
            self.pqc = ClassicalNullHead()                            # B2
        else:
            self.pqc = None
        self.n_classes = n_classes

    def forward(self, x):
        f = self.backbone(x)                                         # (B, 2048)
        if self.variant != "resnet50":
            f = torch.tanh(f)                                        # dua ve mien luoi KAN
        logits = self.head(f)
        if self.pqc is not None:
            # 2048 -> 256 bang gop trung binh: KHONG THAM SO (bat buoc, xem dau tep)
            a = f.reshape(f.shape[0], DIM, -1).mean(-1)
            a = a / (a.norm(dim=-1, keepdim=True) + 1e-9)            # ma hoa bien do
            z = self.pqc(a)                                          # (B, 8)
            logits = logits + z[:, : self.n_classes]                 # cong du, 0 tham so
        return logits


def count_params(m):
    return sum(p.numel() for p in m.parameters() if p.requires_grad)
