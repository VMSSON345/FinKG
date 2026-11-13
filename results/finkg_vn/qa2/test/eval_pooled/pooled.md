# W3: hiệu chính − KB-BINDER trên các câu gộp (D93 (is)-(iz)), commit `6a48aca-dirty`

Số câu: old 55, new 132. Chỉ các dòng của bản 1, chấm bằng bộ nối bản 1. Số gộp = trung bình các trung bình theo loại trên toàn bộ câu của loại; bootstrap phân tầng theo (loại, nhóm), 10,000 lần, hạt giống 20261103.

Kiểm nhóm cũ so với số đã lưu (sai lệch tối đa 0,0005):

| số | tính lại | đã lưu |
|---|---|---|
| main.f1 | 0.8505 | 0.8505 |
| main.strict | 0.7273 | 0.7273 |
| main.exec | 0.8000 | 0.8000 |
| kbb.f1 | 0.7831 | 0.7831 |
| kbb.strict | 0.7091 | 0.7091 |
| kbb.exec | 0.7273 | 0.7273 |

## F1 (chính)

| nhóm | chính | KB-BINDER | hiệu | KTC 95% | đọc |
|---|---|---|---|---|---|
| gộp | 0.884 | 0.804 | +0.080 | [+0.028; +0.131] | dương |
| riêng nhóm cũ | 0.850 | 0.783 | +0.067 | [-0.054; +0.176] | không đủ cỡ mẫu để kết luận |
| riêng nhóm mới | 0.898 | 0.813 | +0.085 | [+0.030; +0.143] | dương |
| gộp, bỏ `vt-inp-03` | 0.883 | 0.807 | +0.076 | [+0.023; +0.127] | dương |

## khớp chặt (mô tả)

| nhóm | chính | KB-BINDER | hiệu | KTC 95% | đọc |
|---|---|---|---|---|---|
| gộp | 0.759 | 0.738 | +0.021 | [-0.037; +0.080] | không đủ cỡ mẫu để kết luận |
| riêng nhóm cũ | 0.727 | 0.709 | +0.018 | [-0.091; +0.127] | không đủ cỡ mẫu để kết luận |
| riêng nhóm mới | 0.773 | 0.750 | +0.023 | [-0.045; +0.091] | không đủ cỡ mẫu để kết luận |
| gộp, bỏ `vt-inp-03` | 0.758 | 0.742 | +0.016 | [-0.044; +0.076] | không đủ cỡ mẫu để kết luận |

## khớp thực thi (mô tả)

| nhóm | chính | KB-BINDER | hiệu | KTC 95% | đọc |
|---|---|---|---|---|---|
| gộp | 0.813 | 0.743 | +0.070 | [+0.005; +0.128] | dương |
| riêng nhóm cũ | 0.800 | 0.727 | +0.073 | [-0.055; +0.200] | không đủ cỡ mẫu để kết luận |
| riêng nhóm mới | 0.818 | 0.750 | +0.068 | [-0.000; +0.136] | không đủ cỡ mẫu để kết luận |
| gộp, bỏ `vt-inp-03` | 0.811 | 0.748 | +0.064 | [+0.004; +0.124] | dương |
