# THIẾT KẾ TRƯỚC — điền 24/08/2026, TRƯỚC khi nhìn bất kỳ kết quả nào

> Đây là lần đầu tệp `THIET-KE-TRUOC.md` của pipeline được dùng thật trên một bài.
> Sweep đã chạy được 1/50 lần, **chưa có một con số kết quả nào**. Điền lúc này là cố ý.

---

## Câu 0. Abstract của bài chưa tồn tại

> Các kiến trúc lai lượng tử-cổ điển ngày càng được đánh giá bằng cách gắn thêm một mạch lượng tử
> tham số hoá nhỏ vào một xương sống cổ điển lớn, rồi quy phần cải thiện quan sát được cho mô-đun
> lượng tử. Chúng tôi chỉ ra rằng giao thức đánh giá đang dùng phổ biến **không đủ để chống đỡ
> phép quy công đó**, và đề xuất ba phép thử rẻ để kiểm nó. Áp lên một bài Transactions vừa công
> bố, ba phép thử cho thấy: (i) phép so duy nhất cô lập được mô-đun lượng tử cho hiệu **âm ở 7
> trên 10 ô** trong chính bảng của bài; (ii) biến thiên giữa hạt giống ngẫu nhiên trên cùng kiến
> trúc **lớn hơn** mọi chênh lệch mà bài diễn giải; (iii) thay mô-đun lượng tử bằng một khối cổ
> điển **khớp chính xác số tham số** cho kết quả không phân biệt được.

**Câu phản biện sẽ dùng để giết nó:**

> *"Kết luận này đã có người nói rồi. Xem arXiv 2407.11075 về KAN, xem đánh giá lại EVQKAN, xem cả
> loạt bằng chứng QML thua cổ điển. Đóng góp mới ở đâu?"*

⇒ Đã nghĩ ra được câu thứ hai, và nó đã **đổi khung bài** (occupied-check 24/08). Trả lời: đóng góp
là **giao thức và lớp lỗi quy công**, không phải kết luận về hiệu năng. Ba công trình kia đều đo
*"phương pháp này có tốt không"*; bài này đo *"phép so sánh có chứng minh được điều nó nói không"*.

---

## Câu 1. Baseline mạnh nhất, và nó đã được chỉnh tử tế chưa?

| | |
|---|---|
| baseline mạnh nhất | `KAN-ResNet50`, tức mô hình chỉ khác `Quantum-KAN-ResNet50` **đúng một thứ** |
| bài đích chỉnh gì cho nó | **không gì cả**: lr dùng chung 1e-3, một seed, và bài gọi đó là *"identical optimization settings to ensure fair comparison"* |
| tôi chỉnh nó ngang bằng cách nào | **10 seed cho MỌI biến thể**, cùng giao thức, cùng lịch lr |

⚠ Chỗ chết của ba bài trước đều ở đây, và bài đích **lặp lại đúng lỗi IoT-J**: gọi "lr dùng chung"
là công bằng. IoT-J tốn 340 run để chứng minh điều ngược lại.

⛔ **Giới hạn tôi tự khai**: tôi **chưa** dò lr riêng từng nhánh (đó là phép đo C, chưa chạy). Nên
bài này **chưa** được nói *"chênh lệch biến mất khi dò lr"*. Chỉ được nói về **biến thiên giữa
seed** và về **điều kiện null**. Ghi ở đây để không tự cho phép mình nói quá về sau.

---

## Câu 2. Khối "đặc biệt" chạm vào bao nhiêu phần bài toán?

| phải in ra | giá trị |
|---|---|
| số chiều **vào** khối lượng tử / tổng | 256 / 2048 (gộp trung bình, không tham số) |
| số tham số khối đó / tổng | **80 / 23.637.136 = 0,00034 %** |
| kết quả khi thay bằng thứ tầm thường | **đang chạy** — hai null, xem dưới |

Hai điều kiện null, cả hai đã cài và đã qua cổng tham số:

| | mạch còn đó? | 152 tham số được học? | số tham số học được |
|---|---|---|---|
| `qkan` (thật) | có | có | 23.637.136 |
| `qkan_frozen` (B1) | **có** | **không** | 23.637.056 |
| `ckan` (B2) | không, thay bằng khối cổ điển | có | **23.637.136**, khớp chính xác |

⚠ Đây là câu giết TDSC và nó tốn năm phút ở đó. Ở đây nó tốn ~11 giờ máy, vẫn rẻ hơn hai bậc so
với việc viết xong rồi bị phản biện hỏi.

---

## Câu 3. ⭐ Kết luận có đổi khi đổi một quyết định phân tích hợp lý không?

**Chốt TRƯỚC khi nhìn số. Đây là mục chống việc chọn thước đo sau khi đã thấy kết quả.**

| quyết định | tôi chọn | giá trị thay thế hợp lý | phải kiểm đổi dấu |
|---|---|---|---|
| thước đo tóm tắt | **`acc_final`**, độ chính xác epoch cuối | `acc_best` · `acc_mean_last5` | ✅ cả ba đã ghi sẵn mỗi lần chạy, không phải chạy lại |
| chọn siêu tham số | **lr dùng chung 1e-3**, đúng như bài đích | dò riêng từng nhánh | ⛔ CHƯA làm, đã khai ở Câu 1 |
| **đơn vị phân tích** | **seed** (n=10), mọi phép so ghép cặp theo seed | lần chạy · epoch | ✅ khai trong `analyse_seeds.py`; đếm theo epoch sẽ phồng p-value |
| dải xét | cả 10 seed, **không loại ngoại lai** | bỏ min/max | ✅ phải in cả `min`, `max`, `biên độ` |
| ansatz PQC | **80 tham số** (Bảng III) | 152 (Bảng IV) | ⚠ bảng bài đích mâu thuẫn; giữ cả hai trong mã |

Vì sao chọn `acc_final`: **đó là thứ bài đích báo cáo**. Chọn thước đo có lợi hơn cho luận điểm của
mình rồi mới công bố là đúng lỗi mình đi bắt. Hai thước đo kia in kèm để **kiểm tính bền**, không
để chọn lại.

⚠ Bốn quyết định loại này làm con số IoT-J chạy từ **+6,12 xuống −0,54 pp** trên cùng bộ run.

---

## Câu 4. Nếu tiền đề của tôi sai thì tôi biết bằng cách nào, và lúc nào?

**Tiền đề chịu lực**: *chênh lệch 0,18–1,07 pp mà bài đích diễn giải là nhỏ hơn nhiễu giữa seed.*

| | |
|---|---|
| phép đo phát hiện tiền đề sai | độ lệch chuẩn giữa 10 seed của **một** biến thể |
| chi phí | **~5,7 giờ** (10 lần chạy × 34 phút) |
| chạy ở bước thứ mấy | **bước đầu tiên**, đang chạy, xong trước mọi thứ khác |

**Tiền đề sai trông như thế nào**: nếu sd giữa seed nhỏ hơn ~0,2 pp thì chênh lệch của bài đích
**phân biệt được với nhiễu**, luận điểm trung tâm sập, và phải đổi hẳn bài. Trong trường hợp đó
phần còn dùng được là **chuỗi ablation đứt** và **mâu thuẫn +80/+152**, cả hai đọc từ bảng đã in
nên không phụ thuộc phép đo nào.

⇒ Ô "biết lúc nào" ghi **trong vòng 6 giờ**, không ghi *"khi phản biện nói"*. Đạt điều kiện của
pipeline.

---

## Thứ tự thi hành, đối chiếu với pipeline

| bước | trạng thái |
|---|---|
| 1. điền bảng này, không mở IDE | ⚠ **làm ngược**: tôi mở IDE trước, điền sau. Xem ghi chú dưới |
| 2. đọc 2-3 bài top để trả lời Câu 1, 2 | ✅ occupied-check 24/08, ba công trình |
| 3. chạy đúng phép đo Câu 4 | ✅ đang chạy |
| 4. nó không giết bài ⇒ mới xây | ⏳ chờ |
| 5. chạy G0→G7 hoàn thiện | ⏳ chờ |

⚠ **Tự khai chỗ làm sai quy trình.** Pipeline nói *"điền bảng trên, KHÔNG mở IDE"*. Tôi đã viết
xong mô hình, năm biến thể, ba cổng kiểm và phóng sweep **trước khi** điền tệp này. Hậu quả đo
được: khối PQC bị viết sai số tham số (152 thay vì 80) và phải sửa lại. Nếu điền Câu 2 trước thì ô
*"số tham số khối đó / tổng"* đã buộc tôi mở bảng bài đích ra tra, và lỗi đó không xảy ra.

Đây là bằng chứng thứ hai trong một ngày cho cùng một điều: **thứ tự các bước không phải thủ tục.**
