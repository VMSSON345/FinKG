# D91: kiểm nghĩa 156 câu của tập kiểm tra (trước lượt chạy)

**Ngày:** 2026-11-11 (phiên 37). Làm sau khi mã đóng băng tại `18f2e80` và sau lượt Opus xem lại mã (D91 (p), (q)); đây là
lần đầu Claude đọc nội dung các câu này. Tệp được kiểm: `data/finlogicqa/en_v1/questions_d91_test.jsonl` (sha256
`d1fe59b8e6ef1e35…`, dựng bằng `scripts/d91_prepare.py --written questions_written.csv --allow-incomplete` từ tệp của người
dùng sha256 `04ed00d065a3fe89…`; vấn đề hình thức duy nhất: ô `template_question` của `n141` trong tệp người dùng bị đổi
một chữ, không ảnh hưởng vì câu mẫu của tệp ra lấy từ `questions_d91.jsonl`; tệp ra không có cột `ai_check`).
156 câu = 39 câu dự phòng của D78 (viết ở đợt D78, chưa từng được kiểm nghĩa) + 117 câu mới.

Cách kiểm (`docs/test_protocol.md` A4): so từng câu với DSL chuẩn về nghĩa, chiều quan hệ, biến trung gian, phạm vi phủ
định, giao hay hợp. Chỉ nêu chỗ lệch; không đánh giá độ khó, không gợi ý cách viết. Chưa gọi mô hình, bộ nối hay hệ thống
trên câu nào. **Claude không viết lại câu nào; người dùng quyết sửa, giữ hay bỏ và tự sửa.**

## Kết quả

| mức | số câu | câu |
|---|---|---|
| khớp | 151 | còn lại |
| **lệch** | **1** | `t141` |
| mơ hồ nhẹ | 4 | `t064`, `t076`, `t142`, `n048` |

Quan hệ đối xứng theo nghĩa (`partners_with`, `competes_with`): câu nói "X hợp tác với A" trong khi DSL chuẩn viết
`partners_with(A, X)` (hoặc ngược lại) **không** tính là lệch, vì câu tự nhiên không phân biệt được hai chiều (ví dụ
`t064`, `t097`, `t130`, `n123`); khớp chặt vẫn phân biệt hai cách viết đó, khớp chính xác gộp thì không.

### Lệch (1)

- **`t141`** (`pin`, nhóm 39 câu cũ, vai trò R1). DSL chuẩn: `?Y . ∃X : produces(X, Y) ∧ depends_on(X, "ConocoPhillips") ∧
  ¬produces("Phillips 66", Y)`, tức X là bên **phụ thuộc vào** ConocoPhillips. Câu: "What is produced by dependencies of
  ConocoPhillips that Phillips 66 does not produce?". Ở các câu khác của cùng người viết, "dependencies of A" /
  "A's dependencies" là **những thứ A phụ thuộc vào** (`t077`, `n075`, `n101`, `n119`: DSL chuẩn `depends_on(A, ·)`); đọc
  theo cách đó, câu này nói `depends_on("ConocoPhillips", X)`, ngược chiều với DSL chuẩn.

### Mơ hồ nhẹ (4)

- **`t064`** (`ip`, câu cũ). "…held by firms operating in Germany that partner with Phillips 66": mệnh đề "that partner
  with Phillips 66" có thể bám vào "firms" (đúng DSL chuẩn) hoặc vào "entities" (đáp án). Cách đọc tự nhiên hơn trùng DSL
  chuẩn.
- **`t076`** (`pi`, câu cũ). "What requirements are shared between Baker Hughes and companies operating in ASIA?": quan hệ
  `depends_on` chỉ được nói bằng chữ "requirements"; ở `t031` cùng người viết dùng "requirements" cho thứ mà công ty
  `subject_to`. Câu không nói rõ là "phụ thuộc vào".
- **`t142`** (`pin`, câu cũ). "Which groups include entities operating in New Zealand that ResMed is not a member of?":
  mệnh đề "that ResMed is not a member of" bám vào "groups" (đúng DSL chuẩn) nhưng đứng sau "New Zealand".
- **`n048`** (`3i`, câu mới). "Which places or markets are common to Apollo Global Management, Ameriprise Financial, and
  KKR & Co.?": quan hệ `operates_in` không được nói ra ("common to"); chỉ suy được từ "places or markets".

## Ghi chú không thuộc phép kiểm nghĩa

- Truy vấn của câu `n046` (`d91-3i#2171`) tương đương, sau khi đổi thứ tự nhánh, với một truy vấn của dữ liệu phép thử
  đầu dừng D72 (`gate-3i#3885`); phát hiện ở lượt xem lại mã (D91 (q)), không liên quan tới lời câu hỏi. Người dùng quyết
  giữ hay bỏ.
- Người dùng sửa câu mới ở tệp `questions_written.csv` của mình; câu thuộc nhóm 39 câu cũ (`t…`) nằm ở
  `results/finlogicqa/d78/questions_filled.csv` (tệp kết quả của D78, không sửa): nếu sửa một câu cũ thì người dùng ghi
  câu mới vào một bản sao của tệp đó và `d91_prepare.py` đọc bản sao qua `--d78-filled`.

## Bổ sung 2026-11-12: câu `t141` do người dùng tự viết lại

Câu mới (nguyên văn của người dùng): "What do entities that rely on ConocoPhillips produce that Phillips 66 does not
produce?". So với DSL chuẩn: **khớp** ("entities that rely on ConocoPhillips" = `depends_on(X, "ConocoPhillips")`; phủ
định bám vào sản phẩm). Tệp chạy dựng lại khác bản trước đúng một dòng; sha256 mới `b3170558…`. Sau khi sửa: 152 khớp,
0 lệch, 4 mơ hồ nhẹ (người dùng chưa quyết về bốn câu này và về `n046`).
