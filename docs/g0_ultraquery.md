# Cổng G0: UltraQuery trên FB15k-237 (bản BetaE)

**Ngày:** 03/11/2026. **Kết quả:** chạy được, số đo khớp bài báo trong khoảng 0,2–0,6 điểm. **Cổng G0 đạt** (cùng với 0 file OCR rỗng, `docs/data_card.md`).
**Kết quả thô:** `results/g0/ultraquery_fb15k237_test.csv`. Log: `outputs/ultraquery/fb15k237_ultraquery_bs32.log` (không commit).

## 1. Đây không phải zero-shot

Checkpoint `ckpts/ultraquery.pth` được huấn luyện trên truy vấn train của chính `FB15k237LogicalQuery` (README ULTRA; bài UltraQuery Bảng 11 ghi FB15k-237 là đồ thị "on which the model was trained"). Lần chạy này vì vậy là **suy luận trong phân phối trên tập test**, không phải zero-shot. Số 24,2 / 8,0 trong bài cũng là số trong phân phối. Không có checkpoint ULTRA nào zero-shot thật với FB15k-237: cả `ultra_3g/4g/50g` đều tiền huấn luyện link prediction trên đồ thị này.

Hệ quả cho khóa luận: khi so FinHRM-KG với UltraQuery trên FB15k-237, cả hai đều được huấn luyện trên FB15k-237, nên so sánh công bằng. Còn trên KG tài chính, UltraQuery chạy zero-shot trong khi FinHRM-KG được huấn luyện; phải báo thêm UltraQuery fine-tune trên cùng KG.

## 2. Protocol

| Mục | Giá trị |
|---|---|
| Dữ liệu | `KG_data.zip` BetaE (MD5 `d54f92e2…`), `FB15k-237-betae`: 14.505 thực thể, 474 quan hệ kể cả nghịch đảo |
| Đồ thị khi suy luận | chỉ cạnh train (544.230); `valid_graph = test_graph = train_graph` trong loader ULTRA |
| Truy vấn test | 87.804 truy vấn, 14 loại; union theo DNF (`2u-DNF`, `up-DNF`) |
| Đáp án | xếp hạng lọc (filtered): mỗi đáp án khó xếp hạng sau khi loại các đáp án đúng khác; MRR tính trên đáp án khó, trung bình theo truy vấn, rồi theo loại |
| EPFO / Neg | trung bình không trọng số của 9 loại không phủ định / 5 loại có phủ định |
| Mô hình | `UltraQuery` (ULTRA 6 lớp × 64, logic `product`), checkpoint `ultraquery.pth`, `threshold 0.0` |
| Mã | ULTRA commit `427966a`, config `configs/exp/ultraquery_eval_transductive.yaml` (sao config gốc, chỉ đổi đường dẫn) |
| Môi trường | image `finhrm:0.1` (PyTorch 2.4.1+cu121, PyG 2.5.3, torch-scatter 2.1.2), RTX 4060 Laptop 8 GB, kernel `rspmm` |
| Siêu tham số chạy | `--epochs 0 --bs 32 --gpus [0]`, seed 1024 (mặc định ULTRA) |
| Thời gian | test 17,8 phút; VRAM khoảng 1,5 GB |
| Tập valid | mặc định ULTRA chỉ đánh giá 1.000 truy vấn valid lấy ngẫu nhiên (`fast_test`); số valid vì vậy nhiễu, không báo cáo |

Lệnh đã chạy (commit `731dc4d`, từ thư mục repo, Git Bash; khi đó config dùng biến `data_subdir`):
```bash
MSYS_NO_PATHCONV=1 docker run --rm --gpus all --shm-size=4g -v "$(pwd -W 2>/dev/null || pwd)":/workspace \
  -v finhrm-cache:/cache -w /workspace/third_party/ultra finhrm:0.1 \
  python script/run_query.py -c /workspace/configs/exp/ultraquery_eval_transductive.yaml \
  --dataset FB15k237LogicalQuery --data_subdir kg_data --epochs 0 --bpe null --gpus "[0]" \
  --bs 32 --threshold 0.0 --ultra_ckpt null --qe_ckpt /workspace/third_party/ultra/ckpts/ultraquery.pth
# Từ commit sau: config dùng --data_root (đường dẫn đầy đủ) và chạy qua scripts/run_ultra_query.py:
#   -w /workspace ... python scripts/run_ultra_query.py -c ... --dataset FB15k237LogicalQuery \
#   --data_root /workspace/data/external/betae/kg_data ...
python scripts/parse_ultra_log.py outputs/ultraquery/fb15k237_ultraquery_bs32.log \
  results/g0/ultraquery_fb15k237_test.csv --split test --meta ...
```

## 3. Kết quả (MRR %, test)

| | 1p | 2p | 3p | 2i | 3i | ip | pi | 2u | up | **EPFO** | 2in | 3in | inp | pin | pni | **Neg** |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Đo lại (PyG, `ultraquery.pth`) | 40,6 | 11,5 | 8,9 | 35,7 | 51,0 | 18,6 | 29,6 | 13,2 | 10,2 | **24,4** | 8,1 | 15,0 | 7,0 | 5,2 | 5,8 | **8,2** |
| Bài UltraQuery (Bảng 11) | | | | | | | | | | 24,2 | | | | | | 8,0 |

Hits@10: EPFO 38,1 (bài 37,8), Neg 18,0 (bài 17,4). Bài chỉ công bố trung bình EPFO/Neg cho FB15k-237, không có số theo loại. Số theo loại có thể đối chiếu một phần: `1p` = 40,6 trùng cột ULTRAQ trong bảng FB15k-237+H của `april-tools/is-cqa-complex` (tập `1p` gần như trùng nhau).

Nhận xét:
- Sai lệch +0,2 (EPFO) và +0,2 (Neg) nằm trong ngưỡng ±2 MRR của kế hoạch. Bài dùng mô hình huấn luyện bằng TorchDrug; checkpoint PyG trong repo không làm thay đổi đáng kể số trên FB15k-237 (README ULTRA báo cải thiện trung bình chủ yếu ở các đồ thị khác).
- Mẫu quen thuộc của CQA trên FB15k-237: truy vấn giao (`2i`, `3i`) dễ hơn `1p`, còn truy vấn chuỗi (`2p`, `3p`) và phủ định rất thấp. Theo phân tích FB15k-237+H, nhiều truy vấn `2i`/`3i` quy về link prediction một bước; số này không nói nhiều về suy luận nhiều bước.

## 4. FB15k-237+H (bổ sung, cùng checkpoint và protocol)

Chạy qua `scripts/run_ultra_query.py` với lớp `FB15k237HLogicalQuery` (`src/finhrm/ultra_compat.py`, thêm `4p`, `4i`); 91.538 truy vấn test, 21 phút. Kết quả: `results/g1/ultraquery_fb15k237h_test.csv`.

| MRR % | 1p | 2p | 3p | 4p | 2i | 3i | 4i | pi | ip | 2u | up | 2in | 3in | inp | pin | pni |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Đo lại | 40,6 | 4,5 | 3,5 | 3,8 | 5,2 | 7,2 | 16,4 | 5,3 | 10,1 | 29,4 | 8,3 | 5,3 | **1,1** | **1,2** | **1,3** | 3,7 |
| README `is-cqa-complex` (ULTRAQ) | 40,6 | 4,5 | 3,5 | 3,8 | 5,2 | 7,2 | 16,4 | 5,3 (`1p2i`) | 10,1 (`2i1p`) | 29,4 | 8,3 (`2u1p`) | 5,3 | **5,5** | **2,2** (`2in1p`) | **2,6** (`2pi1pn`) | 3,7 (`2nu1p`) |

- 13/16 loại khớp đến 0,1. Ánh xạ tên suy từ cấu trúc và số liệu; cần đối chiếu lại với bài.
- Lệch ở `3in`, `inp`, `pin` (của mình thấp hơn). README ghi ngày 2026-10-11 đã tính lại `2in` và `2nu1p` "với file easy-answers của benchmark"; đúng hai loại phủ định này lại khớp. Giả thuyết: ba loại còn lại trong README chưa được tính lại, còn ULTRA lọc đáp án dễ bằng file easy-answers cho mọi loại. **Chưa kiểm chứng.** Theo quy ước, mọi baseline trên FB15k-237+H sẽ tự chạy lại cùng loader này, không chép số từ README.
- Lưu ý khi tổng hợp: ULTRA tính "EPFO" là trung bình mọi loại không chứa chữ `n`, nên trên bộ này EPFO gồm 11 loại (có `4p`, `4i`): 12,2; Neg (5 loại) 2,5. Không so trực tiếp với EPFO 9 loại của BetaE. Khi báo RQ3 nên tách: 9 loại BetaE, và `4p`/`4i` riêng.
- `1p` giống hệt BetaE (40,6): tập `1p` của hai bộ gần như trùng nhau.

## 5. Kiểm tra trên server của giảng viên (job01, 2026-11-03)

Gói `dist/finhrm_job01_864c0d0.zip`, lượt `QUICK=1` (2.000 truy vấn test chọn ngẫu nhiên cố định, seed 0). Log gốc: `outputs/server/results_job01_worker01_20261103-142252/` (không commit).

| | Laptop (RTX 4060, WSL2 + Docker) | Server `worker01` (RTX 3090, Docker) |
|---|---|---|
| Môi trường | torch 2.4.1+cu121, PyG 2.5.3, `rspmm` ok | giống hệt; Python 3.11.9, kernel Linux 5.15, nvcc 12.1 trong image |
| EPFO MRR / H@10 | 24,1 / 38,9 | 24,1 / 38,9 |
| Neg MRR / H@10 | 8,5 / 19,0 | 8,5 / 19,0 |
| Thời gian đánh giá | 110 s | 265 s |
| Đỉnh VRAM của job | 1,17 GiB | 1,17 GiB |

- Kết quả trùng nhau, nên số đo từ hai máy dùng chung được. Không chạy lượt đầy đủ trên server vì không thêm thông tin (cùng mã, cùng kết quả trên tập con).
- **Server chỉ có một RTX 3090 và đang bị dùng chung nặng**: lúc chạy, GPU ở mức 100%, 86°C, có một job huấn luyện khác (10 GB) và một `llama-server` (5 GB), chỉ còn 8,7 GB trống. Job của mình chậm hơn laptop 2,4 lần. Khi lập kế hoạch job huấn luyện, **không được giả định 3090 nhanh hơn 4060**; ưu điểm thực tế của server là bộ nhớ (8–9 GB trống lúc bận, 24 GB lúc rảnh) và chạy được lâu.

## 5b. Đo chi phí huấn luyện trên server (job02, 2026-11-03)

Gói `dist/finhrm_job02_9a523d1.zip`, mỗi lượt 200 bước tối ưu, batch 16 (không lượt nào hết bộ nhớ). Bảng: `results/job02/bench_worker01_20261103.csv`; log gốc `outputs/server/results_job02_worker01_20261103-163654.zip` (không commit). FinReflectKG-sub trong gói là đồ thị ứng viên trước D17–D18.

| Lượt | s/bước (server) | đỉnh VRAM | ngoại suy 40 nghìn bước (server, lúc rảnh) |
|---|---|---|---|
| B1 UltraQuery fine-tune, FinReflectKG-sub | 0,340 | 6,59 GiB | 3,8 giờ |
| B2 GNN-QE từ đầu, FinReflectKG-sub | 0,280 | 6,58 GiB | 3,1 giờ |
| B3 GNN-QE từ đầu, FB15k-237 | 0,435 | 6,93 GiB | 4,8 giờ |

- **Lần này GPU gần như rảnh**: 0% tải, còn 18,1 GB trống (chỉ có `llama-server` giữ ~5 GB), khác hẳn job01 (100% tải, 8,7 GB trống, chậm hơn laptop 2,4 lần). Tốc độ server vì thế dao động mạnh theo người dùng chung; số trên là cận dưới của thời gian.
- Laptop (RTX 4060, cùng image, batch 16, UltraQuery fine-tune trên FinReflectKG-sub sau D17–D18, 40 bước): 0,41 s/bước bỏ bước đầu, đỉnh 6,0 GiB. Như vậy khi server rảnh, B1 trên server chỉ nhanh hơn laptop khoảng 1,2 lần; khi server bận thì chậm hơn. Ưu thế thật của server là VRAM (batch lớn hơn 16 không vừa 8 GB của laptop) và chạy dài không chiếm laptop.
- s/bước gồm cả bước đầu (khởi động); đánh giá valid 1.000 truy vấn mất 8–10 s, test 500 truy vấn 4–6 s.
- Lưu ý giao thức: ULTRA tiền huấn luyện UltraQuery với batch 32 trên mỗi GPU × 4 GPU, 10 × 4.000 bước (`config/ultraquery/pretrain.yaml`); với batch 16 trên một GPU, 40 nghìn bước ứng với số mẫu ít hơn 8 lần. Số bước và batch của job03 cần chốt riêng.
- MRR trong log (200 bước, tập con truy vấn) **không phải kết quả**. Tuy vậy có một tín hiệu cần kiểm: xem `docs/finreflectkg_sub.md` mục 10.

## 6. Việc còn lại liên quan
- Môi trường trên server của giảng viên: chưa biết cấu hình. Image không đặt `TORCH_CUDA_ARCH_LIST`, nên kernel tự biên dịch cho GPU có mặt (mất khoảng 1 phút ở lần chạy đầu, cache trong volume `finhrm-cache`).
