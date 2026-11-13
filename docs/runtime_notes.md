# Thời gian chạy (ghi lại để tra, phiên 41, 2026-11-12)

Tệp này gom các số thời gian chạy và nguồn của chúng. Theo ý người dùng (phiên 41): **lưu ở đây, chỉ đưa vào
khóa luận khi được yêu cầu.** Không phép đo nào được chạy lại để viết tệp này; mọi số đọc từ tệp kết quả có sẵn.

Máy: bộ phân tích câu hỏi và hai tầng chạy trên laptop RTX 4060 8 GB (Qwen3-8B Q4_K_M qua llama.cpp);
huấn luyện FinHRM-KG chạy trên RTX 3090 24 GB dùng chung.

## 1. Bộ phân tích câu hỏi: giây mỗi câu

Tính lại ngày 2026-11-12 từ trường `seconds` của từng dòng trong tệp dự đoán (thời gian ghi lúc gọi mô hình lần
đầu; lượt chạy sau đọc bộ đệm).

| Tập | Dòng | Tệp | n | Trung bình | Trung vị | Dài nhất |
|---|---|---|---|---|---|---|
| FinKG, 156 câu (D91) | FinKG-QA, có suy nghĩ | `results/finlogicqa/d91/run/pred_new_s0.jsonl` | 156 | 15,85 | 10,30 | 104,30 |
| FinKG, 156 câu (D91) | bản trước, có suy nghĩ | `.../d91/run/pred_frozen_s0.jsonl` | 156 | 15,87 | 10,03 | 121,55 |
| FinKG, 156 câu (D91) | w/o thinking | `.../d91/run/pred_new_fast.jsonl` | 156 | 0,95 | 0,72 | 6,15 |
| FinKG, 156 câu (D91) | KB-BINDER(6)-R† | `.../d91/run/pred_kbb.jsonl` | 156 | 5,66 | 6,01 | 8,34 |
| FinKG, 104 câu (D78) | bản trước, có suy nghĩ | `results/finlogicqa/d78/pred_FT.jsonl` | 104 | 16,06 | 10,64 | 70,37 |
| FinKG, 104 câu (D78) | w/o thinking | `results/finlogicqa/d78/pred_F.jsonl` | 104 | 0,98 | 0,78 | 4,78 |
| FinKG, 104 câu (D78) | KB-BINDER(6)-R† | `results/finlogicqa/d78/pred_KBB.jsonl` | 104 | 5,66 | 5,92 | 7,90 |

**Nguồn của hai số ở mục 5.8 của khóa luận** ("trung vị 10,6 giây, dài nhất 70,4 giây"): dòng thứ năm của bảng,
tức **tập 104 câu, bản trước của hệ thống**. Số "15,8 giây" ở mục 5.2 là trung bình trên **tập 156 câu**. Hai chỗ
trong khóa luận đang lấy từ hai tập khác nhau. Trên tập 156 câu, trung vị là 10,3 giây và dài nhất là 104,3 giây.

## 2. Hai tầng suy luận trên FinKG (tập 156 câu)

Nguồn: `results/finlogicqa/d91/report/report.md`, bảng "Thời gian và nối thực thể".

| Dòng | Giây mỗi câu ở tầng dự đoán |
|---|---|
| FinKG-QA (B2, một lượt) | 0,069 |
| + H-module | 0,375 (chậm hơn khoảng 5,5 lần) |

Tầng ký hiệu: vài mili giây mỗi câu (`results/finlogicqa/vi_v1/timing.md`: 0,3–1,9 ms trung bình tùy tập).
Bảng thời gian theo khâu của chế độ không suy nghĩ (bản trước, D75 (13)) ở cùng tệp đó.

## 3. Hỏi đáp tiếng Việt trên FinKG-VN (tập 132 câu)

Nguồn: `results/finkg_vn/qa2/test/eval/eval.md`, cột "giây/câu" và "lần gọi/câu".

| Dòng | Giây mỗi câu | Lần gọi mô hình mỗi câu |
|---|---|---|
| FinKG-QA (cấu hình chính) | 16,6 | 1,1 |
| w/o alias linking | 17,3 | 1,2 |
| w/o checker | 13,3 | 1,0 |
| w/o thinking | 1,1 | 1,3 |
| KB-BINDER(6)-R† | 6,8 | 6,0 |
| Think-on-Graph† | 12,8 | 10,2 |
| Qwen3-8B (closed-book) | 5,5 | 1,0 |

## 4. Huấn luyện FinHRM-KG và TRM-KG

Chép từ `docs/model.md` mục 7 và Phụ lục G của khóa luận; **Claude không mở lại nhật ký huấn luyện để kiểm**.

- FB15k-237, 10.000 bước trên RTX 3090: FinHRM-KG 45.702 giây (4,57 giây mỗi bước); TRM-KG 45.432 giây (4,54);
  tinh chỉnh UltraQuery 0,97 giây mỗi bước.
- Đỉnh bộ nhớ đo trước khi huấn luyện: 9,3 GiB (FinHRM-KG, TRM-KG), 7,2 GiB (tinh chỉnh UltraQuery).

## 5. Chưa có số

- Thời gian dựng đồ thị FinKG và FinKG-VN, thời gian trích 1.680 báo cáo: không được ghi lại lúc chạy.
- Thời gian phản hồi của bản demo đo trên người dùng thật: chưa đo.
