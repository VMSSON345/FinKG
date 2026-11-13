# FinKG: đồ thị tri thức tài chính, bộ câu hỏi FinLogicQA và hệ thống hỏi đáp FinKG-QA

*English summary.* This repository holds the code, data and results of an undergraduate thesis on neuro-symbolic
reasoning over financial knowledge graphs: two graphs (FinKG, filtered from FinReflectKG on S&P 500 10-K filings, and
FinKG-VN, extracted from Vietnamese audited financial statements), the FinLogicQA question sets, a two-tier question
answering system (FinKG-QA) that turns a natural-language question into a logical query with a local 8B language
model, and an evaluation of the Hierarchical Reasoning Model (HRM) mechanism on logical query answering, which gave a
negative result. Documentation is in Vietnamese.

## Kho này có gì

| Thành phần | Mô tả | Ở đâu |
|---|---|---|
| **FinKG** | Đồ thị lọc từ FinReflectKG (báo cáo 10-K của doanh nghiệp S&P 500, 2022–2024): 14.526 nút, 84.939 cạnh, 17 quan hệ; kèm truy vấn logic theo quy ước BetaE | `data/finreflectkg_sub/` (`v1/`: tập cạnh và truy vấn; `build/`: bảng nút và cạnh kèm nguồn), `docs/finreflectkg_sub.md`, `docs/ontology.md` |
| **FinKG-VN** | Đồ thị sở hữu, kiểm soát, lãnh đạo, kiểm toán và niêm yết của doanh nghiệp trên HOSE và HNX, trích bằng quy tắc từ báo cáo tài chính kiểm toán. Năm 2024: 4.839 nút, 6.872 cạnh lưu và 5.194 cạnh suy ra; ba năm 2022–2024: 5.888 nút, 17.326 dòng cạnh | `data/finkg_vn/v1/`, `docs/finkg_vn.md`, `docs/finkg_vn_ontology.md` |
| **FinLogicQA** | Câu hỏi tự nhiên kèm truy vấn logic chuẩn; ba tập kiểm tra: 156 câu tiếng Anh trên FinKG, 104 truy vấn có câu tiếng Anh và tiếng Việt trên FinKG, 132 câu tiếng Việt trên FinKG-VN | `data/finlogicqa/`, `results/finkg_vn/qa/`, `results/finkg_vn/qa2/`, `docs/test_protocol.md` |
| **FinKG-QA** | Hệ thống hỏi đáp hai tầng: bộ phân tích câu hỏi (Qwen3-8B chạy cục bộ, giải mã theo ngữ pháp, vòng kiểm tra), tầng ký hiệu thực thi chính xác trên đồ thị, tầng dự đoán dùng mạng nơ-ron cho đáp án nằm sau cạnh thiếu | `src/finhrm/queries/`, `src/finhrm/kg/`, `src/finhrm/demo/`, `docs/system.md`, `docs/dsl.md`, `docs/demo.md` |
| **FinHRM-KG** | Mô hình đưa vòng lặp hai mức của HRM vào thực thi truy vấn logic, cùng biến thể đối chứng một trạng thái | `src/finhrm/models/`, `src/finhrm/train/`, `docs/model.md`, `docs/m0.md` |

## Kết quả chính

Mỗi con số dưới đây là một lần chạy trên tập kiểm tra tương ứng; chi tiết, khoảng tin cậy và giới hạn ở `docs/system.md`,
`docs/finkg_vn.md` và `docs/model.md`.

| Phép đo | FinKG-QA | KB-BINDER(6)-R† |
|---|---|---|
| FinKG, 156 câu tiếng Anh: EM (coi quan hệ nghịch đảo là một) | 0,846 | 0,731 |
| FinKG, 156 câu tiếng Anh: F1 tập đáp án (tầng ký hiệu) | 0,743 | 0,670 |
| FinKG-VN, 132 câu tiếng Việt: EM (strict) | 0,856 | 0,811 |
| FinKG-VN, 132 câu tiếng Việt: F1 tập đáp án | 0,935 | 0,839 |

† Bản tự cài đặt, chạy bằng cùng mô hình Qwen3-8B; bài gốc dùng mô hình ngôn ngữ khác.

Ba điều cần biết khi đọc bảng:

- Trên FinKG-VN, chênh lệch về EM chưa đủ cỡ mẫu để kết luận; chênh lệch về F1 dồn ở truy vấn chuỗi ba bước.
- Đáp án chuẩn là đáp án của đồ thị, không phải của thực tế. Trên mẫu kiểm 100 cạnh của FinKG, 65,6% cạnh đúng hoàn
  toàn, 25,7% có quan hệ thật nhưng ghi chưa chuẩn, 8,7% không có cơ sở trong đoạn văn nguồn.
- Cơ chế HRM không giúp bài toán này: FinHRM-KG và biến thể đối chứng không hơn mô hình thực thi một lượt trên
  FB15k-237 lẫn FinKG. FinKG-QA vì vậy chạy không có mô-đun H.

## Cấu trúc thư mục

```
src/finhrm/     mã nguồn: extract (trình trích báo cáo), kg, queries, models, train, eval, demo
configs/        cấu hình thí nghiệm và đặc tả ontology (YAML, JSON)
data/           FinKG, FinKG-VN, FinLogicQA (xem DATA_LICENSE.md)
results/        kết quả của ba lượt đo cuối, ontology của hai đồ thị, các mẫu kiểm chất lượng
docs/           tài liệu mô tả dữ liệu, hệ thống, mô hình và giao thức đánh giá
docker/         Dockerfile cho môi trường huấn luyện và bản demo
```

Kết quả trong `results/`:

| Thư mục | Nội dung |
|---|---|
| `results/finlogicqa/d91/` | lượt đo 156 câu tiếng Anh trên FinKG: dự đoán từng câu (`run/`), báo cáo (`report/`), mẫu 100 cạnh kiểm trước khi gộp quan hệ nghịch đảo (`m2_sample/`) |
| `results/finkg_vn/qa2/test/` | lượt đo 132 câu tiếng Việt trên FinKG-VN: câu hỏi, dự đoán, bảng chấm |
| `results/finkg_vn/qa/` | 55 câu của lượt đo trước (dùng trong phép so gộp 187 câu) và kho ví dụ của bộ phân tích câu hỏi |
| `results/finhrm/` | so sánh bật và tắt mô-đun H trên FB15k-237 và FinKG |
| `results/v1_struct/ontology/`, `results/finkg_vn/ontology/` | ontology của FinKG và FinKG-VN (OWL, kết quả kiểm bằng ROBOT và HermiT) |
| `results/finreflectkg_sub/audit_d22/`, `results/rq2/rule_audit/` | mẫu kiểm 100 cạnh của FinKG và 60 cạnh suy ra bằng luật |
| `results/finkg_vn/test_eval*/`, `results/finkg_vn/edge_judge/` | các lượt đo trình trích của FinKG-VN và mẫu 150 cạnh do mô hình chấm |

## Những gì không có trong kho

- Dữ liệu gốc: văn bản OCR báo cáo tài chính (`tinixai/ocr_annual_financials` trên Hugging Face) và bộ FinReflectKG
  đầy đủ (`domyn/FinReflectKG`). Cách tải và phiên bản đã dùng ở `docs/data_card.md`.
- Điểm kiểm tra của mô hình (UltraQuery, tầng dự đoán B2, mô-đun H) và tệp mô hình Qwen3-8B dạng GGUF.
- Mã ULTRA: thêm dưới dạng submodule ở đúng commit đã dùng,

  ```bash
  git submodule add https://github.com/DeepGraphLearning/ULTRA third_party/ultra
  git -C third_party/ultra checkout 427966ad8ed60420eef034063d44f3153addff90
  ```
- Script chạy thí nghiệm, kết quả trung gian và bộ kiểm thử của quá trình phát triển (script dựng đồ thị, chạy và chấm
  các lượt đo, nhãn chuẩn của trình trích). Tài liệu trong `docs/` có chỗ dẫn tới tệp trong `scripts/`, `results/`,
  `tests/` không nằm trong kho này.

Vì thiếu các phần trên, kho này dùng để đọc dữ liệu, mã thư viện và kết quả đã lưu; chạy lại các phép đo, huấn luyện
và bản demo cần thêm script chạy, điểm kiểm tra và mô hình ngôn ngữ.

## Cài đặt và chạy

Môi trường xử lý dữ liệu (Python 3.11, không cần GPU):

```bash
conda env create -f environment.yml
conda activate finkg
```

Môi trường mô hình (PyTorch, PyTorch Geometric, ULTRA) dựng bằng `docker/Dockerfile`. Mã thư viện nằm trong
`src/finhrm/`; thêm `src` vào `PYTHONPATH` để import. Mô tả bản demo web ở `docs/demo.md`.

## Nguồn gốc nhãn và câu hỏi

Câu hỏi của ba tập kiểm tra do tác giả viết. Một phần dữ liệu phụ trợ do mô hình ngôn ngữ lớn soạn: kho ví dụ, tập
phát triển, bảng tên quen, và phần lớn nhãn dùng để đo chất lượng trình trích của FinKG-VN (mô hình soạn và kiểm
chéo). Từng tài liệu trong `docs/` ghi rõ phần nào do người làm, phần nào do mô hình làm.

Cách đọc các tài liệu trong `docs/` và `results/`, vốn là ghi chép trong lúc làm:

- "người dùng" là tác giả của khóa luận; "Claude" là trợ lý AI (Anthropic) đã hỗ trợ viết mã, soạn nháp và kiểm tra;
  "subagent", "Sonnet", "Opus" là các phiên bản mô hình Claude được giao việc phụ như soạn hoặc kiểm nhãn.
- Mã dạng `D` kèm số (D59, D91, …) là số thứ tự quyết định thiết kế trong sổ ghi quyết định nội bộ, không kèm trong
  kho.

## Giấy phép

- Dữ liệu trong `data/` và các tệp chứa trích đoạn văn bản nguồn trong `results/`: CC BY-NC 4.0,
  theo giấy phép của hai bộ dữ liệu gốc. Xem `DATA_LICENSE.md`.
- Mã nguồn: giấy phép MIT, xem `LICENSE`.

## Nguồn dữ liệu và mã nền

- FinReflectKG: `domyn/FinReflectKG` (Hugging Face), CC BY-NC 4.0.
- Văn bản OCR báo cáo tài chính Việt Nam: `tinixai/ocr_annual_financials` (Hugging Face), CC BY-NC 4.0.
- ULTRA và UltraQuery: https://github.com/DeepGraphLearning/ULTRA (MIT).
- FB15k-237 bản BetaE và FB15k-237+H: dùng để đánh giá FinHRM-KG, không kèm trong kho.
