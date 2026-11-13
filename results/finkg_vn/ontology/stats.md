# Ontology FinKG-VN v1: số đo

Đặc tả: `configs/data/finkg_vn_ontology.yaml`. Số liệu sinh bằng `scripts/finkg_vn_ontology.py stats`.

## Nút theo họ

| Phạm vi | auditor | exchange | hnx_sector | listed | other_company | person | province | vnallshare_sector |
|---|---|---|---|---|---|---|---|---|
| ảnh chụp 2024 | 31 | 2 | 13 | 610 | 2.977 | 1.144 | 52 | 10 |
| ba năm, 2022 | 31 | 0 | 0 | 564 | 2.763 | 1.050 | 50 | 0 |
| ba năm, 2023 | 34 | 0 | 0 | 548 | 2.763 | 983 | 50 | 0 |
| ba năm, 2024 | 31 | 2 | 13 | 610 | 2.977 | 1.144 | 52 | 10 |

## Cạnh theo quan hệ

| Quan hệ | 2024 lưu | 2024 suy ra | ba năm 2022 | ba năm 2023 | ba năm 2024 |
|---|---|---|---|---|---|
| `associate_of` | 740 | 0 | 700 | 696 | 740 |
| `audited_by` | 590 | 0 | 527 | 519 | 590 |
| `ceo_of` | 556 | 0 | 511 | 479 | 556 |
| `chairman_of` | 596 | 0 | 549 | 510 | 596 |
| `controls` | 0 | 2.737 | 0 | 0 | 0 |
| `headquartered_in` | 577 | 0 | 533 | 509 | 577 |
| `in_group` | 0 | 2.457 | 0 | 0 | 0 |
| `in_sector` | 494 | 0 | 0 | 0 | 494 |
| `listed_on` | 604 | 0 | 0 | 0 | 604 |
| `subsidiary_of` | 2.715 | 0 | 2.441 | 2.480 | 2.715 |

## Phép kiểm dữ liệu K1–K14

| Phép | Quan hệ | Loại | Phạm vi | Năm | Đơn vị | Vi phạm | Tỉ lệ vi phạm |
|---|---|---|---|---|---|---|---|
| K1 | `*` | domain_range | 2024 | 2024 | 12.066 | 0 | 0,0000 |
| K1 | `*` | domain_range | 3y | 2022 | 5.261 | 0 | 0,0000 |
| K1 | `*` | domain_range | 3y | 2023 | 5.193 | 0 | 0,0000 |
| K1 | `*` | domain_range | 3y | 2024 | 6.872 | 0 | 0,0000 |
| K2 | `subsidiary_of` | asymmetric | 2024 | 2024 | 2.715 | 0 | 0,0000 |
| K2 | `subsidiary_of` | asymmetric | 3y | 2022 | 2.440 | 1 | 0,0004 |
| K2 | `subsidiary_of` | asymmetric | 3y | 2023 | 2.480 | 0 | 0,0000 |
| K2 | `subsidiary_of` | asymmetric | 3y | 2024 | 2.715 | 0 | 0,0000 |
| K3 | `subsidiary_of` | disjoint_with | 2024 | 2024 | 2.715 | 0 | 0,0000 |
| K3 | `subsidiary_of` | disjoint_with | 3y | 2022 | 2.441 | 0 | 0,0000 |
| K3 | `subsidiary_of` | disjoint_with | 3y | 2023 | 2.480 | 0 | 0,0000 |
| K3 | `subsidiary_of` | disjoint_with | 3y | 2024 | 2.715 | 0 | 0,0000 |
| K4 | `chairman_of` | inverse_functional_per_year | 2024 | 2024 | 581 | 15 | 0,0258 |
| K4 | `chairman_of` | inverse_functional_per_year | 3y | 2022 | 525 | 20 | 0,0381 |
| K4 | `chairman_of` | inverse_functional_per_year | 3y | 2023 | 502 | 8 | 0,0159 |
| K4 | `chairman_of` | inverse_functional_per_year | 3y | 2024 | 581 | 15 | 0,0258 |
| K5 | `ceo_of` | inverse_functional_per_year | 2024 | 2024 | 538 | 15 | 0,0279 |
| K5 | `ceo_of` | inverse_functional_per_year | 3y | 2022 | 499 | 10 | 0,0200 |
| K5 | `ceo_of` | inverse_functional_per_year | 3y | 2023 | 465 | 14 | 0,0301 |
| K5 | `ceo_of` | inverse_functional_per_year | 3y | 2024 | 538 | 15 | 0,0279 |
| K6 | `audited_by` | functional_per_year | 2024 | 2024 | 590 | 0 | 0,0000 |
| K6 | `audited_by` | functional_per_year | 3y | 2022 | 527 | 0 | 0,0000 |
| K6 | `audited_by` | functional_per_year | 3y | 2023 | 519 | 0 | 0,0000 |
| K6 | `audited_by` | functional_per_year | 3y | 2024 | 590 | 0 | 0,0000 |
| K7 | `headquartered_in` | functional_per_year | 2024 | 2024 | 577 | 0 | 0,0000 |
| K7 | `headquartered_in` | functional_per_year | 3y | 2022 | 533 | 0 | 0,0000 |
| K7 | `headquartered_in` | functional_per_year | 3y | 2023 | 509 | 0 | 0,0000 |
| K7 | `headquartered_in` | functional_per_year | 3y | 2024 | 577 | 0 | 0,0000 |
| K8 | `listed_on` | functional_per_year | 2024 | 2024 | 604 | 0 | 0,0000 |
| K9 | `in_sector` | functional_per_year | 2024 | 2024 | 494 | 0 | 0,0000 |
| K10 | `controls` | acyclic | 2024 | all | 2.711 | 0 | 0,0000 |
| K11 | `controls` | closed_under_rule | 2024 | all | 2.737 | 0 | 0,0000 |
| K12 | `headquartered_in` | stable_across_years | 3y | all | 558 | 9 | 0,0161 |
| K13 | `subsidiary_of` | attribute_below_50 | 2024 | 2024 | 2.533 | 252 | 0,0995 |
| K14 | `subsidiary_of` | attribute_below_50 | 2024 | 2024 | 2.192 | 18 | 0,0082 |

K1, 2024, 2024: tuân thủ 1,0000; quan hệ có vi phạm: không

K1, 3y, 2022: tuân thủ 1,0000; quan hệ có vi phạm: không

K1, 3y, 2023: tuân thủ 1,0000; quan hệ có vi phạm: không

K1, 3y, 2024: tuân thủ 1,0000; quan hệ có vi phạm: không

Ví dụ vi phạm của từng phép nằm trong `stats.json` (tối đa 10 mỗi phép).

## Câu hỏi năng lực

| Câu | Nguồn | Loại | Trả lời được | Quan hệ | Số đáp án | So chéo | Ví dụ |
|---|---|---|---|---|---|---|---|
| VQ01 | chapter3 | `1p` | dsl | subsidiary_of | 97 | match | org:akavault (Công ty TNHH Akavault); org:antoanthongtincyradar (Công ty Cổ phần An toàn Thông tin Cyradar); org:bandanfpt (Công ty Cổ phần bán dẫn FPT) |
| VQ02 | chapter3 | `1p` | dsl | associate_of | 19 | match | co:CHP (Công ty Cổ phần Thủy điện Miền Trung); co:GDW (Công ty cổ phần Cấp nước Gia Định); co:NBP (Công ty cổ phần Nhiệt điện Ninh Bình) |
| VQ03 | proposal | `1p` | dsl | chairman_of | 1 | match | person:VNM:nguyenhanhphuc (Nguyễn Hạnh Phúc) |
| VQ04 | chapter3 | `1p` | dsl | ceo_of | 1 | match | person:HPG:nguyenvietthang (Nguyễn Việt Thắng) |
| VQ05 | finkg_vn | `2i` | dsl | audited_by, headquartered_in | 1 | match | co:VCC (CTCP Vinaconex 25) |
| VQ06 | finkg_vn | `2i` | dsl | audited_by, in_sector | 9 | match | co:ACB (Ngân hàng Thương mại Cổ phần Á Châu); co:AGR (Công ty Cổ phần Chứng khoán Agribank); co:BID (Ngân hàng Thương mại Cổ phần Đầu tư và Phát triển Việt Nam) |
| VQ07 | finkg_vn | `2p` | dsl | audited_by, subsidiary_of | 1 | match | auditor:Deloitte Việt Nam (Deloitte Việt Nam) |
| VQ08 | proposal | `1p` | dsl | in_group | 70 | match | co:NET (Công ty Cổ Phần Bột Giặt NET); co:VCF (Công ty Cổ phần VINACAFÉ Biên Hòa); org:3fviet (Công ty Cổ phần 3F VIỆT) |
| VQ09 | proposal | `1p` | dsl | in_group | 1 | match | co:GEX (Công ty Cổ phần Tập đoàn GELEX) |
| VQ10 | proposal | `1p` | dsl | controls | 97 | match | co:PGC (Tổng Công ty Gas Petrolimex - Công ty Cổ phần); co:PIA (CTCP Tin học Viễn thông Petrolimex); co:PIT (Công ty Cổ phần Xuất nhập khẩu Petrolimex) |
| VQ11 | finkg_vn | `2in` | dsl | audited_by, headquartered_in | 5 | match | co:DNC (Công ty cổ phần Điện nước lắp máy Hải Phòng); co:DS3 (CÔNG TY CỔ PHẦN DS3); co:HLC (Công ty cổ phần Than Hà Lầm - Vinacomin) |
| VQ12 | finkg_vn | `pi` | dsl | audited_by, subsidiary_of | 0 | match | – |
| VQ13 | finkg_vn | `attribute` | attribute | – | – | – | – |
| VQ14 | finkg_vn | `attribute` | attribute | – | – | – | – |
| VQ15 | chapter3 | `1p` | none | major_shareholder_of | – | – | – |
| VQ16 | proposal | `1p` | none | borrows_from | – | – | – |
| VQ17 | proposal | `1p` | none | major_customer_of | – | – | – |
| VQ18 | proposal | `1p` | none | board_member_of | – | – | – |

Theo trả lời được: {'attribute': 2, 'dsl': 12, 'none': 4}. Theo nguồn: {'chapter3': 4, 'finkg_vn': 7, 'proposal': 7}. Câu `dsl` có ít nhất một đáp án: 11/12 (không đáp án: VQ12).
