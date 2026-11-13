# Mẫu kiểm cho phép gộp quan hệ nghịch đảo (D91 (2))

Một lượt đọc, do mô hình, không có người. `khong_ro` tính là không đúng.

**Cổng M2 (60 cạnh `impacts` / `impacted_by`):** thân đúng 32/60 (cần ≥ 30); chiều ngược đúng 32/32 = 1.0 [0.893, 1.0] (cần ≥ 0,90) → **nhận M2**.

| Quan hệ | n | thân đúng | tỉ lệ | Wilson 95% | chiều ngược đúng / thân đúng |
|---|---|---|---|---|---|
| `impacted_by` | 30 | 27 | 0.9 | [0.744, 0.965] | 27/27 |
| `impacts` | 30 | 5 | 0.167 | [0.073, 0.336] | 5/5 |
| `regulates` | 20 | 8 | 0.4 | [0.219, 0.613] | 8/8 |
| `subject_to` | 20 | 8 | 0.4 | [0.219, 0.613] | 7/8 |
