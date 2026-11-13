# Kiểm nghĩa 55 câu của tập kiểm tra (D93 (hm); sau khi đóng băng `2be480c`)

Tệp được kiểm: `questions_written.csv` ở gốc repo, sha256 `c0def83b49104b14…` (câu do người dùng soạn, có công cụ AI hỗ
trợ). Người kiểm: Claude chính, đọc từng câu so với DSL chuẩn (nghĩa, chiều quan hệ, biến trung gian, phạm vi phủ
định, giao hay hợp). Chỉ nêu chỗ lệch nghĩa; không gợi ý cách viết, không đánh giá độ khó; người dùng quyết sửa, giữ
hay bỏ. Trước lượt chạy, Claude không gọi mô hình, bộ nối hay hệ thống trên các câu này.

## Kết quả

- **Khớp nghĩa: 51 / 55.**
- **Lệch (1):**
  - `vt-inp-03`: DSL chuẩn đặt điều kiện "không có trụ sở ở Đồng Nai" lên **công ty con** niêm yết trên HOSE (công ty
    trung gian), rồi hỏi công ty mẹ của chúng. Trong câu, vế "nhưng không đặt trụ sở tại Đồng Nai" đứng sau cả mệnh đề
    và đọc tự nhiên là điều kiện của **công ty mẹ** (thứ được hỏi). Hai cách đọc cho hai truy vấn khác nhau.
- **Mơ hồ nhẹ, cách đọc tự nhiên vẫn khớp DSL chuẩn (3):**
  - `vt-ip-04`: "niêm yết trên HNX" đứng ngay sau "Cơ Điện Lạnh (REE)"; đọc tự nhiên là điều kiện của các công ty liên
    kết (đúng DSL), nhưng về ngữ pháp cũng gắn được vào REE.
  - `vt-pin-04`: "mà không có trụ sở chính tại Hồ Chí Minh" đọc tự nhiên là điều kiện của đơn vị được hỏi (đúng DSL),
    nhưng cũng gắn được vào "các công ty kiểm soát Thủy điện Thác Bà".
  - `vt-inp-04`: "không được kiểm toán bởi An Việt" đọc tự nhiên là điều kiện của các công ty con (đúng DSL), nhưng về
    ngữ pháp cũng gắn được vào Petrolimex.

## Quy tắc viết (hm)

- (a) Không câu nào trùng câu mẫu (kiểm bằng mã); nhiều câu bám sát cấu trúc câu mẫu.
- (b) Không câu nào chứa tên quan hệ trong mã (kiểm bằng mã).
- (d) Không dòng nào bị bỏ; không dùng dòng dự phòng.
- (f) Ba quan hệ gần nghĩa phân biệt được ở mọi câu có dùng chúng (`vt-3p-02` nói "công ty mẹ sở hữu các doanh
  nghiệp…" cho quan hệ công ty con: hiểu được là công ty mẹ – công ty con).
- (g) Mọi câu có điểm neo là ngành đều cho biết hệ phân ngành.
- Ghi nhận, không phải lỗi: nhiều câu gọi công ty bằng tên quen hoặc kèm mã trong ngoặc; đó là quyền của người viết
  theo (e).
