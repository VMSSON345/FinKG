# Kết quả đánh giá và dữ liệu đối chiếu

Thư mục này lưu các báo cáo tổng hợp và dữ liệu kiểm định chính cho hai đồ thị (`FinKG`, `FinKG-VN`), hệ thống hỏi đáp (`FinKG-QA`), mô hình suy luận nhiều bước (`FinHRM-KG`) và kiểm tra vết suy luận.

Quy ước chung: mỗi cấu hình chạy một lần trên tập kiểm tra; tệp `.md` / `.txt` là bảng tóm tắt đọc trực tiếp, tệp `.json` / `.csv` là số liệu chi tiết, tệp `.tsv` / `.jsonl` là dữ liệu mẫu hoặc dự đoán từng câu.

## 1. Xây dựng và kiểm định đồ thị (`kg_construction/`)

| Thư mục | Nội dung chính | Tệp tiêu biểu |
|---|---|---|
| `kg_construction/finkg_edge_audit/` | Kiểm định thủ công mẫu 100 cạnh của `FinKG` | `summary.md`, `labels_final.tsv` |
| `kg_construction/finkg_ontology/` | Ontology `FinKG`, kiểm tra OWL 2 DL (ROBOT, HermiT) và thống kê xây dựng đồ thị | `ontology_stats.md`, `owl/` (`finreflectkg_sub.ttl`, `robot_profile_after.txt`, `robot_reason.txt`, `schema.png`), `thong_ke_quy_trinh_dung/stats.json` |
| `kg_construction/finkg_domain_rules/` | Luật miền (15 luật ứng viên, kiểm 60 cạnh suy ra, tác động lên tập kiểm định) | `luat_ung_vien/rule_stats_train.md`, `kiem_60_canh/` (`summary.md`, `sample_seed20261105.tsv`), `tac_dong_tap_kiem_dinh/` (`valid_phaseB.md`, `tier2_B2.md`) |
| `kg_construction/finkg_vn_extraction/` | Đánh giá chất lượng trình trích xuất `FinKG-VN` trên ba mẫu báo cáo tài chính | `vn100_hnx30_12_bao_cao/parser_eval_test_dashfix.json`, `cac_ma_con_lai_24_bao_cao/` (`dashfix/summary.md`, `parser_eval_ext_dashfix.json`), `chuc_danh_36_bao_cao/` (`parser_eval_off36.txt`, `parser_eval_off36.json`), `nam_2022_2023_24_bao_cao/` (`summary.md`, `parser_eval_hist.json`) |
| `kg_construction/finkg_vn_stats/` | Quy mô `FinKG-VN` (2024 và ba năm 2022–2024), cạnh suy ra và ontology | `do_thi_3_nam/stats.md`, `luat_kiem_soat_va_nganh/` (`inferred_stats.md`, `sector_hnx_stats.json`), `ontology/` (`stats.md`, `fibo_lookup.md`, `finkg_vn.ttl`, `robot_profile.txt`, `robot_reason.txt`) |

## 2. Hỏi đáp trên đồ thị (`qa_benchmarks/`)

| Thư mục | Nội dung chính | Tệp tiêu biểu |
|---|---|---|
| `qa_benchmarks/finlogicqa_audit/` | Kiểm nghĩa thủ công mẫu 72 câu `FinLogicQA` | `summary.txt`, `bang_ra_da_dien.csv` |
| `qa_benchmarks/finkg_en/` | Đánh giá hỏi đáp tiếng Anh trên `FinKG` (156 câu) và phân tích lỗi | `bang_tong_hop/` (`report.md`, `error_dump.md`), `tog_va_closed_book/report.md`, `bo_tien_de_ontology/abl_summary.json`, `tang_du_doan/tier2_decomp_p70.txt`, `cau_hoi/questions_d91_test.jsonl`, `du_doan_tung_cau/` |
| `qa_benchmarks/finkg_vn/` | Đánh giá hỏi đáp tiếng Việt trên `FinKG-VN` (132 câu) và phân tích lỗi | `bang_tong_hop/eval.md`, `phan_tich_loi/error_dump.md`, `questions.jsonl`, `questions_written.csv`, `queries_test.jsonl`, `du_doan_tung_cau/` |
| `qa_benchmarks/source_grounding/` | Đối chiếu đáp án cuối cùng với văn bản nguồn gốc (60 câu mỗi đồ thị) | `summary.md`, `nhan_finkg_da_dien.csv`, `nhan_finkgvn_lam_lai.csv` |

## 3. Phân tích mô hình suy luận nhiều bước (`hrm_analysis/`)

| Thư mục | Nội dung chính | Tệp tiêu biểu |
|---|---|---|
| `hrm_analysis/fb15k237/` | So sánh `UltraQuery`, `FinHRM-KG` và `TRM-KG` trên `FB15k-237` (BetaE và `+H`) | `tap_kiem_tra/test_summary.md`, `test_betae_*.csv`, `test_plush_*.json`, `tap_kiem_dinh/s1_*.csv` |
| `hrm_analysis/finkg_seeds/` | So sánh bật/tắt mô-đun H trên `FinKG` qua ba hạt giống ngẫu nhiên | `hat_giong_{0,1,2}/` (`*.csv`, `*4p4i*.json`) |
| `hrm_analysis/baseline_probes/` | Các phép thử thăm dò trước khi thiết kế mô-đun H (`M0a`–`M0d`) | `m0*_betae.json`, `m0*_plush.json`, `m0d.json`, `*_per_type.csv` |

## 4. Độ trung thực của vết suy luận (`trace_faithfulness/`)

| Thư mục | Nội dung chính | Tệp tiêu biểu |
|---|---|---|
| `trace_faithfulness/grounded_at_10/` | Đo độ neo nguồn `grounded@k` trên vết suy luận | `faithfulness.md` |
| `trace_faithfulness/manual_50_traces/` | Kiểm tra thủ công 50 vết suy luận trên `FinKG` | `summary.md`, `review_seed20261105.csv` |
