# Giấy phép và nguồn gốc dữ liệu

Dữ liệu trong kho này là dữ liệu phái sinh từ hai bộ dữ liệu phát hành theo giấy phép
[Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)](https://creativecommons.org/licenses/by-nc/4.0/).
Dữ liệu phái sinh được phát hành theo cùng giấy phép: được dùng lại và sửa đổi cho mục đích **phi thương mại**, với
điều kiện ghi nguồn.

| Thư mục | Nội dung | Phái sinh từ |
|---|---|---|
| `data/finreflectkg_sub/v1/` | FinKG: tập cạnh train/valid/test, bảng mã thực thể và quan hệ, truy vấn logic và đáp án | FinReflectKG, `domyn/FinReflectKG` trên Hugging Face (revision `81819dfb`), trích từ báo cáo 10-K của doanh nghiệp S&P 500 |
| `data/finreflectkg_sub/build/` | FinKG: bảng nút (tên, lớp, bậc) và bảng cạnh kèm mã bộ ba, tệp và trang 10-K nguồn; không chứa đoạn văn | FinReflectKG, như trên |
| `data/finreflectkg_sub/names/co_display.tsv` | tên hiển thị của công ty theo mã chứng khoán | danh sách S&P 500 trên Wikipedia tiếng Anh (phiên bản ghi ở dòng đầu tệp), giấy phép CC BY-SA 4.0 |
| `data/finkg_vn/v1/` | FinKG-VN: nút, cạnh, cạnh suy ra bằng luật, bảng bí danh | `tinixai/ocr_annual_financials` trên Hugging Face: văn bản OCR báo cáo tài chính kiểm toán năm của doanh nghiệp niêm yết Việt Nam |
| `data/finlogicqa/` | FinLogicQA: câu hỏi, truy vấn chuẩn và đáp án trên FinKG | truy vấn sinh từ FinKG; câu hỏi do tác giả viết hoặc do mô hình ngôn ngữ soạn (ghi trong `docs/system.md`, `docs/test_protocol.md`) |
| `results/` | đầu ra phép đo và nhãn kiểm tra, một số tệp có trích đoạn văn bản nguồn | hai bộ dữ liệu trên |

Tệp `.pkl` trong `data/finreflectkg_sub/v1/` theo định dạng truy vấn của BetaE; chỉ nạp tệp pickle từ nguồn tin cậy.

## Lưu ý về chất lượng

- FainKG kế thừa lỗi trích xuất của FinReflectKG. Trên mẫu phân tầng 100 cạnh, 65,6% cạnh đúng hoàn toàn; riêng cạnh
  giữa hi công ty là 34%. Xem `docs/finreflectkg_sub.md`.
- FinKG-VN được trích bằng quy tắc; chất lượng từng quan hệ được đo trên ba mẫu báo cáo và ghi ở `docs/finkg_vn.md`,
  `docs/finkg_vn_quality_rules.md`. Cạnh `ceo_of` ngoài nhóm công ty lớn mang cờ `below_recall_threshold`.
- Dữ liệu chỉ phục vụ nghiên cứu. Đây không phải khuyến nghị đầu tư.
