# Gói nộp — Quantum Machine Intelligence (Springer)

**Bài:** What Does the Quantum Module Actually Buy? An Evaluation Protocol for Bolt-On
Parameterised Quantum Circuits · 16 trang · 8 hình · 4 bảng · 12 công thức · 38 tham khảo

## Trong thư mục này

```
main.tex            bản thảo, lớp sn-jnl [sn-mathphys,NameDate,iicol]
sections/           7 mục + Acknowledgment
figures/            6 .pgf sinh từ dữ liệu + 2 hình TikZ vẽ tay + bảng màu
tables/             bảng và macro, SINH TỪ mã, không gõ tay
refs.bib            38 mục, tất cả đã mở nguồn gốc
sn-jnl.cls          ⛔ XEM CẢNH BÁO BÊN DƯỚI
sn-mathphys.bst
main.pdf            đã biên dịch TRONG chính thư mục này
manuscript.zip      ⬅ TẢI LÊN CÁI NÀY (33 tệp, 500 KB)
cover-letter.tex/.pdf   MOT trang
declaration-for-portal.md  ⛔ DÁN VÀO BIỂU MẪU, xem việc 3
```

Gói **tự chứa**: biên dịch ngay trong thư mục này cho 0 lỗi, 0 tham chiếu treo, và nội
dung khác bản gốc **0 dòng**.

## ⛔ BA VIỆC HẢO PHẢI LÀM TRƯỚC KHI BẤM NỘP

1. **Thay `sn-jnl.cls` và `sn-mathphys.bst` bằng bộ CHÍNH THỨC của Springer.**
   Bản đang dùng lấy từ một kho sao chép trên GitHub vì trang hướng dẫn của Springer đòi
   đăng nhập. Dấu hiệu nó không chuẩn: nó gọi `\SetFootnoteHook` mà không
   `\RequirePackage{manyfoot}`, nên `main.tex` phải tự nạp `manyfoot`. Sau khi thay, bỏ
   dòng `\usepackage{manyfoot}` và thử biên dịch lại.

2. **Kiểm hai khối chỉnh khuôn ở đầu `main.tex`: `\geometry{...}` và khối phông.**
   Khối phông đổi thân bài sang **Times** và tiêu đề sang **chữ không chân**, vì đo bằng
   `pdffonts` trên một bài QMI đã đăng cho thấy Springer in bằng Times New Roman cho thân
   bài và Myriad Pro cho tiêu đề, còn khuôn mẫu mặc định cho Computer Modern. Nó ép khổ chữ khớp bản in của QMI
   `\geometry` ép khổ chữ khớp bản in của QMI (493,28pt / cột 238,24pt), cũng đo từ bài
   đã đăng. Nếu Springer đòi dùng nguyên khuôn mẫu thì **xoá cả hai khối**, không sửa gì
   khác: mọi hình sinh theo `figstyle.W1/W2`, đổi lại hai số đó là đủ.

3. ⛔ **Dán `declaration-for-portal.md` vào ô khai bài liên quan của hệ thống nộp.**
   Mục "Declaration of related submissions" đã **bỏ khỏi thư** theo yêu cầu để thư còn
   một trang, nhưng nó **không được bỏ luôn**: sáu bài đang chờ kèm ranh giới nằm trong
   tệp đó. Thư vẫn giữ một câu trỏ tới biểu mẫu, nên nếu không dán thì câu đó thành sai.
   Ở bài QKD-LEO, đoạn khai này **rơi mất** khỏi bản gửi đi mà không ai nhận ra; nếu
   venue nhận bài rồi phát hiện có bài cùng chủ đề đang chờ mà không khai thì đó là vấn
   đề **liêm chính**, nặng hơn desk reject nhiều.

## Nộp cái gì

| tải lên ô nào | tệp |
|---|---|
| Manuscript (LaTeX source) | **`manuscript.zip`** |
| Cover letter | **`cover-letter.pdf`** |
| Ô khai bài liên quan | dán nội dung **`declaration-for-portal.md`** |

`manuscript.zip` **không chứa** thư ngỏ và không chứa hai tệp ghi chú nội bộ này. Nó đã
được kiểm bằng cách **giải nén ra thư mục sạch, xoá `main.pdf` đi rồi bắt nó tự dựng
lại**: 0 lỗi, 0 tràn khung, 0 tham chiếu treo, 16 trang, nội dung khác bản gốc 0 dòng.

## Hai vòng đọc ngoài, đều đã vá hết

**Vòng 1 (Major Revision)** — 4 điểm chặn: thiếu URL artifact · số 1,08 không rút ra được
từ bảng · tỉ lệ dấu 7/1/2 không khác ngẫu nhiên (p = 0,344) · hoà không được khai.

**Vòng 2 (Minor Revision)** — 3 điểm: gọi sai tên 1,08 ở 8 chỗ · câu độ nhạy sai số học
(ρ = 1,31 chứ không "gần một"; 1/10 chứ không 1/6) · không truyền sai số 24% của chính
ước lượng độ lệch. Cả ba đã vá, và cột mới của Bảng 2 làm lộ ra một phát hiện: **thành
phần gây nhiễu (lớp KAN) có trung vị 1,72 pp, LỚN HƠN hiệu ứng lượng tử 1,08 pp**.

## Đã kiểm

- 18/18 cổng PASS
- Phép thử null: xoá toàn bộ hiện vật rồi sinh lại, 15/15 giống hệt byte, PDF khác 0 dòng
- Artifact công khai, verify từ **clone sạch**: 6/6 hình giống hệt byte hình trong bài
- Khai dùng AI: kho được trích có commit nhắc AI, bài có mục Acknowledgment — **nhất quán**
- 0 chỗ trống `[TO FILL]`, 0 macro rỗng in ra bản PDF, 0 câu vỡ

## Còn treo (không chặn nộp)

- **PL1**: QMI có trong danh mục NAFOSTED không, chưa tra được
- Nên gửi **đọc ngoài vòng hai**: vòng một cho Major Revision, bốn điểm chặn đã vá hết
