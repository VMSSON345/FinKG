# Kiểm nghĩa 132 câu của tập kiểm tra FinKG-VN bản 2 (D93 (iw))

Người kiểm: Claude chính (phiên 40, 2026-11-12), **sau khi mã bản 2 đóng băng tại `462b7c7`**. Tệp đã đọc:
`questions_written_qa2.csv` ở gốc repo (sha256 `15357aaef81dfb96…`, tệp của người dùng, không sửa). Cách kiểm: đọc
từng câu cạnh truy vấn chuẩn (`gold_dsl`), xét chiều của từng quan hệ, phạm vi của "hoặc" và "không", và thực thể được
nhắc. Không gọi mô hình, bộ nối hay hệ thống trên các câu này. Claude không viết lại câu nào; câu cần sửa thì người
dùng tự sửa.

Nguồn gốc câu (D93 (jo)): câu do người dùng viết (theo lời người dùng: không dùng công cụ AI khi viết; Claude không
kiểm độc lập được).

## Kết quả

| nhãn | số câu |
|---|---|
| khớp | 131 |
| mơ hồ nhẹ | 1 |
| lệch | 0 |

Theo loại: mỗi loại 12 câu; 11 loại đều 12/12 khớp, trừ `inp` 11 khớp + 1 mơ hồ nhẹ.

## Câu mơ hồ nhẹ

- **`v2-inp-06`**: truy vấn chuẩn đặt điều kiện "không thuộc ngành VNHealth Care" lên **công ty ở giữa** (công ty con
  của Tập đoàn F.I.T). Trong câu, cụm "mà không hoạt động trong ngành VNHealth Care" đứng cuối nên có thể đọc là nói
  về công ty ở giữa (đúng truy vấn chuẩn) hoặc về công ty đáp án (công ty con của công ty con). Cách đọc thứ nhất tự
  nhiên hơn một chút vì cụm đứng liền sau "các công ty con thuộc Tập đoàn F.I.T". Người dùng quyết: sửa cho rõ, hoặc
  giữ.

## Kiểm bằng mã (không gọi bộ nối)

- 67/132 câu có một cụm ba ký tự trong ngoặc; **mọi cụm đều là mã chứng khoán của đúng một điểm neo của câu đó**
  (0 cụm lạc).
- Ngoặc khác: "(VNAllshare)" ở 15 câu (chú thích hệ phân ngành), "(Petrolimex)" 2 câu, "(Vinamilk)", "(Savico)",
  "(Biwase)" mỗi thứ 1 câu; đều chỉ đúng điểm neo.
- Không câu nào viết "(HCM)" sau tên tỉnh Hồ Chí Minh (7 câu neo ở tỉnh này đều viết "Hồ Chí Minh" trần), nên hàng
  rào của D93 (js) không gặp ca nó được làm ra để chặn trong tập này (nhận xét khi đọc, không chạy bộ nối).

## Ghi nhận, không phải lệch nghĩa

- `v2-2p-10`: câu gọi điểm neo là "Đất Xanh (DXG)"; trong đồ thị nút `co:DXG` mang tên "Công ty Cổ phần Bluemarq
  Group". Mã khớp. Tên nút của đồ thị trông lạ (có thể là lỗi tên ở bước dựng đồ thị); không sửa đồ thị, ghi để xem
  lại khi phân tích lỗi. `v2-2u-10` viết "Công ty Cổ phần Bluemarq Group (DXG)".
- `v2-2i-02`, `v2-2i-06`, `v2-2i-08`, `v2-2u-01`, `v2-2u-07`: "CÔNG TY CỔ PHẦN CMC" là nút `co:CVT` (viết đúng tên của
  đồ thị, không kèm mã); người đọc có thể nhầm với Tập đoàn Công nghệ CMC (CMG), nhưng câu trùng tên nút.
- `v2-2p-04`: "công ty con" viết số ít trong khi truy vấn hỏi mọi công ty con; nghĩa không đổi.
- Nhiều câu gọi công ty bằng tên quen không kèm mã ("Petrolimex", "PV GAS", "DNP Holding", "Tập đoàn PAN", "Tập đoàn
  GELEX", "Tập đoàn F.I.T"): đúng nghĩa; đây là chỗ bộ nối tên bị thử, không phải lỗi của câu.
