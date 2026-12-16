# FinKG — Hỏi đáp và suy luận logic trên đồ thị tri thức tài chính

FinKG là kho mã nguồn, dữ liệu và kết quả của một khóa luận về hỏi đáp kết hợp suy luận ký hiệu và dự đoán bằng mạng nơ-ron trên đồ thị tri thức tài chính. Nghiên cứu khảo sát ba vấn đề: xây dựng đồ thị có thể truy xuất nguồn, chuyển câu hỏi tự nhiên thành truy vấn logic và đánh giá liệu cơ chế suy luận phân cấp có cải thiện việc tìm đáp án khi đồ thị thiếu cạnh.

*English summary.* This repository contains two financial knowledge graphs derived from U.S. 10-K filings and Vietnamese audited financial statements, the FinLogicQA question sets, and FinKG-QA, a system that maps natural-language questions to executable logical queries. The evaluation covers query accuracy, answer quality against the graphs and their source documents, and the effect of hierarchical reasoning on logical query answering.

## 1. Dữ liệu và phạm vi nghiên cứu

| Đồ thị | Nguồn và phạm vi | Quy mô bản phát hành |
| --- | --- | --- |
| **FinKG** | Tập con của FinReflectKG, xây dựng từ báo cáo 10-K giai đoạn 2022–2024 của doanh nghiệp S&P 500. | 14.526 nút, 84.939 cạnh, 17 quan hệ gốc. Dữ liệu theo định dạng BetaE mã hóa thêm chiều nghịch đảo, thành 34 mã quan hệ. [Dữ liệu](data/finreflectkg_sub/) |
| **FinKG-VN, năm 2024** | Báo cáo tài chính kiểm toán của doanh nghiệp niêm yết trên HOSE và HNX, bổ sung dữ liệu có cấu trúc về ngành và sàn niêm yết. | 4.839 nút, 6.872 dòng cạnh lưu và 5.194 dòng cạnh suy ra. Đây là bản dùng để đánh giá hỏi đáp và chạy demo FinKG-VN. [Dữ liệu](data/finkg_vn/v1/graph/) |
| **FinKG-VN, 2022–2024** | Bản nhiều năm của FinKG-VN, lưu năm báo cáo trên từng dòng cạnh. | 5.888 nút và 17.326 dòng cạnh lưu. Một bộ ba có thể xuất hiện ở nhiều năm. [Dữ liệu](data/finkg_vn/v1/graph_3y/) |

Quy mô được đếm từ các bảng TSV phát hành, bỏ dòng tiêu đề. Các báo cáo dựng FinKG-VN ghi lại thống kê ở những bước xử lý cụ thể, vì vậy số liệu có thể khác với các bảng hiện có trong kho. [Thống kê xây dựng đồ thị](evaluation/README.md#1-xây-dựng-và-kiểm-định-đồ-thị-kg_construction)

**FinLogicQA** lưu câu hỏi tự nhiên và truy vấn logic chuẩn. Ba tập được mô tả trong nghiên cứu gồm [156 câu tiếng Anh trên FinKG](data/finlogicqa/en_v1/questions_d91_test.jsonl), [104 truy vấn trên FinKG có cách diễn đạt tiếng Anh](data/finlogicqa/en_v1/questions_d78_test.jsonl) và [tiếng Việt](data/finlogicqa/vi_v1/questions_d78_test.jsonl), cùng [132 câu tiếng Việt trên FinKG-VN](evaluation/qa_benchmarks/finkg_vn/questions.jsonl). Tác giả viết câu hỏi của ba tập này. Một số dữ liệu phụ trợ, như ví dụ few-shot, bí danh và nhãn đối chiếu ban đầu, có sự hỗ trợ của mô hình ngôn ngữ. [Kiểm định câu hỏi](evaluation/qa_benchmarks/finlogicqa_audit/summary.txt)

## 2. Phương pháp

1. **Xây dựng đồ thị.** FinKG lọc các bộ ba của FinReflectKG, chuẩn hóa tên và quan hệ, đồng thời lưu tham chiếu về tài liệu 10-K. FinKG-VN trích xuất quan hệ từ văn bản OCR bằng quy tắc, chuẩn hóa thực thể và lưu tệp báo cáo, số trang hoặc bảng nguồn tùy loại cạnh. Hai đồ thị có đặc tả ontology và các phép kiểm định dữ liệu riêng. [Mã trích xuất](src/finhrm/extract/) · [Cấu hình dữ liệu](configs/data/) · [Kiểm định đồ thị](evaluation/kg_construction/)
2. **Biên dịch câu hỏi.** Qwen3-8B chạy cục bộ qua llama.cpp để sinh truy vấn trong ngôn ngữ chuyên biệt FinLogic DSL. Hệ thống dùng ngữ pháp để ràng buộc đầu ra, liên kết tên với thực thể, kiểm tra truy vấn và thử sửa khi cần. DSL biểu diễn các phép duyệt quan hệ, hội, tuyển và phủ định trong phạm vi trình biên dịch hỗ trợ. [Mã xử lý truy vấn](src/finhrm/queries/)
3. **Thực thi và truy xuất bằng chứng.** Tầng ký hiệu thực thi truy vấn trên đồ thị và truy vết các cạnh hỗ trợ đáp án. Cấu hình FinKG cho tiếng Anh dùng đồ thị gộp theo tiên đề nghịch đảo và đối xứng, bổ sung hai luật miền. FinKG-VN dùng đồ thị năm 2024 với các cạnh `controls` và `in_group` suy ra bằng luật. [Thực thi ký hiệu](src/finhrm/kg/symbolic.py) · [Cấu hình FinKG](src/finhrm/demo/kg_merged.py) · [Cấu hình FinKG-VN](src/finhrm/demo/kg_vn.py)
4. **Xếp hạng đáp án và kiểm tra cơ chế HRM.** Trên FinKG, tầng B2 dùng QueryNBFNet theo kiểu GNN-QE để xếp hạng các ứng viên có thể nằm sau cạnh thiếu. Trong thí nghiệm riêng, FinHRM-KG dùng vòng lặp hai mức của Hierarchical Reasoning Model (HRM), được so sánh với biến thể một trạng thái TRM-KG và bộ thực thi một lượt. Demo FinKG-VN dùng tầng ký hiệu. [Mã mô hình](src/finhrm/models/) · [Phân tích HRM](evaluation/hrm_analysis/)

## 3. Thiết kế đánh giá và kết quả

### Hỏi đáp theo đáp án chuẩn trên đồ thị

EM (*exact match*) đo mức khớp giữa truy vấn sinh ra và truy vấn chuẩn theo quy ước của từng tập. F1 đo mức trùng giữa hai tập đáp án. Các điểm dưới đây là trung bình theo loại truy vấn trên từng tập kiểm tra, với một lượt chạy cho mỗi cấu hình được trình bày. Cột cuối ghi chênh lệch FinKG-QA trừ mô hình đối chiếu, kèm khoảng tin cậy 95% từ bootstrap ghép cặp, phân tầng theo loại truy vấn. KB-BINDER(6)-R là bản cài đặt lại dùng cùng mô hình Qwen3-8B.

| Tập kiểm tra và chỉ số | FinKG-QA | KB-BINDER(6)-R | Chênh lệch [KTC 95%] |
| --- | ---: | ---: | ---: |
| FinKG, 156 câu tiếng Anh · EM theo tiên đề của đồ thị gộp | 0,846 | 0,731 | +0,115 [+0,045; +0,186] |
| FinKG, 156 câu tiếng Anh · F1 tầng ký hiệu | 0,743 | 0,670 | +0,073 [+0,024; +0,125] |
| FinKG-VN, 132 câu tiếng Việt · EM khớp chặt | 0,856 | 0,811 | +0,045 [−0,030; +0,121] |
| FinKG-VN, 132 câu tiếng Việt · F1 tầng ký hiệu | 0,935 | 0,839 | +0,096 [+0,038; +0,156] |

Khoảng tin cậy của chênh lệch EM trên FinKG-VN chứa 0. Trên FinKG, khi bổ sung B2 ở ngưỡng 10 ứng viên, độ bao phủ đáp án khó (*hard recall*) tăng từ 0,014 lên 0,193, còn F1 giảm từ 0,743 xuống 0,596. Đáp án khó là các đáp án cần thông tin ngoài phần đồ thị đã quan sát theo giao thức chấm. [Báo cáo FinKG](evaluation/qa_benchmarks/finkg_en/bang_tong_hop/report.md) · [Báo cáo FinKG-VN](evaluation/qa_benchmarks/finkg_vn/bang_tong_hop/eval.md)

### Đối chiếu với tài liệu nguồn

Kiểm định phân tầng 100 cạnh FinKG ước lượng tỷ lệ cạnh đúng hoàn toàn là 0,66 theo trọng số của đồ thị (KTC bootstrap 95% [0,55; 0,75]). Trong phép đối chiếu đáp án với văn bản gốc, mỗi đồ thị có mẫu 60 câu. Trong số câu hệ thống trả được đáp án, 19/53 câu trên FinKG và 50/57 câu trên FinKG-VN được chấm đúng. Kết quả FinKG-VN dùng nhãn sau khi rà soát lại 13 câu. Các tỷ lệ này dùng mẫu và tiêu chí chấm khác với F1 trong bảng trên. [Kiểm định cạnh](evaluation/kg_construction/finkg_edge_audit/summary.md) · [Đối chiếu đáp án](evaluation/qa_benchmarks/source_grounding/summary.md) · [Kiểm định vết suy luận](evaluation/trace_faithfulness/)

### Tác động của suy luận phân cấp

Trên FB15k-237, FinHRM-KG đạt MRR lọc thấp hơn UltraQuery ở cả bản BetaE và bản +H. Trên FinKG, chênh lệch MRR trung bình theo loại truy vấn so với B2 dao động từ khoảng −0,0003 đến +0,0021 qua ba hạt giống. Kết quả cho thấy mức cải thiện nhỏ và phụ thuộc cấu hình trong phạm vi thí nghiệm. FinKG-QA dùng B2 một lượt. [Kết quả FB15k-237](evaluation/hrm_analysis/fb15k237/tap_kiem_tra/test_summary.md) · [Kết quả FinKG qua ba hạt giống](evaluation/hrm_analysis/finkg_seeds/)

## 4. Chạy demo

Mở [kg_viewer/viewer.html](kg_viewer/viewer.html) trong trình duyệt hỗ trợ WebGL để xem hai đồ thị. Giao diện hỏi đáp có thể chạy riêng bằng các lệnh dưới đây tại thư mục gốc của kho.

### Chạy tầng ký hiệu

```bash
conda env create -f environment.yml
conda activate finkg
python scripts/demo_server.py --no_tier2 --host 127.0.0.1 --port 8000 --llm http://127.0.0.1:8080
```

Mở [http://localhost:8000](http://localhost:8000). Có thể nhập DSL trực tiếp hoặc chọn **DSL chuẩn** ở câu ví dụ. Để nhập câu hỏi tự nhiên, chạy thêm `llama-server` với Qwen3-8B tại địa chỉ truyền qua `--llm`. Môi trường tầng ký hiệu dùng Python 3.11 và có thể chạy trên CPU. [Tệp môi trường](environment.yml) · [Máy chủ demo](scripts/demo_server.py)

### Chạy thêm tầng dự đoán B2 cho FinKG

Quy trình đã được cấu hình cho Windows, Git Bash, Docker Desktop và GPU NVIDIA. Điểm kiểm tra B2 nằm tại [models/b2_finkg/best.pt](models/b2_finkg/best.pt). Trên bản sao mới, lấy mã ULTRA theo commit dùng trong thí nghiệm và dựng hai image Docker.

```bash
git clone https://github.com/DeepGraphLearning/ULTRA.git third_party/ultra
git -C third_party/ultra checkout 427966ad8ed60420eef034063d44f3153addff90
docker build -t finhrm:0.1 -f docker/Dockerfile docker
docker build -t finhrm-demo:0.1 -f docker/Dockerfile.demo docker
```

Tải bản Windows CUDA 12.4 của llama.cpp `b12121` và tệp `Qwen3-8B-Q4_K_M.gguf` từ `Qwen/Qwen3-8B-GGUF` (revision dùng trong thí nghiệm là `7c41481f`). Script mặc định tìm chúng ở `data/tools/llama.cpp-b12121/` và `data/models/Qwen3-8B-GGUF/`. Có thể dùng các tài nguyên đã cài ở vị trí khác bằng cách truyền đường dẫn như sau. [Bản phát hành llama.cpp](https://github.com/ggml-org/llama.cpp/releases/tag/b12121) · [Qwen3-8B-GGUF](https://huggingface.co/Qwen/Qwen3-8B-GGUF)

```bash
LLAMA=D:/duong-dan/llama-server.exe MODEL=D:/duong-dan/Qwen3-8B-Q4_K_M.gguf \
  ULTRA_DIR=D:/duong-dan/ULTRA bash scripts/run_demo.sh
```

Nếu tài nguyên nằm ở các đường dẫn mặc định, chạy `bash scripts/run_demo.sh`. Cấu hình suy nghĩ của bộ phân tích có lấy mẫu, nên câu trả lời khi chạy lại có thể khác với dự đoán đã lưu. [Script khởi động](scripts/run_demo.sh)

## 5. Đối chiếu kết quả và phạm vi tái lập

| Thư mục | Nội dung dùng để đối chiếu |
| --- | --- |
| [`data/`](data/) | Đồ thị, bảng ánh xạ thực thể và quan hệ, phân chia train/valid/test của FinKG, câu hỏi, truy vấn chuẩn và dữ liệu bằng chứng dùng trong demo. |
| [`evaluation/`](evaluation/README.md) | Báo cáo, dự đoán theo từng câu, nhãn kiểm định và phân tích lỗi. |
| [`src/finhrm/`](src/finhrm/) và [`configs/`](configs/) | Mã xử lý dữ liệu, thực thi truy vấn, huấn luyện, đánh giá và cấu hình thí nghiệm. |
| [`scripts/`](scripts/) và [`results/finkg_vn/`](results/finkg_vn/) | Điểm vào của demo, ví dụ few-shot và câu hỏi mẫu được máy chủ đọc trực tiếp. |

Kho cung cấp dữ liệu đã xử lý và đầu ra đã lưu để đọc, đối chiếu kết quả và chạy demo. Tái lập toàn bộ thí nghiệm cần thêm dữ liệu nguồn đầy đủ, các script dựng đồ thị và chạy phép đo, cùng checkpoint UltraQuery và mô-đun H. Hai bộ FB15k-237 dùng để đánh giá HRM cũng cần được chuẩn bị riêng.

## 6. Nguồn và giấy phép

- **Mã nguồn** phát hành theo giấy phép MIT. [LICENSE](LICENSE)
- **Dữ liệu phái sinh** sử dụng CC BY-NC 4.0 theo giấy phép nguồn. Bảng tên hiển thị S&P 500 có điều khoản ghi nguồn riêng. [DATA_LICENSE.md](DATA_LICENSE.md)
- **Nguồn dữ liệu gốc** gồm FinReflectKG và kho văn bản OCR báo cáo tài chính kiểm toán Việt Nam. [FinReflectKG](https://huggingface.co/datasets/domyn/FinReflectKG) · [ocr_annual_financials](https://huggingface.co/datasets/tinixai/ocr_annual_financials)
