# FinKG-VN: cạnh suy ra của ảnh chụp 2024 theo D93 (gq)

- `controls`: 2737 dòng ({'controls_base': 2715, 'controls_transitive': 22}), trùng từng byte với tệp trước.
- `in_group` (luật `in_group_top`): 2457 dòng; theo độ sâu {'1': 2435, '2': 22}; tệp trước: {'controls_base': 2715, 'controls_transitive': 22, 'in_group_2': 280}.
- Công ty đứng đầu trong đồ thị: 267; công ty mẹ đồng thời là công ty con: 34; công ty bị kiểm soát: 2444; không thuộc nhóm nào: 0.
- Cờ `support_flagged`: 453 dòng; cờ `multi_top`: 26 dòng của 13 công ty.
- Cỡ nhóm: {'min': 1, 'median': 4, 'max': 112, 'groups_of_1': 52, 'groups_of_10_or_more': 61}.

## Nhóm lớn nhất

- co:VIC: 112
- co:FPT: 97
- co:GVR: 97
- co:PLX: 97
- co:DXG: 87
- co:NVL: 85
- co:HUT: 84
- co:HPG: 72
- co:MSN: 70
- co:GEX: 44
- co:PAN: 33
- co:REE: 33
- co:DNP: 29
- co:PC1: 29
- co:CRE: 27

## Công ty có hai công ty đứng đầu (chuỗi bị đứt do nối tên sót, D93 (go))

- org:cadividongnai: co:GEE, co:GEX
- org:cadivimienbac: co:GEE, co:GEX
- org:chetaodiencohanoi: co:GEE, co:GEX
- org:dautuvaphattriencvt: co:CVT, co:DNP
- org:daycapdienvietnam: co:GEE, co:GEX
- org:daydongvietnamcft: co:GEE, co:GEX
- org:liendoanhbaohiemlaoviet: co:BIC, co:BID
- org:muabandiengelex: co:GEE, co:GEX
- org:phatdiengelex: co:GEE, co:GEX
- org:phuthanhmy: co:GEE, co:GEX
- org:sanxuatmaybienaptruyentaimee: co:GEE, co:GEX
- org:thietbidien: co:GEE, co:GEX
- org:thietbidodienemic: co:GEE, co:GEX

`in_group(x, g)`: x nằm trong nhóm công ty của g, với g là công ty niêm yết cao nhất của chuỗi kiểm soát mà đồ thị thấy; g có thể có công ty mẹ ngoài đời.
