# Mô hình FinHRM-KG: mô-đun L và toán tử mờ (NHÁP, chưa chốt)

Trạng thái: đề xuất của Claude, phiên 6 (2026-11-03). Mỗi điểm cần chốt được hỏi riêng và ghi vào `docs/decisions.md`. **Đã chốt (D31): L1 = (b) cộng vào `rel_reprs`; L2 giữ detach, có cờ; L3 lấy mẫu dropout một lần mỗi nút; L4 chừa `rel_mix`, cài sau M0; L5 chừa `return_hidden`.** L6 và mọi phần ngoài L vẫn là nháp. Nguồn: `thietke.md` (phương án A/B/C của mô-đun H, mốc M0), bản thảo khóa luận Chương 4 (một phương án H khác: con trỏ α, phân phối quan hệ β), mã ULTRA `ultra/ultraquery.py`, `ultra/models.py`, `ultra/layers.py`.

Phạm vi: giao diện mô-đun L (phép chiếu NBFNet có điều kiện) và toán tử mờ, tức các mốc M1 và một phần M2 của `thietke.md`. Mô-đun H, vòng N×T, ACT, `L_rule`, `L_int` không thuộc tài liệu này; chỉ ghi chỗ L phải chừa giao diện cho chúng.

## 1. Những gì mã ULTRA đang làm (căn cứ cho thiết kế)

- `RelationProjection.forward(graph, h_prob, r_index)`:
  1. `rel_reprs = RelNBFNet(graph.relation_graph, query=r_index)`, kích thước `(B, |R|, 64)`: biểu diễn của **mọi** quan hệ, có điều kiện trên quan hệ truy vấn `r`.
  2. `q = rel_reprs[b, r_b]` (vectơ truy vấn).
  3. Điều kiện biên `h_prob ⊗ q` (ngưỡng `threshold` tùy chọn).
  4. `QueryNBFNet` 6 lớp: thông điệp mỗi lớp dùng `relation_projection(rel_reprs)` (MLP riêng mỗi lớp); `q` **không** đi vào thông điệp, chỉ vào điều kiện biên (qua `boundary`) và được ghép vào đặc trưng nút trước MLP đọc ra.
  5. `sigmoid` → tập mờ đích.
- `UltraQuery.apply_projection`: lúc huấn luyện, **traversal dropout** dựa trên tập ký hiệu (bỏ cạnh trực tiếp từ các nút trong tập ký hiệu, chung cho cả batch), dựng lại `relation_graph`; đầu vào bị **`h_prob.detach()`**. Hệ quả: với `2p`, phép chiếu thứ nhất không nhận gradient từ truy vấn `2p`; nó học qua `1p` và các vị trí không đi qua phép chiếu khác.
- Toán tử logic `product`: giao `x·y`, hợp `x + y − x·y`, phủ định `1 − x`, nhị phân, thực thi trên ngăn xếp hậu tố. Đầu ra đổi thành logit `log((p+1e-10)/(1−p+1e-10))`.

## 2. Mô-đun L đề xuất

Tệp `src/finhrm/models/l_module.py`. Bọc đối tượng `Ultra` của ULTRA (không sửa `third_party/ultra`); trọng số nạp từ checkpoint ULTRA như `ultra_query_trainer.py` đang làm.

```python
class ConditionedProjection(nn.Module):
    def __init__(self, ultra: Ultra, cond_dim: int = 0, cond_mode: str = "none",
                 threshold: float = 0.0): ...
    def forward(self, graph, x_in: Tensor,            # (B, |E|) tập mờ nguồn, đã detach hay chưa do bên gọi quyết
                r_index: Tensor,                      # (B,) quan hệ truy vấn
                cond: Tensor | None = None,           # (B, cond_dim) vectơ điều kiện từ H; None = không điều kiện
                rel_mix: Tensor | None = None,        # (B, |R|) phân phối quan hệ β; None = one-hot r_index  [chờ M0]
                return_hidden: bool = False,          # trả thêm trạng thái nút cuối (B, |E|, d) cho Pool của H
                ) -> Tensor | tuple[Tensor, Tensor]: ...
```

Tính chất bắt buộc (kiểm thử M1):
- `cond=None` hoặc `cond_dim=0`, `rel_mix=None`: đầu ra **trùng từng phần tử** `RelationProjection` của ULTRA (cùng trọng số, cùng đầu vào; sai khác ≤ 1e-6).
- Mọi tham số mới khởi tạo bằng 0 sao cho lúc khởi tạo, với `cond` bất kỳ, đầu ra vẫn trùng UltraQuery.
- Một bộ thực thi đồ thị truy vấn (M2) với lịch "một lượt xuôi" cho MRR valid FB15k-237 trùng `docs/g0_ultraquery.md`; khi huấn luyện, cùng seed và cùng batch thì loss trùng `UltraQuery` của ULTRA ở vài bước đầu.

Những gì L **không** làm: làm sắc tập mờ, truyền ngược, đường luật, ghi vào bộ nhớ. Các phép đó (nếu chọn phương án C) nằm ở bộ thực thi, ngoài L. Nhờ vậy L là một hàm thuần "tập mờ, quan hệ, điều kiện → tập mờ", dùng chung cho mọi phương án H.

Theo hướng dẫn của người dùng (phiên 6), **không** tiếp thu từ bản thảo: NBFNet dùng chung trọng số lặp T lần (mất khởi tạo từ ULTRA và mất ablation "tắt H = UltraQuery"). Vậy "T bước L" là khái niệm của bộ thực thi (số lượt quét/tinh chỉnh mỗi chu kỳ H), còn bên trong một lần chiếu vẫn là NBFNet 6 lớp của ULTRA.

### 2.1. Các điểm cần chốt (hỏi từng điểm)

| # | Điểm | Phương án | Đề xuất | Phụ thuộc đề xuất chưa chốt |
|---|---|---|---|---|
| L1 | Cách `cond` điều biến L | (a) cộng vào `q` (như `thietke.md` 4.1): chỉ chạm điều kiện biên và đọc ra; (b) cộng vào `rel_reprs` trước khi các lớp chiếu riêng: điều biến thông điệp ở cả 6 lớp, không phải viết lại vòng NBFNet; (c) FiLM từng lớp trên trạng thái ẩn: mạnh nhất, phải chép vòng `bellmanford` của `QueryNBFNet` sang `src/finhrm` (vẫn dùng lại các lớp ULTRA) | **(b), chốt D31** | Vai trò H: với phương án C, hành động của H nằm ngoài L nên `cond` là phụ; với phương án của bản thảo (con trỏ, β), `cond` là kênh chính. Mỗi cách điều kiện là một cấu hình thử (D27), nên nên chọn trước một cách |
| L2 | Cắt gradient ở đầu vào phép chiếu | giữ `detach` như UltraQuery (cờ `detach_projection_input`, mặc định bật) hay bỏ | giữ, có cờ | `L_int`: nếu có mất mát trên nút trung gian thì các phép chiếu trung gian có tín hiệu riêng, bỏ detach ít cần hơn; nếu không có `L_int` và bỏ detach, động học huấn luyện khác UltraQuery (ablation "tắt H" chỉ còn trùng lúc suy luận) |
| L3 | Traversal dropout khi một nút được chiếu lại nhiều lần trong các chu kỳ | lấy mẫu một lần cho mỗi (batch, nút chiếu) rồi dùng lại qua mọi chu kỳ và đoạn; hay lấy mẫu lại mỗi lần chiếu | lấy mẫu một lần | Chỉ phát sinh nếu H cho phép chiếu lại (phương án C với `backward`/`rule_path`, hay con trỏ α). Lấy mẫu lại làm đáp án "biến mất rồi hiện lại" giữa các chu kỳ, gây nhiễu cho ACT |
| L4 | `rel_mix` (β của bản thảo, ý 3) | rẻ: trộn vectơ `q` theo β, thông điệp vẫn theo `rel_reprs` của quan hệ gốc (một lượt RelNBFNet); đắt: chạy RelNBFNet cho từng quan hệ có trọng số | chừa tham số, chỉ cài sau M0 | M0 đo được lợi ích của bản rẻ (thay quan hệ gốc bằng hỗn hợp với quan hệ tương quan theo luật đào) trước khi huấn luyện |
| L5 | `return_hidden` cho `Pool(x_k, z_L)` (bản thảo, ý 4) | trả trạng thái nút cuối `(B, |E|, 128)` (64 ẩn + 64 truy vấn) | chừa, không tốn khi tắt | Vai trò H (đặc trưng token của H) |
| L6 | Khởi tạo L khi phát triển trên FB15k-237 | `ultraquery.pth` (đã huấn luyện trên chính truy vấn FB15k-237) hay `ultra_50g` | để sau | D29 (iii) chỉ chốt khởi tạo trên FinReflectKG-sub (theo lượt B1 thắng). Trên FB15k-237, baseline công bằng là `ultraquery.pth` + cùng số bước huấn luyện tiếp theo cùng giao thức; cần chốt khi lập kế hoạch thí nghiệm, không cần cho mã L |

## 3. Toán tử mờ

Tệp `src/finhrm/models/fuzzy.py`, hàm thuần, không tham số học:
- `conj(*xs)` = tích; `disj(*xs)` = `1 − ∏(1 − x)`; `neg(x)` = `1 − x`; `to_logit(p)` giống hệt UltraQuery (`1e-10`).
- Dạng n-ngôi trùng với cách UltraQuery gộp nhị phân (`3i` = hai lần giao nhị phân; `2u-DNF`, `up-DNF` theo DNF như dữ liệu BetaE).
- Kiểm thử: các tính chất t-norm (giao hoán, kết hợp, phần tử đơn vị 1, phần tử không 0, De Morgan với phủ định chuẩn); trùng `UltraQuery.conjunction/disjunction/negation` với `logic="product"`.
- Chỉ cài logic tích (CLAUDE.md mục 1). Gödel (min/max) chỉ cần nếu M0 so với kiểu max-product; khi đó thêm sau.

Chưa thuộc phần này (để M4, cần quyết định riêng): phép kéo theo dùng cho `L_rule`. `thietke.md` 4.4 dùng `relu(s_B − s_h)` (vi phạm kiểu Goguen), bản thảo 4.5 dùng Reichenbach `1 − a + ab` với `−log`. Hai cách cho gradient khác nhau khi `a` nhỏ.

## 4. Ý của bản thảo Chương 4 đáng cân nhắc, và nơi chúng chạm vào L

| Ý | Chạm vào L | Quyết định cần riêng |
|---|---|---|
| (1) `L_int` trên nút trung gian (đáp án có sẵn từ thực thi ký hiệu) | L2 | Có, ngoài công thức đề cương; cần ablation riêng (D27: một cấu hình thử nữa) |
| (2) Gradient một bước nới lỏng: giữ gradient cho cả T bước L của chu kỳ cuối | Không (thuộc vòng lặp) | Có; với L là NBFNet 6 lớp, "T bước L" là T lượt quét, bộ nhớ tăng theo T |
| (3) β trộn quan hệ tương quan | L4 | Sau M0 |
| (4) `Pool(x_k, z_L)` cho token của H | L5 | Theo vai trò H |
| (5) Quét (N, T) với N×T cố định cho RQ4 | Không | Ngân sách tính toán (bàn với thầy) |
| (6) TRM-KG: bộ nhớ X là lời giải, trạng thái thực thể là z, cập nhật mọi nút PROJ cùng lúc | L5 (cần trạng thái thực thể), L3 | Khi làm M5 |

## 5. Việc tiếp theo (sau khi chốt L1–L5)

1. `fuzzy.py` + test (không phụ thuộc điểm nào).
2. `l_module.py` + test trùng khớp `RelationProjection` (CPU, đồ thị nhỏ; rồi GPU trong Docker trên FB15k-237).
3. M0 (`thietke.md` mục 8) chạy được ngay với `ultraquery.pth`, không cần L mới; nên chạy song song để có số trước khi chốt vai trò H.

## 6. Bộ thực thi đồ thị truy vấn (M2, chốt D37)

`src/finhrm/models/executor.py`. `QueryExecutor` kế thừa `UltraQuery`: lượt 1 phát lại máy hậu tố của ULTRA (cùng cách gom phép chiếu, cùng traversal dropout, trùng từng bit) và ghi DAG của truy vấn (`ExecState`: loại nút, nút cha, quan hệ hoặc điểm neo, lần gọi chiếu, tập mờ của mọi nút). Phép nguyên thủy trên trạng thái: `forward_node`/`forward_pass` (tính lại theo thứ tự tô-pô), `backward_node` (làm mịn nút cha bằng thông điệp từ nút con), `rule_path` (hợp xác suất có trọng số của phép chiếu trực tiếp và các đường luật dài 2). Lớp ghép cho H chưa viết (chờ thiết kế H). Dạng cụ thể của phép lùi dùng cho M0b chốt ở D38.

## 7. Mô-đun H và vòng HRM, giai đoạn S1 (chốt D45–D49, phiên 11)

Mã: `src/finhrm/models/h_module.py` (tokenizer, bộ điều khiển), `src/finhrm/models/finhrm.py` (vòng lặp, mất mát theo đoạn, dựng từ config), `src/finhrm/train/losses.py` (ACT), `QueryExecutor.replay` trong `executor.py`; config `configs/exp/finhrm_s1_fb15k237.yaml`; test `tests/test_finhrm.py`.

- **L** (D45, D46): `ultraquery.pth` đóng băng; `ConditionedProjection(cond_dim=64, detach_projection_input=False)`; chỉ `cond_proj` (bản đồ 0) và bộ điều khiển được huấn luyện.
- **Token** (D47): mỗi ô của DAG truy vấn là một token (loại phép, vectơ quan hệ 64 chiều của RelNBFNet cho nút chiếu, 5 thống kê tập mờ của M0a trên giá trị hiện tại và chênh so với lượt trước, chỉ số lượt và đoạn) cộng một token toàn cục; ô trống bị che trong attention.
- **Bộ điều khiển:** một `TransformerEncoder` (2 lớp, d = 128, 4 đầu, FFN 256) dùng chung cho mọi cập nhật, phân biệt bằng hai vectơ vai trò. `hrm`: `z_L ← enc(z_L + z_H + tok + role_L)` sau mỗi lượt, `cond = head(z_L[nút])`; `z_H ← enc(z_H + z_L + role_H)` cuối mỗi chu kỳ T lượt; Q(halt, continue) = head(`z_H[toàn cục]`). `trm` (D49): một trạng thái `z ← enc(z + tok + role_L)` sau mỗi lượt, cond và Q đọc từ `z`. Hai bản có đúng cùng tham số (khoảng 0,30 triệu với cấu hình mặc định, cộng 4.160 của `cond_proj`).
- **Lượt L:** `executor.replay(state, graph, cond)` = lượt 1 chạy lại với `cond` theo nút, cùng cách gom phép chiếu theo lần gọi và cùng đồ thị bỏ cạnh (D31 L3), nên khi `cond_proj = 0` trùng UltraQuery từng bit (cả lúc huấn luyện có dropout). `forward_pass` theo nút vẫn giữ cho M0b/M0c nhưng khác lượt 1 ở mức ulp vì gom GEMM khác.
- **Vòng:** lượt 1 → M đoạn × (N·T lượt). Gradient một bước: chỉ lượt cuối mỗi đoạn (và cập nhật H sinh `cond` cho lượt đó) giữ đồ thị; `z_L`, `z_H`, tập mờ detach giữa các đoạn. Mất mát `segment_loss` = Σ_m rank_m + `act_loss_weight`·L_ACT.
- **ACT** (D48): phần thưởng = 1/hạng lọc của đáp án dương điểm cao nhất; Q_halt học phần thưởng, Q_continue học `sigmoid(max Q)` của đoạn sau (detach), đoạn cuối học phần thưởng cuối. Huấn luyện luôn chạy đủ M; suy luận dừng ở đoạn đầu có Q_halt > Q_continue (tối thiểu `min_segments`, tối đa M); `mean_segments` ghi vào metric.
- **Ablation:** `use_h_module` (false = lượt 1), `controller` (`hrm`/`trm`), `act`, `M`, `N`, `T`, `cond_dim`, `detach_projection_input`, `freeze_l`.
- **Đường luật trong lượt replay** (mã sẵn, mặc định tắt; dùng hay không chờ M0c/D44): tại mỗi nút chiếu u →r→ v, `x_v = disj(L(x_u, r; cond), w_1·B_1(x_u), …, w_K·B_K(x_u))`, đúng công thức D42(b), thân luật ký hiệu hoặc mạng, bảng luật `results/m0/m0c_rules_*.json`. Config `rules.mode`: `off`; `fixed` (w = β·conf, như một điểm lưới M0c; khi tắt H thì thêm một lượt replay có luật sau lượt 1, dùng cho kịch bản D42 đạt và D44 trượt: luật là hằng số cho mọi mô hình); `learned` (w = β·conf·sigmoid(đầu luật của H trên `z_L` của nút), đầu luật khởi tạo trọng số 0, bias −4, nên lúc đầu w ≈ 0,018·conf, không trùng UltraQuery từng bit). w = 0 cho lại đúng phép chiếu thường. Test: `tests/test_finhrm_rules.py`.
- **Chưa có (cắm sau):** thông điệp trên cạnh cho truy vấn chu trình (chờ thầy), `L_rule`, `L_int`, giai đoạn S2.

### 7.1. Kết quả FinHRM S1 seed 0 trên FB15k-237 BetaE (D52, server, gói `229b8a8`)

Nguồn: `outputs/finhrm_s1_server_224204/` (zip `results_finhrm_s1_worker01_20261104-224204`), so sánh `results/finhrm/s1_hrm_vs_uqref.{json,csv}` (`scripts/finhrm_gain.py`). RTX 3090, batch 16 × 2, rspmm, tự kiểm 58/58.

- **Huấn luyện:** 10.000 bước, 45.702 s (4,57 s/bước, khớp lượt đo 4,54). Tập chọn: mốc bước 0 = 0,1848; 2k 0,1840, 4k 0,1841, **6k 0,1858** (tốt nhất), 8k 0,1829, 10k 0,1852. Dừng vô ích theo (c2) sửa đổi: 0,1858 < 0,1848 + 0,005. Checkpoint chấm = bước 6.000.
- **(c1) tập chấm (80.894 truy vấn): FinHRM 17,82, `ultraquery.pth` 18,01, Δ = −0,19 [−0,28; −0,09]** điểm MRR trung bình không trọng số 14 loại. **Không có lợi**, và kém mốc có ý nghĩa. (c4): Δ ≤ 0 → giữ 1 seed. (b)/(c3): không chạy `hoff`, `cond1`; chạy TRM với `CAP=10000`.
- **Theo loại (chỉ quan sát, KTC từng loại không hiệu chỉnh đa so sánh):** tăng ở chuỗi và phủ định `1p` +0,53, `3p` +0,53, `inp` +0,89, `pin` +0,57, `2p` +0,30; giảm ở phép giao `3i` −2,74, `2i` −1,47, `pi` −1,30, `ip` −0,58. EPFO 21,92 so với 22,41; phủ định 10,44 so với 10,09. `cond` theo nút làm L sắc hơn ở phép chiếu nhưng làm hỏng tập mờ đầu vào của phép giao.
- **ACT (D52 (d)):** phần thưởng đoạn 1 ≈ 0,94 và đoạn 2 ≈ 0,94 suốt quá trình (đoạn 2 không cải thiện); lúc suy luận `mean_segments` = 1,02, tức H gần như luôn dừng sau đoạn đầu. Rủi ro đã ghi trước ở D52 (d) xảy ra đúng như dự kiến: L đã gần thuộc truy vấn train nên vòng lặp không có tín hiệu học.
- Kết luận cho RQ1 phần H: trên truy vấn dạng cây, kênh `cond` theo nút (kênh duy nhất còn lại sau D53) không đem lại lợi so với `ultraquery.pth`. RQ4 chờ TRM.

### 7.2. Kết quả TRM seed 0 trên FB15k-237 BetaE (RQ4; D52 (c3), server, gói `229b8a8`)

Nguồn: `outputs/finhrm_s1_worker01_20261105-140718/` (zip `results_finhrm_s1_worker01_20261105-140718`, người dùng gửi 2026-11-06; `uqref` và `hrm` trong zip trùng từng byte lượt ở 7.1), so sánh `results/finhrm/s1_trm_vs_uqref.{json,csv}` và `results/finhrm/s1_hrm_vs_trm.{json,csv}` (`scripts/finhrm_gain.py`). RTX 3090, batch 16 × 2, `model.finhrm.controller=trm` (D49, một trạng thái), `rules.mode` off (D53).

- **Huấn luyện:** 10.000 bước (trần cho TRM khi FinHRM dừng ở 10k, D52 (c2)), 45.432 s (4,54 s/bước, khớp lượt đo 4,59). Tập chọn: mốc bước 0 = 0,1848 (cùng khởi tạo với FinHRM); 2k 0,1818, **4k 0,1838** (tốt nhất), 6k 0,1818, 8k 0,1819, 10k 0,1822; không lần nào vượt mốc. Checkpoint chấm = bước 4.000.
- **(c1) tập chấm (80.894 truy vấn): TRM 17,62, `ultraquery.pth` 18,01, Δ = −0,39 [−0,48; −0,30]** điểm MRR trung bình không trọng số 14 loại. **Không có lợi**, kém mốc có ý nghĩa, kém hơn FinHRM (−0,19).
- **FinHRM − TRM: +0,21 [+0,13; +0,28]** (17,82 so với 17,62): cận dưới > 0 nhưng dưới ngưỡng 1,0. (c4): không thêm seed, vì không lượt nào có Δ > 0 so với `ultraquery.pth` (cờ `extra_seeds` trong `s1_hrm_vs_trm.json` là quy tắc so với mốc không seed, không áp cho cặp này).
- **Theo loại (chỉ quan sát, không hiệu chỉnh đa so sánh):** TRM − mốc giảm ở phép giao `3i` −2,82, `2i` −1,03, `pi` −1,16, `ip` −0,96, tăng nhỏ ở `inp` +0,41, `1p` +0,21 (cùng hình thái FinHRM ở 7.1, nặng hơn). FinHRM − TRM dương ở phủ định và chuỗi: `2in` +0,68, `inp` +0,48, `pni` +0,47, `pin` +0,43, `3p` +0,42, `ip` +0,38, `1p` +0,32; `2i` −0,44 (KTC chứa 0).
- **ACT:** `mean_segments` trên tập chấm 1,39 (FinHRM 1,02); phần thưởng đoạn 1 và đoạn 2 trong `loss_parts.csv` gần nhau (khoảng 0,88–0,97) suốt quá trình, tức đoạn thứ hai không cải thiện; TRM dùng đoạn 2 nhiều hơn nhưng không vì thế mà tốt hơn.
- **Kết luận RQ4 (1 seed, FB15k-237 BetaE, truy vấn dạng cây):** cả hai biến thể đệ quy đều kém mô-đun L chạy một lượt (`ultraquery.pth`), FinHRM −0,19, TRM −0,39. Giữa hai biến thể, phân cấp H/L kém ít hơn mạng đệ quy một trạng thái (+0,21, có ý nghĩa thống kê nhưng nhỏ). Câu trả lời cho RQ4: trên truy vấn dạng cây, không cần biến thể đệ quy nào; nếu phải đệ quy thì phân cấp không tệ hơn một trạng thái. Theo D52 không chạy đối chứng (`hoff`, `cond1`) và không thêm seed; khóa luận ghi giới hạn 1 seed và một bộ dữ liệu.

### 7.3. Chấm test một lần: `ultraquery.pth`, FinHRM, TRM trên FB15k-237 BetaE và +H (D74 (5), server, gói `199389e`)

Nguồn: `outputs/finhrm_test_worker01_20261106-140638/` (zip `results_finhrm_test_worker01_20261106-140638`, người dùng gửi 2026-11-07), bảng `results/finhrm/test_summary.{md,json}` (`scripts/finhrm_test_summary.py`), so cặp `results/finhrm/test_{betae,plush,plush_4p4i}_*.{json,csv}` (`scripts/finhrm_gain.py --file per_query.tsv.gz`, `--types 4p 4i` cho dòng RQ3). RTX 3090, mỗi cặp (mô hình, tập) chấm đúng một lần bằng `scripts/eval_test_once.py`; 6/6 lượt exit 0.

- **Kiểm tra:** `best.pt` của FinHRM bước 6.000 fingerprint `e1f0a398013ab47d`, TRM bước 4.000 `f1b44e03af12472e`, cả hai OK (không có MISMATCH); test BetaE 87.804 truy vấn (14 loại), +H 91.538 (16 loại, có `4p` 2.670, `4i` 20.189); `metrics.json` đủ 6. Tự kiểm trên server 52/53: test hỏng `test_executor.py::test_symbolic_program_matches_executor_dag` vì gói thiếu `src/finhrm/kg/symbolic.py` (lỗi đóng gói của `make_server_bundle.py`, mã chấm không dùng module này).
- **Cách tính EPFO trên +H:** `metrics.json` tính EPFO trên 11 loại (9 loại BetaE + `4p`, `4i`); D74 (5) ghi EPFO 9 loại, nên bảng báo cả hai (EPFO9, EPFO11).

| tập | mô hình | EPFO9 | EPFO11 | Neg | macro | `4p` | `4i` | `mean_segments` |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| BetaE | `ultraquery.pth` | 24,36 | – | 8,22 | 18,60 | – | – | – |
| BetaE | FinHRM | 23,81 | – | 8,45 | 18,33 | – | – | 1,02 |
| BetaE | TRM | 23,67 | – | 8,27 | 18,17 | – | – | 1,40 |
| +H | `ultraquery.pth` | 12,66 | 12,20 | 2,53 | 9,18 | 3,82 | 16,37 | – |
| +H | FinHRM | 12,24 | 11,56 | 2,60 | 8,76 | 3,26 | 13,76 | 1,08 |
| +H | TRM | 12,44 | 11,81 | 2,54 | 8,91 | 3,36 | 14,50 | 1,46 |

- **So cặp** (macro không trọng số theo loại của tập; bootstrap phân tầng 10.000 lần, 97,5%, seed 20261103):

| tập | FinHRM − `uqref` | TRM − `uqref` | FinHRM − TRM |
|---|---|---|---|
| BetaE (14 loại) | −0,27 [−0,36; −0,18] | −0,43 [−0,51; −0,34] | +0,16 [+0,08; +0,23] |
| +H (16 loại) | −0,41 [−0,53; −0,30] | −0,27 [−0,38; −0,16] | −0,15 [−0,25; −0,05] |
| +H chỉ `4p`, `4i` | −1,59 [−1,84; −1,33] | −1,17 [−1,41; −0,92] | −0,42 [−0,61; −0,22] |

  Valid (tập chấm BetaE, 7.1–7.2): −0,19 / −0,39 / +0,21.
- **Kết luận valid không đổi** (D52, D74 (5)): không biến thể đệ quy nào có lợi so với `ultraquery.pth`; test cùng chiều valid ở FinHRM − `uqref` và TRM − `uqref` trên cả hai tập. **Ngược chiều valid:** FinHRM − TRM trên +H âm (−0,15, KTC không chứa 0), trong khi valid BetaE và test BetaE dương. Theo D74 (5) báo cả hai; câu "nếu phải đệ quy thì phân cấp không tệ hơn một trạng thái" ở 7.2 chỉ đúng trên BetaE.
- **Theo loại (chỉ mô tả, không hiệu chỉnh đa so sánh):** test BetaE lặp lại hình thái valid: FinHRM tăng ở chuỗi và phủ định (`1p` +0,60, `3p` +0,53, `inp` +0,58, `2u` +0,35), giảm ở phép giao (`3i` −2,93, `2i` −1,74, `pi` −1,42, `ip` −0,71). Trên +H, `4i` (giao bốn nhánh) giảm mạnh nhất (FinHRM −2,61, TRM −1,88), `4p` giảm nhỏ (−0,56, −0,46); `pi` −1,22 / −1,15.
- **Kỳ vọng ghi trước (D74 (5)), 6 điểm:** (1) `uqref` BetaE EPFO 24,36 / Neg 8,22 so với G0 24,4 / 8,2 trong ±0,2 — **đạt**; (2) FinHRM − `uqref` trong [−0,4; 0]: BetaE −0,27 đạt, +H −0,41 **sai** (ngay ngoài biên); (3) TRM − `uqref` trong [−0,6; −0,2]: −0,43 / −0,27 — **đạt** cả hai tập; (4) FinHRM − TRM > 0: BetaE +0,16 đạt, +H −0,15 **sai**; (5) `4p`, `4i` của ba mô hình chênh dưới 0,5 điểm: `4p` chênh tối đa 0,56, `4i` 2,61 — **sai**; (6) MRR +H thấp hơn BetaE nhiều (9,18 so với 18,60) — **đạt**. Tổng: 3 đạt, 2 chỉ đạt trên BetaE, 1 sai.
- **Giới hạn:** 1 seed; checkpoint chọn trên tập chọn valid BetaE (D52) rồi dùng nguyên cho +H; `4p`, `4i` chỉ có ở test +H (không có valid tương ứng).

### 7.4. Kết luận RQ3 (D81, 2026-11-07)

Train ≤ 3 bước, test 4 bước trên FB15k-237+H (1 seed). Lặp H/L và TRM **không giúp** tổng quát độ sâu; cả hai kém UltraQuery một lượt, chênh lớn hơn trung bình 16 loại (−0,41 / −0,27):

| +H test (bootstrap 97,5%) | FinHRM − `uqref` | TRM − `uqref` | FinHRM − TRM |
|---|---|---|---|
| `4p` (độ sâu 4) | −0,56 [−0,97; −0,18] | −0,46 [−0,88; −0,04] | −0,10 [−0,40; +0,21] |
| `4i` (độ rộng 4 nhánh) | −2,61 [−2,92; −2,30] | −1,88 [−2,11; −1,64] | −0,73 [−0,96; −0,51] |
| `4p` + `4i` (ghi trước, D10, D74 (5)) | −1,59 [−1,84; −1,33] | −1,17 [−1,41; −0,92] | −0,42 [−0,61; −0,22] |

- Phần lớn chênh gộp đến từ `4i`, là truy vấn rộng chứ không sâu, cùng hình thái giảm ở phép giao trên BetaE (`3i` −2,93). Ở độ sâu thật (`4p`) chênh khoảng −0,5 điểm. Tách `4p`/`4i` là cách đọc sau khi thấy số; KTC theo loại có sẵn trong lượt chấm.
- Không đọc MRR giữa các loại thành "độ khó theo độ sâu": `4p` (3,8) ngang `3p` (3,5), `4i` (16,4) cao hơn `3i` (7,2) do cách +H dựng truy vấn khó.
- Giới hạn: 1 seed; không có 5 bước, không có valid `4p`/`4i`; FinLogicQA không có câu 4 bước (tầng ký hiệu thực thi chính xác ở mọi độ sâu theo cấu trúc, không phải bằng chứng cho RQ3).

### 7.5. Bật/tắt mô-đun H trên FinKG: FinHRM và TRM seed 0 với L = B2 đóng băng (D92, server, gói `0d681ea`)

Nguồn: `outputs/finhrm_finkg_worker01_20261110-155640/` (zip `results_finhrm_finkg_worker01_20261110-155640`, người dùng gửi 2026-11-11), so sánh `results/finhrm/finkg_{hrm_vs_b2ref,trm_vs_b2ref,hrm_vs_trm,4p4i_hrm_vs_b2ref,4p4i_trm_vs_b2ref}.{json,csv}` (`scripts/finhrm_gain.py --types` 14 loại BetaE), kiểm D92 (8) bằng `results/finhrm/helper_scripts/d92_check.py`. RTX 3090, batch 16 × 2, rspmm, tự kiểm 61/61, checkpoint B2 qua kiểm sha256, ba lượt `b2ref`, `hrm`, `trm` đều `done`. Chỉ valid; không đọc test.

- **Kiểm "tắt H = tầng dự đoán đang dùng" (D92 (8)): đạt.** `b2ref` trùng lượt B2 của job03a trên cả 75.676 truy vấn của tập chấm (chênh lớn nhất theo truy vấn 0,0; ngưỡng ghi trước là 0,001 theo loại).
- **Huấn luyện FinHRM:** 10.000 bước, 29.686 s (2,97 s/bước), đỉnh 8,95 GiB. Tập chọn: mốc bước 0 = 0,1196; 2k 0,1123, 4k 0,1176, **6k 0,1183** (tốt nhất), 8k 0,1178, 10k 0,1163; **không lúc nào vượt mốc**. Dừng vô ích theo D92 (4): 0,1183 < 0,1196 + 0,005. Checkpoint chấm = bước 6.000. TRM (10.000 bước theo số bước của `hrm`, 27.987 s): 2k 0,1129, 4k 0,1170, **6k 0,1194**, 8k 0,1171, 10k 0,1156; cũng không vượt mốc.
- **Tiêu chí D92 (6), tập chấm (66.276 truy vấn của 14 loại): FinHRM 12,25, B2 12,27, Δ = −0,03 [−0,13; +0,07]** điểm MRR trung bình không trọng số. **Không có lợi** (cần Δ ≥ 1,0 và cận dưới > 0); chênh tương đối −0,2%. **TRM 12,36, Δ = +0,09 [−0,01; +0,20]: không có lợi** (ước lượng điểm dương nhưng nhỏ hơn ngưỡng mười lần và khoảng tin cậy chứa 0). **FinHRM − TRM = −0,12 [−0,20; −0,04]**: TRM nhỉnh hơn FinHRM, ngược chiều FB15k-237 valid (+0,21, mục 7.2).
- **Theo loại (chỉ quan sát, KTC từng loại không hiệu chỉnh đa so sánh):** cùng hình thái với FB15k-237: FinHRM tăng ở `1p` +0,82, `2u` +0,76, `ip` +0,59, `pi` +0,57, `3in` +0,48; giảm ở phép giao `2i` −2,35 [−3,02; −1,65], `3i` −1,10, và `2p` −0,38, `up` −0,28. TRM: `3in` +1,55, `ip` +1,23, `pi` +1,07, `2u` +0,88; `2i` −2,51, `3i` −1,50. Vì `2i`, `3i` là hai loại có MRR cao nhất của tầng dự đoán trên FinKG (34,2 và 60,8) và là nơi đáp án khó của hệ thống hỏi đáp dồn về (`docs/system.md` mục 8), phần giảm ở đó là phần đáng kể nhất về mặt sử dụng.
- **`4p`, `4i` (báo riêng, không vào tiêu chí):** FinHRM − B2 −0,37 [−0,65; −0,09] (`4p` −0,13, `4i` −0,60); TRM − B2 −0,95 [−1,25; −0,63].
- **ACT:** phần thưởng đoạn 1 và đoạn 2 trong `loss_parts.csv` gần như bằng nhau suốt quá trình (trung bình 2.000 bước cuối 0,898 và 0,898 với FinHRM; 0,896 và 0,896 với TRM), tức đoạn thứ hai không cải thiện. `mean_segments` trên tập chấm: FinHRM **1,52**, TRM 1,50; trên tập chọn dao động 1,12–1,81 giữa các lần validation. **Lệch kỳ vọng D92 (10)** (1,0–1,1): đầu dừng chọn chạy đoạn hai ở khoảng một nửa số truy vấn dù đoạn hai không đem lại gì; khác FB15k-237 (1,02).
- **Đối chiếu kỳ vọng D92 (10):** `b2ref` tái lập B2 (đúng); Δ của FinHRM trong −0,5 đến +0,3 (đúng); dừng vô ích ở 10.000 bước (đúng, xác suất ghi trước 80%); TRM không hơn FinHRM quá 0,3 điểm (đúng: 0,12); `mean_segments` 1,0–1,1 (**sai**: 1,52).
- **Hệ quả theo tiêu chí ghi trước:** (5) không chạy hai đối chứng `hoff`, `cond1` (chỉ chạy khi `hrm` có lợi). (7) không thêm hạt giống cho FinHRM so với B2 (Δ ≤ 0); **nhưng điều kiện thêm hạt giống cho cặp FinHRM − TRM thỏa**: TRM có Δ > 0 so với `b2ref` (+0,09) và |FinHRM − TRM| = 0,12 < 1,0, nên theo (7) cần hạt giống 1, 2 cho cả FinHRM lẫn TRM (bốn lượt, mỗi lượt khoảng 8 giờ trên server). Chạy hay ghi ngoại lệ là quyết định của người dùng; kết luận "không có lợi" của cả hai biến thể không phụ thuộc bốn lượt này, chúng chỉ cho biết chênh −0,12 giữa hai biến thể có ổn định theo hạt giống hay không.
- **Kết luận (1 hạt giống mỗi biến thể):** trên FinKG, với mô-đun L là tầng dự đoán đang dùng và đóng băng, bật mô-đun H (FinHRM) hay bộ điều khiển một trạng thái (TRM) đều không đem lại lợi so với tắt; hệ thống hỏi đáp giữ cấu hình tắt H (D92 (9)(i), D92 bổ sung (b)). Phạm vi của câu âm như đã ghi ở phiên 28: L đóng băng, L không mang trạng thái qua các lượt, một hạt giống, chỉ valid. Checkpoint `hrm` (`runs/hrm/ckpt/best.pt`, bước 6.000) có sẵn cho dòng ablation "tầng dự đoán có H" của D92 bổ sung (a); mã cho dòng đó chưa viết.
