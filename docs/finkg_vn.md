# FinKG-VN v1: mô tả bộ dữ liệu

**Ngày:** 2026-11-11 (phiên 36). **Trạng thái:** nháp của Claude, gom từ các ghi chú D93, D94 và các tệp kết quả; người dùng chưa duyệt từng mục.
**Quyết định gốc:** `docs/decisions.md` D93 (0)–(12) và các ghi chú (a)–(ig) trở đi; D94. **Tài liệu kèm:** `docs/finkg_vn_quality_rules.md` (quy tắc chất lượng và mọi số đo trích xuất), `docs/finkg_vn_ontology.md` (ontology, đối chiếu FIBO), `docs/finkg_vn_gold_guide.md` (hướng dẫn gán nhãn), `docs/finkg_vn_prompts/` (lời giao việc cho mô hình), `docs/kg_quality_sources.md` (cách làm của các bên khác).

## 0. Tóm tắt và vị trí trong khóa luận

FinKG-VN v1 là đồ thị tri thức về **sở hữu – kiểm soát, lãnh đạo, kiểm toán, niêm yết** của các công ty niêm yết trên HOSE và HNX, trích bằng trình trích bảng và biểu thức chính quy (không dùng mô hình ngôn ngữ để trích) từ văn bản OCR của báo cáo tài chính kiểm toán năm.

- **Vị trí (D93 (0)):** phần bổ sung trên thị trường Việt Nam. KG chính của khóa luận vẫn là FinReflectKG-sub (FinKG, D7); mọi bảng kết quả chính không đổi. FinKG-VN **không** huấn luyện mô hình mạng, không có tầng dự đoán, không có mô-đun H, không chia train/valid/test.
- **Quy mô:** ảnh chụp năm 2024 có **4.839 nút, 6.872 cạnh lưu, 5.194 cạnh suy ra** (đồ thị hỏi đáp gộp 12.066 bộ ba); đồ thị ba năm 2022–2024 có **5.888 nút, 17.326 dòng cạnh**.
- **Dùng để:** minh họa luật kiểm soát (suy diễn tiến), ontology đối chiếu FIBO, và hỏi đáp tiếng Việt chỉ bằng tầng ký hiệu (mục 8).

## 1. Nguồn dữ liệu

| Nguồn | Dùng cho | Ghi chú |
|---|---|---|
| HF `tinixai/ocr_annual_financials` (CC BY-NC 4.0), thư mục `ocr_annual_financials/` | mọi cạnh trích | OCR báo cáo tài chính kiểm toán năm; chỉ dùng năm tài chính 2022, 2023, 2024; **không đọc năm 2025**, không lấy 2015–2021 |
| Công bố thành phần VN100 (HOSE, 15/07/2024) và trang HNX30 (23/10/2024), `data/external/vn_index/` | lớp lõi; `listed_on` của lớp lõi | 130 mã, 116 mã có báo cáo năm 2024 |
| Danh sách niêm yết cuối năm 2024, `data/external/vn_listing/` | tổng thể 604 mã; `listed_on` | **bản dựng lại** từ dữ liệu giao dịch CafeF, đối chiếu danh sách hiện tại của hai sở: HOSE 390 mã (công bố 393), HNX 307 (khoảng 312) |
| Chỉ số ngành VNAllshare (HOSE) | `in_sector` của mã HOSE trong VNAllshare (257 cạnh) | rổ chỉ số xây theo GICS, không phải nhãn GICS |
| Cột "Ngành" của danh sách HNX, tải 2026-11-10 | `in_sector` của mã HNX (237 cạnh) | nhãn năm 2026, cách phân ngành riêng của HNX, **không so được** với ngành VNAllshare, độ đúng không đo; 110/604 mã vẫn không có ngành |
| Tên tổ chức phát hành trong danh sách của hai sở (tải 2026-11-10) | bảng bí danh mã – tên | tên có thể đã đổi so với 2024 |

Mỗi mã dùng **một tài liệu chính** mỗi năm, chọn bằng quy tắc máy (`pick_doc`: bỏ bản tiếng Anh, bản giải trình, tệp dưới 30.000 byte; ưu tiên bản hợp nhất lớn nhất). Năm 2024: hợp nhất 341, bản duy nhất 250, bản riêng 10.

## 2. Phạm vi: ba lớp dữ liệu

| Lớp | Tổng thể | Báo cáo trích được | Mẫu kiểm tra | Cách gọi nhãn (bắt buộc) |
|---|---|---|---|---|
| **Lõi** (VN100 + HNX30, năm 2024) | 130 mã, 116 có báo cáo | 116/116 | 12 báo cáo, hạt giống 20261119 | "mô hình soạn, người dùng duyệt bảng" (222/222 dòng `dung`; bốn báo cáo lớn được mô hình đọc lại độc lập, trùng 142/142 dòng) |
| **Mở rộng** (mọi mã HOSE + HNX còn lại có báo cáo năm 2024; không UPCoM) | 488 mã | 485/488 (PGV lỗi chạy; PSE, TIX không có báo cáo dùng được) | 24 báo cáo, hạt giống 20261120; thêm 12 mã dự phòng dùng để đo lại phần chức danh | "nhãn do mô hình ngôn ngữ soạn và kiểm chéo, không có người gán nhãn" |
| **Lịch sử** (báo cáo năm 2022, 2023 của 604 mã trên) | 560 và 538 cặp (mã, năm) | 551 và 528 | 24 báo cáo (12 mỗi năm), hạt giống 20261125 | như lớp mở rộng, nói thêm: "một bản nhãn và một lượt kiểm; hai báo cáo lớn nhất (55% số dòng công ty con và liên kết) có thêm một bản đọc độc lập, bổ sung sau khi phát hiện lượt kiểm không chép giá trị in trước khi so" |

- Ba năm cộng lại: 1.680 báo cáo được trích (2024: 601; 2023: 528; 2022: 551).
- **12 cặp dự phòng của lớp lịch sử vẫn giữ mù và không có trong đồ thị:** VCB, HDG, ABT, SRC, PMS, BXH (báo cáo năm 2022); CRE, AAA, TLH, KMR, VTZ, TV3 (báo cáo năm 2023). Chúng chỉ được trích bổ sung khi người dùng quyết không sửa trình trích nữa.
- Mẫu của lớp lịch sử đo **báo cáo cũ của những công ty có báo cáo năm 2024 đã mở**, không đo công ty mới.

## 3. Quy trình

1. **Trích** (`src/finhrm/extract/`, `scripts/finkg_vn_extract_all.py --year`): trình trích bảng HTML và biểu thức chính quy trên văn bản OCR; không gọi mô hình ngôn ngữ. Trình trích **đóng băng** trước mỗi phép đo (mã băm từng tệp ghi ở D93; bản hiện hành: `people.py` blob `edee7990c93d`, `structure.py` `42136bccc0e4`, `meta.py` `3a257e770d2f`, `pipeline.py` `c7960d355251`, `ocr_doc.py` `8320e54890ce`, `schema.py` `bf7846b2c993`, `src/finhrm/kg/normalize.py` `fd9e9f2dd6d8`; bộ chấm `scripts/eval_pilot_parsers.py` `61dc315f67d9`). Tài liệu gây lỗi chạy được ghi lại, không sửa trình trích.
2. **Bảng bí danh mã – tên** (`scripts/finkg_vn_alias.py`): một tên công ty con hay liên kết chỉ được nối vào mã niêm yết khi khóa tên chuẩn hóa **trùng chính xác** tên chính thức của hai sở (nguồn S1; mẫu chấm mù do mô hình: 55/55). Tên do trình trích đọc (S3) không xác nhận được (0/5) nên không dùng để gộp nút. Kết quả: chỉ **129 dòng** nối được vào mã; phần lớn công ty con niêm yết vẫn là nút `org:` rời.
3. **Dựng đồ thị** (`scripts/finkg_vn_build.py`, `finkg_vn_build_3y.py`): nút `co:<MÃ>`, `org:<khóa tên>` (gộp giữa các báo cáo bằng khóa trùng chính xác), `person:<MÃ>:<khóa tên>` (người **không gộp** giữa các công ty), `auditor:`, `province:`, `exchange:`, `sector:`. Mọi cạnh trích mang năm, ngày kết thúc năm tài chính, tệp, trang, lớp, mức D94 và cờ.
4. **Bảng kiểm tự động** (D94 (6)): năm 2024 loại 0 cạnh (tỷ lệ ngoài 0–100, cạnh tự trỏ, thiếu nguồn gốc); **5.182/5.774 = 89,7% cạnh trích không dính cờ đáng ngờ**. Con số này **không phải độ chính xác**: phần lớn cạnh dính cờ là do `count_mismatch` (số dòng trích khác câu nêu số lượng của báo cáo).
5. **Cạnh từ nguồn có cấu trúc:** `listed_on` (604), `in_sector` (257 + 237), chỉ cho năm 2024.
6. **Luật** (`scripts/finkg_vn_rules.py`), chỉ trên ảnh chụp 2024: mục 6.

## 4. Lược đồ và quy ước

Chi tiết lớp, quan hệ, đặc tính: `docs/finkg_vn_ontology.md` mục 1–2. Tóm tắt 10 quan hệ (đầu → đuôi):

| Quan hệ | Nghĩa | Nguồn | Cạnh 2024 |
|---|---|---|---|
| `subsidiary_of` | báo cáo của b liệt kê a là công ty con (trực tiếp hoặc gián tiếp) | trích | 2.715 |
| `associate_of` | báo cáo của b liệt kê a là công ty liên kết, liên doanh, cơ sở đồng kiểm soát | trích | 740 |
| `chairman_of` | a là chủ tịch hội đồng quản trị của b tại ngày kết thúc năm | trích | 596 |
| `ceo_of` | a đứng đầu điều hành b tại ngày kết thúc năm (định nghĩa rộng, xem dưới) | trích | 556 |
| `audited_by` | b ký báo cáo kiểm toán độc lập của a | trích | 590 |
| `headquartered_in` | trụ sở chính đăng ký của a ở tỉnh b | trích | 577 |
| `listed_on` | a niêm yết trên sàn b cuối 2024 | danh sách (bản dựng lại) | 604 |
| `in_sector` | a được xếp vào ngành b | danh sách | 494 |
| `controls` | a kiểm soát b, trực tiếp hoặc qua nhiều tầng | suy ra | 2.737 |
| `in_group` | a nằm trong nhóm công ty của b | suy ra | 2.457 |

Quy ước ngữ nghĩa (D94 (5), `docs/finkg_vn_quality_rules.md` mục 4):

- **Công ty con** là thực thể báo cáo liệt kê là công ty con, bất kể tỷ lệ; **không suy `controls` từ tỷ lệ sở hữu** (kiểm soát theo chuẩn mực kế toán dựa trên quyền chi phối). Tỷ lệ sở hữu và tỷ lệ biểu quyết là thuộc tính của cạnh, không phải quan hệ.
- **`ceo_of` theo định nghĩa rộng (D93 (dn), (dy)):** tổng giám đốc; giám đốc khi công ty không có tổng giám đốc; người giữ quyền; **phó tổng giám đốc được ghi phụ trách điều hành khi công ty không có tổng giám đốc tại nhiệm**. Cạnh mang chức danh in và cờ (`acting` 9, `deputy_in_charge` 4, `director_as_head` 87 cạnh ở năm 2024; cờ suy từ ô chức danh, có thể sai ở ô bị OCR dồn chữ).
- Chức danh xét tại **ngày kết thúc năm tài chính in trong báo cáo**; năm tài chính không kết thúc 31/12 thì cạnh gắn năm dương lịch mà năm tài chính kết thúc (cờ `fy_not_dec31`, 70 cạnh).
- Báo cáo in hai số khác nhau cho một tỷ lệ: lấy số ở bảng cấu trúc, gắn cờ.

## 5. Số liệu

**Ảnh chụp 2024** (`data/finkg_vn/v1/graph/`): 4.839 nút = 610 công ty có mã, 2.977 công ty khác (nút theo tên), 1.144 người, 31 hãng kiểm toán, 52 tỉnh, 2 sàn, 23 ngành (10 VNAllshare + 13 HNX). 6.872 cạnh lưu = 5.774 cạnh trích + 604 `listed_on` + 494 `in_sector`. Cạnh suy ra ở tệp riêng: 5.194.

**Hình dạng:** phần sở hữu là nhiều hình sao rời nhau: 81% nút của phần này có bậc 1, cụm liên thông lớn nhất chỉ 4,9% số nút. Hệ quả: truy vấn nhiều bước hiếm khi đi xa hơn hai bước.

**Đồ thị ba năm** (`data/finkg_vn/v1/graph_3y/`): 5.888 nút, 17.326 dòng cạnh (16.228 cạnh trích gắn năm + 1.098 cạnh có cấu trúc của năm 2024). Cạnh trích khác nhau không tính năm: 7.260, nhiều hơn riêng năm 2024 25,7%; 50,7% có mặt ở cả ba năm. Hai năm cũ không có `listed_on`, `in_sector` và cạnh suy ra. **Chênh lệch theo năm chỉ là mô tả** (lẫn thay đổi thật với dòng trích sót và tên đọc khác nhau).

Ghi chú: `stats.json` của hai lượt dựng giữ số trước khi nối cạnh ngành HNX (4.826 nút / 6.635 cạnh; 5.875 / 17.089); số mới ở `results/finkg_vn/rules/`.

## 6. Luật và cạnh suy ra (chỉ trên ảnh chụp 2024)

```
subsidiary_of(b, a)                           → controls(a, b)
controls(a, b) ∧ controls(b, c)               → controls(a, c)
controls(g, x) ∧ ¬∃y subsidiary_of(g, y)      → in_group(x, g)
```

- `controls`: 2.737 dòng (2.715 trực tiếp, 22 bắc cầu). `in_group`: 2.457 dòng, 267 công ty đứng đầu; nhóm lớn nhất: VIC 112, FPT 97, GVR 97, PLX 97.
- **Cách gọi bắt buộc:** `in_group(x, g)` = x nằm trong nhóm công ty của g, với g là **công ty niêm yết cao nhất của chuỗi kiểm soát mà đồ thị thấy**; không gọi là "tập đoàn" theo nghĩa pháp lý. Số kèm: trên mẫu 30 công ty đứng đầu (một lượt đọc, do mô hình, không có người), báo cáo của **4/30 = 0,133 [0,053; 0,297]** gọi một pháp nhân khác là công ty mẹ (tính cả cổ đông tổ chức nắm trên 50%: 6/30 = 0,200); con số thiên thấp.
- Luật thứ ba thay luật hai bậc của bản thảo (Bảng 3.3) theo quyết định của người dùng (D93 (gm)); nó có phủ định nên không phải luật Horn.
- 13 công ty có hai công ty đứng đầu (cờ `multi_top`), đều do chuỗi kiểm soát bị đứt vì nối tên sót (GEE – GEX, CVT – DNP, BIC – BID); không nối tay.
- Cạnh suy ra **không có mức chất lượng riêng**: độ chính xác không hơn `subsidiary_of` và còn phụ thuộc phép gộp nút theo khóa, chưa đo.

## 7. Chất lượng trích xuất

Quy tắc ba mức (D94): **A** khi độ chính xác và độ phủ đều ≥ 0,9; **B** khi độ chính xác ≥ 0,9 và độ phủ từ 0,7 đến dưới 0,9 (vào đồ thị, mang cờ `below_recall_threshold`); **C** còn lại (không vào). Quy tắc viết sau khi đã thấy mọi số của năm 2024, nên chỉ là tiêu chí ghi trước cho lớp lịch sử. Mỗi phép đo làm **một lần** trên mẫu chưa mở, với trình trích đã đóng băng.

| Quan hệ | Lõi 2024 (12 báo cáo) | Mở rộng 2024 (24 báo cáo) | Lịch sử 2022–2023 (24 báo cáo) |
|---|---|---|---|
| `subsidiary_of` | 1,000 / 0,991 (112/113): A | 0,981 / 0,938 (106/113): A | 0,992 / 0,913: A, **kèm câu bắt buộc bên dưới** |
| `associate_of` | 1,000 / 1,000 (48/48): A | 0,977 / 1,000: A | 0,935 / 0,967: A |
| `chairman_of` | 12/12: A | 24/24 (bản trình trích cũ); 11/12 trên 12 báo cáo khác (bản hiện hành): A | 0,920 / 0,958: A |
| `ceo_of` | 12/12: A | 0,909 / 0,833 (bản cũ); 0,900 / 0,818 trên 12 báo cáo khác (bản hiện hành): **B, ngoại lệ** | 0,955 / 0,875: B |
| `audited_by` | 11/12: A | 22/24: A | 23/24: A |
| `headquartered_in` | 11/12: A | lúc đo 21/24 (mức B); 22/24 sau khi sửa lỗi dấu gạch của bộ chấm: A, **ngoại lệ, báo cả hai số** | 1,000 / 0,917: A |
| `listed_on` do trình trích đọc | 10/12: C | 18/24: C | C |

(Số trong ô: độ chính xác / độ phủ, hoặc số đúng trên số báo cáo với mục mỗi báo cáo một giá trị.) `listed_on` trong đồ thị lấy từ danh sách, không lấy từ trình trích. Tỷ lệ sở hữu đúng 160/160 (lõi) và 149/149 (mở rộng) trên cặp đã khớp.

**Các câu bắt buộc khi dùng bảng này:**

- **`subsidiary_of` lớp lịch sử:** sáu báo cáo của lớp lõi giữ 102/138 dòng và được trích đủ; ở 18 báo cáo ngoài lớp lõi độ phủ chỉ **24/36 = 0,667 [0,503; 0,798]**, ba báo cáo bị sót cả bảng (MVB/2023, VC2/2023, NHC/2022); bỏ GEX hoặc SAB thì độ phủ gộp xuống dưới 0,9; mức không đổi vì quy tắc ghi trước dùng số gộp.
- **`ceo_of` lớp mở rộng:** không đạt ngưỡng độ phủ ghi trước; quyết định đưa vào đồ thị (có cờ) được lấy **sau khi thấy kết quả** (D93 (dy)–(ec)); vòng sửa chức danh của trình trích là kết quả âm trên 12 báo cáo mới (chủ tịch 11/12 đạt, người đứng đầu điều hành 9 đúng trên 11 nhãn, 10 trích: trượt); bộ nguồn FinReflectKG không đặt ngưỡng nào để so. Mọi cạnh `ceo_of` của lớp mở rộng và lớp lịch sử mang cờ `below_recall_threshold`.
- **`headquartered_in` lớp mở rộng:** lỗi dấu gạch dài của bộ chấm được phát hiện sau khi thấy kết quả; báo cả 21/24 và 22/24.
- Mẫu nhỏ: mục mỗi báo cáo một giá trị có khoảng tin cậy rộng; ở lớp lõi ba báo cáo (GEX, GMD, CII) giữ 124/161 dòng công ty con và liên kết.

**Phép đo phụ (đều do mô hình, không có người):**

- Mẫu 150 cạnh của đồ thị 2024 do mô hình chấm (một lượt đọc): 148/150; `chairman_of` 23/25, năm quan hệ còn lại 25/25. Chỉ đo độ chính xác; người chấm thấy điều trình trích nêu; không thay số đo trên mẫu có nhãn. Cả hai cạnh sai đều mang cờ kiểm tự động.
- Phép thử lỗi cài sẵn cho lượt kiểm nhãn bằng mô hình: 35 lỗi cài trên 9 báo cáo, được nêu 35/35 [0,901; 1,000], báo lệch nhầm 0/74. Không phải ước lượng độ đúng của nhãn (lỗi nhân tạo, tỉ lệ lỗi cài cao, lỗi chung của mọi lượt đọc không được thử).
- Bộ nguồn để so cách làm: bài FinReflectKG kiểm bằng luật hình thức và mô hình giám khảo, không có nhãn người, không đo độ phủ (`docs/kg_quality_sources.md`; câu trích phải đối chiếu lại trước khi dùng).

## 8. Hỏi đáp tiếng Việt trên FinKG-VN (D93 (hg)–(ig))

### 8.1. Thiết lập

- **Chỉ tầng ký hiệu** trên ảnh chụp 2024: cạnh lưu cộng cạnh suy ra, 12.066 bộ ba, 10 quan hệ; không tầng dự đoán, không huấn luyện gì. Đáp án chuẩn là đáp án **của đồ thị**, không phải của thực tế: lỗi của đồ thị đi thẳng vào đáp án chuẩn.
- **Bộ phân tích câu hỏi:** Qwen3-8B Q4_K_M chạy cục bộ qua llama.cpp, ngữ pháp GBNF của DSL, 11 ví dụ cố định, vòng kiểm tra (cú pháp, ngữ nghĩa, cây, chiều và kiểu đối số theo miền dự định của ontology; tối đa 2 lần sửa), chế độ suy nghĩ. Bộ nối tên: khớp chính xác → bỏ dấu → khớp mờ không ngưỡng từ chối; **không có bảng tên quen** (kiểu "Petrolimex" → PLX).
- **11 loại truy vấn** `1p 2p 3p 2i ip 2u up 2in 3in inp pin`; `3i` và `pi` bị bỏ theo ngưỡng ghi trước (bể dưới 300 truy vấn), không ngoại lệ.
- **Ba tập không trùng truy vấn**, rút từ bể bằng hạt giống ghi trước: kho ví dụ 110 và tập phát triển 132 (**câu do mô hình viết và mô hình kiểm, không có người**; số trên đó lạc quan); tập kiểm tra 55 câu, 5 mỗi loại (**câu do người dùng viết, có dùng công cụ AI để kiểm lại**: người dùng viết, đưa công cụ AI kiểm, rồi tự viết lại trước khi nộp, D93 (in), (io); không viết trần "câu người viết" mà không nhắc công cụ AI). Kiểm nghĩa 55 câu: 51 khớp, 1 lệch, 3 mơ hồ nhẹ; câu lệch `vt-inp-03` được **Claude viết lại** theo yêu cầu của người dùng trước lượt chạy (làm khác quy tắc viết, D93 (if)), nên mọi số chính được báo kèm số trên 54 câu còn lại.
- **Thứ tự:** tiêu chí, kỳ vọng ghi trước → mã, prompt, kho ví dụ, bộ nối **đóng băng** (`2be480c`; một lượt Opus xem lại mã độc lập, không lỗi nào được xác nhận) → Claude mới đọc câu kiểm tra → người dùng chốt tệp (`1a1f654`) → **một lượt chạy** (2026-11-11, 18:52–19:16, chạy trọn một mạch) → chỉ phân tích lỗi.
- **Bốn dòng:** cấu hình chính; chế độ nhanh (tắt suy nghĩ); không vòng kiểm tra; KB-BINDER(6)-R (cùng Qwen3-8B, 40 ví dụ gần nhất từ kho, 6 nháp, bỏ phiếu theo tập đáp án). Một hạt giống; độ dao động theo hạt giống không đo.
- **Độ đo:** khớp chặt (số chính: DSL dự đoán trùng DSL chuẩn sau chuẩn hóa, gồm thực thể đã nối); khớp nới (coi `controls(x, y)` và `subsidiary_of(y, x)` là một); khớp thực thi (tập đáp án trùng); F1 tập đáp án; tỉ lệ hợp lệ; tỉ lệ điểm neo nối đúng. Số gộp là trung bình các trung bình theo loại; khoảng tin cậy 95% bằng bootstrap phân tầng theo loại (10.000 lần, hạt giống 20261103).

### 8.2. Kết quả trên tập kiểm tra (55 câu; `results/finkg_vn/qa/test/eval/`)

| Dòng | Hợp lệ | Khớp chặt | Khớp nới | Khớp thực thi | F1 | Nối điểm neo | Giây/câu |
|---|---|---|---|---|---|---|---|
| Cấu hình chính | 0,964 | **0,727 [0,618; 0,836]** | 0,764 | 0,800 | 0,850 [0,759; 0,927] | 0,918 | 18,0 |
| Chế độ nhanh | 0,836 | 0,545 [0,436; 0,655] | 0,564 | 0,582 | 0,671 | 0,918 | 1,1 |
| Không vòng kiểm tra | 0,927 | 0,709 [0,600; 0,818] | 0,745 | 0,764 | 0,814 | 0,900 | 14,5 |
| KB-BINDER | 0,855 | 0,709 [0,618; 0,800] | 0,709 | 0,727 | 0,783 [0,704; 0,860] | 0,782 | 6,7 |

Số câu khớp chặt: 40, 30, 39, 39 trên 55. Truy vấn chuẩn đưa qua cùng đường ống chấm ra 1,000 (kiểm đường ống).

**Ba so sánh ghi trước** (bootstrap ghép cặp, A − B):

| | So sánh | 55 câu | 54 câu (bỏ `vt-inp-03`) | Đọc |
|---|---|---|---|---|
| V1 | chính − KB-BINDER, F1 | +0,067 [−0,054; +0,176] | +0,047 [−0,067; +0,156] | không đủ cỡ mẫu để kết luận |
| V2 | chính − nhanh, khớp chặt | +0,182 [+0,091; +0,291] | +0,164 [+0,073; +0,255] | dương |
| V3 | chính − không vòng kiểm tra, khớp chặt | +0,018 [0,000; +0,055] | +0,018 [0,000; +0,055] | không đủ cỡ mẫu để kết luận |
| phụ | chính − KB-BINDER, khớp chặt | +0,018 [−0,091; +0,127] | −0,005 [−0,118; +0,105] | không đủ cỡ mẫu để kết luận |
| phụ | chính − KB-BINDER, khớp thực thi | +0,073 [−0,055; +0,200] | +0,050 [−0,077; +0,164] | không đủ cỡ mẫu để kết luận |

**Số chính trên 54 câu** (`results/finkg_vn/qa/test/eval_54/`): cấu hình chính khớp chặt 0,718 [0,605; 0,832], F1 0,841; chế độ nhanh 0,555; không vòng kiểm tra 0,700; KB-BINDER 0,723, F1 0,794. Câu do Claude viết lại được cấu hình chính trả lời đúng và KB-BINDER trả lời sai, tức nó **nghiêng về phía cấu hình chính**; bỏ câu đó thì hai dòng ngang nhau về khớp chặt.

**Cách đọc:**

1. Cấu hình chính dịch đúng hoàn toàn khoảng 73% số câu; F1 tập đáp án 0,85.
2. **Không phân biệt được cấu hình chính với KB-BINDER** ở bất kỳ độ đo nào với 55 câu. Không viết "hơn KB-BINDER".
3. **Chế độ suy nghĩ có lợi rõ** (+0,18 khớp chặt, khoảng tin cậy không chứa 0), giá là 18 giây mỗi câu so với 1 giây.
4. **Vòng kiểm tra gần như không thêm gì ở đây** (+0,018, tức đúng 1 câu). V3 là "cùng một nháp, có và không có vòng sửa" (dòng không vòng kiểm tra dùng lại bản nháp đầu của cấu hình chính từ bộ đệm), không phải hai lượt lấy mẫu độc lập. Vòng kiểm tra đổi đầu ra ở 5/55 câu, chỉ 1 câu thành khớp chặt.
5. Theo loại (5 câu mỗi loại) chỉ là mô tả: cấu hình chính 1,00 ở `3in`, `pin`; 0,60 ở `2p`, `3p`, `2u`, `up`, `2in`, `inp`. Không kết luận được loại nào khó hơn.
6. **Khớp thực thi và F1 hơi rộng tay.** Ba truy vấn (`vt-up-04`, `vt-up-05`, `vt-inp-01`) có một nhánh không đổi tập đáp án cuối; ở `vt-up-04` cả cấu hình chính lẫn KB-BINDER nối sai công ty trong nhánh đó mà vẫn được khớp thực thi và F1 bằng 1. Ngoài ra `vt-2p-01` của cấu hình chính sai cả chiều lẫn thực thể nhưng tình cờ ra đúng tập tỉnh. Vì vậy số chính là khớp chặt.

### 8.3. Đối chiếu kỳ vọng ghi trước (D93 (hr))

| Kỳ vọng | Thật | |
|---|---|---|
| giữ 11–13 loại | 11 | đúng; đoán sai loại nào yếu |
| người dùng bỏ 10–25% truy vấn | 0% | **lệch** (kỳ vọng viết khi giả định câu do người viết) |
| tập phát triển, khớp chặt 0,80–0,92 | 0,871 | đúng |
| tập kiểm tra, khớp chặt 0,60 (0,45–0,75) | 0,727 | trong khoảng, cao hơn điểm đoán |
| khớp nới cao hơn khớp chặt 0,03–0,08 | +0,037 | đúng |
| khớp thực thi không thấp hơn khớp nới | 0,800 so với 0,764 | đúng |
| F1 0,65 (0,50–0,80) | 0,850 | **lệch, cao hơn khoảng** |
| nối điểm neo 0,85–0,95 | 0,918 | đúng |
| hợp lệ ≥ 0,95 | 0,964 | đúng |
| V2: nhanh thấp hơn khoảng 0,10, khoảng tin cậy chứa 0 | +0,182, không chứa 0 | **lệch, lợi lớn hơn** |
| V3: thấp hơn khoảng 0,05, chứa 0 | +0,018, cận dưới 0,000 | nhỏ hơn đoán |
| KB-BINDER khớp chặt 0,50 (0,35–0,65), F1 0,55 | 0,709; 0,783 | **lệch, KB-BINDER mạnh hơn nhiều** |
| V1 khoảng +0,10, 60% khả năng chứa 0 | +0,067, chứa 0 | đúng |
| 12–20 giây mỗi câu | 18,0 | đúng |
| nhầm trong họ kiểm soát từ 1/4 số lỗi | 2/15 = 0,13 | **lệch, ít hơn** |

Khoảng cách tập phát triển → tập kiểm tra của cấu hình chính: 0,871 → 0,727 (−0,14). Các chỗ lệch cùng một hướng: tập kiểm tra dễ hơn Claude đoán. Một lý do có thể (không kiểm được): nhiều câu bám sát cấu trúc câu mẫu, như bước kiểm nghĩa đã ghi nhận.

### 8.4. Phân tích lỗi (chỉ đọc, không chạy lại; `results/finkg_vn/qa/test/errors/`)

15 câu không khớp chặt của cấu hình chính, xếp theo D93 (ik) (Claude xếp bằng tay; hai phiên làm việc xếp độc lập, cùng ra các nhóm dưới đây):

| Nguyên nhân | Số câu | Câu |
|---|---|---|
| Nối tên sai nút vì tên quen | 7 | `vt-2i-03`, `vt-up-04`, `vt-ip-02`, `vt-inp-04`, `vt-2u-01`, `vt-2p-01` (kèm lỗi chiều), `vt-up-05` (kèm DSL không thành cây) |
| Đảo chiều quan hệ | 4 | `vt-1p-02`, `vt-2p-02`, `vt-3p-01`, `vt-2in-03` |
| Nhầm quan hệ trong họ kiểm soát (đáp án vẫn đúng) | 2 | `vt-3p-03`, `vt-2in-04` |
| Cấu trúc (thêm một phủ định thừa, không thành cây) | 1 | `vt-inp-01` |
| Chép nhầm thực thể | 1 | `vt-2u-03` |
| Vị trí phủ định | 0 | |

- **Tên quen là nguồn lỗi lớn nhất.** Bộ nối chọn sai nút ở 7 câu: "Becamex IDC" → IDC (2 câu; đúng là BCM), "Petrolimex" → PGC (2 câu; đúng là PLX), "BIDV" → BSI (đúng là BID), "DIC Corp" → một nút công ty không mã (đúng là DIG), "Tập đoàn Cao su Việt Nam (GVR)" → VIC. Ở 5 câu đây là lỗi duy nhất. "PV GAS", "Vietnam Airlines (HVN)" được nối đúng. Đây đúng là giới hạn đã ghi trước: không có bảng tên quen và khớp mờ không có ngưỡng từ chối. Khi câu viết kèm mã trong ngoặc, mô hình có lúc bỏ mã khi chép tên ("Becamex IDC (BCM)" thành "Becamex IDC").
- **Chiều:** ba trong bốn lỗi là đảo chiều `associate_of` ("X có công ty liên kết Y" so với "X là công ty liên kết của Y"); một lỗi đảo chiều `in_group`. Vòng kiểm tra không bắt được vì hai đầu cùng là công ty.
- **Họ kiểm soát:** 2/15 theo quy tắc máy (`controls` thay cho `subsidiary_of`), cả hai vẫn ra đúng đáp án. Ít hơn nhiều so với lo ngại ban đầu.
- **KB-BINDER** (16 câu sai): 8 câu không có ứng viên nào thực thi được (đều ở `2p`, `3p`, `ip`, `up`), 4 câu nối sai cùng các tên quen trên, 4 câu khác. **Chế độ nhanh** (25 câu sai): 9 câu DSL không hợp lệ.

Ví dụ:

| Câu | Chuẩn | Dự đoán | Lỗi |
|---|---|---|---|
| `vt-1p-02` "Những đơn vị nào ghi nhận … VINA2 (VC2) là công ty liên kết, liên doanh?" | `associate_of(VC2, Y)` | `associate_of(Y, VC2)` | chiều |
| `vt-2i-03` "Những công ty con nào của Becamex IDC (BCM) được kiểm toán bởi A&C?" | `… subsidiary_of(Y, BCM)` | `… subsidiary_of(Y, "Becamex IDC")` → IDC | nối tên |
| `vt-inp-04` "… các công ty con của Petrolimex không được kiểm toán bởi An Việt?" | `… subsidiary_of(X, PLX) …` | đúng cấu trúc, "Petrolimex" → PGC | nối tên |
| `vt-2u-03` "… thuộc nhóm công ty của Tập đoàn GELEX, hoặc do … Công nghiệp Gelex kiểm soát" | `in_group(Y, GEX) ∨ controls(GEE, Y)` | `in_group(Y, GEX) ∨ controls(GEX, Y)` | chép sai tên |
| `vt-3p-03` "Các công ty mẹ của những doanh nghiệp niêm yết trên HOSE được kiểm toán bởi những hãng nào?" | `… subsidiary_of(Z, X) …` | `… controls(X, Y) …` | họ kiểm soát, đáp án đúng |
| `vt-2in-03` "… ngoại trừ công ty đứng đầu nhóm công ty của … (PSE)?" | `¬in_group(PSE, Y)` | `¬in_group(Y, PSE)` | chiều |
| `vt-inp-01` "… không phải là công ty liên doanh, liên kết của PV GAS hoạt động trong các ngành nào?" | 3 nguyên tử | thêm `¬subsidiary_of`, đảo `in_sector`, không thành cây | không hợp lệ |

### 8.5. Giới hạn của phép đo này

Chỉ tầng ký hiệu; 55 câu, số theo loại không kết luận được; không có `3i`, `pi`; câu kiểm tra do người dùng viết, có dùng công cụ AI để kiểm lại, một câu do Claude viết lại; tập phát triển và kho ví dụ do mô hình viết; một hạt giống; không neo vào người và công ty không mã; đáp án chuẩn là của đồ thị; không bảng tên quen; hai hệ phân ngành; bể truy vấn không phải mẫu đều của mọi truy vấn hợp lệ; **không so được với số trên FinKG** (khác đồ thị, khác tập câu, khác cách soạn câu). Sau lượt chạy không sửa mã, prompt, câu hỏi và không chạy thêm cấu hình nào.

### 8.6. Bản 2: thêm bảng tên quen và quy tắc mã trong ngoặc (D93 (iq)–(jx))

**Thiết lập.** Bản 2 = bản 1 (mã đóng băng `2be480c`, không sửa) + hai thay đổi **chỉ ở bộ nối tên**: (A) bảng tên quen (90 tên cho 86/610 mã; **do mô hình ngôn ngữ soạn và kiểm; không có người**; mẫu 60 dòng do mô hình chấm có tra web 60/60; độ phủ không đo); (B) quy tắc "có mã chứng khoán trong ngoặc thì nối theo mã", kèm một hàng rào thêm sau lượt xem lại mã (không áp khi phần chữ đứng trước mã là tên một nút không phải công ty, ví dụ "Hồ Chí Minh (HCM)"; đây là ngoại lệ so với quy tắc ghi trước, D93 (js)). Bộ phân tích, prompt, kho ví dụ, vòng kiểm tra giữ như bản 1.

- **Tập kiểm tra mới:** 132 câu, 11 loại × 12, rút từ bể cũ bằng hạt giống ghi trước, không trùng truy vấn nào đã dùng. **Câu do người dùng viết (theo lời người dùng: không dùng công cụ AI khi viết; Claude không kiểm độc lập được).** Kiểm nghĩa sau khi mã đóng băng: 131 khớp, 1 mơ hồ nhẹ (`v2-inp-06`, giữ nguyên), 0 lệch; Claude không viết lại câu nào. 55 câu của bản 1 thành tập phát triển của bản 2.
- **Thứ tự:** tiêu chí và kỳ vọng ghi trước (`533631e`) → mã → một lượt Opus xem lại (không lỗi nào làm sai con số; một hành vi được sửa bằng hàng rào nói trên) → **đóng băng `462b7c7`** → Claude mới đọc câu → người dùng chốt (`e38f92b`) → **một lượt chạy** (2026-11-12, 15:49–17:25, một mạch) → chỉ phân tích lỗi.
- **Chín dòng**, một hạt giống. Hai dòng không dùng đồ thị theo cách của hệ thống: **kiểu Think-on-Graph, chạy bằng Qwen3-8B** (chùm 3, sâu 3, tối đa 40 lần gọi, trả tối đa 10 tên) và **Qwen3-8B đóng sách**; mã chuyển từ phép đo trên FinKG, câu lệnh tiếng Việt do Claude dịch.

**Kết quả trên 132 câu** (`results/finkg_vn/qa2/test/eval/`):

| Dòng | Hợp lệ | Khớp chặt | Khớp thực thi | F1 | Nối điểm neo | Sai chỉ vì nối tên | Giây/câu |
|---|---|---|---|---|---|---|---|
| Bản 2, cấu hình chính | 0,970 | **0,856 [0,795; 0,909]** | 0,902 | **0,935 [0,895; 0,969]** | 1,000 | 0 câu | 16,6 |
| Bản 1, cấu hình chính | 0,970 | 0,773 [0,705; 0,841] | 0,818 | 0,898 | 0,957 | 8 câu | 17,3 |
| Kiểu KB-BINDER(6)-R, Qwen3-8B, bộ nối bản 2 | 0,939 | 0,811 [0,758; 0,856] | 0,811 | 0,839 [0,791; 0,884] | 0,902 | 1 câu | 6,8 |
| Kiểu KB-BINDER(6)-R, Qwen3-8B, bộ nối bản 1 | 0,909 | 0,750 [0,689; 0,811] | 0,750 | 0,813 | 0,852 | 6 câu | 6,8 |
| Bản 2, chế độ nhanh | 0,924 | 0,636 [0,561; 0,712] | 0,667 | 0,727 | 0,961 | 0 | 1,1 |
| Bản 2, không vòng kiểm tra | 0,902 | 0,803 [0,742; 0,864] | 0,833 | 0,867 | 1,000 | 0 | 13,3 |
| Kiểu Think-on-Graph, Qwen3-8B | – | – | – | 0,094 [0,067; 0,123] | – | – | 12,8 |
| Qwen3-8B đóng sách | – | – | – | 0,008 [0,002; 0,017] | – | – | 5,5 |

Số câu khớp chặt: 113, 102, 107, 99, 84, 106 trên 132. Truy vấn chuẩn qua cùng đường ống chấm ra 1,000.

**Phép so ghi trước** (bootstrap ghép cặp, A − B):

| | So sánh | Hiệu [KTC 95%] | Đọc |
|---|---|---|---|
| W1 | bản 2 − bản 1, khớp chặt, 132 câu | +0,083 [+0,038; +0,129] | dương |
| W2 | bản 2 − kiểu KB-BINDER cùng bộ nối, F1, 132 câu | +0,096 [+0,038; +0,156] | dương |
| W2, phụ | cùng cặp, khớp chặt | +0,045 [−0,030; +0,121] | không đủ cỡ mẫu để kết luận |
| W3 | bản 1 − kiểu KB-BINDER bộ nối bản 1, F1, gộp 55 + 132 = 187 câu | +0,080 [+0,028; +0,131] | dương |
| W3 | riêng 55 câu cũ | +0,067 [−0,054; +0,176] | không đủ cỡ mẫu để kết luận |
| W3 | riêng 132 câu mới | +0,085 [+0,030; +0,143] | dương |
| W3 | gộp, bỏ `vt-inp-03` (186 câu) | +0,076 [+0,023; +0,127] | dương |
| W3, phụ | gộp, khớp chặt | +0,021 [−0,037; +0,080] | không đủ cỡ mẫu để kết luận |
| phụ | bản 2 − chế độ nhanh, khớp chặt | +0,220 [+0,129; +0,303] | dương |
| phụ | bản 2 − không vòng kiểm tra, khớp chặt | +0,053 [+0,023; +0,091] | dương |
| phụ | kiểu KB-BINDER: bộ nối bản 2 − bản 1, F1 | +0,027 [+0,005; +0,053] | dương |
| phụ | bản 2 − kiểu Think-on-Graph, F1 | +0,841 [+0,791; +0,887] | dương |
| phụ | bản 2 − Qwen đóng sách, F1 | +0,927 [+0,886; +0,963] | dương |

**Cách đọc (bắt buộc):**

1. **Bộ nối bản 2 có tác dụng trên tập này, nhưng phần hơn dồn vào ít tên.** Bản 2 đúng thêm 11 câu so với bản 1, không làm hỏng câu nào; cả 11 đều do bản 1 nối sai nút. 7 câu nhờ bảng tên quen, trong đó **6 câu cùng một tên "Petrolimex"** (1 câu "Biwase"); 4 câu nhờ quy tắc mã. Cả 132 câu chỉ dùng bảng tên quen cho 3 tên khác nhau ("Petrolimex", "PV GAS", "Biwase"); quy tắc mã được dùng ở 53 câu vì người dùng viết kèm mã ở 67/132 câu. "Petrolimex" là tên đã biết nối sai từ tập kiểm tra bản 1, và PLX là điểm neo của 15/132 truy vấn. Bỏ sáu câu "Petrolimex" thì bản 2 hơn bản 1 5 câu (khoảng +0,04; mô tả). **Không viết rằng bảng tên quen phủ rộng**; tỉ lệ nối điểm neo 1,000 phụ thuộc việc một nửa số câu có mã.
2. **So với dòng kiểu KB-BINDER:** viết được "F1 tập đáp án của hệ thống cao hơn dòng kiểu KB-BINDER(6)-R chạy bằng Qwen3-8B, trên 132 câu và trên 187 câu gộp, khoảng tin cậy không chứa 0". **Phải kèm:** về khớp chặt không đủ cỡ mẫu để kết luận; **khoảng cách dồn ở truy vấn ba bước `3p`**, nơi dòng kiểu KB-BINDER đúng 1/12 câu (hệ thống 9/12; ở tập bản 1 cũng 1/5): 6 câu không nháp nào thực thi được, 5 câu rút truy vấn về hai bước hoặc tự chèn một công ty lạ. Ở 10 loại còn lại hai dòng ngang nhau, có loại dòng kiểu KB-BINDER cao hơn (`ip`, `2in`). Tính sau khi thấy số, chỉ mô tả: bỏ `3p` thì W2 còn +0,045 F1 và −0,017 khớp chặt. Không viết trần "hơn KB-BINDER" (bài gốc dùng Codex).
3. **W3:** hai nhóm câu khác cách soạn (55 câu cũ: người dùng viết, có dùng công cụ AI để kiểm lại, một câu do Claude viết lại; 132 câu mới: như trên); kết quả nhóm cũ đã biết khi W3 được ghi, phần sạch là nhóm mới. Câu "không phân biệt được với KB-BINDER trên 55 câu" ở 8.2 vẫn đúng cho riêng 55 câu đó.
4. **Chế độ suy nghĩ có lợi rõ** (+0,22 khớp chặt), như ở bản 1. **Vòng kiểm tra lần này có tác dụng** (+0,053): đổi DSL ở 13 câu, sửa đúng 7, không làm hỏng câu nào (bản 1: sửa 1/55). Đây là "cùng một nháp, có và không có vòng sửa".
5. **Hai dòng không sinh truy vấn gần như không trả lời được:** kiểu Think-on-Graph F1 0,094 (có đáp án 92/132 câu; `1p` 0,50, mọi loại khác ≤ 0,14), Qwen đóng sách 0,008. Giới hạn của hai dòng này: trả tối đa 10 tên nên trần F1 là 0,861 (53/132 truy vấn có hơn 10 đáp án); khoảng 3% tên trả lời hỏng định dạng và không được lọc; câu lệnh là bản dịch của Claude. Khoảng cách với hệ thống (trên 0,8) lớn hơn mọi giới hạn này cộng lại.

**Đối chiếu kỳ vọng ghi trước (D93 (ja)):**

| Kỳ vọng | Thật | |
|---|---|---|
| bản 1 khớp chặt 0,70 (0,60–0,80) | 0,773 | trong khoảng, cao hơn điểm đoán |
| bản 2 khớp chặt 0,77 (0,67–0,86) | 0,856 | sát cận trên |
| bản 2 F1 0,87 (0,78–0,94) | 0,935 | trong khoảng |
| nối điểm neo bản 2 0,95–0,99; bản 1 0,90–0,94 | 1,000; 0,957 | **cả hai cao hơn khoảng** |
| W1 +0,06, không chứa 0 | +0,083, không chứa 0 | đúng |
| kiểu KB-BINDER khớp chặt 0,68 (bộ nối bản 1), 0,73 (bản 2) | 0,750; 0,811 | **lệch, mạnh hơn đoán** |
| W2 +0,05, 60% khả năng chứa 0 | +0,096, không chứa 0 | **lệch, lớn hơn** (dồn ở `3p`) |
| W3 +0,06, 50% khả năng chứa 0 | +0,080, không chứa 0 | gần điểm đoán |
| chế độ nhanh thấp hơn khoảng 0,15 | 0,220 | **lệch, lớn hơn** |
| không vòng kiểm tra thấp hơn 0,00–0,04, chứa 0 | 0,053, không chứa 0 | **lệch** |
| kiểu Think-on-Graph F1 0,10–0,25 | 0,094 | hơi dưới khoảng |
| Qwen đóng sách F1 0,02–0,10 | 0,008 | **dưới khoảng** |
| 15–20 giây mỗi câu | 16,6 | đúng |
| bảng tên quen 150–300 mã | 86 | **lệch, mỏng hơn nhiều** |

**19 câu không khớp chặt của bản 2** (`results/finkg_vn/qa2/test/errors/error_dump.md`; Claude xếp bằng tay, một lượt, chưa ai xem lại; không câu nào do nối tên):

| Nguyên nhân | Số câu | Câu |
|---|---|---|
| Đảo chiều quan hệ | 7 | `associate_of`: `v2-2p-11`, `v2-3p-08`, `v2-2in-04`; `controls`: `v2-ip-07`, `v2-2in-11`; `in_group`: `v2-inp-12`, `v2-pin-05` |
| Cấu trúc hoặc DSL không hợp lệ | 5 | `v2-2p-07`, `v2-3p-02`, `v2-3p-07`, `v2-ip-04`, `v2-inp-02` |
| Sai quan hệ | 1 | `v2-pin-10` |
| Đáp án đúng, DSL khác chuẩn | 6 | họ kiểm soát: `v2-up-04`, `v2-pin-02`, `v2-pin-11`; phép hợp viết ở dạng phân phối: `v2-up-07`, `v2-up-10`; thêm một phủ định thừa: `v2-3in-01` |

Tức 13 câu sai đáp án và 6 câu chỉ khác cách viết. Lỗi còn lại lớn nhất là **chiều quan hệ giữa hai công ty** (vòng kiểm tra không bắt được vì hai đầu cùng kiểu); bốn trong bảy lỗi chiều nằm ở nhánh phủ định nên F1 của các câu đó vẫn 0,67–0,99.

**Giới hạn của phép đo bản 2:** một hạt giống; 132 câu, số theo loại chỉ mô tả; chỉ tầng ký hiệu; đáp án chuẩn là của đồ thị; bảng tên quen do mô hình soạn và kiểm, độ phủ không đo; một nửa số câu viết kèm mã chứng khoán; hàng rào của quy tắc mã là ngoại lệ thêm sau lượt xem lại mã và không gặp ca nào của nó trong tập này; nguồn gốc câu theo lời người dùng, Claude không kiểm độc lập được; nút `co:DXG` mang tên lạ trong đồ thị (không sửa); không so được với số trên FinKG. Sau lượt chạy không sửa mã, prompt, câu hỏi, bảng tên quen và không chạy thêm cấu hình nào.

## 9. Ontology

`docs/finkg_vn_ontology.md`; đặc tả `configs/data/finkg_vn_ontology.yaml`; tệp OWL `results/finkg_vn/ontology/finkg_vn.ttl` (305 bộ ba; 0 vi phạm hồ sơ OWL 2 DL; HermiT nhất quán). Ba điểm cần nhớ:

- **Mức tuân thủ miền bằng 1 theo cách dựng, không phải phép đo** (loại nút do script gán), khác FinKG.
- 18 câu hỏi năng lực: 12 viết được bằng DSL, 11 có đáp án (VQ12 ra rỗng theo dữ liệu, giữ nguyên).
- Ánh xạ FIBO `master_2026Q3` bằng SKOS: 15/19 thuật ngữ có thuật ngữ FIBO tương ứng. **FIBO định nghĩa công ty con là bị kiểm soát và sở hữu từ 50%**, lệch quy ước theo quyền kiểm soát của ta (chỉ ghi "gần"; cạnh công ty con có tỷ lệ biểu quyết dưới 50%: 18/2.192 = 0,8%). FIBO không có quan hệ cho công ty liên kết và "được kiểm toán bởi". Ánh xạ do mô hình tra, Claude kiểm IRI trên tệp gốc; chưa có người am hiểu FIBO xem.

## 10. So với FinKG (FinReflectKG-sub)

- Không so hai thị trường về số lượng. FinKG có khoảng 58 cạnh mỗi báo cáo (mô hình ngôn ngữ đọc văn bản tự do của 10-K); FinKG-VN khoảng 10 cạnh mỗi báo cáo vì chỉ sáu quan hệ trích từ bảng.
- Điểm giống: cùng cửa sổ năm 2022–2024, cùng cỡ số báo cáo, chất lượng **được đo** theo từng quan hệ. **Không viết "chất lượng tương đương"**; cách viết chữ "tương đương" chưa được người dùng duyệt và còn phải hỏi thầy.
- Hai đồ thị bổ sung nhau về nội dung: FinKG-VN có đúng nhóm quan hệ mà FinKG không dựng được từ 10-K (công ty con, liên kết, người đứng đầu, kiểm toán); FinKG-VN không có nhóm quan hệ kinh doanh của FinKG (cạnh tranh, cung ứng, sản phẩm, quản lý, tác động).

## 11. Giới hạn

1. **Nhãn không do người gán** ở mọi lớp ngoài lớp lõi (và ở lớp lõi, người dùng duyệt bảng do mô hình soạn). Mẫu kiểm tra nhỏ (12 hoặc 24 báo cáo).
2. **Độ phủ ngoài nhóm công ty lớn thấp hơn số gộp cho thấy** (câu bắt buộc của `subsidiary_of` lớp lịch sử).
3. **Nút không gộp đủ:** chỉ 129 dòng nối được tên với mã; hãng kiểm toán ngoài danh mục thành nút riêng (68 cạnh có cờ); người không gộp giữa các công ty, nên không hỏi được "một người giữ chức ở những công ty nào".
4. **`in_group` phụ thuộc phần đồ thị thấy được**; không phải tập đoàn theo nghĩa pháp lý.
5. **`in_sector` trộn hai hệ phân ngành** không so được với nhau; nhánh HNX là nhãn năm 2026; 110/604 mã không có ngành.
6. **Danh sách niêm yết là bản dựng lại**, lệch vài mã so với số công bố của hai sở.
7. Lược đồ nhỏ, đồ thị hình sao rời; không có cổ đông lớn, thành viên hội đồng quản trị (người dùng quyết không thêm), vay nợ, nhà cung cấp và khách hàng lớn.
8. Thời gian nằm ở thuộc tính của cạnh; DSL không hỏi được theo năm và theo tỷ lệ sở hữu. Cạnh sàn, ngành và cạnh suy ra chỉ có cho năm 2024.
9. Ba mã không trích được (PGV, PSE, TIX); 12 cặp dự phòng của lớp lịch sử chưa có trong đồ thị.
10. Dữ liệu nguồn theo CC BY-NC 4.0: chỉ dùng phi thương mại, trích dẫn nguồn.

## 12. Tệp và cách sinh lại

| Nội dung | Vị trí |
|---|---|
| Đầu ra thô của trình trích | `data/finkg_vn/v1/raw/`, `raw_2022/`, `raw_2023/` (không commit) |
| Bảng bí danh | `data/finkg_vn/v1/alias/` |
| Đồ thị 2024; đồ thị ba năm | `data/finkg_vn/v1/graph/`, `graph_3y/` (`nodes.tsv`, `edges.tsv`, `edges_inferred.tsv`, `candidates.tsv`) |
| Phạm vi và mẫu | `configs/data/finkg_vn_v1_scope.json`, `finkg_vn_v1_ext_sample.json`, `finkg_vn_v1_hist_sample.json` |
| Nhãn cuối | `tests/fixtures/finkg_vn_gold_test_final/`, `finkg_vn_gold_ext_final/`, `finkg_vn_gold_res_final/`, `finkg_vn_gold_hist_final/` |
| Kết quả đo trích xuất | `results/finkg_vn/test_eval/`, `test_eval_ext/`, `test_eval_res/`, `test_eval_hist/` |
| Luật, cạnh ngành HNX, mẫu công ty đứng đầu | `results/finkg_vn/rules/`, `results/finkg_vn/top_parent/` |
| Mẫu 150 cạnh, phép thử lỗi cài sẵn, bảng bí danh | `results/finkg_vn/edge_judge/`, `seeded_check/`, `alias_check/` |
| Ontology | `configs/data/finkg_vn_ontology.yaml`, `results/finkg_vn/ontology/` |
| Hỏi đáp | `results/finkg_vn/qa/` (bể truy vấn, kho ví dụ, tập phát triển, tập kiểm tra, kết quả) |

Script chính: `scripts/finkg_vn_extract_all.py`, `finkg_vn_alias.py`, `finkg_vn_build.py`, `finkg_vn_build_3y.py`, `finkg_vn_rules.py`, `finkg_vn_sector_hnx.py`, `finkg_vn_ontology.py`, `finkg_vn_qa_{build,run,eval}.py`, `finkg_vn_qa_test.sh`.
