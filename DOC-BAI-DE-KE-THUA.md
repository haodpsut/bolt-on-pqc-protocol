# ĐỌC BÀI ĐỂ KẾ THỪA — năm ô, điền 23/08/2026

**Bài đích**: *Quantum Fusion Learning for 6G Networks with Kolmogorov-Arnold Networks*
Paracha, Khalid, Rizvi, **Trung Q. Duong**, **Moe Z. Win**, **Hyundong Shin**
**IEEE TNSE 2026**, DOI `10.1109/TNSE.2026.3725065`, 17 trang. Bản PDF: `target-paper-TNSE-2026.pdf`

> Đây là lần đầu pipeline chạy đúng bước 0 từ dòng đầu. Trước nay bốn tệp bước 0 chưa để lại dấu
> vết trong thư mục bài nào.

---

## Ô 1. Tuyên bố chính, một câu có số

Kiến trúc lai lượng tử-cổ điển (PQC 8 qubit, 10 lớp, gắn sau ResNet50 hoặc SwinT, cộng lớp KAN)
cho hiệu năng **cạnh tranh** trên ba nhiệm vụ 6G, và ở nhiệm vụ phân loại ảnh vệ tinh RSSCN7 bản
Quantum-KAN-SwinT đạt **86,96%**, cao nhất, *"demonstrating the advantage of quantum-enhanced
feature modeling."*

## Ô 2. Bảng/hình nào chống đỡ

Bảng kết quả ba nhiệm vụ. Con số then chốt, nhiệm vụ RSSCN7:

| mô hình | test acc |
|---|---|
| ResNet50 | 84,46% |
| KAN-ResNet50 | **84,82%** |
| Quantum-KAN-ResNet50 | **84,64%** ← thêm lượng tử thì TỆ ĐI 0,18 pp |
| Quantum-KAN-SwinT | **86,96%** ← chỗ duy nhất lượng tử thắng |

Nhiệm vụ ISAC (DeepSense 6G): bài tự viết Quantum-KAN-ResNet50 *"its overall performance slightly
**decreases**"*, và Quantum-KAN-SwinT *"closely follows"* chứ không dẫn.

## Ô 3. ⭐ Con số đó sẽ ĐỔI nếu điều gì khác đi

### (0) Phát hiện nặng nhất: hiệu ứng thật của PQC nằm ngay trong bảng của bài, và nó ÂM

Phép so duy nhất cô lập được PQC là `Quantum-KAN-X` với `KAN-X` **cùng xương sống**. Tính từ
Bảng III và Bảng IV của chính bài:

| ô | KAN | Q-KAN | hiệu (pp) |
|---|---|---|---|
| DeepSense SC-6 ResNet | 43,17 | 42,08 | **−1,09** |
| DeepSense SC-6 SwinT | 43,17 | 43,17 | 0,00 |
| DeepSense SC-8 ResNet | 56,31 | 55,45 | **−0,86** |
| DeepSense SC-8 SwinT | 59,78 | 58,04 | **−1,74** |
| DeepSense SC-9 ResNet | 52,43 | 48,74 | **−3,69** |
| DeepSense SC-9 SwinT | 51,09 | 51,01 | **−0,08** |
| RSSCN7 ResNet | 84,82 | 84,64 | **−0,18** |
| RSSCN7 SwinT | 85,89 | 86,96 | **+1,07** |

⇒ **PQC tốt lên 1 ô, tệ đi 6 ô, hoà 1 ô.**

Câu tổng kết của bài: *"the incorporation of PQC modules **further boosts accuracy** by capturing
higher-order feature dependencies that are difficult to model using purely classical
architectures."*

**Lỗi là ở SUY LUẬN, không ở số.** Bài so PQC với `ResNet50` trần (84,64 > 84,46 nên "cải thiện")
thay vì với `KAN-ResNet50` (84,82), là mô hình chỉ khác đúng một thứ. **Chuỗi ablation bị đứt**,
nên hiệu ứng bị gán nhầm cho PQC. Đây đúng lỗi mà bản sửa IoT-J tự rút về mình: trích một phần ba
thuận lợi rồi gọi là đóng góp kiến trúc.

### (1) PQC là 152 tham số trên 23,5 triệu

| mô hình | tham số | PQC thêm |
|---|---|---|
| KAN-ResNet50 | 23.562.702 | |
| Quantum-KAN-ResNet50 | 23.562.854 | **+152** |
| KAN-SwinT | 38.614.722 | |
| Quantum-KAN-SwinT | 38.614.874 | **+152** |

**0,00065% mô hình.** Đúng câu PB2 dùng để giết TDSC của Hảo, ở dạng cực đoan hơn.

### (2) SC-6: ba kiến trúc SwinT cho kết quả GIỐNG HỆT tới bốn chữ số

`0,4317 / 0,7760 / 0,8798` cho cả SwinT, KAN-SwinT và Quantum-KAN-SwinT. Thêm KAN: không đổi gì.
Thêm PQC: không đổi gì. ⇒ **cơ chế không kích hoạt**, xem [[feedback-co-che-khong-kich-hoat]].

### (3) Một seed duy nhất

Đếm trên toàn văn 15.050 từ: **0** "standard deviation" · **0** dấu `±` · **0** khoảng tin cậy ·
**0** "averaged over" hay chạy lặp · **3** lần "seed", đều là *"a **fixed** random seed"*.

Chênh lệch được diễn giải: **0,18 đến 1,07 pp**. Bài IoT-J của chính Hảo đo độ lệch chuẩn giữa
seed là **5,61 và 14,21 pp** ở bối cảnh tương tự. Nếu cùng bậc thì **toàn bộ thứ tự nằm trong nhiễu**.

### (4) Learning rate dùng chung, và được GỌI LÀ công bằng

Nguyên văn: *"All models are trained for 50 epochs using Adam with an initial learning rate of
$10^{-3}$ **under identical optimization settings to ensure fair comparison**."* Đúng nhiễu mà
IoT-J tốn 340 run để chứng minh là ngược lại.

### (5) Đặc tả TỐT hơn trung bình, nhưng sáu chỗ quyết định vẫn thiếu

⚠ Lần kiểm đầu tôi dọn văn bản bằng biểu thức tham lam và **ăn mất 7.294/15.050 từ**, nên báo
thiếu hàng loạt thứ bài có thật. Bảng dưới là kết quả **sau khi làm lại trên bản gốc**. Ghi lại
sai sót này vì nó đúng lớp lỗi pipeline vẫn đi bắt: kiểm trên dữ liệu đã bị cắt thì cho kết luận
sai theo hướng có lợi cho người kiểm.

**Bài CÓ nêu** (mức trên trung bình cho một Transactions):

| | |
|---|---|
| qubit · lớp PQC | 8 · 10 |
| mã hoá · phép đo | biên độ · giá trị kỳ vọng, cơ sở Pauli-Z |
| epoch · optimizer · lr | 50 · Adam · $10^{-3}$ |
| batch size | **32** |
| lịch giảm lr | **ReduceLROnPlateau**, hệ số 0,1, kiên nhẫn 5 epoch |
| vị trí lớp KAN | thay toàn bộ hàm kích hoạt GELU |
| chia dữ liệu | 80/20, seed cố định |

**Bài KHÔNG nêu**, và đây là chỗ chặn:

| thiếu | hậu quả |
|---|---|
| **trọng số tiền huấn luyện** | chỗ duy nhất nhắc "pretrained" là nói về công trình khác. ResNet50 có ImageNet hay không đổi accuracy **hàng chục điểm** |
| **ansatz cụ thể** | biết 8 qubit 10 lớp, **không biết mỗi lớp gồm cổng gì theo thứ tự nào** |
| trình mô phỏng lượng tử | 0 lần nhắc PennyLane/Qiskit/TorchQuantum/statevector |
| framework + phiên bản | 0 lần nhắc PyTorch/TensorFlow |
| cỡ ảnh đầu vào | 0 |
| mã nguồn | 0 |

⇒ **Bài đáng tin về mặt trung thực, nhưng KHÔNG cài lại đúng như khẳng định được.** Hai chỗ chặn
cứng: ansatz quyết định mạch lượng tử **là gì**, tiền huấn luyện quyết định **điểm xuất phát** của
mọi con số. Thứ làm được là **tái dựng có kiểm soát**, nêu rõ mọi lựa chọn ta phải tự quyết ở chỗ
bài để trống.

## Ô 4. Đo cái nghi nhất tốn bao nhiêu

**Điểm mấu chốt: phát hiện trung tâm KHÔNG cần chạy lại gì.** Bảng III và IV của chính bài đã đủ
để chứng minh PQC âm ở 6/8 ô. Cái cần đo là **liệu bất kỳ chênh lệch nào trong đó có phân biệt
được với nhiễu hay không** — và đó là thứ bài không thể trả lời vì chỉ có một seed.

| # | phép đo | quy mô | vì sao |
|---|---|---|---|
| **A** | **độ lệch chuẩn giữa seed** trên RSSCN7: 3 biến thể ResNet × 10 seed | 30 run | Nếu sd cùng bậc với 0,18–1,07 pp thì **toàn bộ thứ tự trong bài nằm trong nhiễu**. Đây là phép đo quyết định. |
| **B** | **null**: thay PQC bằng đầu cổ điển **cùng 152 tham số** × 10 seed | 10 run | Nếu null cho kết quả ngang thì PQC không đóng góp gì ngoài việc thêm 152 tham số. |
| **C** | quét lr 6 điểm × 3 biến thể × 10 seed | 180 run | Kiểm tuyên bố "identical settings ⇒ fair". Chỉ chạy nếu A và B chưa dứt điểm. |

**Chi phí, và một ràng buộc thật.** RSSCN7 có ~2.800 ảnh, ResNet50, 50 epoch. Trên CPU Mac, một
run cỡ **2 giờ** ⇒ 30 run là **~60 giờ**, quá chậm. Ba đường xử lý, phải chọn trước khi bắt đầu:

1. Dùng **GPU** (VPS sol1). Lưu ý sổ ghi GPU vô dụng cho tải KAN/MLP nhỏ, nhưng ResNet50 thì
   **ngược lại**, GPU sẽ ăn đứt. Cần kiểm lại VPS có GPU dùng được không.
2. Đổi sang **xương sống nhỏ hơn** (ResNet18) và khai rõ là **không tái lập bài gốc mà là tái
   dựng có kiểm soát** — hợp lý vì bài gốc vốn đã không tái lập được (xem ô 3 mục 5).
3. Chạy phép đo A trên **DeepSense SC-6** (915 mẫu) trước, rẻ hơn nhiều, và đó cũng đúng ô mà ba
   kiến trúc cho kết quả **giống hệt** — chỗ đáng ngờ nhất.

⇒ **Đề nghị: bắt đầu bằng đường 3.** Rẻ nhất, và nhắm thẳng vào bất thường rõ nhất. Nếu SC-6 cho
sd lớn thì luận điểm đã đứng, chưa cần đụng RSSCN7.

## Ô 5. Tác giả tự khai hạn chế gì, hoãn gì

Abstract dùng **"competitive"**, không dùng "outperforms". Bài **tự báo cáo** hai chỗ PQC thua và
không giấu. In đủ số để người đọc kỹ tự tính ra hiệu ứng âm ở 6/8 ô.

⇒ **Đây KHÔNG phải bài thổi phồng.** Nó là bài báo cáo trung thực dưới một **giao thức đánh giá
yếu**, cộng **một câu tổng kết không theo dữ liệu của chính nó**. Điều này đổi hẳn cách viết bài
kiểm toán: **đánh giao thức, không đánh người**, và trích chính bảng của họ làm bằng chứng.

---

# KẾT LUẬN BƯỚC 0 — hướng đi, và ba việc phải chốt trước

## Bài viết được, và nó KHÔNG phụ thuộc việc tái lập chính xác bài gốc

Vì bài gốc không tái lập chính xác được, đóng góp không thể là *"chạy lại, ra khác"* (sẽ thành cãi
nhau về chi tiết cài đặt). Nó chuyển thành câu hỏi về **giao thức**:

> Kiến trúc lai lượng tử-cổ điển đang được đánh giá bằng giao thức nào, và dưới một giao thức nêu
> đủ seed, dò siêu tham số **từng nhánh**, và ablation **đúng chuỗi**, thì mô-đun lượng tử
> **152 tham số trên 23,5 triệu** còn đóng góp gì?

Ba lý do hướng này có cửa, khác hẳn bốn hướng "cơ chế mới" đã chết 4/4:

1. **Bằng chứng trung tâm nằm trong bảng của chính bài đích**, không cần chạy lại gì để nêu.
2. **Dụng cụ đã có sẵn**: quét lr, giao thức lồng nhau, ghép cặp seed, kiểm dấu mức ô. Vừa dùng
   xong trên IoT-J.
3. **Tư cách hiếm**: Hảo đã áp đúng giao thức đó lên bài của chính mình trước và tự rút ba tuyên
   bố. Câu đó viết được vào bài và nó đổi hoàn toàn giọng.

## ⛔ BA VIỆC PHẢI CHỐT TRƯỚC KHI CHẠY DÒNG MÃ NÀO

1. **Ranh giới với `TCCN-TP-26-1197`** — ĐÃ ĐỌC BẢN NỘP, ranh giới viết ra được và sạch:

   | | TCCN đang chờ | bài mới |
   |---|---|---|
   | **đối tượng** | **KAN so với MLP**: một họ xấp xỉ hàm này so với họ kia | **mô-đun PQC gắn thêm** vào xương sống cổ điển lớn |
   | **câu hỏi** | KAN có bằng/hơn MLP ở cùng ngân sách tham số không, và cạnh KAN có diễn giải được không | một khối **152 tham số trên 23,5 triệu** có được quy công cho một hiệu ứng nào không |
   | **dữ liệu** | tín hiệu không dây: mô hình hoá PA, ước lượng kênh OFDM, AMC trên RML2016.10a | ảnh và cảm biến 6G: RSSCN7, DeepSense 6G, GenSC-6G |
   | **cái bị kiểm** | tuyên bố *hiệu quả tham số* và *khả diễn giải* | **tính toàn vẹn của chuỗi ablation** và **cỡ hiệu ứng so với nhiễu** |
   | **kết luận** | phụ thuộc chế độ; KAN thắng ở vài ô, thua CNN nhỏ ở phân loại | (chưa có) |

   Hai bài dùng chung **kỷ luật** (khớp tham số, nhiều seed) nhưng hỏi **hai câu khác nhau**, trên
   **hai loại dữ liệu khác nhau**, về **hai đối tượng khác nhau**. Giống ranh giới CV-QKD / DV-QKD
   đã cứu bài QKD: kiểm được trong vài phút, không phải câu chữ.

   ⚠ Vẫn cần Hảo xác nhận, và **phải khai trong cover letter** như bài QKD đã khai.
2. **Giọng bài**: bài đích có ba Fellow IEEE (Duong, Win, Shin). Đánh giao thức, không đánh người,
   và **khai rằng chúng tôi tìm ra lỗi này ở bài của chính mình trước**.
3. **Venue Elsevier Q1, không gold OA** — CHƯA XÁC MINH ĐƯỢC, và tôi ghi rõ thay vì đoán.
   ScienceDirect chặn truy cập tự động (HTTP 403), nên **không tra được scope và APC từ máy này**.

   Điều tôi tin chắc: phần lớn tạp chí lâu năm của Elsevier là **hybrid**, tức APC chỉ phát sinh
   nếu **tự chọn** open access. Ràng buộc "không gold OA" vì thế **dễ thoả ở Elsevier hơn ở IEEE**.
   Rủi ro thật không phải phí, mà là **scope** — đúng thứ đã giết hai lần trong tháng này.

   Ứng viên, xếp theo mức hợp với **dạng bài** (kiểm toán giao thức) chứ không theo chủ đề:

   | venue | vì sao |
   |---|---|
   | **Information Fusion** | bài đích tên là *Quantum **Fusion** Learning*; tạp chí có đăng bài phê bình và benchmark |
   | **Future Generation Computer Systems** | phạm vi rộng, có mảng quantum computing và hệ thống ML |
   | **Computer Networks** | hợp nếu đóng khung theo ba nhiệm vụ 6G |
   | **Neurocomputing** | có đăng bài phân tích và so sánh phương pháp |

   **Ba việc phải làm, chưa cái nào xong:**
   - **§8c** mở trang tạp chí, đọc cột mô hình OA và APC. Không đoán theo tên.
   - **PL1** đối chiếu danh mục NAFOSTED.
   - **§8b** tìm tiền lệ **CÙNG DẠNG BÀI**: bài kiểm toán, kết quả âm, hoặc bài về giao thức
     đánh giá. ⚠ Bài học TAES: khớp dương tính theo chủ đề trả lời *"venue này có đăng lĩnh vực
     này không"*, **không** trả lời *"venue này có coi dạng bài của tôi là bài của họ không"*.
     Bốn tiền lệ TAES đều là bài vệ tinh, còn bài nộp là bài QKD dùng vệ tinh làm đầu vào.

## Bước kế tiếp nếu ba việc trên thông

Chạy phép đo **A** của ô 4 trên **DeepSense SC-6** trước: rẻ nhất, và nhắm thẳng vào ô mà ba kiến
trúc cho kết quả **giống hệt tới bốn chữ số**. Nếu sd giữa seed lớn thì luận điểm đã đứng, chưa
cần đụng RSSCN7.


---

## §8c ĐÃ CHẠY (24/08) — ràng buộc "không gold OA" THOẢ, nhưng §8b lòi ra rủi ro thật

Tra được qua tìm kiếm (ScienceDirect chặn mở thẳng, HTTP 403).

| tạp chí | mô hình | nộp đường thường | APC nếu tự chọn OA |
|---|---|---|---|
| Information Fusion | **hybrid** | **miễn phí** | 4.130 USD |
| Computer Networks | **hybrid** | **miễn phí** | không tra được số |
| Future Generation Computer Systems | **hybrid** | **miễn phí** | theo APC |
| Neurocomputing | **hybrid** | **miễn phí** | 2.930 USD |

⇒ **Cả bốn đều hybrid**: chọn subscription thì **không mất đồng nào**. Ràng buộc "đặc biệt không
được gold OA" **dễ thoả ở Elsevier hơn ở IEEE**, nơi Access và Open Journal là bẫy. Phí chỉ phát
sinh nếu **tự bấm** chọn OA lúc nộp. **Đừng bấm.**

### ⚠ Nhưng §8b trả về đúng cái bẫy TAES, lần này ngược chiều

Tìm tiền lệ ở Information Fusion thì ra **hai bài, đều là bài chủ đề khớp**:

- **QNMF** (2023): mạng nơ-ron lượng tử hợp nhất đa phương thức để chẩn đoán
- **QMFND** (2024): hợp nhất đa phương thức lượng tử phát hiện tin giả

Đọc thô thì đây là tín hiệu tốt: tạp chí **có** đăng "quantum multimodal fusion". Nhưng đó chính là
phép thử SAI mà TAES đã dạy. Hỏi lại cho đúng: *hai bài đó thuộc dạng nào?*

**Cả hai đều là bài "phương pháp lượng tử của tôi CHẠY ĐƯỢC".** Cùng thể loại với bài Duong. Còn
bài định viết nói **ngược lại**: hiệu ứng PQC âm ở 6/8 ô, và cách so sánh của cả dòng này bị gãy.

Tức là ở Information Fusion, tiền lệ chủ đề dương tính lại là **bằng chứng bất lợi**: tạp chí đã
đăng đúng thứ mà bài này đi phản bác, và phản biện nhiều khả năng là tác giả của chính hai bài đó.

**Đây KHÔNG phải lý do bỏ Information Fusion.** Nhưng nó đổi việc phải làm: cần tìm tiền lệ
**cùng DẠNG bài** ở đó (bài kiểm toán, bài giao thức đánh giá, bài kết quả âm). Chưa tìm thấy cái
nào. Nếu không có, đó là venue sai bất kể hệ số ảnh hưởng bao nhiêu, và mẫu đúng vẫn là
[[reference-qunap-reality-check-qml-ids]]: QML **thua** mà vẫn đăng, vì đóng góp là **giao thức**.

**Còn nợ:** PL1 danh mục NAFOSTED cho bốn tạp chí này.


---

## VENUE: Neurocomputing (Hảo đề xuất 24/08, đã phản biện 3 bài ở đó)

**Kết luận: hợp hơn Information Fusion, nhưng vì lý do KHÁC lý do Hảo nêu.**

Việc đã phản biện 3 bài cho họ (đã ghi sẵn ở `ORCID-BIO.md` dòng 40) cho **hiệu chuẩn**: anh đã
thấy tận mắt mẫu phiếu và ngưỡng chấp nhận của họ. Nó **không** hạ ngưỡng, và cũng chưa trả lời
câu hỏi scope. Ba lý do dưới đây mới là cái làm venue này hợp.

### 1. Scope khớp TRỰC TIẾP, khác hẳn hai lần desk reject vừa rồi

Phạm vi Neurocomputing, trích: *"architectures, learning methods, analysis of network dynamics,
theories of learning"*. Bài định viết là **phân tích một tuyên bố về kiến trúc**: module PQC thêm
152 tham số vào 23,5 triệu, và hiệu ứng âm ở 6/8 ô.

Đối chiếu hai lần chết vì scope trong tháng: ISJ và TAES giết bài QKD vì bài là **vật lý/an ninh**
nộp vào venue **hệ thống/hàng không**. Ở đây bài là **mạng nơ-ron** nộp vào tạp chí **mạng nơ-ron**.
Khoảng cách gần hơn hẳn.

### 2. Có tiền lệ KAN tại chính tạp chí

*Fractional Kolmogorov-Arnold Networks with trainable Jacobi basis functions*, **Neurocomputing 623
(2025)**. KAN không phải chủ đề lạ ở đây.

### 3. ⭐ KHÔNG dính bẫy đã bắt được ở Information Fusion

Information Fusion có QNMF (2023) và QMFND (2024), **hai bài "quantum fusion chạy được"**, tức đúng
thể loại bài này đi bác, và phản biện dễ rơi vào tay tác giả của chúng. Neurocomputing **không có
khối bài đó**. Rủi ro xung đột phản biện thấp hơn nhiều.

### ⚠ RÀNG BUỘC ĐÓNG KHUNG, bắt buộc

Neurocomputing là tạp chí **tính toán nơ-ron**, KHÔNG phải tạp chí mạng. Bài Duong đóng khung theo
**6G**. Nếu bài kiểm toán bám khung 6G thì **tự tạo lại đúng lỗi scope của ISJ và TAES**.

⇒ Phải đóng khung là **bài về kiến trúc và giao thức đánh giá**, dùng các nhiệm vụ 6G chỉ làm
**dữ liệu vào**. Câu chốt phải là *"module lượng tử này có thật sự đóng góp gì không, và phép so
sánh chứng minh nó có đúng không"*, không phải *"6G cần gì"*.

### Còn nợ, KHÔNG được bỏ qua

- **§8b dạng bài**: vẫn CHƯA tìm được bài kiểm toán / kết quả âm / giao thức đánh giá nào đã đăng
  ở Neurocomputing. Đây là phép kiểm quyết định, xem [[feedback-tien-le-duong-tinh-lai-bat-loi]].
  Dấu hiệu thuận: tạp chí đòi review phải có *"organizing argument"* chứ không liệt kê, và có
  **Software Track**. Cả hai cho thấy họ nhận bài mà đóng góp là **phân tích**, không phải phương
  pháp mới. Nhưng đó là suy luận, chưa phải hiện vật.
- **PL1 NAFOSTED**: chưa tra. ⛔ Và pipeline **không có tệp PL1 nào** dù memory nhắc tới nó nhiều
  lần: `find` trên `my-skills/` trả về 0 kết quả. Một cổng được nhắc mà không tồn tại.
- **Occupied-check cho chính bài kiểm toán**: không gian quantum-KAN đang đông nhanh (EVQKAN,
  QKAN, QuKAN, quantum variational activation functions, đều 2025-2026). Với bài kiểm toán thì
  đông là **tốt**, nhiều mục tiêu hơn. Nhưng phải kiểm **đã có ai kiểm toán trước chưa**.


---

# ⚠ OCCUPIED-CHECK 24/08 — KHÔNG giết hướng, nhưng ĐỔI KHUNG. Đọc kỹ.

Chạy occupied-check cho **chính bài kiểm toán** (không phải cho bài đích). Ba thứ đã bị chiếm:

| công trình | đã chiếm cái gì |
|---|---|
| **arXiv 2407.11075** *KAN: A Critical Assessment of Claims, Performance, and Practical Viability* | đúng THỂ LOẠI và đúng PHƯƠNG PHÁP: so sánh có khống chế tham số và chi phí tính. Kết luận: KAN chỉ thắng ở hồi quy ký hiệu, thua ở ML/CV/NLP |
| **arXiv 2606.27126** (KAN cho khí động học) | *"KAN phụ thuộc hạt giống RNG lớn hơn HẲN so với MLP"*. Đây gần đúng thứ phép đo A sắp in ra |
| **EVQKAN chạy lại dưới giao thức không rò rỉ** | đã kiểm toán MỘT phương pháp quantum-KAN và thấy nó thua QNN |

⇒ Kết luận **"KAN/lượng tử không hơn cổ điển"** ĐÃ BỊ CHIẾM, và bị chiếm từ nhiều phía. Cộng với
[[reference-kan-tuyen-bo-bi-phan-bac]] (năm tuyên bố bài KAN gốc đều đã bị phản bác) và
[[reference-qml-thua-co-dien-bang-chung]], **không được bán kết luận này như phát hiện.**

Đây đúng khuôn RP-14 đã giết hướng DP-giải-thích: **chỗ trống nằm ở chi tiết, còn kết luận thì đã
có người ngồi.** Nếu viết theo khung "chúng tôi phát hiện lượng tử không giúp gì" thì phản biện chỉ
cần dán ba trích dẫn trên là xong.

## Cái CÒN TRỐNG, và nó hẹp hơn nhưng sắc hơn

Không công trình nào ở trên chạm vào **lớp lỗi cụ thể** của bài đích:

1. **Chuỗi ablation bị đứt.** Quy công cho PQC bằng cách so với xương sống TRẦN thay vì so với
   `KAN-xương-sống`. Đây là lỗi **kiểm được bằng mắt trên bảng đã in**, không cần chạy lại gì. Nó
   là lỗi về LẬP LUẬN, khác hẳn ba công trình trên vốn đều là lỗi về HIỆU NĂNG.
2. **Mô-đun gắn thêm tí hon.** 152 tham số trên 23,5 triệu. Chưa ai đo lớp kiến trúc này.
3. **⭐ Điều kiện null chưa ai làm**: đóng băng PQC, hoặc thay bằng khối cổ điển ĐÚNG 152 tham số.
   Nếu độ chính xác không đổi thì 152 tham số lượng tử **chưa từng đóng góp gì**, và điều đó đúng
   bất kể tranh cãi về cài đặt.

## ⇒ ĐÓNG KHUNG LẠI, theo mẫu QUNAP *Reality Check*

**Không** viết: *"chúng tôi thấy lượng tử không giúp"* (đã bị chiếm).
**Viết**: *"đây là giao thức ba phép thử để đánh giá mô-đun lượng tử GẮN THÊM, và đây là kết quả
khi áp nó."* Đóng góp là **GIAO THỨC**, kết quả âm chỉ là hiện vật minh hoạ.

Đúng mẫu [[reference-qunap-reality-check-qml-ids]]: QML thua mà vẫn đăng được, vì thứ đem bán là
giao thức đánh giá chứ không phải phát hiện.

**Hệ quả cho thực nghiệm:** phép đo **B (điều kiện null)** vừa nhảy từ hàng phụ lên **hàng trung
tâm**, vì nó là phần DUY NHẤT chưa ai làm. Bổ sung hai biến thể null:
- **B1** đóng băng tham số PQC ở giá trị khởi tạo ngẫu nhiên (0 tham số lượng tử được học)
- **B2** thay PQC bằng khối cổ điển đúng 152 tham số


---

# ⛔ SỬA LỖI 24/08 — ô 3 mục (0) và (1) của tôi ĐÃ SAI. Nay trích tự động.

Ghi chú bước 0 **chép tay** số tham số từ bảng bài đích và ghi `23.562.702 → 23.562.854 = +152`.
Tôi đã dùng con số đó suy ngược ra ansatz, viết cả một khối mô phỏng 152 tham số, cho nó **qua bốn
cổng kiểm**, và **mọi cổng đều PASS**. Vì mọi cổng chỉ hỏi *"cài đặt có khớp đặc tả không"*, không
cổng nào hỏi *"đặc tả có khớp bài gốc không"*.

Nay có `repo/scripts/extract_target_tables.py`: trích thẳng từ PDF, **không gõ tay số nào**. Đây là
**chỗ ở duy nhất** của mọi con số thuộc bài đích.

## Hai thứ sai, và một thứ sai NGƯỢC HƯỚNG có lợi cho tôi

1. **`+152` là số của Bảng IV (DeepSense), không phải Bảng III (RSSCN7).** Bảng III và Bảng V đều
   ghi **+80**.
2. **Ô 3 mục (0) của tôi chỉ đếm 8 ô** vì bỏ sót Bảng V. Đủ là **10 ô**.
3. ⚠ **Và tôi lấy nhầm cột ở Bảng V**: bảng đó có `Training | Validation | Test`, cột đầu là độ
   chính xác **huấn luyện**. Lấy cột 0 cho hiệu `+1,05 / −0,55`; lấy đúng cột Test cho
   **`+7,24 / −2,15`**. Một chỉ số cột sai không làm chương trình đổ, nó chỉ làm số sai.

## Bằng chứng trung tâm, bản đã sửa và trích tự động

| bảng | xương sống | Q-KAN trừ KAN (pp) |
|---|---|---|
| RSSCN7 | ResNet50 | **-0.18** |
| RSSCN7 | SwinT | **+1.07** |
| DeepSense | ResNet50 | **-1.09** |
| DeepSense | ResNet50 | **-0.86** |
| DeepSense | ResNet50 | **-3.69** |
| DeepSense | SwinT | **+0.00** |
| DeepSense | SwinT | **-1.74** |
| DeepSense | SwinT | **-0.08** |
| GenSC-6G | ResNet50 | **+7.24** |
| GenSC-6G | SwinT | **-2.15** |

⇒ **ÂM 7 ô · BẰNG 0 1 ô · DƯƠNG 2 ô** trên 10 ô, biên độ **−3,69 đến +7,24 pp**.
Câu tổng kết của bài vẫn là PQC *"further boosts accuracy"*, vì bài so `Quantum-KAN-X` với xương
sống **trần** chứ không so với `KAN-X`.

## ⭐ Và chính việc trích tự động sinh ra một PHÁT HIỆN MỚI

Hiệu tham số của mô-đun PQC **không nhất quán giữa các bảng của chính bài**:

| | |
|---|---|
| Bảng III (RSSCN7) · Bảng V (GenSC-6G) | **+80** = 10 lớp × 8 qubit × 1 góc quay, ràng buộc KHÔNG tham số |
| Bảng IV (DeepSense) | **+152** = 80 + 9×8, tức ràng buộc CÓ tham số |

Bài mô tả **duy nhất một** mô-đun 8 qubit 10 lớp dùng chung cho mọi thí nghiệm, nhưng bảng tham số
của chính họ ngụ ý **hai mạch khác nhau**. Bài không khai khác biệt này ở đâu. Đây là phát hiện đọc
thẳng từ bảng **đã in**, không cần chạy lại gì, và nó siết thêm luận điểm không tái lập được: ansatz
không chốt được vì số liệu của chính bài mâu thuẫn.

**Bài học ghi lại**: cổng kiểm cài đặt so với đặc tả **không thay được** việc trích số từ nguồn gốc.
Bốn cổng xanh trên một đặc tả sai vẫn cho kết quả sai. Xem [[feedback-so-headline-mot-cho-o]].


---

# ✅ VENUE CHỐT 24/08: **Quantum Machine Intelligence** (Springer). Bỏ Neurocomputing.

Neurocomputing bị bỏ vì §8b không xong: tìm ba lần không ra tiền lệ **cùng dạng bài** ở đó. Thay vì
tìm tiếp, tôi hỏi ngược lại: *venue nào ĐÃ ĐĂNG bài cùng dạng?* Sổ có sẵn câu trả lời ở
[[reference-qml-thua-co-dien-bang-chung]], lập 11/08, mà tôi không nối vào lúc chọn venue.

| venue | công trình cùng dạng | mô hình phí |
|---|---|---|
| **Quantum Machine Intelligence** (Springer) | **Schnabel & Roth 2025**: >20.000 mô hình, 64 bộ dữ liệu, dò siêu tham số hiện đại, **29 trích dẫn** | **hybrid**, nộp thường miễn phí |
| Quantum Sci. Technol. (IOP) | Flórez-Ablan & Roth 2025: nhân lượng tử chỉnh tối ưu hội tụ về RBF | **hybrid**, miễn phí |
| Physical Review A (APS) | Slattery 2023: lợi thế biến mất khi dò siêu tham số | hybrid |
| Mach. Learn. Sci. Technol. (IOP) | Fellner 2026: *"fair comparison through extensive hyperparameter optimization"* | ⛔ **gold OA hoàn toàn**, LOẠI |

⚠ MLST là bài **cùng dạng nhất** trong cả nhóm và vẫn phải loại vì gold OA. Ghi lại để không tiếc.

## Vì sao chọn QMI

1. **§8b đạt bằng HIỆN VẬT, không bằng suy luận.** Schnabel & Roth 2025 đăng ở chính tạp chí này,
   đúng thể loại "so sánh công bằng, kết quả bất lợi cho lượng tử", và được trích 29 lần. Đây là
   thứ Neurocomputing không có.
2. **Hybrid**: nộp đường thường miễn phí. APC £2.590 chỉ phát sinh nếu **tự bấm** chọn OA.
3. **Hệ số ảnh hưởng 4,6 · SJR 1,059 · h-index 23.** ⚠ Chưa xác minh được quartile chính xác,
   SCImago không mở được từ máy này. **Phải kiểm trước khi nộp.**
4. **Ràng buộc đóng khung NHẸ ĐI, không nặng thêm.** Với Neurocomputing tôi phải né khung 6G vì đó
   là tạp chí tính toán nơ-ron. QMI có phạm vi đúng là học máy lượng tử, nên khung lượng tử là tự
   nhiên và các nhiệm vụ 6G dùng làm dữ liệu vào không gây lệch scope.

## ⚠ Rủi ro của chính lựa chọn này, phải trả lời trong bài

Nộp vào QMI nghĩa là **phản biện gần như chắc chắn biết Schnabel & Roth**. Họ sẽ hỏi thẳng:
*"khác gì bài đó?"* Câu trả lời phải nằm sẵn trong phần Related Work:

| | Schnabel & Roth và nhóm đó | bài này |
|---|---|---|
| **đối tượng** | mô hình lượng tử **thuần**: nhân lượng tử, QNN, biến phân | **mô-đun PQC gắn thêm** vào xương sống cổ điển 23,5 triệu tham số |
| **câu hỏi** | lượng tử có **tốt bằng** cổ điển không | phép so sánh có **cô lập được** mô-đun lượng tử không |
| **kiểu hỏng** | hiệu năng | **quy công**: hiệu ứng bị gán cho khối 80 tham số |
| **kết luận nếu đúng** | lượng tử chưa tới | *"lượng tử tốt hay không"* là câu bài đó **chưa hề đo được** |

⇒ Bài này KHÔNG nói lại "lượng tử thua". Nó nói: ở lớp kiến trúc gắn-thêm, giao thức đang dùng
**không đủ để nói câu nào cả**, theo chiều nào.

Sổ ngày 11/08 ghi *"không viết bài kiểm chứng thực tế QML, đã có người làm"*. Luật đó vẫn đúng và
vẫn giữ. Bài này lách được vì nó **không** là bài kiểm chứng hiệu năng.
