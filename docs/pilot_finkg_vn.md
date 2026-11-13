# Pilot FinKG-VN (Giai đoạn 2P) và đề xuất cổng GP

**Ngày:** 03/11/2026
**Trạng thái:** đã đo xong; **quyết định GP đã chốt 2026-11-03**: FinReflectKG-sub là KG chính (mục 6, `docs/decisions.md` D7).
**Tái lập:** commit parser `744a030`; lệnh ở mục 8.

## 1. Tóm tắt

Pilot **không đạt** cổng GP theo ngưỡng đã định trong `docs/plan.md` mục 2P. Đạt 3/5 tiêu chí:

| Tiêu chí (trên dữ liệu pilot, chưa tải bù) | Ngưỡng | Kết quả | Đạt? |
|---|---|---|---|
| P/R parser HĐQT | ≥ 0,9 | P 1,00 / R 1,00 (55 người) | Có |
| P/R parser công ty con | ≥ 0,9 | P 0,95 / **R 0,79** (175 thực thể) | **Không** |
| P/R parser liên kết, liên doanh | ≥ 0,9 | **P 0,68 / R 0,65** (49 thực thể) | **Không** |
| Số thực thể | ≥ 5.000 | 6.518 | Có |
| Số cạnh (chưa tính nghịch đảo) | ≥ 20.000 | **9.395** | **Không** |
| Số quan hệ có ≥ 300 cạnh | ≥ 8 | 8 (`listed_on` = 301, sát ngưỡng) | Có |
| Truy vấn hợp lệ 2p, 3p, 2i, ip, pi | ≥ 1.000 mỗi loại | 3.551 đến ≥ 20.000 | Có |

Đề xuất theo đúng quy tắc đã chốt: **FinReflectKG-sub là KG chính** cho thí nghiệm lõi; FinKG-VN thu gọn thành bộ sạch cho RQ2 (luật sở hữu, kiểm soát) và demo tiếng Việt.

Lý do quan trọng hơn cả các con số parser: **đồ thị có cấu trúc hình sao**. Bỏ ba quan hệ hub (kiểm toán, sàn, tỉnh), thành phần liên thông lớn nhất chỉ còn 7,9% thực thể (pilot) hoặc 25,7% (dữ liệu đầy đủ). Lỗi parser sửa được; cấu trúc này thì không sửa bằng parser.

## 2. Dữ liệu và phạm vi

- **Đầu vào cổng GP**: 8.174 file OCR có nội dung tại thời điểm bắt đầu pilot, chốt trong `data/interim/pilot_manifest.tsv` trước khi tải bù. Chỉ đọc file năm tài chính 2024: 1.092 file, 638 mã.
- **Mẫu không ngẫu nhiên.** Lần tải dở dừng theo thứ tự chữ cái: 8.174 file chỉ phủ các mã từ A đến LCD. Thiếu toàn bộ M–Z (VIC, VHM, VNM, MSN, SSI, VCB, TCB, MBB, VPB…). Hệ quả: cạnh nối giữa hai công ty niêm yết bị đánh giá thấp hơn mức "×2" (số cạnh như vậy tăng xấp xỉ theo bình phương số công ty).
- **Đo bổ sung trên dữ liệu đầy đủ** (sau khi tải bù, 2.212 file FY2024, 1.392 mã), để kiểm tra giả định "×2". Số này **không** dùng để chấm cổng vì ngưỡng được định nghĩa trên dữ liệu pilot.
- **Không đọc file FY2025** trong pilot: holdout niêm phong là BCTN 2025, và cạnh 2025 được dành cho tập test theo thời gian. Không chạm `pdf/HOLDOUT_NIEM_PHONG/`.
- Khoảng 202/1.092 file FY2024 không có cụm "báo cáo kiểm toán" ở phần đầu (công văn giải trình, báo cáo soát xét…); parser vẫn chạy trên chúng. 13 file là quỹ ETF (mã `FUE…`).

## 3. Phương pháp

### 3.1. Parser (`src/finhrm/extract/`)

| Mô-đun | Trích | Cách làm |
|---|---|---|
| `structure.py` | công ty con, liên kết, liên doanh; tỷ lệ sở hữu, biểu quyết; cổ đông (thử nghiệm) | bảng HTML → lưới (mở rộng rowspan/colspan); nhận cột tên và cột tỷ lệ theo tiêu đề; chọn cột năm hiện hành; loại quan hệ lấy từ dòng phân mục trong bảng, tiêu đề, rồi câu dẫn gần nhất; bảng nối trang khớp tiêu đề mờ |
| `people.py` | HĐQT, Ban TGĐ, Ban kiểm soát; chức danh; tại nhiệm cuối năm | quét các trang đầu; chức danh khớp trên chữ đã bỏ dấu (chịu lỗi OCR "Chú tịch"); tách nhiều người trong một ô; xét ngày bổ nhiệm/miễn nhiệm so với 31/12 |
| `meta.py` | tên đơn vị, kiểm toán, sàn, tỉnh trụ sở | từ điển hãng kiểm toán; câu niêm yết phải có chủ ngữ là chính công ty |

Không suy `controls` từ tỷ lệ > 50% (CLAUDE.md mục 8). Bộ gold xác nhận điều này cần thiết: trong 20 báo cáo có công ty con 33,15% (BID–LVI), 44,42% (BCM), 45,66% (FPT–FTEL), và liên kết 76,92% sở hữu/40% biểu quyết (HEJ).

### 3.2. Bộ gold và cách đo

- **Nhãn do Claude subagent tạo, đọc trực tiếp văn bản OCR, không xem parser. Chưa có người duyệt.** Đây là hạn chế lớn nhất của số P/R; cần người duyệt ít nhất phần công ty con/liên kết trước khi đưa vào khóa luận.
- **Tập phát triển** (`tests/fixtures/pilot_gold/`): 10 báo cáo chọn ngẫu nhiên phân tầng (seed 20261103): EIB, BID, ABW, BMS, AIC, HEJ, BCM, HMS, AMS, HTC. Đã dùng để sửa parser, nên số đo trên tập này lạc quan.
- **Tập kiểm tra** (`tests/fixtures/pilot_gold_test/`): 10 báo cáo mới (seed 20261104), nghiêng về báo cáo hợp nhất: ACB, BVB, ECC, GVR, HHV, HTM, CNT, HAH, DXS, DFC. Đo **một lần** với parser đã đóng băng ở commit `744a030`. Lưu ý: tôi đã đọc bản tóm tắt của agent gán nhãn (có nêu vài ca khó) trước khi đo, nhưng không sửa parser sau khi đọc.
- So khớp tên: khóa chuẩn hóa (bỏ dấu, bỏ loại hình pháp lý, bỏ khoảng trắng) và rapidfuzz ≥ 90 (công ty), ≥ 85 (người). Quan hệ nhân sự chấm theo trạng thái **tại nhiệm 31/12/2024**. Khoảng tin cậy 95% theo Wilson.

## 4. Kết quả parser

### 4.1. Tập kiểm tra (kết quả chính thức của pilot)

| Quan hệ | Gold | Dự đoán | Đúng | P [95% CI] | R [95% CI] |
|---|---|---|---|---|---|
| công ty con + liên kết (không xét loại) | 224 | 193 | 171 | 0,89 [0,83; 0,92] | 0,76 [0,70; 0,81] |
| `subsidiary_of` | 175 | 146 | 139 | 0,95 [0,90; 0,98] | 0,79 [0,73; 0,85] |
| `associate_of` | 49 | 47 | 32 | 0,68 [0,54; 0,80] | 0,65 [0,51; 0,77] |
| tỷ lệ sở hữu đúng (trên cặp đã khớp) | 120 | | 116 | 0,97 | |
| `board_member_of` | 55 | 55 | 55 | 1,00 [0,93; 1,00] | 1,00 [0,93; 1,00] |
| chủ tịch | 10 | 10 | 10 | 1,00 | 1,00 |
| CEO | 10 | 12 | 10 | 0,83 | 1,00 |
| kiểm toán (theo báo cáo) | | | 8/10 | | |
| sàn niêm yết (theo báo cáo) | | | 7/10 | | |

GVR chiếm 99/175 công ty con của tập kiểm tra. Lỗi tập trung ở 4/10 báo cáo, mỗi báo cáo một kiểu định dạng chưa gặp ở tập phát triển:

| Báo cáo | Lỗi | Ảnh hưởng |
|---|---|---|
| GVR | 24 công ty con 100% vốn nằm dưới một tiêu đề, không có cột tỷ lệ; vài dòng bị OCR cắt tên | sót 32 công ty con |
| HTM | bảng liên kết có định dạng khác | sót cả 13 liên kết |
| HHV | bảng bên liên quan bị nhận nhầm là bảng liên kết; dòng "Lỗ từ công ty liên doanh liên kết" lọt vào | 11 + 3 dương tính giả |
| CNT | tên công ty dính liền địa chỉ, không có dấu cách ("…Phía Nam38E Trần Cao Vân") | 7 thực thể đúng nhưng tên sai, tính là vừa sót vừa thừa |

Cả bốn kiểu đều sửa được. Nhưng mọi bản sửa sau thời điểm này phải được đo lại trên một tập kiểm tra mới; không được đo lại trên tập này.

### 4.2. Tập phát triển

Lần 1 (commit `2abd485`, trước khi sửa): `subsidiary_of` P 0,93 / R 0,45; `associate_of` P 0,92 / R 0,85; HĐQT P 0,90 / R 1,00. Sau khi sửa (commit `744a030`): `subsidiary_of` P 0,94 / R 1,00; `associate_of` 1,00 / 1,00; HĐQT 0,94 / 1,00. Khoảng cách giữa tập phát triển (R = 1,00) và tập kiểm tra (R = 0,79) cho thấy định dạng báo cáo đa dạng hơn những gì 10 báo cáo bao phủ.

## 5. Cấu trúc đồ thị

Mô hình thực thể: công ty có báo cáo riêng = mã chứng khoán; công ty khác gộp theo khóa tên chuẩn hóa (khớp chính xác, hoặc rapidfuzz ≥ 95 với tên công ty niêm yết). Người **theo phạm vi từng công ty** (biến thể chính, xem 5.3).

| | Pilot (cổng) | Đầy đủ (bổ sung) |
|---|---|---|
| Báo cáo FY2024 / mã | 1.092 / 638 | 2.212 / 1.392 |
| Báo cáo có bảng công ty con/liên kết | 452 | 1.002 |
| Thực thể (công ty / người / tỉnh / kiểm toán / sàn) | 6.518 (3.047 / 3.363 / 63 / 42 / 3) | 14.065 (6.599 / 7.350 / 63 / 50 / 3) |
| Cạnh | 9.395 | 20.650 |
| `board_member_of` | 2.585 | 5.621 |
| `subsidiary_of` | 1.958 | 4.407 |
| `headquartered_in` (hub) | 1.925 | 4.014 |
| `associate_of` | 737 | 1.843 |
| `ceo_of` | 647 | 1.417 |
| `audited_by` (hub) | 625 | 1.362 |
| `chairman_of` | 617 | 1.375 |
| `listed_on` (hub) | 301 | 611 |
| `shareholder_of` (thử nghiệm, không tính vào cổng) | 300 | 640 |
| Bậc: trung vị / p99 / max | 1 / 28 / 452 | 1 / 28 / 1.026 |
| Thực thể bậc 1 | 57,5% | 59,7% |
| LCC, đủ quan hệ | 99,7% | 99,9% |
| **LCC, bỏ quan hệ hub** | **7,9%** (520 thành phần) | **25,7%** (921 thành phần) |
| Cạnh con/liên kết mà bên con là một mã có báo cáo riêng | 72 / 2.695 | 358 / 6.250 |

### 5.1. Hình sao

Trung vị bậc là 1 và gần 60% thực thể là lá. Liên thông toàn cục đến gần như hoàn toàn từ ba quan hệ hub: tỉnh (Hà Nội có bậc 452 trong pilot, 1.026 trong dữ liệu đầy đủ), sàn và hãng kiểm toán. Bỏ chúng, đồ thị vỡ thành hàng trăm cụm tập đoàn. Dữ liệu đầy đủ cải thiện (LCC 25,7%) đúng như dự đoán ở mục 2, nhưng vẫn còn xa một đồ thị liên kết tốt.

### 5.2. Truy vấn hợp lệ

Chia cạnh 90/5/5 (seed 0). Truy vấn test hợp lệ: 1–100 đáp án trên đồ thị đầy đủ và ít nhất một đáp án khó (không suy ra được từ train+valid). Ứng viên được sinh ngẫu nhiên có giới hạn, nên số liệu là cận dưới; "≥ 20.000" nghĩa là chạm trần đếm.

| Loại | Pilot: tất cả | Pilot: không dùng hub | Pilot: chỉ quan hệ công ty–công ty | Đầy đủ: tất cả / không hub / chỉ công ty |
|---|---|---|---|---|
| 2p | 8.211 | 5.432 | 1.914 | 17.922 / 12.517 / 4.436 |
| 3p | ≥ 20.000 | 5.602 | 746 | ≥ 20.000 / 7.658 / 1.587 |
| 2i | 3.551 | 1.924 | 595 | 7.482 / 4.238 / 1.293 |
| ip | ≥ 20.000 | 10.817 | 3.172 | ≥ 20.000 / 10.820 / 3.270 |
| pi | ≥ 20.000 | 3.143 | 757 | ≥ 20.000 / 3.497 / 1.087 |

**Phản biện chính tiêu chí này:** ngưỡng 1.000 truy vấn quá dễ đạt, nên không phân biệt được đồ thị tốt với đồ thị hình sao. Với người theo phạm vi công ty, nhiều truy vấn chỉ là vòng lặp tầm thường, ví dụ công ty → thành viên HĐQT → CEO của cùng công ty đó. Chỉ khi giới hạn ở quan hệ công ty–công ty mới thấy sự thưa (pilot: 3p, 2i, pi dưới 1.000). Lẽ ra ngưỡng nên đặt trên tập truy vấn không dùng hub. Tôi không đổi ngưỡng sau khi đã thấy kết quả; chỉ ghi lại ở đây để rút kinh nghiệm.

### 5.3. Người trùng tên

Nếu gộp người theo tên giữa các công ty, LCC khi bỏ hub nhảy lên 70% (pilot) và 88% (đầy đủ). Nhưng các tên gộp nhiều nhất là tên phổ biến: "Nguyễn Anh Tuấn" ở 9 công ty không liên quan, "Nguyễn Văn Dũng" 8, "Nguyễn Văn Hùng" 7. Trong 2.921 khóa tên, 328 khóa xuất hiện ở ≥ 2 công ty. BCTC không có năm sinh hay số định danh để phân biệt, nên **liên kết thành viên HĐQT chéo** (interlocking directorates) không dùng được nếu không có nguồn khác (BCTN, danh sách người nội bộ).

## 6. Đề xuất quyết định GP

1. **Theo quy tắc đã chốt: FinReflectKG-sub là KG chính** cho thí nghiệm lõi (RQ1, RQ3, RQ4). FinKG-VN thu gọn thành bộ sạch phục vụ RQ2 (luật sở hữu, kiểm soát, tập đoàn) và demo tiếng Việt.
2. FinKG-VN thu gọn vẫn đáng làm: dữ liệu VN có nhãn kiểm soát chuẩn mực kế toán (công ty con < 50%, liên kết > 50% sở hữu), đúng chất liệu cho luật `controls` và cho lập luận "không suy kiểm soát từ tỷ lệ". Phạm vi gợi ý: `subsidiary_of`, `associate_of`, `controls` (từ danh sách công ty con), `in_group`, `chairman_of`, `ceo_of`, `audited_by`, `listed_on`; bỏ `board_member_of` chéo công ty cho đến khi có cách phân biệt người trùng tên.
3. Người dùng đã xác nhận ngày 2026-11-03; ghi ở `docs/decisions.md` D7.

Lập luận ngược mà bạn hoặc giảng viên có thể đưa ra, và vì sao tôi chưa đồng ý:
- *"Dữ liệu đầy đủ đạt 20.650 cạnh."* Ngưỡng định nghĩa trên dữ liệu pilot với kỳ vọng ×2; kết quả ×2,2 khớp kỳ vọng, nên dữ liệu đầy đủ cũng chỉ vừa chạm ngưỡng. Hơn nữa P của `associate_of` là 0,68, tức một phần cạnh là sai.
- *"Sửa parser là đạt P/R."* Có thể, nhưng cần thêm một vòng gán nhãn và một tập kiểm tra mới. Kể cả khi đạt, cấu trúc hình sao và quy mô ~20 nghìn cạnh (kế hoạch 2A đặt mục tiêu ≥ 100 nghìn bộ ba) vẫn không đổi.

## 7. Hạn chế của pilot

- Nhãn gold do LLM tạo, chưa có người duyệt (mục 3.2).
- Mẫu pilot lệch theo bảng chữ cái (mục 2).
- Chưa có `in_sector`: cần danh sách mã–ngành ICB có giấy phép rõ ràng; truy cập API chứng khoán bên ngoài bị chặn trong phiên này và tôi không thử đường vòng.
- Gộp công ty không niêm yết chỉ bằng khóa tên chính xác; chưa có gộp mờ giữa các báo cáo, nên số thực thể công ty có thể bị thổi phồng và số cạnh nối cụm bị đánh giá thấp.
- Công ty con niêm yết thường được ghi bằng tên khác tên trên báo cáo của chính nó (ví dụ "Công ty Cổ phần Chứng khoán BIDV" so với tên đầy đủ của BSI), nên chỉ 113 + 10 lần khớp với mã niêm yết trong pilot. Đây là nguồn đánh giá thấp liên kết giữa các cụm. Cần bảng bí danh mã–tên.

## 8. Tái lập

```bash
# môi trường finkg (conda, Python 3.11)
python scripts/eval_pilot_parsers.py                                   # tập phát triển
python scripts/eval_pilot_parsers.py --gold-dir tests/fixtures/pilot_gold_test --out data/interim/pilot/parser_eval_TEST.json
python scripts/pilot_finkg_vn.py                                       # cổng GP: manifest pilot, FY2024
python scripts/pilot_finkg_vn.py --manifest full --tag full            # bổ sung: dữ liệu đầy đủ
```

Kết quả nằm ở `data/interim/pilot/` (không commit): `parser_eval_*.json`, `stats_{pilot,full}_2024.json`, `triples_{pilot,full}_2024.tsv` (mỗi bộ ba kèm file nguồn).
