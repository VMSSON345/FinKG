| Quan hệ | Cạnh | train / valid / test (v1) | Miền xác định (họ, tỉ lệ ≥ 1%) | Miền giá trị (họ, tỉ lệ ≥ 1%) | Đầu / đuôi khác nhau |
|---|---|---|---|---|---|
| `acquires` | 541 | 495 / 23 / 23 | filer 0,96; company 0,04 | company 0,72; goods 0,20; filer 0,05; place 0,02 | 282 / 503 |
| `announces` | 1.294 | 1.162 / 57 / 75 | filer 0,88; authority 0,08; company 0,03; place 0,01 | event 0,72; goods 0,17; company 0,07; market 0,02 | 483 / 735 |
| `causes_shortage_of` | 153 | 140 / 7 / 6 | filer 0,44; event 0,39; goods 0,07; authority 0,04; company 0,04; place 0,03 | goods 0,95; event 0,05 | 104 / 111 |
| `competes_with` | 2.612 | 2.353 / 123 / 136 | filer 0,98; goods 0,01 | company 0,69; filer 0,21; goods 0,08 | 377 / 1.396 |
| `depends_on` | 16.998 | 15.322 / 830 / 846 | filer 0,97; company 0,01 | goods 0,56; company 0,21; authority 0,07; place 0,07; market 0,03; sector 0,03; filer 0,02; event 0,02 | 804 / 6.387 |
| `has_stake_in` | 4.000 | 3.598 / 198 / 204 | filer 0,93; company 0,06 | company 0,64; goods 0,21; filer 0,06; place 0,05; sector 0,02; authority 0,01 | 666 / 3.010 |
| `impacted_by` | 8.524 | 7.684 / 436 / 404 | filer 0,99 | event 0,86; goods 0,06; place 0,02; company 0,02; market 0,01; sector 0,01; authority 0,01 | 572 / 1.583 |
| `impacts` | 577 | 525 / 25 / 27 | filer 0,72; authority 0,15; event 0,05; goods 0,03; place 0,03 | event 0,35; goods 0,24; sector 0,12; place 0,09; company 0,07; filer 0,06; market 0,05; authority 0,02 | 311 / 464 |
| `in_gics_sector` | 528 | – (bộ phụ) | filer 1,00 | gics_sector 1,00 | 528 / 11 |
| `in_gics_sub_industry` | 528 | – (bộ phụ) | filer 1,00 | gics_sub_industry 1,00 | 528 / 129 |
| `invests_in` | 2.365 | 2.144 / 114 / 107 | filer 0,98; company 0,01 | goods 0,46; company 0,31; place 0,10; sector 0,06; filer 0,03; market 0,01; event 0,01 | 469 / 1.632 |
| `involved_in` | 1.021 | 939 / 46 / 36 | filer 0,89; company 0,07; authority 0,02; place 0,01 | company 0,46; event 0,41; filer 0,07; goods 0,03; authority 0,02 | 436 / 766 |
| `listed_on` | 528 | – (bộ phụ) | filer 1,00 | exchange 1,00 | 528 / 3 |
| `member_of` | 1.138 | 1.032 / 53 / 53 | filer 0,94; company 0,05 | market 0,81; company 0,09; authority 0,09 | 545 / 213 |
| `operates_in` | 22.597 | 20.343 / 1.112 / 1.142 | filer 0,93; company 0,06 | place 0,87; sector 0,06; goods 0,05 | 1.285 / 3.399 |
| `partners_with` | 5.248 | 4.742 / 280 / 226 | filer 0,97; company 0,03 | company 0,75; filer 0,13; authority 0,07; goods 0,03 | 627 / 2.656 |
| `produces` | 7.630 | 6.901 / 357 / 372 | filer 0,90; company 0,08 | goods 0,96; company 0,02 | 923 / 3.539 |
| `regulates` | 1.750 | 1.567 / 87 / 96 | authority 1,00 | filer 0,53; company 0,21; goods 0,16; authority 0,03; event 0,02; market 0,02; place 0,02; sector 0,01 | 373 / 870 |
| `sub_industry_of` | 129 | – (bộ phụ) | gics_sub_industry 1,00 | gics_sector 1,00 | 129 / 11 |
| `subject_to` | 4.725 | 4.255 / 229 / 241 | filer 0,95; company 0,04 | authority 0,70; company 0,08; place 0,08; event 0,07; market 0,04; goods 0,01 | 651 / 1.129 |
| `supplies` | 3.766 | 3.406 / 182 / 178 | filer 0,86; company 0,11; goods 0,01 | goods 0,59; company 0,30; filer 0,05; authority 0,03; place 0,02 | 806 / 2.346 |

Nút theo họ: goods 5.186, company 4.179, place 2.105, event 1.162, authority 625, filer 556, sector 437, market 276, gics_sub_industry 129, gics_sector 11, exchange 3

## Đối chiếu với đặc tả `configs/data/finreflectkg_sub_ontology.yaml` (mô tả, không cổng)

| Quan hệ | Cạnh | Miền xác định dự định | Đầu tuân thủ | Miền giá trị dự định | Đuôi tuân thủ | Cả hai |
|---|---|---|---|---|---|---|
| `acquires` | 541 | org | 1,00 | org, goods | 0,97 | 0,97 |
| `announces` | 1.294 | agent | 0,98 | event, goods | 0,89 | 0,88 |
| `causes_shortage_of` | 153 | * | mở | goods | 0,95 | 0,95 |
| `competes_with` | 2.612 | org | 0,99 | org | 0,90 | 0,90 |
| `depends_on` | 16.998 | org | 0,98 | org, goods, authority | 0,86 | 0,85 |
| `has_stake_in` | 4.000 | org | 0,99 | org | 0,69 | 0,69 |
| `impacted_by` | 8.524 | * | mở | * | mở | mở |
| `impacts` | 577 | * | mở | * | mở | mở |
| `invests_in` | 2.365 | org | 0,99 | org, goods, place | 0,90 | 0,90 |
| `involved_in` | 1.021 | agent | 0,98 | event | 0,41 | 0,40 |
| `member_of` | 1.138 | org | 1,00 | market, org, authority | 1,00 | 0,99 |
| `operates_in` | 22.597 | org | 0,99 | place, market, sector | 0,94 | 0,93 |
| `partners_with` | 5.248 | org | 0,99 | agent | 0,95 | 0,95 |
| `produces` | 7.630 | org | 0,98 | goods | 0,96 | 0,95 |
| `regulates` | 1.750 | authority | 1,00 | * | mở | 1,00 |
| `subject_to` | 4.725 | org | 0,99 | authority | 0,70 | 0,70 |
| `supplies` | 3.766 | org | 0,97 | org, goods | 0,94 | 0,92 |
| `in_gics_sector` | 528 | filer | 1,00 | gics_sector | 1,00 | 1,00 |
| `in_gics_sub_industry` | 528 | filer | 1,00 | gics_sub_industry | 1,00 | 1,00 |
| `sub_industry_of` | 129 | gics_sub_industry | 1,00 | gics_sector | 1,00 | 1,00 |
| `listed_on` | 528 | filer | 1,00 | exchange | 1,00 | 1,00 |

| Quan hệ đối xứng về nghĩa | Cặp | Có cạnh ngược | Cặp nộp–nộp | Có cạnh ngược (nộp–nộp) |
|---|---|---|---|---|
| `competes_with` | 2.612 | 0,04 | 552 | 0,18 |
| `partners_with` | 5.248 | 0,02 | 646 | 0,09 |

| Quan hệ hàm | Đầu | Đầu có đúng một đuôi |
|---|---|---|
| `in_gics_sector` | 528 | 1,00 |
| `in_gics_sub_industry` | 528 | 1,00 |
| `sub_industry_of` | 129 | 1,00 |
| `listed_on` | 528 | 1,00 |

| Câu hỏi năng lực | Nguồn | Loại | Quan hệ | Trả lời được ở | Thiếu |
|---|---|---|---|---|---|
| CQ01 | system | `1p` | competes_with | v1 | – |
| CQ02 | system | `2p` | competes_with, supplies | v1 | – |
| CQ03 | system | `2i` | depends_on, operates_in | v1 | – |
| CQ04 | system | `2i` | impacted_by, regulates | v1 | – |
| CQ05 | system | `2in` | impacted_by, operates_in | v1 | – |
| CQ06 | system | `2p` | has_stake_in, produces | v1 | – |
| CQ07 | v1_struct | `2i` | competes_with, in_gics_sub_industry | v1_struct | – |
| CQ08 | v1_struct | `2i` | in_gics_sector, listed_on | v1_struct | – |
| CQ09 | chapter3 | `1p` | has_subsidiary | candidates_only | has_subsidiary |
| CQ10 | chapter3 | `1p` | major_shareholder_of | none | major_shareholder_of |
| CQ11 | chapter3 | `pin` | has_subsidiary, in_gics_sub_industry, supplies | candidates_only | has_subsidiary |
| CQ12 | chapter3 | `1p` | ceo_of | none | ceo_of |
| CQ13 | chapter3 | `1p` | affiliate_of | none | affiliate_of |
| CQ14 | chapter3 | `1p` | supplies | v1 | – |
| CQ15 | chapter3 | `2p` | exposed_to_risk, has_subsidiary | none | exposed_to_risk, has_subsidiary |

Phủ: v1 7, v1_struct 2, candidates_only 2, none 4

## Khớp với Bảng 3.2 (Chương 3), theo định nghĩa

| Quan hệ | Tầng | Tên ở Chương 3 | Mức khớp | Cạnh v1 | Cạnh | Ghi chú |
|---|---|---|---|---|---|---|
| `operates_in` | v1 | operates_in | full | 22.597 | 22.597 | – |
| `produces` | v1 | produces | full | 7.630 | 7.630 | – |
| `partners_with` | v1 | partner_of | full | 5.248 | 5.248 | – |
| `has_stake_in` | v1 | has_stake_in | full | 4.000 | 4.000 | Chương 3 kèm tỷ lệ nếu có; KG không có tỷ lệ; dữ liệu chỉ 0,69 cạnh có đuôi thuộc miền dự định (3.4) |
| `competes_with` | v1 | competitor_of | full | 2.612 | 2.612 | – |
| `invests_in` | v1 | invests_in | full | 2.365 | 2.365 | nhóm Đầu tư của Bảng 3.2 (người dùng quyết thêm 2026-11-06); không hàm ý sở hữu; H3 dùng quan hệ này |
| `involved_in` | v1 | involved_in | full | 1.021 | 1.021 | khớp theo định nghĩa (Company → Event); dữ liệu chỉ 0,41 đuôi là sự kiện, 0,46 là công ty (3.4) |
| `acquires` | v1 | acquired | full | 541 | 541 | – |
| `depends_on` | v1 | supplier_of⁻¹, customer_of⁻¹ | partial | 16.998 | 16.998 | chỉ khi đuôi là công ty (nhà cung cấp hoặc khách hàng lớn, D19); đầu vào, công nghệ, hạ tầng không có |
| `subject_to` | v1 | regulated_by | partial | 4.725 | 4.725 | chỉ khi đuôi là cơ quan; luật, quy định, thuế không có |
| `supplies` | v1 | supplier_of, customer_of⁻¹ | partial | 3.766 | 3.766 | chỉ khi đuôi là công ty; đuôi là sản phẩm (D30) không có |
| `regulates` | v1 | regulated_by⁻¹ | partial | 1.750 | 1.750 | chỉ khi đuôi là công ty (Bảng 3.2: Company → RegulatoryBody) |
| `member_of` | v1 | listed_on | partial | 1.138 | 1.138 | chỉ khi đuôi là sàn; chỉ số, hiệp hội, tập đoàn không có |
| `impacted_by` | v1 | – | none | 8.524 | 8.524 | gần exposed_to_risk nhưng khác nghĩa (đuôi chủ yếu là sự kiện; RiskFactor bỏ ở D8), không tính |
| `announces` | v1 | – | none | 1.294 | 1.294 | – |
| `impacts` | v1 | – | none | 577 | 577 | – |
| `causes_shortage_of` | v1 | – | none | 153 | 153 | – |
| `in_gics_sector` | v1_struct | in_sector | full | 0 | 528 | Chương 3 dùng một quan hệ in_sector cho mọi cấp |
| `in_gics_sub_industry` | v1_struct | in_sector | full | 0 | 528 | Chương 3 dùng một quan hệ in_sector cho mọi cấp |
| `listed_on` | v1_struct | listed_on | full | 0 | 528 | – |
| `sub_industry_of` | v1_struct | sub_sector_of | full | 0 | 129 | – |
| `has_subsidiary` | candidates | has_subsidiary | full | 0 | 0 | chỉ ứng viên, không trong tập cạnh |

Cạnh v1 (84.939) theo mức khớp: full 46.014 (0,54), partial 28.377 (0,33), none 10.548 (0,12)
