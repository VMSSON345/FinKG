# D103: đối chiếu đáp án với văn bản gốc, kết quả

Sinh bằng `scripts/e2e_check_score.py` từ `nhan_*_da_dien.csv`. Khoảng tin cậy chỉ lưu ở đây (D103 (6)).

## FinKG

- Câu trong mẫu: 60; có đáp án từ đồ thị: 53; không có: 7
- Độ chính xác đầu-cuối: 19/53 = 0.358 (Wilson 95% [0.243; 0.493])
- Bỏ câu `khong_du_thong_tin`: 19/46 = 0.413 (Wilson 95% [0.283; 0.557])
- Cơ cấu nhãn: `dung` 19, `sai_truy_van` 3, `sai_du_lieu` 24, `khong_du_thong_tin` 7

| Loại | dung | sai_truy_van | sai_du_lieu | khong_du_thong_tin |
|---|---|---|---|---|
| 1p | 4 | 0 | 1 | 0 |
| 2i | 1 | 0 | 0 | 2 |
| 2in | 1 | 1 | 3 | 0 |
| 2p | 1 | 0 | 2 | 1 |
| 2u | 2 | 1 | 1 | 0 |
| 3i | 2 | 0 | 1 | 1 |
| 3in | 2 | 0 | 0 | 0 |
| 3p | 1 | 1 | 2 | 0 |
| inp | 2 | 0 | 2 | 0 |
| ip | 0 | 0 | 4 | 0 |
| pi | 0 | 0 | 3 | 2 |
| pin | 2 | 0 | 2 | 0 |
| up | 1 | 0 | 3 | 1 |

## FinKG-VN, lần chấm đầu (bảng lỗi)

- Câu trong mẫu: 60; có đáp án từ đồ thị: 57; không có: 3
- Độ chính xác đầu-cuối: 37/57 = 0.649 (Wilson 95% [0.519; 0.760])
- Bỏ câu `khong_du_thong_tin`: 37/44 = 0.841 (Wilson 95% [0.706; 0.921])
- Cơ cấu nhãn: `dung` 37, `sai_truy_van` 2, `sai_du_lieu` 5, `khong_du_thong_tin` 13

| Loại | dung | sai_truy_van | sai_du_lieu | khong_du_thong_tin |
|---|---|---|---|---|
| 1p | 5 | 0 | 1 | 0 |
| 2i | 4 | 0 | 0 | 1 |
| 2in | 5 | 0 | 1 | 0 |
| 2p | 1 | 0 | 0 | 3 |
| 2u | 3 | 0 | 0 | 2 |
| 3in | 2 | 1 | 1 | 2 |
| 3p | 2 | 1 | 0 | 2 |
| inp | 3 | 0 | 0 | 2 |
| ip | 2 | 0 | 0 | 1 |
| pin | 5 | 0 | 1 | 0 |
| up | 5 | 0 | 1 | 0 |

## FinKG-VN, sau khi gán lại 13 câu (D103 (12))

- Câu trong mẫu: 60; có đáp án từ đồ thị: 57; không có: 3
- Độ chính xác đầu-cuối: 50/57 = 0.877 (Wilson 95% [0.768; 0.939])
- Không còn câu `khong_du_thong_tin`
- Cơ cấu nhãn: `dung` 50, `sai_truy_van` 2, `sai_du_lieu` 5, `khong_du_thong_tin` 0

| Loại | dung | sai_truy_van | sai_du_lieu | khong_du_thong_tin |
|---|---|---|---|---|
| 1p | 5 | 0 | 1 | 0 |
| 2i | 5 | 0 | 0 | 0 |
| 2in | 5 | 0 | 1 | 0 |
| 2p | 4 | 0 | 0 | 0 |
| 2u | 5 | 0 | 0 | 0 |
| 3in | 4 | 1 | 1 | 0 |
| 3p | 4 | 1 | 0 | 0 |
| inp | 5 | 0 | 0 | 0 |
| ip | 3 | 0 | 0 | 0 |
| pin | 5 | 0 | 1 | 0 |
| up | 5 | 0 | 1 | 0 |
