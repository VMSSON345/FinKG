# Khảo sát rút gọn (cập nhật 2026-11-03)

Mục đích: chọn nhanh phương pháp tốt nhất hiện có làm nền và baseline, thay cho giai đoạn khảo sát dài trong đề cương. Đây là nguồn cho Chương 2. Các số liệu cần kiểm tra lại với bản chính thức của từng bài trước khi đưa vào khóa luận.

## 1. Trả lời truy vấn logic phức (CQA) trên FB15k-237, protocol BetaE

MRR (%). EPFO = trung bình 9 loại không phủ định; Neg = trung bình 5 loại có phủ định.

**Lưu ý protocol**: có hai họ số liệu không tương thích. QTO tự báo 33,5/15,5, còn FIT (ICLR'24) và NLISA (KDD'26) đo lại QTO được 27,4/13,4. Chỉ so trong cùng một protocol và tự chạy lại baseline.

| Phương pháp | Năm / Hội nghị | EPFO | Neg | Mã nguồn | Framework | Ghi chú |
|---|---|---|---|---|---|---|
| BetaE | 2020 NeurIPS | 20,9 | 5,5 | snap-stanford/KGReasoning | PyTorch | baseline nhúng kinh điển |
| GNN-QE | 2022 ICML | 26,8 | 10,2 | DeepGraphLearning/GNN-QE | TorchDrug | gần nhất với đề tài; TorchDrug đóng băng |
| LMPNN | 2023 ICLR | 24,1 | ~8 | HKUST-KnowComp/LMPNN | PyTorch | |
| CQD-A | 2023 NeurIPS | 25,7 | 10,7 | april-tools | PyTorch | |
| Q2T | 2023 EMNLP-F | 27,6 | 7,1 | YaooXu/Q2T | PyTorch | |
| QTO | 2023 ICML | 33,5 (tự báo) / 27,4 (FIT đo lại) | 15,5 / 13,4 | bys0318/QTO | PyTorch | cần ComplEx tiền huấn luyện, không có license |
| FIT | 2024 ICLR | 27,4 | 13,4 | HKUST-KnowComp/FIT | PyTorch | MIT |
| CLMPT | 2024 KDD | 25,9 | 7,9 | qianlima-lab/CLMPT | PyTorch | |
| UltraQuery | 2024 NeurIPS | 24,2 | 8,0 | DeepGraphLearning/ULTRA | PyG | **chọn làm mã nền** |
| CKGC | 2024 preprint | 34,8 | 25,3 | changyi7231/CKGC | PyTorch | cần xác minh khả năng tái lập |
| NLISA | 2026 KDD | 27,0 | 13,2 | HKUST-KnowComp/NLISA_KDD2026 | PyTorch | |

Xu hướng 2024–2026: tìm kiếm ký hiệu trên KGE tiền huấn luyện (QTO, FIT, NLISA) và phê phán benchmark. Bài "Is Complex Query Answering Really Complex?" (arXiv:2410.12537) cho thấy phần lớn truy vấn test quy về link prediction một bước và đề xuất bộ FB15k-237+H.

## 2. Lựa chọn mã nền

**Chọn `DeepGraphLearning/ULTRA` (nhánh UltraQuery)**:
- MIT, dựa trên PyTorch Geometric.
- Đã có GNN điều kiện kiểu NBFNet (dùng làm mô-đun L), toán tử logic mờ t-norm tích, loader FB15k-237/NELL995 BetaE.
- Yêu cầu gốc: Python 3.9, torch 2.1, PyG 2.4, kernel CUDA `rspmm` biên dịch lúc chạy. Kế hoạch dùng torch 2.4 + PyG 2.5 trong Docker.

Không chọn:
- **GNN-QE repo**: phụ thuộc TorchDrug 0.2.1 (07/2023, Python < 3.11), không còn bảo trì. Vẫn dùng GNN-QE làm baseline nhưng cài lại trên mã PyG.
- **QTO/FIT**: là baseline tốt nhưng dựa trên tối ưu lúc suy luận với ma trận kề nơ-ron dày, khó gắn bộ lập kế hoạch học được.

## 3. Suy luận đệ quy tiềm ẩn: HRM và TRM

- **HRM** (sapientinc/HRM, Apache-2.0): 27M tham số, cần FlashAttention và extension `adam-atan2`, mặc định 8 GPU. Chỉ đọc mã để lấy đúng công thức giám sát sâu, gradient một bước, đầu Q. Không import.
- **TRM** (arXiv:2510.04871, MIT): một mạng 2 lớp đệ quy, bỏ gradient một bước, Sudoku-Extreme 87% so với HRM 55%. Repo đã archive 04/2026.
- **Phân tích ARC Prize về HRM** (arcprize.org/blog/hrm-analysis): Transformer cùng cỡ chỉ kém khoảng 5 điểm; **vòng tinh chỉnh ngoài là yếu tố chính**; huấn luyện với nhiều vòng quan trọng hơn số vòng lúc suy luận; ACT gần tương đương số bước cố định.
- **Dissecting HRM** (arXiv:2609.22197, 08/2026): Transformer đệ quy một trạng thái tương đương HRM; HRM về bản chất là tinh chỉnh lặp có ràng buộc.

Hệ quả thiết kế: biện minh việc tách H/L bằng cấu trúc CQA (H lập kế hoạch trên đồ thị tính toán, L thực thi phép chiếu). Bắt buộc có ablation một mạng đệ quy đơn cùng số tham số (RQ4). Ưu tiên giám sát sâu và vòng tinh chỉnh ngoài.

Chưa tìm thấy công trình nào áp dụng HRM/TRM cho đồ thị tri thức. Khoảng trống của đề tài còn nguyên.

## 4. KG tài chính

| Bộ dữ liệu | Quy mô | Ghi chú |
|---|---|---|
| FinReflectKG (domyn, HF) | 17,5 triệu bộ ba, 743 công ty S&P 500, 10-K 2014–2024, 24 loại thực thể, 29 quan hệ, parquet 1,67 GB | CC BY-NC 4.0. **Dùng**: lọc thành FinReflectKG-sub làm KG tài chính thứ hai |
| FinDKG | 13.645 thực thể, 15 quan hệ, 144 nghìn bộ bốn (bản `FinDKG/`; bản `FinDKG-full` phủ 2018–2022 theo `time2id.txt`, không phải 1999–2023 như ghi trước đây), đã chia theo thời gian | GPL-3.0. **Dùng**: kiểm tra tính tổng quát, quan hệ sự kiện |
| FinKario | báo cáo phân tích tiếng Trung, 19 quan hệ | dữ liệu qua Google Drive |
| KG doanh nghiệp VN | **không có bộ mở** | tự xây FinKG-VN là đóng góp dữ liệu |

## 5. Công cụ tiếng Việt và LLM

- `underthesea` 9.x (Apache-2.0, còn bảo trì): tách từ, NER. `pyvi` và `VnCoreNLP` cũ, không còn cập nhật.
- Chuẩn hóa tên công ty: luật bỏ tiền tố pháp lý (CTCP, Công ty Cổ phần, TNHH, …) + đối chiếu bảng mã niêm yết + `rapidfuzz`. Không dựa vào NER.
- Bộ phân tích truy vấn NL→DSL và baseline Think-on-Graph: LLM mở ≤ 8B chạy local, mặc định Qwen3-8B (Q4), dự phòng Sailor2-8B. Dùng giải mã ràng buộc theo ngữ pháp DSL để model nhỏ luôn sinh truy vấn đúng cú pháp.
- Trích xuất đoạn văn tự do khi xây KG: Claude API, có cache.

## 6. Baseline sẽ chạy

1. GNN-QE-style (cài trên mã ULTRA) — kiến trúc gần nhất.
2. UltraQuery — cùng mã nền, khớp số tham số.
3. QTO hoặc FIT — neuro-symbolic mạnh nhất có mã.
4. BetaE — baseline nhúng kinh điển.
5. Biến thể TRM (một mạng đệ quy) — cho RQ4.
6. Think-on-Graph với Qwen3-8B trên FinLogicQA — baseline LLM + KG, cùng model với bộ phân tích truy vấn.

## Nguồn

- QTO: https://arxiv.org/abs/2212.09567
- FIT: https://arxiv.org/abs/2304.07063
- UltraQuery: https://arxiv.org/abs/2404.07198 — mã: https://github.com/DeepGraphLearning/ULTRA
- CKGC: https://arxiv.org/abs/2410.07165
- Q2T: https://arxiv.org/abs/2310.11246
- CLMPT: https://arxiv.org/abs/2402.12954
- NLISA: https://arxiv.org/abs/2505.08155
- Is CQA really complex?: https://arxiv.org/abs/2410.12537
- GNN-QE: https://github.com/DeepGraphLearning/GNN-QE — TorchDrug trên PyPI: https://pypi.org/project/torchdrug/
- HRM: https://arxiv.org/abs/2506.21734 — https://github.com/sapientinc/HRM
- TRM: https://arxiv.org/abs/2510.04871 — https://github.com/SamsungSAILMontreal/TinyRecursiveModels
- ARC Prize HRM analysis: https://arcprize.org/blog/hrm-analysis
- Dissecting HRM: https://arxiv.org/abs/2609.22197
- FinReflectKG: https://huggingface.co/datasets/domyn/FinReflectKG
- FinDKG: https://github.com/xiaohui-victor-li/FinDKG
- FinKario: https://github.com/Jackson906E/FinKario
- underthesea: https://github.com/undertheseanlp/underthesea
- Dữ liệu OCR: https://huggingface.co/datasets/tinixai/ocr_annual_financials
