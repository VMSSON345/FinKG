FinKG-VN v1, lớp mở rộng, mẫu 24 báo cáo FY2024, trình trích 0691486, nhãn b38d941, bộ chấm sau khi sửa dấu gạch (D93 (cm)) | sha256 JSON đánh giá: bb59e4df3da61c482741596b6669c359844dcba9c32713deaf35134dcfe58a82 | số báo cáo: 24

# Tóm tắt phép đo một lần

- Ngưỡng đạt: 0,90 (cả độ chính xác và độ phủ với quan hệ gộp; độ đúng với mục theo báo cáo)
- Ghi chú: thành viên HĐQT (board member) không được báo cáo, vì nhãn của mẫu này chỉ có chủ tịch.

## 1. Quan hệ gộp

| Quan hệ | Nhãn | Dự đoán | TP | P | KTC 95% của P | R | KTC 95% của R | Kết luận |
|---|---|---|---|---|---|---|---|---|
| subsidiary_of | 113 | 108 | 106 | 0,981 | [0,935; 0,995] | 0,938 | [0,878; 0,970] | đạt |
| associate_of | 42 | 43 | 42 | 0,977 | [0,879; 0,996] | 1,000 | [0,916; 1,000] | đạt |
| chairman | 24 | 24 | 24 | 1,000 | [0,862; 1,000] | 1,000 | [0,862; 1,000] | đạt |
| ceo | 24 | 22 | 20 | 0,909 | [0,722; 0,975] | 0,833 | [0,641; 0,933] | trượt |
| holding (phụ) | 155 | 151 | 148 | 0,980 | [0,943; 0,993] | 0,955 | [0,910; 0,978] | — |
| ownership_pct_value (phụ) | 149 | 149 | 149 | 1,000 | [0,975; 1,000] | 1,000 | [0,975; 1,000] | — |

## 2. Mục theo báo cáo

| Mục | n | Đúng | Độ đúng | KTC 95% | Số lỗi cho phép ở n này | Bỏ qua (nhãn trống) | Kết luận |
|---|---|---|---|---|---|---|---|
| auditor | 24 | 22 | 0,917 | [0,742; 0,977] | 2 | 0 | đạt |
| headquarters | 24 | 22 | 0,917 | [0,742; 0,977] | 2 | 0 | đạt |
| exchange | 24 | 18 | 0,750 | [0,551; 0,880] | 2 | 0 | trượt |

## 3. Độ đúng theo báo cáo của chủ tịch và tổng giám đốc

| Mục | n | Đúng | Độ đúng | KTC 95% |
|---|---|---|---|---|
| chairman | 24 | 24 | 1,000 | [0,862; 1,000] |
| ceo | 24 | 20 | 0,833 | [0,641; 0,933] |

## 4. Theo tầng

Độ đúng có trọng số theo quy mô tổng thể: tổng của (N_s / N) × (đúng_s / n_s).

| Mục | HOSE/consolidated | HOSE/other | HNX/consolidated | HNX/other | Có trọng số | Chuẩn hóa lại |
|---|---|---|---|---|---|---|
| auditor | 8/9 (N=167) | 4/4 (N=93) | 7/7 (N=59) | 3/4 (N=167) | 0,876 | không |
| headquarters | 8/9 (N=167) | 4/4 (N=93) | 7/7 (N=59) | 3/4 (N=167) | 0,876 | không |
| exchange | 6/9 (N=167) | 3/4 (N=93) | 5/7 (N=59) | 4/4 (N=167) | 0,803 | không |
| chairman | 9/9 (N=167) | 4/4 (N=93) | 7/7 (N=59) | 4/4 (N=167) | 1,000 | không |
| ceo | 9/9 (N=167) | 3/4 (N=93) | 5/7 (N=59) | 3/4 (N=167) | 0,832 | không |

Quan hệ gộp theo tầng (không đặt trọng số):

| Quan hệ | Tầng | Nhãn | Dự đoán | TP | P | R |
|---|---|---|---|---|---|---|
| subsidiary_of | HOSE/consolidated | 59 | 58 | 57 | 0,983 | 0,966 |
| subsidiary_of | HOSE/other | 0 | 0 | 0 | n/a | n/a |
| subsidiary_of | HNX/consolidated | 54 | 50 | 49 | 0,980 | 0,907 |
| subsidiary_of | HNX/other | 0 | 0 | 0 | n/a | n/a |
| associate_of | HOSE/consolidated | 31 | 32 | 31 | 0,969 | 1,000 |
| associate_of | HOSE/other | 2 | 2 | 2 | 1,000 | 1,000 |
| associate_of | HNX/consolidated | 8 | 8 | 8 | 1,000 | 1,000 |
| associate_of | HNX/other | 1 | 1 | 1 | 1,000 | 1,000 |

## 5. Mức tập trung và độ nhạy khi bỏ từng báo cáo

### subsidiary_of

| Mã | Nhãn | Dự đoán | TP |
|---|---|---|---|
| ADC | 0 | 0 | 0 |
| ASP | 7 | 7 | 7 |
| ATS | 0 | 0 | 0 |
| CDC | 7 | 7 | 7 |
| DHP | 0 | 0 | 0 |
| DMC | 0 | 0 | 0 |
| DNP | 29 | 29 | 29 |
| HDA | 4 | 0 | 0 |
| HRC | 0 | 0 | 0 |
| HTG | 5 | 5 | 5 |
| HTN | 1 | 0 | 0 |
| HVN | 17 | 17 | 17 |
| KSV | 7 | 7 | 7 |
| PET | 14 | 14 | 14 |
| S99 | 10 | 10 | 9 |
| SAM | 6 | 7 | 6 |
| SHP | 0 | 0 | 0 |
| SJ1 | 2 | 2 | 2 |
| SJD | 1 | 1 | 1 |
| STK | 1 | 0 | 0 |
| SZL | 0 | 0 | 0 |
| THB | 1 | 1 | 1 |
| TTT | 1 | 1 | 1 |
| V21 | 0 | 0 | 0 |

- P khi bỏ một báo cáo: nhỏ nhất 0,975 (bỏ DNP), lớn nhất 0,990 (bỏ SAM)
- R khi bỏ một báo cáo: nhỏ nhất 0,917 (bỏ DNP), lớn nhất 0,972 (bỏ HDA)
- Kết luận đạt/trượt (toàn mẫu: đạt) không đổi khi bỏ bất kỳ báo cáo nào

### associate_of

| Mã | Nhãn | Dự đoán | TP |
|---|---|---|---|
| ADC | 0 | 0 | 0 |
| ASP | 10 | 11 | 10 |
| ATS | 0 | 0 | 0 |
| CDC | 3 | 3 | 3 |
| DHP | 1 | 1 | 1 |
| DMC | 0 | 0 | 0 |
| DNP | 5 | 5 | 5 |
| HDA | 0 | 0 | 0 |
| HRC | 0 | 0 | 0 |
| HTG | 2 | 2 | 2 |
| HTN | 0 | 0 | 0 |
| HVN | 8 | 8 | 8 |
| KSV | 2 | 2 | 2 |
| PET | 4 | 4 | 4 |
| S99 | 1 | 1 | 1 |
| SAM | 4 | 4 | 4 |
| SHP | 0 | 0 | 0 |
| SJ1 | 0 | 0 | 0 |
| SJD | 0 | 0 | 0 |
| STK | 0 | 0 | 0 |
| SZL | 2 | 2 | 2 |
| THB | 0 | 0 | 0 |
| TTT | 0 | 0 | 0 |
| V21 | 0 | 0 | 0 |

- P khi bỏ một báo cáo: nhỏ nhất 0,971 (bỏ HVN), lớn nhất 1,000 (bỏ ASP)
- R khi bỏ một báo cáo: nhỏ nhất 1,000 (bỏ ADC), lớn nhất 1,000 (bỏ ADC)
- Kết luận đạt/trượt (toàn mẫu: đạt) không đổi khi bỏ bất kỳ báo cáo nào

## 6. reporting_entity (phụ)

17/24 = 0,708 [0,508; 0,851], bỏ qua 0

## 7. Báo cáo có lỗi theo quan hệ / mục

| Quan hệ / mục | Mã có lỗi |
|---|---|
| associate_of | ASP |
| auditor | HTN, V21 |
| ceo | ADC, HRC, SJ1, TTT |
| exchange | HDA, HRC, HTG, HVN, S99, SAM |
| headquarters | ADC, SJD |
| holding | ASP, HDA, HTN, S99, SAM, STK |
| reporting_entity | ADC, DMC, HRC, HTG, HVN, PET, SAM |
| subsidiary_of | HDA, HTN, S99, SAM, STK |

Nội dung lỗi nằm trong JSON của bộ đánh giá.
