# Mẫu 150 cạnh do mô hình làm giám khảo (D93 (ep))

`KHONG_RO` tính là không đúng và được báo riêng.

## Theo quan hệ

| Nhóm | ĐÚNG/n | Tỉ lệ | Wilson 95% | SAI | KHÔNG RÕ |
|---|---|---|---|---|---|
| subsidiary_of | 25/25 | 1,000 | [0,867; 1,000] | 0 | 0 |
| associate_of | 25/25 | 1,000 | [0,867; 1,000] | 0 | 0 |
| chairman_of | 23/25 | 0,920 | [0,750; 0,978] | 2 | 0 |
| ceo_of | 25/25 | 1,000 | [0,867; 1,000] | 0 | 0 |
| audited_by | 25/25 | 1,000 | [0,867; 1,000] | 0 | 0 |
| headquartered_in | 25/25 | 1,000 | [0,867; 1,000] | 0 | 0 |
| Gộp, không trọng số | 148/150 | 0,987 | [0,953; 0,996] | 2 | 0 |

Gộp có trọng số theo số cạnh của từng quan hệ trong đồ thị: 0,992 (khoảng xấp xỉ chuẩn 95% [0,981; 1,000]; trọng số subsidiary_of 0,470, associate_of 0,128, chairman_of 0,103, ceo_of 0,096, audited_by 0,102, headquartered_in 0,100).

## Theo lớp

| Nhóm | ĐÚNG/n | Tỉ lệ | Wilson 95% | SAI | KHÔNG RÕ |
|---|---|---|---|---|---|
| core | 45/45 | 1,000 | [0,921; 1,000] | 0 | 0 |
| ext | 103/105 | 0,981 | [0,933; 0,995] | 2 | 0 |

## Chỉ trên báo cáo ngoài các báo cáo có nhãn hoặc đã quét

| Nhóm | ĐÚNG/n | Tỉ lệ | Wilson 95% | SAI | KHÔNG RÕ |
|---|---|---|---|---|---|
| subsidiary_of | 9/9 | 1,000 | [0,701; 1,000] | 0 | 0 |
| associate_of | 9/9 | 1,000 | [0,701; 1,000] | 0 | 0 |
| chairman_of | 19/21 | 0,905 | [0,711; 0,973] | 2 | 0 |
| ceo_of | 17/17 | 1,000 | [0,816; 1,000] | 0 | 0 |
| audited_by | 21/21 | 1,000 | [0,845; 1,000] | 0 | 0 |
| headquartered_in | 21/21 | 1,000 | [0,845; 1,000] | 0 | 0 |
| Gộp | 96/98 | 0,980 | [0,929; 0,994] | 2 | 0 |

## Cạnh có cờ kiểm F so với không cờ

| Nhóm | ĐÚNG/n | Tỉ lệ | Wilson 95% | SAI | KHÔNG RÕ |
|---|---|---|---|---|---|
| có cờ F | 7/9 | 0,778 | [0,453; 0,937] | 2 | 0 |
| không cờ F | 141/141 | 1,000 | [0,973; 1,000] | 0 | 0 |

## Tỷ lệ sở hữu và biểu quyết (so với giá trị trình trích)

- subsidiary_of: 21/25 dòng có tỷ lệ quan sát khớp (dung sai 0,01); 0 dòng không so (để trống).
- associate_of: 20/25 dòng có tỷ lệ quan sát khớp (dung sai 0,01); 0 dòng không so (để trống).

## Các dòng không phải ĐÚNG (2)

| row_id | mã | quan hệ | giá trị | mã chấm | lý do |
|---|---|---|---|---|---|
| 3 | AGG | chairman_of | Đỗ Lê Hùng | SAI | Báo cáo ghi Ông Nguyễn Bá Sáng là Chủ tịch HĐQT; Đỗ Lê Hùng chỉ là Thành viên độc lập (bổ nhiệm 18/10/2024). |
| 6 | APH | chairman_of | Phạm Ánh Dương | SAI | Ông Phạm Ánh Dương miễn nhiệm chức Chủ tịch ngày 9/10/2024; Chủ tịch cuối năm là Nguyễn Lê Thăng Long (bổ nhiệm 9/10/2024); trang 73 ghi Dương là Phó Chủ tịch HĐQT. |
