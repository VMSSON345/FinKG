# D91 report — commit `9b39bf0-dirty`

Câu hỏi `data/finlogicqa/en_v1/questions_d91_test.jsonl` (156); 13 loại. Mọi dòng chấm với đáp án chuẩn mức M2 (dòng `@goldG`: đáp án chuẩn mức G, số kèm). Macro theo loại; KTC 95% bootstrap phân tầng theo loại (10.000, seed 20261103, mỗi KTC và mỗi phép so cặp dùng một bộ sinh số mới). Chú thích: phần tăng do đồ thị gộp không phải cải thiện của bộ phân tích.

Thiết lập: `NEW` = M2, hai luật, sửa chiều bật; `GPLUS` = M2, hai luật, sửa chiều tắt; `ORIG3` = G, ba luật, sửa chiều tắt; `ORIG2` = G, hai luật, sửa chiều tắt; `M1FIX` = M1, hai luật, sửa chiều bật; `H3FIX` = M2, ba luật, sửa chiều bật. `em_merged` của mỗi dòng tính theo tiên đề của mức đồ thị của chính dòng đó: ở dòng mức G (`frozen_asis_s0`, `frozen_orig2_s0`) nó bằng khớp chặt, ở `new_M1_s0` theo định nghĩa mức M1 (so với `new_s0` chỉ có `f1_tier1`, `exec` so sánh được); số khớp chính xác gộp của bản đóng băng lấy ở dòng `frozen_gplus_s*`.

**Cảnh báo (dòng/so sánh bị bỏ hoặc thiếu):**

- row new_s1: missing results\finlogicqa\d91\run\pred_new_s1.jsonl
- row new_s2: missing results\finlogicqa\d91\run\pred_new_s2.jsonl
- row frozen_gplus_s1: missing results\finlogicqa\d91\run\pred_frozen_s1.jsonl
- row frozen_gplus_s2: missing results\finlogicqa\d91\run\pred_frozen_s2.jsonl
- comparison Q1_s1: row missing (new_s1)
- comparison Q1_s2: row missing (new_s2)
- comparison Q2_s1: row missing (new_s1)
- comparison Q2_s2: row missing (new_s2)
- comparison S_tpl_Q1: row missing (tpl_new_s0)

## Tầng ký hiệu

| dòng | n | valid | em_strict | em_merged | exec | p | r | f1_tier1 | hard_recall | rỗng | số lần đảo | câu bị đảo |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| new_s0 | 156 | 0.994 [0.981; 1.000] | 0.705 [0.635; 0.776] | 0.846 [0.788; 0.897] | 0.872 [0.821; 0.923] | 0.837 [0.783; 0.890] | 0.702 [0.652; 0.751] | 0.743 [0.692; 0.794] | 0.014 [0.000; 0.031] | 17 | 3 | 3 |
| new_s0@goldG | 156 | 0.994 [0.981; 1.000] | 0.705 [0.635; 0.776] | 0.846 [0.788; 0.897] | 0.872 [0.821; 0.923] | 0.763 [0.705; 0.822] | 0.691 [0.642; 0.741] | 0.690 [0.637; 0.744] | 0.028 [0.010; 0.051] | 17 | 3 | 3 |
| frozen_gplus_s0 | 156 | 0.987 [0.968; 1.000] | 0.712 [0.647; 0.782] | 0.853 [0.795; 0.904] | 0.872 [0.821; 0.923] | 0.837 [0.783; 0.890] | 0.695 [0.645; 0.745] | 0.737 [0.685; 0.789] | 0.014 [0.000; 0.031] | 18 | 0 | 0 |
| frozen_gplus_s0@goldG | 156 | 0.987 [0.968; 1.000] | 0.712 [0.647; 0.782] | 0.853 [0.795; 0.904] | 0.872 [0.821; 0.923] | 0.763 [0.703; 0.822] | 0.684 [0.635; 0.735] | 0.684 [0.630; 0.739] | 0.028 [0.010; 0.051] | 18 | 0 | 0 |
| frozen_asis_s0 | 156 | 0.987 [0.968; 1.000] | 0.712 [0.647; 0.782] | 0.712 [0.647; 0.782] | 0.731 [0.667; 0.795] | 0.739 [0.676; 0.804] | 0.554 [0.496; 0.613] | 0.597 [0.536; 0.658] | 0.020 [0.003; 0.041] | 32 | 0 | 0 |
| frozen_asis_s0@goldG | 156 | 0.987 [0.968; 1.000] | 0.712 [0.647; 0.782] | 0.712 [0.647; 0.782] | 0.731 [0.667; 0.795] | 0.708 [0.644; 0.773] | 0.584 [0.527; 0.644] | 0.613 [0.553; 0.676] | 0.021 [0.004; 0.042] | 32 | 0 | 0 |
| frozen_orig2_s0 | 156 | 0.987 [0.968; 1.000] | 0.712 [0.647; 0.782] | 0.712 [0.647; 0.782] | 0.731 [0.667; 0.795] | 0.747 [0.683; 0.811] | 0.554 [0.496; 0.613] | 0.600 [0.539; 0.662] | 0.014 [0.000; 0.031] | 32 | 0 | 0 |
| new_noB_s0 | 156 | 0.994 [0.981; 1.000] | 0.705 [0.635; 0.776] | 0.846 [0.788; 0.897] | 0.872 [0.821; 0.923] | 0.837 [0.783; 0.890] | 0.702 [0.652; 0.751] | 0.743 [0.692; 0.794] | 0.014 [0.000; 0.031] | 17 | 0 | 0 |
| frozen_plusB_s0 | 156 | 0.987 [0.968; 1.000] | 0.712 [0.647; 0.782] | 0.853 [0.795; 0.904] | 0.872 [0.821; 0.923] | 0.837 [0.783; 0.890] | 0.698 [0.648; 0.747] | 0.741 [0.689; 0.792] | 0.014 [0.000; 0.031] | 18 | 4 | 4 |
| new_H3_s0 | 156 | 0.994 [0.981; 1.000] | 0.705 [0.635; 0.776] | 0.846 [0.788; 0.897] | 0.872 [0.821; 0.923] | 0.828 [0.774; 0.881] | 0.702 [0.653; 0.751] | 0.739 [0.689; 0.791] | 0.020 [0.003; 0.041] | 17 | 3 | 3 |
| new_M1_s0 | 156 | 0.994 [0.981; 1.000] | 0.705 [0.635; 0.776] | 0.782 [0.718; 0.846] | 0.808 [0.750; 0.865] | 0.791 [0.731; 0.849] | 0.658 [0.605; 0.712] | 0.695 [0.639; 0.751] | 0.014 [0.000; 0.031] | 20 | 13 | 11 |
| kbb (kiểu KB-BINDER(6)-R) | 156 | 0.821 [0.763; 0.878] | 0.679 [0.609; 0.744] | 0.731 [0.667; 0.795] | 0.731 [0.667; 0.795] | 0.741 [0.679; 0.801] | 0.635 [0.581; 0.686] | 0.670 [0.614; 0.724] | 0.016 [0.002; 0.034] | 28 | 0 | 0 |
| kbb@goldG (kiểu KB-BINDER(6)-R) | 156 | 0.821 [0.763; 0.878] | 0.679 [0.609; 0.744] | 0.731 [0.667; 0.795] | 0.731 [0.667; 0.795] | 0.678 [0.614; 0.741] | 0.626 [0.572; 0.678] | 0.625 [0.567; 0.681] | 0.019 [0.004; 0.037] | 28 | 0 | 0 |
| oracle | 156 | 1.000 [1.000; 1.000] | 0.968 [0.936; 0.994] | 0.968 [0.936; 0.994] | 0.968 [0.936; 0.994] | 0.894 [0.849; 0.936] | 0.757 [0.717; 0.796] | 0.806 [0.765; 0.846] | 0.010 [0.000; 0.026] | 15 | 0 | 0 |
| oracle@goldG | 156 | 1.000 [1.000; 1.000] | 0.968 [0.936; 0.994] | 0.968 [0.936; 0.994] | 0.968 [0.936; 0.994] | 0.819 [0.768; 0.868] | 0.747 [0.705; 0.787] | 0.753 [0.708; 0.797] | 0.024 [0.007; 0.046] | 15 | 0 | 0 |
| new_fast | 156 | 0.955 [0.923; 0.981] | 0.635 [0.564; 0.705] | 0.699 [0.628; 0.769] | 0.731 [0.667; 0.795] | 0.687 [0.619; 0.753] | 0.586 [0.526; 0.644] | 0.616 [0.554; 0.678] | 0.010 [0.000; 0.026] | 29 | 19 | 15 |
| new_s0_H | 156 | 0.994 [0.981; 1.000] | 0.705 [0.635; 0.776] | 0.846 [0.788; 0.897] | 0.872 [0.821; 0.923] | 0.837 [0.783; 0.890] | 0.702 [0.652; 0.751] | 0.743 [0.692; 0.794] | 0.014 [0.000; 0.031] | 17 | 3 | 3 |

## Hai tầng (tầng dự đoán B2, k = 10)

| dòng | tệp, run | f1_two_tier | hard_recall_two_tier | hits1 | thiếu dòng tầng 2 |
|---|---|---|---|---|---|
| new_s0 | tier2_b2.jsonl, new_s0 | 0.596 [0.556; 0.636] | 0.193 [0.146; 0.241] | 0.853 [0.801; 0.904] | 0 |
| new_s0@goldG | tier2_b2.jsonl, new_s0 | 0.549 [0.509; 0.590] | 0.207 [0.158; 0.257] | 0.833 [0.776; 0.891] | 0 |
| frozen_gplus_s0 | tier2_b2.jsonl, frozen_s0 | 0.590 [0.549; 0.632] | 0.186 [0.140; 0.234] | 0.853 [0.795; 0.904] | 0 |
| frozen_gplus_s0@goldG | tier2_b2.jsonl, frozen_s0 | 0.544 [0.502; 0.585] | 0.201 [0.151; 0.251] | 0.833 [0.776; 0.891] | 0 |
| frozen_asis_s0 | tier2_b2.jsonl, frozen_s0 | 0.503 [0.458; 0.547] | 0.192 [0.144; 0.241] | 0.795 [0.731; 0.853] | 0 |
| frozen_asis_s0@goldG | tier2_b2.jsonl, frozen_s0 | 0.503 [0.457; 0.548] | 0.196 [0.147; 0.247] | 0.769 [0.705; 0.833] | 0 |
| oracle | tier2_b2.jsonl, oracle | 0.645 [0.611; 0.678] | 0.223 [0.177; 0.271] | 0.904 [0.859; 0.942] | 0 |
| oracle@goldG | tier2_b2.jsonl, oracle | 0.597 [0.563; 0.633] | 0.238 [0.190; 0.288] | 0.897 [0.853; 0.942] | 0 |
| new_fast | tier2_b2.jsonl, new_fast | 0.522 [0.473; 0.569] | 0.155 [0.111; 0.199] | 0.724 [0.654; 0.788] | 0 |
| new_s0_H | tier2_b2h.jsonl, new_s0 | 0.592 [0.551; 0.634] | 0.187 [0.141; 0.235] | 0.846 [0.788; 0.897] | 0 |

## Thời gian và nối thực thể

| dòng | giây/câu (bộ phân tích) | giây/câu (tầng dự đoán) | entity_acc |
|---|---|---|---|
| new_s0 | 15.846 | 0.069 | 0.973 |
| new_s0@goldG | 15.846 | 0.069 | 0.973 |
| frozen_gplus_s0 | 15.865 | 0.055 | 0.978 |
| frozen_gplus_s0@goldG | 15.865 | 0.055 | 0.978 |
| frozen_asis_s0 | 15.865 | 0.055 | 0.978 |
| frozen_asis_s0@goldG | 15.865 | 0.055 | 0.978 |
| frozen_orig2_s0 | 15.865 | – | 0.978 |
| new_noB_s0 | 15.846 | – | 0.973 |
| frozen_plusB_s0 | 15.865 | – | 0.978 |
| new_H3_s0 | 15.846 | – | 0.973 |
| new_M1_s0 | 15.846 | – | 0.973 |
| kbb | 5.656 | – | 0.991 |
| kbb@goldG | 5.656 | – | 0.991 |
| oracle | – | 0.072 | 0.983 |
| oracle@goldG | – | 0.072 | 0.983 |
| new_fast | 0.946 | 0.057 | 0.974 |
| new_s0_H | 15.846 | 0.375 | 0.973 |

## So cặp (bootstrap ghép cặp phân tầng)

| nhóm | so sánh | chỉ số | ước lượng | KTC 95% | n | đọc |
|---|---|---|---|---|---|---|
| Q1 | new_s0 − frozen_gplus_s0 | em_merged | -0.006 | [-0.019; +0.000] | 156 | không đủ cỡ mẫu để kết luận (ổn định theo hạt giống: None) |
| Q2 | new_s0 − kbb | f1_tier1 | +0.073 | [+0.024; +0.125] | 156 | dương (ổn định theo hạt giống: None) |
| Q3 | frozen_gplus_s0 − frozen_asis_s0 | f1_tier1 | +0.140 | [+0.099; +0.184] | 156 | dương |
| Q3 | frozen_gplus_s0 − frozen_asis_s0@goldG | f1_tier1 | +0.124 | [+0.083; +0.167] | 156 | dương |
| Q3 (mô tả) | frozen_gplus_s0 − frozen_orig2_s0 | f1_tier1 | +0.137 | [+0.095; +0.181] | 156 | dương |
| Q3 (mô tả) | frozen_orig2_s0 − frozen_asis_s0 | f1_tier1 | +0.003 | [+0.000; +0.007] | 156 | dương |
| phụ | new_s0 − frozen_gplus_s0 | exec | +0.000 | [+0.000; +0.000] | 156 | không đủ cỡ mẫu để kết luận |
| phụ | new_s0 − frozen_gplus_s0 | f1_tier1 | +0.006 | [-0.000; +0.018] | 156 | không đủ cỡ mẫu để kết luận |
| phụ | new_s0 − kbb | em_merged | +0.115 | [+0.045; +0.186] | 156 | dương |
| phụ | new_s0_H − new_s0 | f1_two_tier | -0.004 | [-0.010; +0.001] | 156 | không đủ cỡ mẫu để kết luận |
| phụ | new_s0_H − new_s0 | hard_recall_two_tier | -0.005 | [-0.038; +0.028] | 156 | không đủ cỡ mẫu để kết luận |
| phụ | new_s0_H − new_s0 | hits1 | -0.006 | [-0.026; +0.013] | 156 | không đủ cỡ mẫu để kết luận |
| phụ | new_s0 − new_noB_s0 | em_merged | +0.000 | [+0.000; +0.000] | 156 | không đủ cỡ mẫu để kết luận |
| phụ | new_s0 − new_noB_s0 | exec | +0.000 | [+0.000; +0.000] | 156 | không đủ cỡ mẫu để kết luận |
| phụ | new_s0 − new_noB_s0 | f1_tier1 | +0.000 | [+0.000; +0.000] | 156 | không đủ cỡ mẫu để kết luận |
| phụ | frozen_plusB_s0 − frozen_gplus_s0 | em_merged | +0.000 | [+0.000; +0.000] | 156 | không đủ cỡ mẫu để kết luận |
| phụ | frozen_plusB_s0 − frozen_gplus_s0 | exec | +0.000 | [+0.000; +0.000] | 156 | không đủ cỡ mẫu để kết luận |
| phụ | frozen_plusB_s0 − frozen_gplus_s0 | f1_tier1 | +0.004 | [+0.000; +0.012] | 156 | không đủ cỡ mẫu để kết luận |
| phụ | new_H3_s0 − new_s0 | f1_tier1 | -0.003 | [-0.008; -0.000] | 156 | âm |
| phụ | new_M1_s0 − new_s0 | f1_tier1 | -0.047 | [-0.078; -0.021] | 156 | âm |
| phụ | new_H3_s0 − new_s0 | exec | +0.000 | [+0.000; +0.000] | 156 | không đủ cỡ mẫu để kết luận |
| phụ | new_M1_s0 − new_s0 | exec | -0.064 | [-0.103; -0.032] | 156 | âm |

## Ba hạt giống: thấp nhất – cao nhất (macro)

| họ | chỉ số | thấp nhất – cao nhất |
|---|---|---|
| new (new_s0) | valid | 0.994 – 0.994 |
| new (new_s0) | em_strict | 0.705 – 0.705 |
| new (new_s0) | em_merged | 0.846 – 0.846 |
| new (new_s0) | exec | 0.872 – 0.872 |
| new (new_s0) | p | 0.837 – 0.837 |
| new (new_s0) | r | 0.702 – 0.702 |
| new (new_s0) | f1_tier1 | 0.743 – 0.743 |
| new (new_s0) | hard_recall | 0.014 – 0.014 |
| new (new_s0) | f1_two_tier | 0.596 – 0.596 |
| new (new_s0) | hard_recall_two_tier | 0.193 – 0.193 |
| new (new_s0) | hits1 | 0.853 – 0.853 |
| frozen_gplus (frozen_gplus_s0) | valid | 0.987 – 0.987 |
| frozen_gplus (frozen_gplus_s0) | em_strict | 0.712 – 0.712 |
| frozen_gplus (frozen_gplus_s0) | em_merged | 0.853 – 0.853 |
| frozen_gplus (frozen_gplus_s0) | exec | 0.872 – 0.872 |
| frozen_gplus (frozen_gplus_s0) | p | 0.837 – 0.837 |
| frozen_gplus (frozen_gplus_s0) | r | 0.695 – 0.695 |
| frozen_gplus (frozen_gplus_s0) | f1_tier1 | 0.737 – 0.737 |
| frozen_gplus (frozen_gplus_s0) | hard_recall | 0.014 – 0.014 |
| frozen_gplus (frozen_gplus_s0) | f1_two_tier | 0.590 – 0.590 |
| frozen_gplus (frozen_gplus_s0) | hard_recall_two_tier | 0.186 – 0.186 |
| frozen_gplus (frozen_gplus_s0) | hits1 | 0.853 – 0.853 |

## Bước sửa chiều trên `new_s0`

Số câu bị đảo: 3 (tổng số lần đảo 3). So `new_noB_s0` với `new_s0`: `em_merged` sai→đúng 0, đúng→sai 0; `exec` sai→đúng 0, đúng→sai 0.

## Theo nhóm (chỉ mô tả, không KTC)

`new_s0`:

| nhóm | n | valid | em_strict | em_merged | exec | p | r | f1_tier1 | hard_recall |
|---|---|---|---|---|---|---|---|---|---|
| d78_reserve | 39 | 1.000 | 0.692 | 0.897 | 0.923 | 0.872 | 0.715 | 0.772 | 0.000 |
| new | 117 | 0.991 | 0.709 | 0.829 | 0.855 | 0.825 | 0.697 | 0.733 | 0.018 |

`frozen_gplus_s0`:

| nhóm | n | valid | em_strict | em_merged | exec | p | r | f1_tier1 | hard_recall |
|---|---|---|---|---|---|---|---|---|---|
| d78_reserve | 39 | 1.000 | 0.692 | 0.897 | 0.923 | 0.872 | 0.715 | 0.772 | 0.000 |
| new | 117 | 0.983 | 0.718 | 0.838 | 0.855 | 0.825 | 0.688 | 0.725 | 0.018 |

`kbb`:

| nhóm | n | valid | em_strict | em_merged | exec | p | r | f1_tier1 | hard_recall |
|---|---|---|---|---|---|---|---|---|---|
| d78_reserve | 39 | 0.872 | 0.692 | 0.821 | 0.821 | 0.830 | 0.681 | 0.727 | 0.019 |
| new | 117 | 0.803 | 0.675 | 0.701 | 0.701 | 0.711 | 0.619 | 0.650 | 0.015 |


## Theo loại

`em_merged`:

| dòng | 1p | 2p | 3p | 2i | 3i | ip | pi | 2u | up | 2in | 3in | inp | pin |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| new_s0 | 0.917 | 0.917 | 0.833 | 1.000 | 0.917 | 0.833 | 0.833 | 0.750 | 0.833 | 0.833 | 0.750 | 0.833 | 0.750 |
| frozen_gplus_s0 | 0.917 | 0.917 | 0.833 | 1.000 | 0.917 | 0.833 | 0.833 | 0.750 | 0.917 | 0.833 | 0.750 | 0.833 | 0.750 |
| kbb | 0.833 | 0.667 | 0.250 | 0.583 | 0.750 | 0.667 | 0.500 | 0.917 | 0.917 | 0.917 | 0.833 | 0.917 | 0.750 |
| oracle | 0.917 | 0.917 | 1.000 | 1.000 | 1.000 | 0.917 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.917 | 0.917 |

`f1_tier1`:

| dòng | 1p | 2p | 3p | 2i | 3i | ip | pi | 2u | up | 2in | 3in | inp | pin |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| new_s0 | 0.774 | 0.760 | 0.801 | 0.468 | 0.702 | 0.636 | 0.829 | 0.762 | 0.920 | 0.890 | 0.527 | 0.868 | 0.720 |
| frozen_gplus_s0 | 0.774 | 0.760 | 0.801 | 0.468 | 0.702 | 0.636 | 0.829 | 0.764 | 0.920 | 0.812 | 0.527 | 0.868 | 0.720 |
| kbb | 0.774 | 0.582 | 0.240 | 0.468 | 0.646 | 0.630 | 0.434 | 0.869 | 0.841 | 0.881 | 0.684 | 0.875 | 0.779 |
| oracle | 0.774 | 0.760 | 0.959 | 0.468 | 0.702 | 0.611 | 0.902 | 0.949 | 0.920 | 0.963 | 0.726 | 0.875 | 0.871 |

Ghi chú cố định: phần tăng do đồ thị gộp không phải cải thiện của bộ phân tích.
