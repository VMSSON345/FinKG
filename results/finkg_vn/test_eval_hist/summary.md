FinKG-VN 2022-2023 test sample, extractor people.py edee7990c93d, evaluator 61dc315f67d9 | sha256 JSON đánh giá: 477e4577310a6a36a430e59c979ef125e5a81189e29cfeea277b182082ba2a83 | số báo cáo: 24 (2022: 12, 2023: 12)

# Tóm tắt phép đo một lần, mẫu kiểm tra lớp lịch sử 2022–2023

Nhãn của mẫu này là nhãn do mô hình ngôn ngữ soạn và kiểm chéo, không có người gán nhãn; một bản nhãn và một lượt kiểm, không có bản thứ hai. Mẫu đo các báo cáo cũ (2022–2023) của những công ty mà báo cáo năm 2024 đã được dùng khi chỉnh và đo trình trích, không đo trên công ty mới. 12 báo cáo mỗi năm là bằng chứng yếu.

Số chính để xếp mức (D94 mục 1) là số gộp không trọng số trên cả mẫu; các bảng kèm không dùng để xếp mức. Không báo dòng `board_member`.

## 1. Số chính và mức theo D94

Quan hệ tính trên dòng:

| Quan hệ | Nhãn | Trích | Đúng | P | KTC 95% của P | R | KTC 95% của R |
|---|---|---|---|---|---|---|---|
| subsidiary_of | 138 | 127 | 126 | 0,992 | [0,957; 0,999] | 0,913 | [0,854; 0,950] |
| associate_of | 60 | 62 | 58 | 0,935 | [0,846; 0,975] | 0,967 | [0,886; 0,991] |
| chairman_of | 24 | 25 | 23 | 0,920 | [0,750; 0,978] | 0,958 | [0,798; 0,993] |
| ceo_of | 24 | 22 | 21 | 0,955 | [0,782; 0,992] | 0,875 | [0,690; 0,957] |

Mục mỗi báo cáo một giá trị (P = đúng / báo cáo trình trích có giá trị; R = đúng / báo cáo nhãn có giá trị):

| Mục | Báo cáo đo | Nhãn có giá trị | Trích có giá trị | Đúng (có giá trị) | P | R | Độ đúng thường | KTC 95% |
|---|---|---|---|---|---|---|---|---|
| audited_by | 24 | 24 | 24 | 23 | 0,958 | 0,958 | 0,958 | [0,798; 0,993] |
| headquartered_in | 24 | 24 | 22 | 22 | 1,000 | 0,917 | 0,917 | [0,742; 0,977] |
| listed_on | 24 | 12 | 11 | 9 | 0,818 | 0,750 | 0,833 | [0,641; 0,933] |

Mức A: P ≥ 0,9 và R ≥ 0,9; mức B: P ≥ 0,9 và 0,7 ≤ R < 0,9; mức C: còn lại.

| Quan hệ | Mức | Ghi chú |
|---|---|---|
| subsidiary_of | A | — |
| associate_of | A | — |
| chairman_of | A | — |
| ceo_of | B | — |
| audited_by | A | — |
| headquartered_in | A | — |
| listed_on | C | (chỉ để tham khảo: cạnh lấy từ nguồn có cấu trúc, D94 mục 3) |

Độ đúng thường do bộ đánh giá in: auditor 23/24; headquarters 22/24; exchange 20/24

Độ đúng theo báo cáo của chủ tịch và người đứng đầu điều hành (đúng khi số đúng = số nhãn = số trích):

| Mục | n | Đúng | Độ đúng | KTC 95% |
|---|---|---|---|---|
| chairman | 24 | 21 | 0,875 | [0,690; 0,957] |
| ceo | 24 | 20 | 0,833 | [0,641; 0,933] |

## 2. Bảng kèm (không dùng để xếp mức)

### Năm 2022 (12 báo cáo)

| Quan hệ | Nhãn | Trích | Đúng | P | KTC 95% của P | R | KTC 95% của R |
|---|---|---|---|---|---|---|---|
| subsidiary_of | 37 | 36 | 36 | 1,000 | [0,904; 1,000] | 0,973 | [0,862; 0,995] |
| associate_of | 22 | 26 | 22 | 0,846 | [0,665; 0,939] | 1,000 | [0,851; 1,000] |
| chairman_of | 12 | 14 | 12 | 0,857 | [0,601; 0,960] | 1,000 | [0,757; 1,000] |
| ceo_of | 12 | 10 | 10 | 1,000 | [0,722; 1,000] | 0,833 | [0,552; 0,953] |

| Mục | Báo cáo đo | Nhãn có giá trị | Trích có giá trị | Đúng (có giá trị) | P | R | Độ đúng thường | KTC 95% |
|---|---|---|---|---|---|---|---|---|
| audited_by | 12 | 12 | 12 | 12 | 1,000 | 1,000 | 1,000 | [0,757; 1,000] |
| headquartered_in | 12 | 12 | 12 | 12 | 1,000 | 1,000 | 1,000 | [0,757; 1,000] |
| listed_on | 12 | 5 | 5 | 3 | 0,600 | 0,600 | 0,750 | [0,468; 0,911] |

| Mục | n | Đúng | Độ đúng | KTC 95% |
|---|---|---|---|---|
| chairman | 12 | 10 | 0,833 | [0,552; 0,953] |
| ceo | 12 | 10 | 0,833 | [0,552; 0,953] |

### Năm 2023 (12 báo cáo)

| Quan hệ | Nhãn | Trích | Đúng | P | KTC 95% của P | R | KTC 95% của R |
|---|---|---|---|---|---|---|---|
| subsidiary_of | 101 | 91 | 90 | 0,989 | [0,940; 0,998] | 0,891 | [0,815; 0,938] |
| associate_of | 38 | 36 | 36 | 1,000 | [0,904; 1,000] | 0,947 | [0,827; 0,985] |
| chairman_of | 12 | 11 | 11 | 1,000 | [0,741; 1,000] | 0,917 | [0,646; 0,985] |
| ceo_of | 12 | 12 | 11 | 0,917 | [0,646; 0,985] | 0,917 | [0,646; 0,985] |

| Mục | Báo cáo đo | Nhãn có giá trị | Trích có giá trị | Đúng (có giá trị) | P | R | Độ đúng thường | KTC 95% |
|---|---|---|---|---|---|---|---|---|
| audited_by | 12 | 12 | 12 | 11 | 0,917 | 0,917 | 0,917 | [0,646; 0,985] |
| headquartered_in | 12 | 12 | 10 | 10 | 1,000 | 0,833 | 0,833 | [0,552; 0,953] |
| listed_on | 12 | 7 | 6 | 6 | 1,000 | 0,857 | 0,917 | [0,646; 0,985] |

| Mục | n | Đúng | Độ đúng | KTC 95% |
|---|---|---|---|---|
| chairman | 12 | 11 | 0,917 | [0,646; 0,985] |
| ceo | 12 | 10 | 0,833 | [0,552; 0,953] |

### Ô lõi (6 báo cáo)

| Quan hệ | Nhãn | Trích | Đúng | P | KTC 95% của P | R | KTC 95% của R |
|---|---|---|---|---|---|---|---|
| subsidiary_of | 102 | 103 | 102 | 0,990 | [0,947; 0,998] | 1,000 | [0,964; 1,000] |
| associate_of | 49 | 48 | 48 | 1,000 | [0,926; 1,000] | 0,980 | [0,893; 0,996] |
| chairman_of | 6 | 6 | 6 | 1,000 | [0,610; 1,000] | 1,000 | [0,610; 1,000] |
| ceo_of | 6 | 6 | 5 | 0,833 | [0,436; 0,970] | 0,833 | [0,436; 0,970] |

| Mục | Báo cáo đo | Nhãn có giá trị | Trích có giá trị | Đúng (có giá trị) | P | R | Độ đúng thường | KTC 95% |
|---|---|---|---|---|---|---|---|---|
| audited_by | 6 | 6 | 6 | 6 | 1,000 | 1,000 | 1,000 | [0,610; 1,000] |
| headquartered_in | 6 | 6 | 6 | 6 | 1,000 | 1,000 | 1,000 | [0,610; 1,000] |
| listed_on | 6 | 3 | 4 | 3 | 0,750 | 1,000 | 0,833 | [0,436; 0,970] |

| Mục | n | Đúng | Độ đúng | KTC 95% |
|---|---|---|---|---|
| chairman | 6 | 6 | 1,000 | [0,610; 1,000] |
| ceo | 6 | 4 | 0,667 | [0,300; 0,903] |

### Bốn ô mở rộng gộp lại (18 báo cáo)

| Quan hệ | Nhãn | Trích | Đúng | P | KTC 95% của P | R | KTC 95% của R |
|---|---|---|---|---|---|---|---|
| subsidiary_of | 36 | 24 | 24 | 1,000 | [0,862; 1,000] | 0,667 | [0,503; 0,798] |
| associate_of | 11 | 14 | 10 | 0,714 | [0,454; 0,883] | 0,909 | [0,623; 0,984] |
| chairman_of | 18 | 19 | 17 | 0,895 | [0,686; 0,971] | 0,944 | [0,742; 0,990] |
| ceo_of | 18 | 16 | 16 | 1,000 | [0,806; 1,000] | 0,889 | [0,672; 0,969] |

| Mục | Báo cáo đo | Nhãn có giá trị | Trích có giá trị | Đúng (có giá trị) | P | R | Độ đúng thường | KTC 95% |
|---|---|---|---|---|---|---|---|---|
| audited_by | 18 | 18 | 18 | 17 | 0,944 | 0,944 | 0,944 | [0,742; 0,990] |
| headquartered_in | 18 | 18 | 16 | 16 | 1,000 | 0,889 | 0,889 | [0,672; 0,969] |
| listed_on | 18 | 9 | 7 | 6 | 0,857 | 0,667 | 0,833 | [0,608; 0,942] |

| Mục | n | Đúng | Độ đúng | KTC 95% |
|---|---|---|---|---|
| chairman | 18 | 15 | 0,833 | [0,608; 0,942] |
| ceo | 18 | 16 | 0,889 | [0,672; 0,969] |

### Mã đã thấy trong công việc năm 2024 (có nhãn năm 2024, mã phát triển, hoặc thuộc phạm vi lõi) (6 báo cáo)

Tệp: BCM_2022, CTG_2022, GEX_2023, IDV_2022, SAB_2023, VRE_2023

| Quan hệ | Nhãn | Trích | Đúng | P | KTC 95% của P | R | KTC 95% của R |
|---|---|---|---|---|---|---|---|
| subsidiary_of | 102 | 103 | 102 | 0,990 | [0,947; 0,998] | 1,000 | [0,964; 1,000] |
| associate_of | 49 | 48 | 48 | 1,000 | [0,926; 1,000] | 0,980 | [0,893; 0,996] |
| chairman_of | 6 | 6 | 6 | 1,000 | [0,610; 1,000] | 1,000 | [0,610; 1,000] |
| ceo_of | 6 | 6 | 5 | 0,833 | [0,436; 0,970] | 0,833 | [0,436; 0,970] |

| Mục | Báo cáo đo | Nhãn có giá trị | Trích có giá trị | Đúng (có giá trị) | P | R | Độ đúng thường | KTC 95% |
|---|---|---|---|---|---|---|---|---|
| audited_by | 6 | 6 | 6 | 6 | 1,000 | 1,000 | 1,000 | [0,610; 1,000] |
| headquartered_in | 6 | 6 | 6 | 6 | 1,000 | 1,000 | 1,000 | [0,610; 1,000] |
| listed_on | 6 | 3 | 4 | 3 | 0,750 | 1,000 | 0,833 | [0,436; 0,970] |

| Mục | n | Đúng | Độ đúng | KTC 95% |
|---|---|---|---|---|
| chairman | 6 | 6 | 1,000 | [0,610; 1,000] |
| ceo | 6 | 4 | 0,667 | [0,300; 0,903] |

### Mã còn lại (18 báo cáo)

Tệp: ACG_2023, ALT_2022, BFC_2023, CTI_2022, DC4_2022, DL1_2022, GSP_2023, HGM_2023, HHP_2022, HNA_2022, HVT_2022, KST_2023, MVB_2023, NHC_2022, SDC_2023, TPP_2022, VC2_2023, VSI_2023

| Quan hệ | Nhãn | Trích | Đúng | P | KTC 95% của P | R | KTC 95% của R |
|---|---|---|---|---|---|---|---|
| subsidiary_of | 36 | 24 | 24 | 1,000 | [0,862; 1,000] | 0,667 | [0,503; 0,798] |
| associate_of | 11 | 14 | 10 | 0,714 | [0,454; 0,883] | 0,909 | [0,623; 0,984] |
| chairman_of | 18 | 19 | 17 | 0,895 | [0,686; 0,971] | 0,944 | [0,742; 0,990] |
| ceo_of | 18 | 16 | 16 | 1,000 | [0,806; 1,000] | 0,889 | [0,672; 0,969] |

| Mục | Báo cáo đo | Nhãn có giá trị | Trích có giá trị | Đúng (có giá trị) | P | R | Độ đúng thường | KTC 95% |
|---|---|---|---|---|---|---|---|---|
| audited_by | 18 | 18 | 18 | 17 | 0,944 | 0,944 | 0,944 | [0,742; 0,990] |
| headquartered_in | 18 | 18 | 16 | 16 | 1,000 | 0,889 | 0,889 | [0,672; 0,969] |
| listed_on | 18 | 9 | 7 | 6 | 0,857 | 0,667 | 0,833 | [0,608; 0,942] |

| Mục | n | Đúng | Độ đúng | KTC 95% |
|---|---|---|---|---|
| chairman | 18 | 15 | 0,833 | [0,608; 0,942] |
| ceo | 18 | 16 | 0,889 | [0,672; 0,969] |

### Số có trọng số theo ô (độ đúng mỗi báo cáo một giá trị)

Trọng số mỗi báo cáo = số mã của ô trong tổng thể năm đó / số báo cáo của ô trong mẫu năm đó.

| Ô (năm/ô) | N | n | Trọng số mỗi báo cáo |
|---|---|---|---|
| 2022/HNX/consolidated | 67 | 3 | 22,33 |
| 2022/HNX/other | 143 | 2 | 71,50 |
| 2022/HOSE/consolidated | 158 | 3 | 52,67 |
| 2022/HOSE/other | 80 | 1 | 80,00 |
| 2022/core | 112 | 3 | 37,33 |
| 2023/HNX/consolidated | 72 | 3 | 24,00 |
| 2023/HNX/other | 130 | 2 | 65,00 |
| 2023/HOSE/consolidated | 161 | 3 | 53,67 |
| 2023/HOSE/other | 69 | 1 | 69,00 |
| 2023/core | 106 | 3 | 35,33 |

| Mục | n | Có trọng số | Không trọng số |
|---|---|---|---|
| auditor | 24 | 0,978 | 0,958 |
| headquarters | 24 | 0,929 | 0,917 |
| exchange | 24 | 0,851 | 0,833 |
| chairman | 24 | 0,937 | 0,875 |
| ceo | 24 | 0,892 | 0,833 |

Độ đúng giá trị tỷ lệ sở hữu trên cặp đã khớp: 184/185 = 0,995 [0,970; 0,999]; pooled over all reports; the evaluator output has no per-subset breakdown.

## 3. Theo báo cáo và phép bỏ từng báo cáo một

### subsidiary_of

| Báo cáo | Năm | Ô | Nhãn | Trích | Đúng |
|---|---|---|---|---|---|
| ACG_2023 | 2023 | HOSE/consolidated | 3 | 3 | 3 |
| ALT_2022 | 2022 | HNX/consolidated | 3 | 3 | 3 |
| BCM_2022 | 2022 | core | 11 | 11 | 11 |
| BFC_2023 | 2023 | HOSE/consolidated | 5 | 5 | 5 |
| CTG_2022 | 2022 | core | 8 | 8 | 8 |
| CTI_2022 | 2022 | HOSE/consolidated | 6 | 6 | 6 |
| DC4_2022 | 2022 | HOSE/consolidated | 2 | 2 | 2 |
| DL1_2022 | 2022 | HNX/consolidated | 2 | 2 | 2 |
| GEX_2023 | 2023 | core | 50 | 51 | 50 |
| GSP_2023 | 2023 | HOSE/other | 0 | 0 | 0 |
| HGM_2023 | 2023 | HNX/other | 0 | 0 | 0 |
| HHP_2022 | 2022 | HOSE/consolidated | 1 | 1 | 1 |
| HNA_2022 | 2022 | HOSE/other | 0 | 0 | 0 |
| HVT_2022 | 2022 | HNX/other | 0 | 0 | 0 |
| IDV_2022 | 2022 | core | 3 | 3 | 3 |
| KST_2023 | 2023 | HNX/other | 0 | 0 | 0 |
| MVB_2023 | 2023 | HNX/consolidated | 8 | 0 | 0 |
| NHC_2022 | 2022 | HNX/consolidated | 1 | 0 | 0 |
| SAB_2023 | 2023 | core | 26 | 26 | 26 |
| SDC_2023 | 2023 | HNX/consolidated | 1 | 1 | 1 |
| TPP_2022 | 2022 | HNX/other | 0 | 0 | 0 |
| VC2_2023 | 2023 | HNX/consolidated | 3 | 0 | 0 |
| VRE_2023 | 2023 | core | 4 | 4 | 4 |
| VSI_2023 | 2023 | HOSE/consolidated | 1 | 1 | 1 |

- P khi bỏ một báo cáo: nhỏ nhất 0,990 (bỏ SAB_2023), lớn nhất 1,000 (bỏ GEX_2023)
- R khi bỏ một báo cáo: nhỏ nhất 0,864 (bỏ GEX_2023), lớn nhất 0,969 (bỏ MVB_2023)
- Mức toàn mẫu: A; mức đổi khi bỏ: GEX_2023, SAB_2023

### associate_of

| Báo cáo | Năm | Ô | Nhãn | Trích | Đúng |
|---|---|---|---|---|---|
| ACG_2023 | 2023 | HOSE/consolidated | 1 | 1 | 1 |
| ALT_2022 | 2022 | HNX/consolidated | 1 | 1 | 1 |
| BCM_2022 | 2022 | core | 14 | 14 | 14 |
| BFC_2023 | 2023 | HOSE/consolidated | 0 | 0 | 0 |
| CTG_2022 | 2022 | core | 1 | 1 | 1 |
| CTI_2022 | 2022 | HOSE/consolidated | 0 | 0 | 0 |
| DC4_2022 | 2022 | HOSE/consolidated | 0 | 1 | 0 |
| DL1_2022 | 2022 | HNX/consolidated | 2 | 5 | 2 |
| GEX_2023 | 2023 | core | 14 | 13 | 13 |
| GSP_2023 | 2023 | HOSE/other | 0 | 0 | 0 |
| HGM_2023 | 2023 | HNX/other | 1 | 1 | 1 |
| HHP_2022 | 2022 | HOSE/consolidated | 1 | 1 | 1 |
| HNA_2022 | 2022 | HOSE/other | 0 | 0 | 0 |
| HVT_2022 | 2022 | HNX/other | 0 | 0 | 0 |
| IDV_2022 | 2022 | core | 2 | 2 | 2 |
| KST_2023 | 2023 | HNX/other | 1 | 1 | 1 |
| MVB_2023 | 2023 | HNX/consolidated | 1 | 0 | 0 |
| NHC_2022 | 2022 | HNX/consolidated | 0 | 0 | 0 |
| SAB_2023 | 2023 | core | 18 | 18 | 18 |
| SDC_2023 | 2023 | HNX/consolidated | 0 | 0 | 0 |
| TPP_2022 | 2022 | HNX/other | 1 | 1 | 1 |
| VC2_2023 | 2023 | HNX/consolidated | 2 | 2 | 2 |
| VRE_2023 | 2023 | core | 0 | 0 | 0 |
| VSI_2023 | 2023 | HOSE/consolidated | 0 | 0 | 0 |

- P khi bỏ một báo cáo: nhỏ nhất 0,909 (bỏ SAB_2023), lớn nhất 0,982 (bỏ DL1_2022)
- R khi bỏ một báo cáo: nhỏ nhất 0,952 (bỏ SAB_2023), lớn nhất 0,983 (bỏ MVB_2023)
- Mức toàn mẫu: A; mức không đổi khi bỏ bất kỳ báo cáo nào

## 4. Báo cáo có lỗi theo quan hệ / mục

| Quan hệ / mục | Báo cáo có lỗi |
|---|---|
| associate_of | DC4_2022, DL1_2022, GEX_2023, MVB_2023 |
| auditor | VC2_2023 |
| ceo | CTG_2022, NHC_2022, VC2_2023, VRE_2023 |
| chairman | ALT_2022, DL1_2022, VC2_2023 |
| exchange | CTG_2022, DL1_2022, HNA_2022, VC2_2023 |
| headquarters | ACG_2023, VC2_2023 |
| holding | DC4_2022, DL1_2022, MVB_2023, NHC_2022, VC2_2023 |
| reporting_entity | BCM_2022, CTG_2022, HNA_2022, TPP_2022, VC2_2023 |
| subsidiary_of | GEX_2023, MVB_2023, NHC_2022, VC2_2023 |

Nội dung lỗi nằm trong JSON của bộ đánh giá.
