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
| **FinKG** | Đồ thị lọc từ FinReflectKG (báo cáo 10-K của doanh nghiệp S&P 500, 2022–2024): 14.526 nút, 84.939 cạnh, 17 quan hệ; kèm truy vấn logic theo quy ước BetaE | `data/finreflectkg_sub/` (`v1/`: tập cạnh và truy vấn; `build/`: bảng nút và cạnh kèm nguồn), `evaluation/kg_construction/` (`finkg_edge_audit/`, `finkg_ontology/`) |
| **FinKG-VN** | Đồ thị sở hữu, kiểm soát, lãnh đạo, kiểm toán và niêm yết của doanh nghiệp trên HOSE và HNX, trích bằng quy tắc từ báo cáo tài chính kiểm toán. Năm 2024: 4.839 nút, 6.872 cạnh lưu và 5.194 cạnh suy ra; ba năm 2022–2024: 5.888 nút, 17.326 dòng cạnh | `data/finkg_vn/v1/`, `evaluation/kg_construction/` (`finkg_vn_extraction/`, `finkg_vn_stats/`) |
| **FinLogicQA** | Câu hỏi tự nhiên kèm truy vấn logic chuẩn; ba tập kiểm tra: 156 câu tiếng Anh trên FinKG, 104 truy vấn có câu tiếng Anh và tiếng Việt trên FinKG, 132 câu tiếng Việt trên FinKG-VN | `data/finlogicqa/`, `results/finkg_vn/`, `evaluation/qa_benchmarks/` |
| **FinKG-QA** | Hệ thống hỏi đáp hai tầng: bộ phân tích câu hỏi (Qwen3-8B chạy cục bộ, giải mã theo ngữ pháp, vòng kiểm tra), tầng ký hiệu thực thi chính xác trên đồ thị, tầng dự đoán dùng mạng nơ-ron cho đáp án nằm sau cạnh thiếu | `src/finhrm/queries/`, `src/finhrm/kg/`, `src/finhrm/demo/`, `evaluation/qa_benchmarks/` |
| **FinHRM-KG** | Mô hình đưa vòng lặp hai mức của HRM vào thực thi truy vấn logic, cùng biến thể đối chứng một trạng thái | `src/finhrm/models/`, `src/finhrm/train/`, `evaluation/hrm_analysis/` |

## Kết quả chính

Mỗi con số dưới đây là một lần chạy trên tập kiểm tra tương ứng; chi tiết và khoảng tin cậy xem ở `evaluation/` (`qa_benchmarks/` và `hrm_analysis/`).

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
evaluation/     kết quả thực nghiệm và dữ liệu kiểm định chính theo từng nhóm bài toán
kg_viewer/      trình xem toàn cảnh hai đồ thị bằng WebGL (mở trực tiếp `viewer.html`, không cần server)
results/        tệp ví dụ few-shot và câu hỏi mẫu của FinKG-VN phục vụ bản demo (`qa/fewshot/`, `qa2/test/`)
docker/         Dockerfile cho môi trường huấn luyện và bản demo
```

Chỉ mục chi tiết từng nhóm kết quả và dữ liệu đối chiếu xem tại `evaluation/README.md`. Thư mục `results/` chỉ giữ hai tệp mà mã bản demo đọc trực tiếp (`results/finkg_vn/qa/fewshot/questions.jsonl` và `results/finkg_vn/qa2/test/questions.jsonl`).

## Những gì không có trong kho

- Dữ liệu gốc: văn bản OCR báo cáo tài chính (`tinixai/ocr_annual_financials` trên Hugging Face) và bộ FinReflectKG
  đầy đủ (`domyn/FinReflectKG`).
- Điểm kiểm tra của UltraQuery và mô-đun H, tệp mô hình Qwen3-8B dạng GGUF và llama.cpp. Điểm kiểm tra của tầng
  dự đoán (B2) có trong kho để chạy bản demo (`models/b2_finkg/best.pt`).
- Mã ULTRA: thêm dưới dạng submodule ở đúng commit đã dùng,

  ```bash
  git submodule add https://github.com/DeepGraphLearning/ULTRA third_party/ultra
  git -C third_party/ultra checkout 427966ad8ed60420eef034063d44f3153addff90
  ```
- Script chạy thí nghiệm, kết quả trung gian và bộ kiểm thử của quá trình phát triển (script dựng đồ thị, huấn luyện và
  kiểm thử tự động). `scripts/` chỉ giữ sáu tệp phục vụ bản demo.

Vì thiếu các phần trên, kho này dùng để đọc dữ liệu, mã thư viện, kết quả đã lưu và chạy bản demo; chạy lại các phép
đo và huấn luyện cần thêm script chạy và điểm kiểm tra.

## Cài đặt và chạy

Môi trường xử lý dữ liệu (Python 3.11, không cần GPU):

```bash
conda env create -f environment.yml
conda activate finkg
```

Môi trường mô hình (PyTorch, PyTorch Geometric, ULTRA) dựng bằng `docker/Dockerfile`. Mã thư viện nằm trong
`src/finhrm/`; thêm `src` vào `PYTHONPATH` để import.

## Chạy bản demo

Bản demo là trang web cục bộ (http://localhost:8000): câu hỏi tiếng Anh hoặc tiếng Việt → truy vấn DSL (Qwen3-8B) →
tầng ký hiệu kèm đoạn 10-K nguồn → tầng dự đoán, cùng vết suy luận. Ô chọn đồ thị cạnh ô nhập câu hỏi chuyển sang
FinKG-VN: câu hỏi tiếng Việt về công ty niêm yết Việt Nam, chỉ có tầng ký hiệu (FinKG-VN không có tầng dự đoán), mỗi
cạnh dẫn về tệp báo cáo tài chính và số trang. Các tệp dữ liệu bản demo đọc đều có
trong kho: đồ thị (`data/finreflectkg_sub/`), đoạn văn nguồn của từng cạnh và phạm vi quan hệ cho vòng kiểm tra
(`data/finreflectkg_sub/demo/`), ví dụ và câu hỏi mẫu (`data/finlogicqa/`), đặc tả ontology
(`configs/data/finreflectkg_sub_ontology.yaml`), điểm kiểm tra tầng dự đoán (`models/b2_finkg/best.pt`). Với FinKG-VN:
đồ thị năm 2024 và cạnh suy ra bằng luật kiểm soát (`data/finkg_vn/v1/graph/`), tên chính thức và bảng tên quen
(`data/finkg_vn/v1/alias/`), ví dụ few-shot (`results/finkg_vn/qa/fewshot/`), 132 câu kiểm tra dùng làm câu ví dụ
(`results/finkg_vn/qa2/test/questions.jsonl`), đặc tả ontology (`configs/data/finkg_vn_ontology.yaml`).

Cách 1, chỉ tầng ký hiệu (không cần GPU hay Docker; môi trường `finkg`):

```bash
PYTHONPATH=src python scripts/demo_server.py --no_tier2 --port 8000 --llm http://127.0.0.1:8080
```

Không có llama-server thì trang vẫn chạy truy vấn DSL gõ tay và nút "DSL chuẩn" của các câu ví dụ.

Cách 2, đầy đủ (Windows, Git Bash, GPU NVIDIA khoảng 8 GB, Docker Desktop):

1. Thêm ULTRA (lệnh ở mục "Những gì không có trong kho").
2. Dựng image: `docker build -t finhrm:0.1 -f docker/Dockerfile docker`, rồi
   `docker build -t finhrm-demo:0.1 -f docker/Dockerfile.demo docker`.
3. Tải llama.cpp bản b12121 (bản Windows CUDA 12.4, gồm cả các tệp DLL CUDA) vào `data/tools/llama.cpp-b12121/`
   và `Qwen3-8B-Q4_K_M.gguf` (Hugging Face `Qwen/Qwen3-8B-GGUF`, bản đã dùng: revision `7c41481f`) vào
   `data/models/Qwen3-8B-GGUF/`.
4. Chạy `bash scripts/run_demo.sh` (bật llama-server rồi container; lần đầu nạp mất khoảng 1 phút).

Nếu llama.cpp, mô hình Qwen hoặc ULTRA đã có ở chỗ khác trên máy thì không cần chép vào kho, truyền đường dẫn qua
biến môi trường:

```bash
LLAMA=D:/duong/dan/llama-server.exe MODEL=D:/duong/dan/Qwen3-8B-Q4_K_M.gguf ULTRA_DIR=D:/duong/dan/ULTRA \
  bash scripts/run_demo.sh
```

Tầng ký hiệu của bản demo dùng đồ thị gộp theo tiên đề nghịch đảo và đối xứng cùng hai luật H1, H2, đúng cấu hình của
lượt đo 156 câu tiếng Anh. Phần câu hỏi tiếng Việt trên FinKG của bản demo chưa được đo độ chính xác.

Nhánh FinKG-VN gọi đúng bộ phân tích câu hỏi bản 2 đã đo trên 132 câu (chế độ suy nghĩ: cấu hình chính, có suy nghĩ
và vòng kiểm tra; chế độ nhanh: vòng kiểm tra, không suy nghĩ), bộ liên kết thực thể có bảng tên quen, tầng ký hiệu
trên đồ thị năm 2024 cộng cạnh `controls`, `in_group` suy ra bằng luật. Kho không kèm bộ đệm phản hồi của mô hình, nên
lần đầu hỏi mỗi câu Qwen3-8B được gọi lại (khoảng 15–20 giây ở chế độ suy nghĩ) và kết quả có thể khác lượt đo vì chế
độ suy nghĩ có lấy mẫu. `--no_finkg_vn` chạy bản demo chỉ với FinKG.

Trên máy 16 GB RAM, nên bật Docker Desktop trước rồi mới bật llama-server: nếu llama-server đã chiếm bộ nhớ, máy ảo
WSL của Docker có thể không khởi động được (lỗi `0x800705aa`).

## Nguồn gốc nhãn và câu hỏi

Câu hỏi của ba tập kiểm tra do tác giả viết. Một phần dữ liệu phụ trợ do mô hình ngôn ngữ lớn hỗ trợ soạn hoặc kiểm chéo
(ví dụ few-shot, bảng tên quen, nhãn đối chiếu ban đầu của trình trích `FinKG-VN`). Trong một số báo cáo gốc ở
`evaluation/`, "người dùng" chỉ tác giả, "Claude" / "subagent" chỉ trợ lý AI hỗ trợ kiểm tra, còn mã dạng `D...` là
mã quy ước ghi chú kỹ thuật nội bộ.

## Giấy phép

- Dữ liệu trong `data/` và các tệp đối chiếu trong `evaluation/`: CC BY-NC 4.0,
  theo giấy phép của hai bộ dữ liệu gốc. Xem `DATA_LICENSE.md`.
- Mã nguồn: giấy phép MIT, xem `LICENSE`.

## Nguồn dữ liệu và mã nền

- FinReflectKG: `domyn/FinReflectKG` (Hugging Face), CC BY-NC 4.0.
- Văn bản OCR báo cáo tài chính Việt Nam: `tinixai/ocr_annual_financials` (Hugging Face), CC BY-NC 4.0.
- ULTRA và UltraQuery: https://github.com/DeepGraphLearning/ULTRA (MIT).
- FB15k-237 bản BetaE và FB15k-237+H: dùng để đánh giá FinHRM-KG, không kèm trong kho.
