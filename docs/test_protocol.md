# Quy trình tạo và dùng tập kiểm tra câu hỏi (FinLogicQA trên FinKG, hỏi đáp tiếng Việt trên FinKG-VN)

**Ngày:** 2026-11-11 (phiên 36). **Trạng thái:** Claude gom từ các quy tắc đã ghi và đã dùng: D78 (4)–(10) (tập kiểm tra FinLogicQA) và D93 (hj)–(hq), (ht), (hu), (ib), (if) (hỏi đáp trên FinKG-VN). Người dùng đồng ý việc gom (D93 (in)); **phần A không thêm quy tắc mới**; phần B là đề xuất rút từ hai lượt đã làm, **chưa duyệt**. Tài liệu này dùng cho mọi tập kiểm tra câu hỏi về sau (trước hết là tập của gói D91); mỗi tập vẫn cần một quyết định riêng ghi cỡ mẫu, hạt giống, các dòng so sánh và kỳ vọng.

Nguồn tham khảo của các bộ dữ liệu khác: `docs/qa_protocol_sources.md` (subagent Sonnet tra, Claude kiểm chọn mẫu; câu trích phải mở lại nguồn trước khi đưa vào khóa luận). Điều viết được theo tệp đó:

- Chuỗi "sinh dạng logic → câu mẫu → người viết lại" là khuôn chung của Overnight (2015), GrailQA (2021), KQA Pro (2022). Bước kiểm chéo từng câu có ở GrailQA và KQA Pro, **không có** ở Overnight.
- **Khác với ta, phải nói rõ:** ở cả ba bộ, người viết lại và người kiểm là nhiều người làm thuê (crowd), không phải một tác giả; ở ta người viết là một người (tác giả khóa luận) và bên kiểm nghĩa là mô hình. Bước "đóng băng hệ thống trước khi đọc câu kiểm tra" là của ta, **không gán cho các bộ đó**.
- GrailQA tự báo lỗi hay gặp nhất khi viết câu là hiểu sai chiều quan hệ, giống lỗi đảo chiều của ta.
- Cặp độ đo "khớp chính xác dạng logic + F1 tập đáp án" trùng với GrailQA, Pangu, KB-BINDER, TIARA. Bộ chấm khớp chính xác của GrailQA so bằng đẳng cấu đồ thị và coi quan hệ nghịch đảo là tương đương (với các cặp có trong bảng nghịch đảo của ontology); khớp chặt của ta **chặt hơn** (không coi quan hệ nào là tương đương).
- Baseline của ta là **kiểu** KB-BINDER(6)-R (6 nháp, chọn ví dụ bằng BM25), chạy bằng Qwen3-8B thay cho Codex của bài gốc: không gọi là "KB-BINDER" trần.

## A. Quy tắc đã dùng

### A1. Thứ tự bắt buộc

1. **Ghi tiêu chí trước** vào `docs/decisions.md` và commit: loại truy vấn, điều kiện truy vấn hợp lệ, ngưỡng giữ loại, cỡ mẫu, hạt giống, quy tắc viết câu, các dòng (cấu hình) được chạy, độ đo, so sánh chính, kỳ vọng của Claude (không phải cổng), giới hạn.
2. **Dựng bể truy vấn và rút mẫu một lần** bằng hạt giống đã ghi. Không nới ngưỡng, không tăng số lần thử, không rút lại sau khi thấy số.
3. **Tập phát triển** dùng để gỡ lỗi mã và sửa lời prompt, bảng nghĩa quan hệ, bộ nối: số vòng sửa có trần ghi trước (FinKG-VN: tối đa 3), mỗi vòng ghi nhật ký (đổi gì, số trước và sau).
4. **Đóng băng** mã, prompt, kho ví dụ, bộ nối bằng một commit; ghi mã băm từng tệp.
5. **Sau khi đóng băng**, Claude mới đọc và **kiểm nghĩa** câu của tập kiểm tra.
6. Người dùng **chốt tệp câu hỏi** → commit (ghi sha256) → **một lượt chạy**, mỗi dòng một lần.
7. Sau lượt chạy: **chỉ phân tích lỗi**. Không sửa mã, prompt, câu hỏi; không chạy lại; không thêm cấu hình. Tập đã chạy trở thành dữ liệu phát triển cho mọi phiên bản sau.

### A2. Rút truy vấn

- Truy vấn rút ngẫu nhiên từ đồ thị theo từng loại cấu trúc (các loại của BetaE mà DSL viết được), số bằng nhau mỗi loại, kèm truy vấn dự phòng cùng loại (R1, R2, …) theo thứ tự rút.
- Điều kiện hợp lệ ghi trước (FinKG-VN, D93 (hj): loại điểm neo được phép; 1–50 đáp án; không đi ra từ nút người; không quay lại; không nhánh thừa). Không lọc theo "nghe có tự nhiên không": việc đó thuộc quyền bỏ của người viết.
- Một loại chỉ được giữ khi bể đủ lớn theo ngưỡng ghi trước (FinKG-VN: ít nhất 300 truy vấn thuộc ít nhất 5 tổ hợp quan hệ); loại không đạt bị bỏ và ghi là giới hạn.
- Tập kiểm tra, tập phát triển, kho ví dụ **không trùng truy vấn**; trên FinKG còn loại mọi truy vấn đã dùng ở các tập trước.
- Bể không phải mẫu đều của mọi truy vấn hợp lệ (bộ rút nghiêng về nút nhiều cạnh): ghi là giới hạn.

### A3. Viết câu

Người viết nhận, cho mỗi truy vấn: DSL chuẩn, một câu mẫu do máy sinh (chỉ để hiểu nghĩa), điểm neo, số đáp án và vài đáp án ví dụ. Quy tắc:

- (a) Không chép câu mẫu hay câu trong kho ví dụ.
- (b) Không dùng tên quan hệ trong mã (`subsidiary_of`, `has_stake_in`, …); từ tự nhiên thì được.
- (c) Đa dạng cách hỏi, không dùng một khuôn cho cả loại.
- (d) Được **bỏ** truy vấn không nói tự nhiên được: ghi lý do, thay bằng dự phòng kế tiếp cùng loại; hết dự phòng thì loại đó ít câu hơn. Không bỏ chỉ vì điểm neo lạ. Báo tỉ lệ bỏ theo loại.
- (e) Tên thực thể viết như người dùng vẫn viết (tên quen, tên đầy đủ, mã), không ép chép tên nút.
- (f) Các quan hệ gần nghĩa phải nói phân biệt được (FinKG-VN: "công ty con"; "kiểm soát, trực tiếp hoặc gián tiếp"; "thuộc nhóm công ty của…").
- (g) Điểm neo thuộc một hệ phân loại không duy nhất thì câu phải cho biết hệ nào (FinKG-VN: ngành VNAllshare hay ngành của HNX).
- Tập song ngữ (D78): mỗi ngôn ngữ viết thẳng từ truy vấn, không dùng máy dịch; ghi ngôn ngữ viết trước.

### A4. Kiểm nghĩa

- Claude so từng câu với DSL chuẩn: nghĩa, chiều quan hệ, biến trung gian, phạm vi phủ định, giao hay hợp. Kết quả ghi vào một tệp (`meaning_check.md`): khớp, lệch, mơ hồ nhẹ.
- Claude **chỉ nêu chỗ lệch nghĩa**; không gợi ý cách viết cho dễ phân tích, không đánh giá độ khó. **Người dùng** quyết sửa, giữ hay bỏ, và tự sửa.
- Trước lượt chạy, Claude không gọi mô hình, bộ nối hay hệ thống trên câu kiểm tra.
- Kiểm hình thức bằng mã (không in nội dung câu trước khi đóng băng): đủ dòng, cột cố định không đổi, không câu nào trùng câu mẫu hay chứa tên quan hệ trong mã.

### A5. Lượt chạy và cách chấm

- Mỗi dòng một lần; luôn có dòng "truy vấn chuẩn qua cùng đường ống" để kiểm đường ống (phải ra 1,000).
- Số gộp là trung bình các trung bình theo loại; khoảng tin cậy 95% bằng bootstrap phân tầng theo loại (10.000 lần, hạt giống 20261103); so sánh giữa hai dòng bằng bootstrap ghép cặp. So sánh chính ghi trước; không sửa lỗi bội; báo đủ mọi so sánh. Số theo loại chỉ để mô tả.
- Cách đọc ghi trước: khoảng tin cậy của hiệu chứa 0 thì viết "không đủ cỡ mẫu để kết luận", không viết "hơn".
- Ngoại lệ duy nhất được chạy tiếp: lượt bị dừng vì lỗi mã trước khi ghi đủ tệp dự đoán (sửa lỗi mã, chạy tiếp dòng đó); lỗi ở bước chấm thì sửa mã chấm và tính lại từ dự đoán đã lưu. Đều ghi nhật ký.
- Sau lượt chạy: đối chiếu từng kỳ vọng ghi trước, nêu chỗ lệch; phân loại lỗi (chiều, quan hệ, cấu trúc, thực thể, không hợp lệ, vị trí phủ định) kèm 5–10 ví dụ.

### A6. Cách gọi nguồn gốc câu (bắt buộc ở mọi chỗ báo số)

| Tập | Cách gọi |
|---|---|
| FinLogicQA trên FinKG: tập D78 (104 truy vấn, EN + VI), tập 40 câu D70, 121 câu D75, 54 câu (c) | câu do người dùng viết (theo các ghi chú D65, D70, D75, D78) |
| FinLogicQA trên FinKG: tập kiểm tra D91 (156 câu tiếng Anh) | "câu do người dùng viết (theo lời người dùng: viết tay, không dùng công cụ AI; Claude không kiểm độc lập được)"; 39 câu là câu dự phòng đã viết ở D78; câu `t141` người dùng viết lại sau lượt kiểm nghĩa của Claude (D91 (x), 2026-11-12) |
| FinLogicQA: tập câu mẫu (270, 900, 120 câu phủ định) | câu do máy sinh từ mẫu |
| FinLogicQA: kho ví dụ D70 (180 câu) | câu do Claude viết |
| FinKG-VN: kho ví dụ 110, tập phát triển 132 | "câu do mô hình viết và mô hình kiểm, không có người" |
| FinKG-VN: tập kiểm tra 55 câu | "câu do người dùng viết, có dùng công cụ AI để kiểm lại"; không viết trần "câu người viết" mà không nhắc công cụ AI; 1/55 câu (`vt-inp-03`) do Claude viết lại sau khi kiểm nghĩa, nên số chính luôn kèm số trên 54 câu |

Ghi chú cho dòng cuối: ngày 2026-11-11 người dùng làm rõ rằng mình viết câu, dùng công cụ AI để kiểm lại, rồi tự viết lại trước khi nộp (D93 (in), nguyên văn ở đó). Người dùng chốt cách gọi trong bảng cùng ngày (D93 (io)); nó thay cách gọi cũ "câu do người dùng soạn, có công cụ AI hỗ trợ" ở các ghi chú và tệp kết quả viết trước đó (không sửa lại các tệp cũ). Mức hỗ trợ của công cụ là theo lời người dùng; Claude không kiểm độc lập được.

Mọi làm khác quy tắc phải được ghi là **ngoại lệ** kèm một phép kiểm độ nhạy (như số trên 54 câu).

## B. Đề xuất rút từ hai lượt đã làm (chưa duyệt; hỏi riêng từng điểm khi soạn tập mới)

1. **Ghi cách viết ngay trong tệp câu hỏi.** Thêm một cột do người viết điền cho cả tệp hoặc từng dòng: tự viết / có công cụ AI kiểm lại / công cụ AI viết nháp rồi người sửa. Lý do: ở FinKG-VN câu hỏi về nguồn gốc chỉ được hỏi sau khi nộp, và kỳ vọng ghi trước đã viết sai giả định.
2. **Claude không viết lại câu kiểm tra, kể cả khi được bảo.** Câu lệch nghĩa thì người dùng sửa, hoặc bỏ và dùng dự phòng. Lý do: câu `vt-inp-03` do Claude viết lại đã nghiêng về phía cấu hình chính (cấu hình chính đúng, KB-BINDER sai).
3. **Cỡ mẫu theo so sánh chính, không theo số loại.** 55 câu (5 mỗi loại) không tách được hệ thống khỏi KB-BINDER (hiệu F1 +0,067, khoảng tin cậy rộng khoảng ±0,11). Muốn kết luận được một hiệu cỡ 0,07 thì cần nhiều câu hơn nhiều; nếu không viết nổi thì ghi trước rằng so sánh đó chỉ mô tả.
4. **Tên thực thể:** nếu bộ nối không có bảng tên quen thì ghi trước đó là giới hạn và báo riêng số câu sai chỉ vì nối tên (FinKG-VN: 5/15 câu sai).
5. **Loại bỏ nhánh không đổi đáp án ngay khi rút truy vấn** (điều kiện "không thừa" xét cả đáp án cuối), để khớp thực thi và F1 không rộng tay (FinKG-VN: 3/55 truy vấn dính).
6. **Một phiên làm việc tại một thời điểm** khi đọc kết quả: phiên 35 và 36 cùng đọc và cùng ghi một lượt chạy.
