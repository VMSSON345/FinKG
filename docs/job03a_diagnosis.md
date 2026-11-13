# Chẩn đoán job03a: vì sao UltraQuery fine-tune trên FinReflectKG-sub không vượt mức sàn ở `1p`

**Ngày:** 04/11/2026 (phiên 9)
**Tính chất:** phân tích **sau khi thấy kết quả** cổng D23 sơ bộ (`results/job03a/gate_finreflectkg_sub_v1_prelim_B1u50only.json`). Không đổi luật cổng, không thêm ứng viên, không đổi kết quả cổng. Chỉ dùng valid; không đọc test của KG nào. Mọi đề xuất ở mục 5 chờ người dùng quyết từng điểm.
**Tái lập:** `python scripts/diagnose_job03a.py` (CPU, khoảng 1,5 phút) → `results/job03a/diagnosis/`. Ba mô hình được so trên **tập chấm cổng** của valid (D24), ghép theo vị trí truy vấn:
- `ft` = B1u50 (UltraQuery khởi tạo `ultra_50g`, 40.000 bước, checkpoint chọn bước 40.000);
- `zs` = `ultra_50g` zero-shot, chỉ `1p` (chẩn đoán D23 đã ghi trước);
- `floor` = mức sàn độ phổ biến theo phép toán cuối (D23).

Kiểm tra căn chỉnh trước khi đọc số: thứ tự valid dựng lại đúng như `LogicalQueryDataset.process()` của ULTRA, khớp file mức sàn về loại và số đáp án khó của cả 80.476 truy vấn; RR mức sàn tính lại lệch tối đa 5e-11; loại và số đáp án khó của hai file `ft`, `zs` cũng khớp.

Quy ước trong tài liệu: **[đo]** là số đo trực tiếp trên file; **[suy]** là suy đoán chưa kiểm.

---

## 0. Tóm tắt

1. **[đo]** `1p` trên tập chấm cổng: `ft` 0,070, `zs` 0,129, `floor` 0,069. Fine-tune làm giảm `1p` ở 28/34 cặp quan hệ–chiều; sáu cặp tăng đều có n ≤ 90.
2. **[đo]** Mức `1p` ngang sàn là tổng của **hai chế độ trái ngược**. Khi điểm neo là **công ty nộp** (tâm của đồ thị hình sao, bậc trung vị khoảng 145; 43% truy vấn): `ft` 0,018, sàn 0,094, `zs` 0,088. Khi điểm neo là nút khác (57%): `ft` 0,110, sàn 0,050, `zs` 0,160. Phần mất ở nhóm đầu (−0,033) gần đúng bằng phần được ở nhóm sau (+0,034).
3. **[đo]** Ở nhóm điểm neo là công ty nộp, `ft` gần như bằng 0 với hầu hết họ đáp án (sự kiện 0,003, địa điểm 0,006, cơ quan 0,008, hàng hóa 0,010; ngoại lệ là thị trường, n = 43), và càng tệ khi điểm neo có nhiều đáp án dễ. Chính các quan hệ chính xác nhất trong mẫu D22 (`operates_in` 16/16, `impacted_by` 9/9 đúng, nhãn nháp) mất nhiều nhất, nên nhiễu nhãn không giải thích được việc giảm này.
4. **[đo]** Không phải do cách chia: valid/test chia **ngẫu nhiên theo cặp nút** (D15), không theo thời gian; mọi thực thể đều có cạnh train. Đáp án khó không bao giờ nối thẳng với điểm neo trong train. FB15k-237 cũng vậy (0,000), nhưng ở đó cùng công thức fine-tune vẫn chạy tốt.
5. **[đo]** Điều kiện (b) đạt nhờ **tra cứu**: 95% đáp án khó của `2i` và 89% của `3i` đã có sẵn trong train ở tất cả các nhánh trừ một. Một cách xếp hạng **không cần mô hình** ("đếm số nhánh đã có trong train, phá hòa bằng độ phổ biến") đạt trung bình 8 loại 0,134, còn `ft` đạt 0,136. Chuỗi (`2p`, `3p`) và hợp (`2u`, `up`) đều dưới mức sàn.
6. **[suy]** Cơ chế khả dĩ nhất: công thức fine-tune của UltraQuery (traversal dropout chỉ bỏ 25% cạnh đáp án; trộn nhiều phép giao) dạy mô hình dựa vào việc cạnh có sẵn hay không. Với điểm neo là tâm sao, cách đó đè mất cả độ phổ biến lẫn tín hiệu cấu trúc mà `ultra_50g` vốn có. Hai biến thể của cơ chế này chưa tách được nếu không chạy mô hình (mục 4).

---

## 1. Câu hỏi 1: cách chia valid/test

**[đo]** Theo `docs/finreflectkg_sub.md` mục 9 và D15: chia cạnh 90/5/5 **ngẫu nhiên theo cặp nút không thứ tự**, không theo năm. Nút nào cũng có cạnh train, nên không có thực thể mới ở valid.

| Đặc điểm đáp án khó `1p` (valid, tập chấm cổng; 7.224 đáp án của 5.176 truy vấn) | Tỉ lệ |
|---|---|
| nối thẳng với điểm neo trong train (qua bất kỳ quan hệ nào) | **0** (hệ quả của D15) |
| khoảng cách tới điểm neo trong đồ thị train = 2 / 3 / ≥ 4 | 0,424 / 0,563 / 0,013 |
| chưa từng là đuôi của quan hệ đó trong train | 0,128 |
| bậc train của đáp án ≤ 1 / của điểm neo ≤ 1 / một trong hai | 0,088 / 0,093 / 0,180 |

Đối chiếu tỉ lệ "đáp án khó `1p` nối thẳng với điểm neo trong train" trên valid: FB15k-237 BetaE 0,000 (cách dựng FB15k-237 đã loại cặp này), FinReflectKG-sub 0,000, FinDKG 0,302 (chia theo thời gian). Vậy về mặt này FinReflectKG-sub giống FB15k-237; **cách chia không phải điểm khác biệt**. Khác biệt nằm ở cấu trúc đồ thị: bậc trung vị trong train là 3 (FB15k-237: 22), và có khoảng 556 công ty nộp làm tâm sao.

Thực thể "hiếm" có ảnh hưởng nhưng nhỏ: với 12,8% đáp án chưa từng là đuôi của quan hệ, cả ba cách đều gần 0 (`ft` 0,012, `zs` 0,019, sàn 0,000). Với đáp án bậc 1, `ft` còn nhỉnh hơn `zs` (0,040 so với 0,004; n = 294).

## 2. Câu hỏi 2: `1p` theo quan hệ (`results/job03a/diagnosis/1p_by_relation.csv`)

Dấu `+` là chiều gốc (điểm neo thường là công ty nộp), `−` là chiều nghịch đảo (đáp án thường là công ty nộp). "Góp" là đóng góp của nhóm vào chênh lệch MRR `1p` toàn tập.

| Quan hệ | n | `ft` | `zs` | sàn | `ft`−`zs`, góp | D22 đúng/một phần/sai (nháp) |
|---|---|---|---|---|---|---|
| +operates_in | 420 | 0,021 | 0,138 | 0,141 | −0,117, −0,009 | 16/0/0 |
| +impacted_by | 266 | 0,003 | 0,095 | 0,232 | −0,092, −0,005 | 9/0/0 |
| −has_stake_in | 186 | 0,152 | 0,277 | 0,037 | −0,125, −0,004 | 5/2/0 |
| −produces | 307 | 0,150 | 0,224 | 0,029 | −0,074, −0,004 | 7/0/0 |
| −depends_on | 656 | 0,083 | 0,114 | 0,034 | −0,030, −0,004 | 4/16/4 |
| −partners_with | 236 | 0,116 | 0,195 | 0,042 | −0,079, −0,004 | 3/14/0 |
| +subject_to | 164 | 0,013 | 0,107 | 0,155 | −0,094, −0,003 | 2/2/2 |
| +depends_on | 381 | 0,008 | 0,048 | 0,028 | −0,040, −0,003 | 4/16/4 |
| −operates_in | 482 | 0,124 | 0,149 | 0,068 | −0,025, −0,002 | 16/0/0 |

- **[đo]** Quan hệ chiều `+` xuất phát từ công ty nộp tới nút trung tâm (địa điểm, sự kiện, cơ quan) là nơi `ft` sụp gần về 0 và thua sàn nhiều nhất. Với các quan hệ chiều `−` lớn trong bảng (đáp án là công ty), `ft` vẫn hơn sàn 1,8–5 lần, dù vẫn thua `zs`. Một số quan hệ chiều `−` nhỏ thì `ft` dưới sàn (`−regulates`, `−announces`, `−member_of`, `−impacts`; xem file CSV).
- **[đo]** Nối với D22 (nhãn nháp, n nhỏ): `operates_in` và `impacted_by` đúng hết trong mẫu nhưng mất nhiều nhất; `depends_on`, quan hệ nhiễu nhất (4/16/4), mất ít hơn. Không có dấu hiệu "quan hệ càng nhiễu thì fine-tune càng hỏng".

## 3. Câu hỏi 3: đáp án khó của `1p` (`1p_by_answer_feature.csv`, `summary.json`)

Bảng đặc điểm dùng truy vấn có đúng một đáp án khó (77,6% truy vấn `1p`).

**Theo điểm neo** (mức truy vấn, toàn bộ 5.176 truy vấn):

| Điểm neo | n (tỉ lệ) | số đáp án dễ TB | `ft` | `zs` | sàn |
|---|---|---|---|---|---|
| công ty nộp | 2.233 (0,431) | 18,7 | **0,018** | 0,088 | **0,094** |
| nút khác | 2.943 (0,569) | 5,8 | 0,110 | **0,160** | 0,050 |

**Điểm neo là công ty nộp, theo họ đáp án** (truy vấn một đáp án khó, n ≥ 20):

| Họ đáp án | n | `ft` | `zs` | sàn |
|---|---|---|---|---|
| cơ quan | 144 | 0,008 | 0,142 | 0,173 |
| sự kiện | 201 | 0,003 | 0,071 | 0,201 |
| địa điểm | 136 | 0,006 | 0,188 | 0,135 |
| hàng hóa | 361 | 0,010 | 0,026 | 0,031 |
| công ty không nộp | 356 | 0,015 | 0,013 | 0,020 |
| công ty nộp | 151 | 0,044 | 0,180 | 0,052 |
| thị trường | 43 | 0,373 | 0,454 | 0,460 |

**Điểm neo là công ty nộp, theo số đáp án dễ của truy vấn:** ≤ 2: `ft` 0,083, `zs` 0,161, sàn 0,137 (n = 290); 3–5: 0,017 / 0,063 / 0,070; 6–10: 0,010 / 0,056 / 0,062; 11–20: 0,004 / 0,065 / 0,103; > 20: 0,008 / 0,078 / 0,082.

**Theo bằng chứng cấu trúc** (số hàng xóm chung của điểm neo và đáp án trong train): 0: `ft` 0,063, `zs` 0,075 (61% đáp án); 1: 0,136 / 0,208; 2–5: 0,110 / 0,281; > 5: **0,045 / 0,277** (n = 187). `zs` tăng mạnh theo bằng chứng cấu trúc, `ft` thì không, thậm chí giảm ở nhóm nhiều hàng xóm chung nhất. Theo độ phổ biến (thứ hạng của đáp án dưới mức sàn bằng 1, tức đáp án là đuôi phổ biến nhất của quan hệ): `ft` 0,295, `zs` 0,571.

**[đo] Kết luận câu 3:** chỗ hỏng là truy vấn có **điểm neo là tâm sao với nhiều hàng xóm cùng quan hệ**. Ở đó `ft` đánh mất cả hai tín hiệu mà `zs` dùng được: độ phổ biến của đuôi và hàng xóm chung. Đây không phải chuyện đáp án hiếm.

## 4. Câu hỏi 4: phép giao (`intersection_lookup.csv`)

Với mỗi đáp án khó, đếm số nhánh của truy vấn đã đúng sẵn trong đồ thị train (cách phân tích của bài FB15k-237+H). "Tra cứu + phổ biến" là cách xếp hạng không cần mô hình, được nghĩ ra **sau khi thấy kết quả** và chỉ dùng để chẩn đoán: xếp theo số nhánh đã đúng trong train, hòa thì theo điểm mức sàn, rồi theo khóa phá hòa của D23; lọc như ULTRA.

| Loại | Đáp án khó có (số nhánh − 1) nhánh đúng sẵn | Có ≥ 1 nhánh đúng sẵn | `ft` | Tra cứu + phổ biến | Sàn |
|---|---|---|---|---|---|
| `2i` | 0,951 | 0,951 | 0,264 | 0,238 | 0,128 |
| `3i` | 0,886 | 0,989 | 0,556 | 0,496 | 0,147 |
| `4i` (chỉ báo) | 0,876 | 0,998 | 0,736 | 0,681 | 0,150 |
| `pi` (nhánh `1p` đúng sẵn) | 0,713 | 0,713 | 0,114 | 0,117 | 0,073 |

- **[đo]** Trung bình 8 loại của (b): `ft` 0,1360; tra cứu + phổ biến (thay sàn ở `2i`, `3i`, `pi`; các loại khác giữ sàn vì với đáp án khó, phép toán cuối không bao giờ đúng sẵn trong train) 0,1340; sàn D23 0,0711. Vậy so với một bộ thực thi ký hiệu không học, mô hình chỉ hơn **+0,002**.
- **[đo]** Khi không nhánh nào đúng sẵn, mô hình thua sàn: `2i` (304 truy vấn) `ft` 0,039, sàn 0,087; `pi` (2.060 truy vấn) `ft` 0,031, sàn 0,038, tra cứu + phổ biến 0,050.
- Mức sàn D23 bỏ qua điểm neo (đã ghi trước), nên phép giao vượt nó chỉ nhờ tra cứu. Điều kiện (b) đạt vì vậy, không chứng minh mô hình học được suy luận nhiều bước trên KG này.

## 5. Câu hỏi 5: cách huấn luyện (config, trainer, mã ULTRA)

| Mục | job03a B1u50 | UltraQuery gốc (`config/ultraquery/pretrain.yaml`) |
|---|---|---|
| Mô hình | Ultra 6 × 64, `QueryNBFNet`, `sum`, DistMult, logic tích | như nhau |
| Khởi tạo | `ultra_50g.pth` | `ultra_4g.pth` |
| Traversal dropout | 0,25, `more_dropout` 0 | như nhau (bản quy nạp dùng 0,5) |
| Loss | BCE trên mọi thực thể, trọng số âm tự đối kháng nhiệt độ 0,2, `strict_negative` | như nhau (`ultra_query_loss` chép nguyên của `run_query.py`) |
| Tối ưu | Adam, lr 5e-4, 40.000 bước | như nhau |
| Batch hiệu dụng | 32 (16 × 2, D25) | 32 mỗi GPU × 4 GPU = 128, nên gốc thấy gấp 4 lần số mẫu |
| Trộn loại truy vấn | hoán vị đều trên tập train, nên theo kích thước tập: mỗi loại `1p 2p 3p 2i 3i` 18,2%, mỗi loại phủ định 1,8% | như nhau (cùng tỉ lệ 10:1 của BetaE) |
| Chọn checkpoint | TB 14 loại trên tập chọn (D24) | `fast_test` trên valid |

Những điểm liên quan **[đo, từ mã và dữ liệu]**:
- **Traversal dropout** (`third_party/ultra/ultra/ultraquery.py`, `traversal_dropout`): ở mỗi phép chiếu khi huấn luyện, mỗi cạnh (h, r, ·) đi được từ điểm neo bị bỏ độc lập với xác suất 0,25, trừ cạnh có một đầu bậc ≤ 1. Trên FinReflectKG-sub, 98,5% cạnh train bỏ được, nên quy tắc giữ cạnh bậc ≤ 1 không đáng kể. Kết quả: khi huấn luyện, khoảng **75% đáp án `1p` là cạnh có sẵn trong đồ thị**. Ở valid, đáp án khó **không bao giờ** là cạnh có sẵn. ULTRA lúc tiền huấn luyện link prediction thì luôn bỏ cạnh đích (`remove_easy_edges`). Đồ thị có `inverse_rel_plus_one=True` nên cạnh nghịch đảo được tìm đúng (kiểm bằng đọc mã).
- **Truy vấn `1p` lúc train** (38.410 truy vấn): điểm neo là công ty nộp chỉ chiếm 19,8% số truy vấn nhưng mang **50,7% số cặp (truy vấn, đáp án) dương** (TB 9,5 đáp án so với 2,3).
- **Đường học trên tập chọn** (`trajectory.csv`): `1p` đạt 0,091 ở bước 2.000, xuống 0,046 ở bước 8.000, rồi dao động 0,059–0,081 đến hết, quanh mức sàn của tập chọn (0,073). Trung bình 8 loại chỉ tăng từ 0,117 lên 0,130; điểm chọn tăng từ 0,087 lên 0,096. `zs` chưa đo trên tập chọn (chỉ có 0,129 trên tập chấm cổng; mức sàn hai tập gần nhau, 0,073 và 0,069), nên con số "giảm ngay trong 2.000 bước đầu" là ước lượng. Phần giảm của `1p` diễn ra sớm và không hồi lại, nên tăng ngân sách bước không có khả năng sửa được.
- B1uq (người dùng báo, chưa có file): xuất phát từ `1p` 0,011, đến bước 10.000 là 0,055, cùng vùng với B1u50. Nếu bản cuối xác nhận điều này thì khởi tạo không quyết định mức cân bằng của `1p`.

## 6. Các giả thuyết, xếp theo bằng chứng

| # | Giả thuyết | Bằng chứng | Kết luận |
|---|---|---|---|
| G1 | Fine-tune phá năng lực dự đoán liên kết của `ultra_50g` **ở truy vấn có điểm neo là tâm sao** | [đo] mục 2–3: `ft` 0,018 so với `zs` 0,088 ở nhóm này; giảm theo số đáp án dễ; mất cả độ phổ biến lẫn hàng xóm chung. [đo] mục 5: giảm sớm, không hồi | **Đứng vững về vị trí**; cơ chế xem G1a/G1b |
| G1a | ... vì mục tiêu huấn luyện lệch với valid: 75% cạnh đáp án hiện diện, nên mô hình học "kề trực tiếp thì đúng, còn lại đẩy xuống", và trọng số âm tự đối kháng phạt mạnh nhất các nút phổ biến không kề | [đo] cơ chế dropout, 51% cặp dương của `1p` có điểm neo là công ty nộp. [suy] việc mô hình "đẩy xuống" các nút phổ biến không kề chưa được quan sát trên điểm số | Khả dĩ nhất, chưa kiểm |
| G1b | ... vì áp lực từ phép giao: với t-norm tích, một nút phổ biến bị chấm cao ở một nhánh sẽ thành dương tính giả, nên mô hình học phép chiếu chỉ giữ hàng xóm trực tiếp | [đo] phép giao cải thiện dần trong lúc `1p` đi xuống; 95% đáp án `2i` giải được bằng tra cứu. [suy] quan hệ nhân quả | Khả dĩ, chưa tách khỏi G1a |
| G2 | Mức sàn mạnh đúng ở nhóm điểm neo là tâm sao | [đo] sàn 0,094 so với 0,050; `zs` cũng không vượt sàn ở nhóm này (0,088) | Đúng. Muốn qua (a), mô hình phải giữ độ phổ biến ở nhóm này và dùng cấu trúc ở nhóm còn lại; `zs` làm được tổng thể (0,129) |
| G3 | Nhiễu nhãn (trích xuất bằng LLM) | [đo] mất nhiều nhất ở quan hệ chính xác nhất trong D22; `zs` đạt 0,129 trên cùng nhãn | **Không phải nguyên nhân chính**. Nhiễu vẫn hạ trần của mọi mô hình |
| G4 | Chia theo thời gian, thực thể mới, hoặc cạnh đáp án bị lộ | [đo] chia ngẫu nhiên theo cặp, không có thực thể mới, không kề trực tiếp (giống FB15k-237) | **Bác** |
| G5 | Quy tắc giữ cạnh bậc ≤ 1 của traversal dropout | [đo] 98,5% cạnh bỏ được | **Bác** |
| G6 | Thiếu ngân sách bước | [đo] `1p` không tăng sau bước 2.000 | **Bác** cho `1p` |
| G7 | Batch hiệu dụng nhỏ hơn bản gốc 4 lần | không đo | Ít khả năng: hướng trôi có hệ thống và xuất hiện sớm |
| G8 | Khởi tạo | B1uq (người dùng báo, bước 10.000) về cùng vùng | Có thể bác khi B1uq xong |
| G9 | `2u` rất thấp (0,0095 so với sàn 0,045) do điểm số giữa hai nhánh không cùng thang: đáp án khó bị chấm gần 0 ở nhánh của nó nên thua mọi nút được nhánh kia chấm cao | [suy] chưa có điểm số | Mở |

## 7. Kiểm tra rẻ để xác nhận cơ chế (đề xuất, chưa chạy)

Cả bốn kiểm tra cần torch, nên phải chạy trong Docker `finhrm:0.1`. C1–C3 chỉ suy luận. Đề xuất chạy trên **tập chọn** (300 truy vấn mỗi loại) thay vì tập chấm cổng, để tập chấm cổng không bị dùng thêm cho các quyết định sau này. Số đo chỉ để chẩn đoán.

- **C1** `ultra_50g` zero-shot trên 14 loại của tập chọn (5–10 phút GPU). Câu hỏi: fine-tune có giúp được gì cho chuỗi và hợp không, hay `zs` cũng dưới sàn?
- **C2** So điểm số trên các truy vấn `1p` có điểm neo là công ty nộp của tập chọn, giữa `best.pt` của B1u50 và `ultra_50g`: thứ hạng của các nút phổ biến không kề và của đáp án dễ. Phân biệt "đẩy xuống có hệ thống" (G1a) với "điểm số thành nhiễu".
- **C3** Phản thực tế: chấm lại B1u50 trên các truy vấn đó sau khi bỏ cạnh (h, r, ·) của điểm neo khỏi đồ thị. Nếu RR tăng mạnh thì chỗ hỏng phụ thuộc vào tín hiệu "có cạnh sẵn".
- **C4** (huấn luyện ngắn, phải ghi trước) ba lượt 4.000 bước trên laptop, khoảng 1,5–2 giờ mỗi lượt, sau khi M0b xong: (i) công thức hiện tại, (ii) chỉ `1p`, (iii) `1p` luôn bỏ cạnh đích (dropout 1,0 cho `1p`, 0,25 cho loại khác). (i) so với (ii) tách G1b; (i) so với (iii) tách G1a.

## 8. Hướng đi

Mỗi hướng là một quyết định riêng, chờ người dùng.

**H-A. Áp D28 nếu cổng chính thức trượt** (chờ thầy). Chi phí tính toán: 0. Rủi ro: góc "tài chính" của khóa luận yếu đi; RQ2 phụ thuộc FinKG-VN v1 chưa dựng (parser liên kết P/R 0,68/0,65). Claude khuyên: chuẩn bị áp D28 và **không cứu cổng**. Cổng ghi trước đã làm đúng việc của nó, và chẩn đoán này biến thất bại thành một phát hiện có thể báo cáo (H-E).

**H-B. Công thức fine-tune khác, như một thí nghiệm mới** (ghi trước dưới số D mới, ghi rõ là sau khi thấy kết quả). Ứng viên, chọn sau C4: (1) thêm loss link prediction của ULTRA (bỏ cạnh đích) song song với loss truy vấn; (2) dropout theo loại (`1p` luôn bỏ cạnh đích); (3) lr nhỏ hơn hoặc kéo trọng số về `ultra_50g`. Chi phí: C4 khoảng 6 giờ laptop, cộng một lượt đầy đủ khoảng 12 giờ server hoặc hai phiên Kaggle cho mỗi công thức. Rủi ro: (i) **không đổi được kết quả D23**, vì thêm ứng viên sau khi thấy số là trái luật; (ii) được thiết kế từ chính tập chấm cổng nên ước lượng trên tập đó sẽ lạc quan; (iii) theo D27, nếu dùng thì mọi baseline và FinHRM trên KG này phải cùng công thức, lệch khỏi công thức công bố của UltraQuery; (iv) dù sửa được `1p` thì (b) vẫn bị tra cứu chi phối (mục 4), nên khoảng trống để phân biệt mô hình ở RQ1/RQ4 vẫn nhỏ. Claude khuyên: chỉ làm nếu C2/C3 xác nhận G1a. Khi đó giá trị chính là cho mô-đun L của FinHRM (L lượt 1 dùng đúng loss này theo D37, nên cũng sẽ sụp), không phải để cứu cổng.

**H-C. Sửa dữ liệu:** không tìm thấy lỗi. Cấu trúc hình sao, nút trung tâm và cách chia theo cặp là tính chất của dữ liệu, cùng quy ước với FB15k-237. Bỏ truy vấn có điểm neo là tâm sao, hay bỏ nút trung tâm, để qua cổng là "chỉnh bộ lọc để vượt mức sàn", D23 cấm. Claude khuyên: **không sửa**.

**H-D. Khởi tạo mô-đun L từ `ultra_50g`** (thay quy tắc D29 (iii) "lấy cách khởi tạo của lượt B1 thắng trên tập chọn"). Lý do để thận trọng: (i) con số 0,129 đo trên tập chấm cổng, nên đổi quy tắc vì nó là quyết định sau khi thấy số; (ii) nếu B1u50 thắng tập chọn thì D29 (iii) đã cho ra `ultra_50g`; (iii) quan trọng hơn, khởi tạo không chặn được sụp đổ (G8): FinHRM lượt 1 học cùng loss với UltraQuery (D37), nên với công thức hiện tại L cũng sẽ sụp như B1. Claude khuyên: giữ D29 (iii), quyết khi B1uq xong. Thứ quyết định thật là công thức huấn luyện (H-B), hoặc một lựa chọn thiết kế bàn cùng thầy: đóng băng hay ràng buộc L quanh `ultra_50g` và chỉ học H.

**H-E. Tác động lên câu chuyện khóa luận.**
- **RQ1:** trên FinReflectKG-sub, baseline mạnh nhất hiện có chỉ ngang "tra cứu + phổ biến", nên mọi chênh lệch của FinHRM ở đây khó diễn giải. Cần đưa baseline ký hiệu thuần (tra cứu + phổ biến, đúng đề xuất 2 còn mở trong CLAUDE.md mục 9) vào mọi bảng, cạnh mức sàn D23. Trên FB15k-237(+H), RQ1 không bị ảnh hưởng.
- **RQ2:** không đổi trực tiếp (làm trên FinKG-VN). [suy] Ở các truy vấn có điểm neo là tâm sao, cấu trúc thưa và độ phổ biến chi phối; đây là chỗ luật miền có thể giúp, nếu FinKG-VN có cấu trúc tương tự.
- **RQ3:** `4p` 0,032 dưới sàn 0,037, còn `4i` do tra cứu (0,736 so với tra cứu 0,681). Vậy không đo được tổng quát hóa theo độ sâu trên KG này; dùng FB15k-237+H (đã có trong D10 và D28).
- **RQ4:** như RQ1.
- **Đóng góp mới có thể báo cáo:** "phân tích khả năng học của KG tài chính trích xuất bằng LLM". Cổng ghi trước, kết quả âm báo trung thực, cơ chế định vị được (tâm sao, tra cứu), và bằng chứng trong miền tài chính cho phê phán của bài FB15k-237+H. Đây là điểm mạnh về phương pháp, không phải điểm yếu, nếu viết đúng như vậy.

## 9. Đoạn cho thư gửi thầy (người dùng sửa trước khi gửi)

> **Cập nhật về cổng khả năng học của FinReflectKG-sub.** Lượt UltraQuery fine-tune đầu tiên (khởi tạo ULTRA 50g, 40 nghìn bước) chưa qua cổng ghi trước: ở truy vấn một bước, MRR 0,070 chỉ ngang mức sàn độ phổ biến 0,069, trong khi chính ULTRA 50g không fine-tune đạt 0,129. Em đã phân tích trên valid. Phần hỏng tập trung ở truy vấn có điểm neo là công ty nộp báo cáo (tâm của đồ thị hình sao, 43% truy vấn): ở đó mô hình fine-tune gần như về 0 (0,018), còn mức sàn đạt 0,094. Với các truy vấn còn lại, mô hình vẫn hơn mức sàn hai lần. Nhiễu nhãn và cách chia dữ liệu không giải thích được việc giảm này. Phần nhiều bước qua cổng chủ yếu nhờ tra cứu: 89–95% đáp án của phép giao đã có sẵn trong train ở mọi nhánh trừ một, và một bộ thực thi ký hiệu không học đạt 0,134 so với 0,136 của mô hình. Em đoán nguyên nhân là công thức fine-tune chuẩn của UltraQuery (75% cạnh đáp án vẫn hiện diện khi huấn luyện) không hợp với đồ thị hình sao; em sẽ kiểm bằng vài phép đo chỉ suy luận. Em chờ hai ứng viên còn lại để chấm cổng chính thức, và nếu trượt, em đề nghị theo phương án D28 (FB15k-237 và +H làm bộ chính, KG tài chính là nghiên cứu tình huống), kèm phân tích này như một kết quả. Em xin ý kiến thầy về hai điểm: thầy có đồng ý không "cứu" cổng bằng công thức huấn luyện mới (chỉ làm thí nghiệm riêng, ghi rõ là làm sau), và có nên đưa baseline ký hiệu thuần (tra cứu cộng độ phổ biến) vào mọi bảng không.

## 10. Hạn chế của phân tích này

- Phân tích làm sau khi thấy kết quả, trên chính tập chấm cổng; cách xếp hạng "tra cứu + phổ biến" và cách tách theo công ty nộp được chọn sau khi xem số. Chúng là chẩn đoán, không phải kết quả kiểm định.
- Chỉ có RR theo truy vấn, chưa có điểm số của mô hình, nên cơ chế (G1a/G1b, G9) là suy đoán cho tới khi chạy C1–C4.
- `zs` chỉ có cho `1p`. Nhãn D22 là nháp, n theo quan hệ rất nhỏ.
- Số liệu B1uq là người dùng báo (bước 10.000), chưa có file. B2 chưa xong.


## 11. Kết quả C1–C3 (D39, phiên 10, 2026-11-04)

Tiêu chí ghi trước ở **D39** (commit `ad8b975`). Chỉ suy luận, **tập chọn** của valid (300 truy vấn mỗi loại), không dùng tập chấm cổng, không đụng test. `ft` = B1u50 `best.pt`, `zs` = `ultra_50g`, `uq` = `ultraquery.pth`. Mã: `scripts/job03a_mechanism.py`, `scripts/job03a_mechanism_all.sh` (RTX 4060 laptop, tổng khoảng 10 phút). Kết quả: `results/job03a/mechanism/` (`c1_per_type.csv`, `c2_scores.csv`, `c3_counterfactual.csv`, `summary.json`). KTC 95% bootstrap, 10.000 lần. Kiểm trước: RR qua đường của script trùng `evaluate()` (chênh 0) ở cả ba mô hình; `ft` TB 14 loại 0,0956, trùng điểm chọn checkpoint của B1u50.

### 11.1. C1: `zs` và `ft` trên 14 loại (MRR, tập chọn)

| Loại | `zs` | `ft` | sàn | | Loại | `zs` | `ft` | sàn |
|---|---|---|---|---|---|---|---|---|
| `1p` | **0,120** | 0,070 | 0,073 | | `2in` | 0,031 | 0,009 | 0,043 |
| `2p` | 0,008 | 0,029 | 0,050 | | `3in` | 0,056 | 0,156 | 0,092 |
| `3p` | 0,005 | 0,032 | 0,041 | | `inp` | 0,008 | 0,032 | 0,061 |
| `2i` | 0,142 | 0,229 | 0,106 | | `pin` | 0,001 | 0,021 | 0,029 |
| `3i` | 0,185 | 0,580 | 0,157 | | `pni` | 0,015 | 0,009 | 0,024 |
| `ip` | 0,018 | 0,057 | 0,045 | | `2u` | 0,049 | 0,011 | 0,048 |
| `pi` | 0,047 | 0,089 | 0,062 | | `up` | 0,003 | 0,016 | 0,034 |

Trung bình 8 loại (b) của D23: `zs` 0,057, `ft` 0,130, sàn 0,068; `zs` − sàn −0,011 [−0,018; −0,004].

- **[đo]** `zs` vượt sàn ở `1p` (+0,047 [+0,021; +0,074]) nhưng **dưới sàn ở mọi chuỗi và hợp** (`2p` 0,008, `3p` 0,005, `up` 0,003). ULTRA tiền huấn luyện dự đoán liên kết không biết thực thi chuỗi trên tập mờ; đây không phải năng lực mà fine-tune làm mất.
- **[đo]** Fine-tune cải thiện chuỗi (`2p` +0,021, `3p` +0,028) nhưng vẫn dưới sàn; phần lớn lợi ở phép giao (`3i` +0,40). `2u` giảm (0,049 → 0,011), khớp G9 (hai nhánh không cùng thang), chưa kiểm.
- Vậy trên KG này chưa có mô hình nào vượt sàn ở chuỗi và hợp, dù fine-tune hay không.

### 11.2. C2: điểm số trên `1p`, đồ thị gốc

| Số đo (TB theo truy vấn [KTC 95%]) | công ty nộp: `ft` | công ty nộp: `zs` | điểm neo khác: `ft` | điểm neo khác: `zs` |
|---|---|---|---|---|
| n | 129 | 129 | 171 | 171 |
| m1 Spearman với điểm sàn | 0,20 [0,18; 0,23] | 0,18 [0,16; 0,19] | 0,32 | 0,32 |
| m2 phân vị thứ hạng của 10 nút phổ biến không kề | **0,55** [0,48; 0,60] | **0,02** [0,01; 0,02] | 0,04 | 0,01 |
| m3 tỉ lệ kề điểm neo trong top-10 | **0,86** [0,81; 0,91] | **0,43** [0,40; 0,47] | 0,23 | 0,20 |
| xác suất TB của đáp án dễ / đáp án khó / trung vị ứng viên | 0,92 / 0,33 / 0,27 | 0,47 / 0,35 / 0,09 | 0,94 / 0,21 / 0,08 | 0,85 / 0,61 / 0,07 |
| m5 Spearman `ft`–`zs` | 0,10 [0,07; 0,12] | | 0,24 | |

- **[đo]** Dự đoán ghi trước của G1a đúng cả hai vế ở nhóm công ty nộp: top-10 ứng viên của `ft` gần như toàn nút đã kề điểm neo qua quan hệ khác (0,86 so với 0,43), còn các đuôi phổ biến không kề bị đẩy xuống giữa bảng xếp hạng (phân vị 0,55 so với 0,02). Không phải "điểm số thành nhiễu": m1 của `ft` không gần 0 và m3 tăng mạnh.
- **[đo]** Ở nhóm điểm neo khác, `ft` và `zs` gần như giống nhau về m2, m3: thiên lệch chỉ xuất hiện ở tâm sao.
- **[đo]** `ft` rất chắc với đáp án dễ (0,92) và đẩy xác suất của nhiều ứng viên lên (trung vị 0,27), nên đáp án khó (0,33) gần như không tách khỏi nền.

### 11.3. C3: bỏ cạnh `(neo, r, ·)` lúc suy luận (`traversal_dropout` tỉ lệ 1,0)

| Mô hình, nhóm | n | MRR gốc | MRR sau khi bỏ | chênh [KTC 95%] | số cạnh bỏ TB |
|---|---|---|---|---|---|
| `ft`, công ty nộp | 129 | 0,009 | 0,012 | +0,003 [−0,004; +0,012] | 38,8 |
| `ft`, điểm neo khác | 171 | 0,117 | 0,097 | −0,020 [−0,045; +0,003] | 9,9 |
| `zs`, công ty nộp | 129 | 0,073 | 0,047 | −0,026 [−0,046; −0,010] | 38,8 |
| `zs`, điểm neo khác | 171 | 0,156 | 0,112 | −0,044 [−0,072; −0,020] | 9,9 |
| `uq` FB15k-237, ≤ 2 đáp án dễ | 157 | 0,565 | 0,591 | +0,026 [+0,006; +0,050] | 1,0 |
| `uq` FB15k-237, 3–10 | 84 | 0,267 | 0,255 | −0,012 [−0,068; +0,046] | 11,0 |
| `uq` FB15k-237, > 10 | 59 | 0,160 | 0,109 | −0,052 [−0,085; −0,020] | 62,7 |

- **[đo]** Bỏ cạnh `(neo, r, ·)` **không cứu được** `ft` ở nhóm công ty nộp. Theo diễn giải ghi trước, vế "chỗ hỏng phụ thuộc tín hiệu có cạnh `r` sẵn lúc suy luận" **không được ủng hộ**. Chênh của `ft` trừ chênh của `zs` dương (+0,029 [+0,012; +0,050]), nhưng đó chủ yếu là `zs` mất đi, không phải `ft` hồi lại.
- **[đo]** `zs` và `uq` (ở nhóm nhiều đáp án dễ) đều giảm khi bỏ cạnh: các cạnh `r` của điểm neo là tín hiệu hữu ích cho mô hình bình thường. Đối chứng FB15k-237 không cho thấy hiện tượng bất thường nào; vì `ft` không hồi lại, đối chứng này không cần để tách "hình sao" khỏi "công thức nói chung".

### 11.4. Đọc chung (phần **[suy]** là diễn giải sau khi thấy số)

- **[đo]** Cơ chế ở vị trí: `ft` học một thiên lệch có hệ thống "nút đã kề điểm neo thì xếp cao", và thiên lệch này chỉ gây hại ở tâm sao (nhiều hàng xóm, đáp án khó không bao giờ kề).
- **[suy]** C3 cho thấy thiên lệch không nằm ở cạnh `r` lúc suy luận mà ở các nút kề qua **quan hệ khác**, nên bỏ cạnh `r` không đổi được top-10 của `ft`. Khớp với cách huấn luyện (75% đáp án `1p` là cạnh có sẵn), nhưng C3 không tách được G1a với G1b; chỉ C4 tách được.
- **[đo]** C1 làm yếu một phần lập luận của mục 6: fine-tune không "phá" năng lực nhiều bước của `ultra_50g`, vì `ultra_50g` vốn không có năng lực đó (dưới sàn ở mọi chuỗi và hợp). Fine-tune đổi `1p` lấy chuỗi và phép giao; tổng lại vẫn không vượt sàn ở chuỗi và hợp.
- Hệ quả cho FinHRM trên KG này (không phải quyết định): mô-đun L phải được huấn luyện mới thực thi được chuỗi, và công thức huấn luyện hiện tại sinh ra thiên lệch ở tâm sao. Việc có chạy C4 hay không quyết riêng (mục B2 của brief phiên 10).
