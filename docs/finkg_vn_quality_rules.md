# Quy tắc chất lượng của FinKG-VN (D94)

Soạn ngày 2026-11-11 (phiên 31) theo ý của người dùng ở D93 (ec). **Người dùng đồng ý cả tám điểm Claude hỏi bằng
một câu ("đồng ý hết"), ghi ở `docs/decisions.md` D94.** Bản này được viết
**sau khi đã thấy mọi kết quả đo của năm 2024**, nên với các số đó nó chỉ là cách sắp xếp lại, không phải tiêu chí ghi
trước; nó chỉ có giá trị ghi trước cho những phép đo làm sau ngày được duyệt (phần 2022–2023 và về sau). Nó thay
câu "chỉ đưa quan hệ vào KG khi precision và recall ≥ 0,9" ở CLAUDE.md mục 6 và ngưỡng đạt/trượt của D93 (5).

Cách làm của các bên khác dùng để tham khảo nằm ở `docs/kg_quality_sources.md`. Không bên nào có quy tắc dùng nguyên
được; con số dưới đây là của dự án.

## 1. Ba mức cho mỗi quan hệ, xét riêng từng lớp dữ liệu

| Mức | Điều kiện trên mẫu kiểm tra | Xử lý |
|---|---|---|
| **A. Đạt** | độ chính xác ≥ 0,9 **và** độ phủ ≥ 0,9 | vào tập cạnh, không cờ |
| **B. Độ phủ thấp** | độ chính xác ≥ 0,9, độ phủ từ 0,7 đến dưới 0,9 | vào tập cạnh, mang cờ `below_recall_threshold`, luôn báo kèm hai số |
| **C. Không đạt** | độ chính xác < 0,9, hoặc độ phủ < 0,7 | không vào tập cạnh; giữ dạng ứng viên kèm số đo |

- Lý do tách hai độ đo: cạnh sai làm đồ thị nói điều không đúng; cạnh thiếu chỉ làm đồ thị không đầy đủ, điều mà
  mọi đồ thị tri thức đều có. YAGO, Knowledge Vault, NELL, theo các bản đã đọc, chỉ báo độ chính xác của dữ kiện;
  Knowledge Vault nêu hai mức tin cậy 0,7 và 0,9.
- Số dùng để xếp mức là ước lượng điểm gộp trên mẫu. Với mục mỗi báo cáo một giá trị (kiểm toán, tỉnh, sàn): độ
  chính xác = số đúng / số báo cáo trình trích có đưa ra giá trị; độ phủ = số đúng / số báo cáo nhãn có giá trị.
- "Đạt" là đạt trên mẫu, không phải bảo đảm thống kê: khoảng Wilson 95% luôn in cạnh con số.

## 2. Cách đo

1. Mỗi lớp dữ liệu (lõi; mở rộng 2024; lịch sử 2022–2023) có mẫu kiểm tra riêng, rút bằng hạt giống ghi trước, **tối
   thiểu 24 báo cáo** (12 báo cáo chỉ dùng cho việc đo lại sau một vòng sửa hẹp, và khi đó phải nói rõ là bằng chứng yếu).
2. Báo cáo của mẫu không được mở cho tới khi trình trích đóng băng (ghi mã băm từng tệp). Người soạn nhãn không xem
   trình trích. Đo một lần; mẫu đã đo trở thành dữ liệu phát triển.
3. Nhãn theo quy trình D93 (bu): mô hình soạn; bản thứ hai độc lập cho công ty con và liên kết của các báo cáo nhiều
   dòng; mô hình khác kiểm toàn bộ; kiểm tự động. Câu mô tả bắt buộc: lớp lõi "mô hình soạn, người dùng duyệt bảng";
   các lớp khác "nhãn do mô hình ngôn ngữ soạn và kiểm chéo, không có người gán nhãn".
4. Báo theo từng quan hệ: số nhãn, số trích, số đúng, độ chính xác, độ phủ, khoảng Wilson 95%; phép bỏ từng báo cáo
   một cho công ty con và liên kết; số có trọng số theo tầng (số kèm); danh sách ca phán đoán của nhãn.
5. Điều kém hơn các bên khác phải nêu: mẫu nhỏ (YAGO2 chấm tới khi khoảng tin cậy hẹp hơn ±5%), nhãn không do người gán.

## 3. Nguồn có cấu trúc đi trước trình trích

Khi một quan hệ có nguồn có cấu trúc thì cạnh lấy từ nguồn đó, số đo của trình trích chỉ để tham khảo: `listed_on` từ
danh sách chỉ số (lõi) và bản dựng lại của danh sách niêm yết (mở rộng); `in_sector` từ chỉ số ngành. Chất lượng
của chính nguồn đó phải được nêu (ví dụ: danh sách niêm yết là bản dựng lại, HOSE 390 mã so với 393 công bố).

## 4. Quy ước ngữ nghĩa cho ca ranh giới (mỗi ca đều gắn cờ hoặc thuộc tính trên cạnh)

- Công ty con là thực thể báo cáo liệt kê là công ty con, bất kể tỷ lệ; không suy `controls` từ tỷ lệ sở hữu. Thực thể
  đã bán, sáp nhập, giải thể trước ngày kết thúc năm không tính. Liên kết gồm cả liên doanh và cơ sở đồng kiểm soát (cờ `jv`).
- Chủ tịch, người đứng đầu điều hành: xét tại **ngày kết thúc năm tài chính in trong báo cáo**; việc bổ nhiệm, miễn
  nhiệm sau ngày đó không tính.
- `ceo_of`: tổng giám đốc; giám đốc khi không có tổng giám đốc; người giữ quyền; phó tổng giám đốc được ghi phụ trách
  điều hành khi không có tổng giám đốc tại nhiệm. Cạnh mang chức danh in và cờ cho hai ca sau (D93 (dn)).
- Năm tài chính không kết thúc 31/12: cạnh gắn năm dương lịch mà năm tài chính kết thúc, kèm ngày kết thúc.
- Sàn chỉ ghi khi báo cáo nêu nơi niêm yết; tỉnh theo trụ sở chính đăng ký.
- **(mới, đề xuất)** Báo cáo in hai số khác nhau cho cùng một tỷ lệ sở hữu: lấy số ở bảng công ty con, liên kết của
  thuyết minh cấu trúc, gắn cờ (hiện mới quyết ở mức một ca, CDC, D93 (bw)).

## 5. Kiểm tự động trên toàn đồ thị (không dùng mô hình)

- **Loại cạnh và đếm:** tỷ lệ ngoài 0–100; cạnh tự trỏ; cạnh thiếu nguồn gốc (tệp, trang).
- **Giữ cạnh, gắn cờ và đếm:** một công ty có hơn một chủ tịch hoặc hơn một người đứng đầu điều hành cuối năm; cùng một
  thực thể vừa là công ty con vừa là liên kết của một công ty; hai công ty là công ty con của nhau; số công ty con trích
  được khác câu nêu số lượng của báo cáo; tên trông như tiêu đề, dòng tổng, địa chỉ.
- Báo tỉ lệ cạnh qua mọi luật, theo cách FinReflectKG báo (64,8% bộ ba của họ qua cả bốn luật).
- Việc dùng mô hình làm giám khảo trên một mẫu cạnh của toàn đồ thị (D93 (by)) là quyết định riêng, hỏi ở bước dựng đồ thị.

## 6. Thay đổi và ngoại lệ

1. Sửa trình trích: phải kiểm phần không sửa trùng từng byte, đóng băng lại, và đo phần đã sửa trên mẫu chưa mở. Không
   còn mẫu chưa mở thì không sửa.
2. Sửa lỗi kỹ thuật của bộ chấm sau khi thấy số: được, nhưng báo cả hai số.
3. Ngưỡng, mức và quy ước chốt trước khi đo. Làm khác sau khi thấy kết quả chỉ khi người dùng quyết, và phải ghi là
   **ngoại lệ sau khi thấy kết quả** ở mọi chỗ báo con số đó.
4. Sổ ngoại lệ hiện có: (a) `ceo_of` lớp mở rộng được đưa vào dù không đạt ngưỡng độ phủ ghi trước (D93 (dz)–(eb));
   (b) `headquartered_in` lớp mở rộng 21/24 lúc đo, 22/24 sau khi sửa bộ chấm (D93 (dc)–(dd)).

## 7. Áp vào các quan hệ đã đo của năm 2024 (xếp lại sau khi đã thấy số)

| Quan hệ | Lõi (12 báo cáo): chính xác / phủ | Mức | Mở rộng (24 báo cáo): chính xác / phủ | Mức |
|---|---|---|---|---|
| `subsidiary_of` | 1,000 / 0,991 | A | 0,981 / 0,938 | A |
| `associate_of` | 1,000 / 1,000 | A | 0,977 / 1,000 | A |
| `chairman_of` | 1,000 / 1,000 | A | 1,000 / 1,000 (bản đã sửa, 12 báo cáo khác: 1,000 / 0,917) | A |
| `ceo_of` | 1,000 / 1,000 | A | 0,909 / 0,833 (bản đã sửa, 12 báo cáo khác: 0,900 / 0,818) | B, ngoại lệ (a) |
| `audited_by` | 0,917 / 0,917 | A | 0,917 / 0,917 | A |
| `headquartered_in` | 1,000 / 0,917 | A | 0,957 / 0,917 (lúc đo: 0,913 / 0,875, tức mức B) | A, ngoại lệ (b) |
| `listed_on` từ trình trích | 0,857 / 0,857 | C | 0,750 / 0,857 | C; cạnh lấy từ nguồn có cấu trúc (mục 3) |

Tỷ lệ sở hữu là thuộc tính của cạnh công ty con, liên kết (đúng 160/160 và 149/149 trên cặp đã khớp). `controls`,
`in_group` suy bằng luật từ `subsidiary_of`, mang cờ là cạnh suy ra.

## 8. Lớp lịch sử 2022–2023 (đo ngày 2026-11-11, phiên 33; tiêu chí ghi trước ở D93 (ff)–(fn))

Mẫu 24 báo cáo (12 mỗi năm, hạt giống 20261125), đo một lần, xếp mức trên số gộp. Nhãn do mô hình ngôn ngữ soạn và
kiểm chéo, không có người gán nhãn; một bản nhãn và một lượt kiểm; hai báo cáo lớn nhất (GEX/2023, SAB/2023, 55% số
dòng công ty con và liên kết) có thêm một bản đọc độc lập. Mẫu đo báo cáo cũ của những công ty mà báo cáo năm 2024 đã
được dùng khi chỉnh và đo trình trích, không đo công ty mới. Chi tiết: D93 (ga)–(gd), `results/finkg_vn/test_eval_hist/`.

| Quan hệ | Nhãn / trích / đúng | Chính xác / phủ | Mức |
|---|---|---|---|
| `subsidiary_of` | 138 / 127 / 126 | 0,992 / 0,913 | A (xem câu kèm bên dưới) |
| `associate_of` | 60 / 62 / 58 | 0,935 / 0,967 | A |
| `chairman_of` | 24 / 25 / 23 | 0,920 / 0,958 | A |
| `ceo_of` | 24 / 22 / 21 | 0,955 / 0,875 | B (cờ `below_recall_threshold`) |
| `audited_by` | 24 / 24 / 23 | 0,958 / 0,958 | A |
| `headquartered_in` | 24 / 22 / 22 | 1,000 / 0,917 | A |
| `listed_on` từ trình trích | 12 / 11 / 9 | 0,818 / 0,750 | C; chỉ để tham khảo |

**Câu bắt buộc kèm mức A của `subsidiary_of`:** sáu báo cáo của lớp lõi giữ 102/138 dòng và được trích đủ; ở 18 báo
cáo ngoài lớp lõi độ chính xác là 24/24 nhưng độ phủ chỉ 24/36 = 0,667 [0,503; 0,798], ba báo cáo bị sót cả bảng
(MVB/2023, VC2/2023, NHC/2022); bỏ GEX hoặc SAB khỏi mẫu thì độ phủ gộp xuống dưới 0,9. Mức không đổi vì quy tắc ghi
trước dùng số gộp của cả lớp.

## 9. Cạnh suy ra và cạnh ngành của mã HNX (phiên 34, D93 (gp)–(gw))

- **Cạnh suy ra không có mức riêng.** `controls` (2.737 dòng) và `in_group` (2.457 dòng, luật `in_group_top`) chỉ có
  trên ảnh chụp năm 2024, nằm ở tệp riêng, mang cờ `inferred`. Độ chính xác của chúng không hơn độ chính xác của
  `subsidiary_of` ở mục 7 và còn phụ thuộc phép gộp nút theo khóa giữa các báo cáo, **chưa được đo**. Cờ thêm:
  `support_flagged` (cạnh gốc mang cờ đáng ngờ), `multi_top` (công ty có hai công ty đứng đầu: 13 công ty, đều do
  chuỗi bị đứt vì nối tên sót).
- **Cách gọi bắt buộc của `in_group(x, g)`:** x nằm trong nhóm công ty của g, với g là công ty niêm yết cao nhất của
  chuỗi kiểm soát **mà đồ thị thấy**; không gọi là "tập đoàn" theo nghĩa pháp lý. Số kèm: trên mẫu 30 công ty đứng
  đầu (một lượt đọc, do mô hình, không có người), báo cáo của 4/30 = 0,133 [0,053; 0,297] gọi một pháp nhân khác là
  công ty mẹ; tính cả cổ đông tổ chức nắm trên 50% là 6/30 = 0,200 [0,095; 0,373]; con số thiên thấp.
- **`in_sector` của mã HNX** (237 cạnh, nút `sector:HNX:…`, cờ `sector_scheme:hnx`, `label_after_snapshot`) lấy từ
  cột "Ngành" của danh sách HNX tải ngày 2026-11-10: nguồn có cấu trúc theo mục 3, nhưng là nhãn năm 2026, theo cách
  phân ngành riêng của HNX (không so được với chỉ số ngành VNAllshare của mã HOSE), độ đúng không được đo. 110/604
  mã vẫn không có ngành.
