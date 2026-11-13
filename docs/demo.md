# Demo web FinHRM-KG (D64)

Trang web cục bộ ghép ba bước của hệ thống (D58): câu hỏi tiếng Anh hoặc tiếng Việt (D75) → DSL (Qwen3-8B, D63) → tầng 1 "khớp trên KG hiện có" kèm đoạn 10-K → tầng 2 "dự đoán" của B2, cùng vết suy luận theo từng nút. Không dùng Streamlit, không cần mạng khi chạy. Giao diện làm lại ngày 2026-11-08 theo kiểu sản phẩm, có tiến độ thật từ máy chủ và giao diện tiếng Việt/tiếng Anh (ghi chú dưới D64 trong `docs/decisions.md`); cách hệ thống trả lời không đổi.

## Bản D91 (2026-11-12)

Mặc định, bản demo chạy "bản mới" của gói D91 (dòng `new_s0` của lượt đo; `docs/system.md` mục 21). Bốn thay đổi so với bản cũ, mã mới ở tệp mới, không sửa tệp nào trong danh sách đóng băng của `results/finlogicqa/d91/freeze.md`:

1. **Đồ thị gộp mức M2** ở tầng 1 (`src/finhrm/demo/kg_merged.py`, lớp `MergedDemoKG` kế thừa `DemoKG`): đồ thị thực thi chính là `finhrm.kg.merged.tier1_graph("M2", …)`, tức cạnh train cộng cạnh soi gương theo tiên đề của `configs/data/finreflectkg_sub_ontology.yaml` (cặp nghịch đảo `regulates`/`subject_to`, `impacts`/`impacted_by`; quan hệ đối xứng `competes_with`, `partners_with`) cộng closure của hai luật. Bộ nối thực thể, bậc, tên hiển thị và kho chứng cứ vẫn tính từ train gốc. Tầng 2 (B2) giữ đồ thị gốc, không có mô-đun H.
2. **Hai luật** `regulated_subject`, `acquire_stake` (bỏ `invest_stake`), closure tính lại trên đồ thị gộp (153 cạnh xuôi).
3. **Sửa chiều quan hệ theo kết quả thực thi** (`finhrm.queries.direction_fix`): với câu tiếng Anh, phép chiếu nào ra rỗng theo chiều ban đầu mà có kết quả theo chiều ngược thì đổi chiều. Tầng 1, tầng 2 và vết suy luận chạy trên truy vấn sau khi đổi. DSL nhập tay (`/api/dsl`, nút "DSL chuẩn") chạy đúng như đã gõ, không đổi chiều.
4. **Giới hạn độ sâu ngoặc của ngữ pháp bằng 2** (`finhrm.queries.grammar_depth.gbnf_limited`), chỉ cho câu tiếng Anh; request trùng từng byte với `scripts/d91_nl2dsl_run.py --checker [--think --think_seed 0] --grammar_depth 2`, nên câu đã đo lấy từ bộ đệm `data/cache/nl2dsl/`. Câu tiếng Việt vẫn dùng ngữ pháp `dsl.gbnf`, không có bước đổi chiều (bộ phân tích tiếng Việt giữ bản đã đo; chỉ đồ thị là chung).

Cài đặt: `src/finhrm/demo/engine_d91.py` (`D91Engine` kế thừa `DemoEngine`): `_ask` đổi ngữ pháp theo ngôn ngữ quanh lời gọi gốc bằng `try/finally`; `ask` bật cờ "đang là câu tiếng Anh" (theo luồng, đặt lại trong `finally`); `run_dsl` là khối của `DemoEngine.run_dsl` thêm bước đổi chiều (cách (a) của lời giao việc). Khi không có lần đảo nào, kết quả trùng `DemoEngine.run_dsl` trên cùng KG (trừ khóa `direction_fix`, test `tests/test_d91_demo.py`). Kết quả có thêm trường `direction_fix` = `{applied, n_flips, flips: [{rel, before, after, position}], dsl_fixed}` (`applied`: bước đổi chiều đã chạy cho kết quả này; `out["dsl"]` vẫn là DSL bộ phân tích sinh, `out["canonical"]` là của biểu thức đã thực thi). Sự kiện tiến độ mới `{"stage": "fix", "state": "done", "n_flips": …}` (chỉ báo cáo; trang bỏ qua). `/api/status` thêm vào `kg`: `version` ("d91" hoặc "legacy"), `merge_level`, `rules`, `train_edges` / `mirror_edges` / `rule_edges` (số cạnh xuôi: 76.608 / 19.732 / 153), `direction_fix`, `grammar_depth`, `vi_note`.

Giao diện: cạnh soi gương hiện nhãn "suy từ ontology: nghịch đảo của `regulates`" hoặc "suy từ ontology: quan hệ đối xứng", bên dưới là cạnh gốc kèm nút "10-K" (cạnh soi gương tự nó không có đoạn 10-K); cạnh suy ra bằng luật có thân là cạnh soi gương cũng hiện cạnh gốc của thân. Khi có lần đảo chiều, tab Đáp án và tab Truy vấn có dòng "Hệ thống đã đảo chiều quan hệ … vì chiều ban đầu không có kết quả" kèm truy vấn sau khi đổi, và tab Chi tiết kỹ thuật liệt kê các lần đảo. Giới thiệu và ghi chú tầng 1 nêu đồ thị = cạnh train + cạnh soi gương + closure hai luật. Cờ `--legacy` của `scripts/demo_server.py` chạy đúng bản cũ (`DemoKG.load` với `--closure`, `DemoEngine`, 3 luật, không đảo chiều, ngữ pháp không giới hạn); với bản đó trang không có trường mới nên không vẽ thêm gì.

Phép kiểm trên 156 câu của lượt đo (`scripts/d91_demo_check.py`, `results/finlogicqa/d91/demo_check.{md,json}`; không phải phép đo mới, không gọi mô hình: địa chỉ mô hình trỏ vào cổng đóng): 156/156 câu lấy trọn từ bộ đệm, 0 trượt bộ đệm; 155 câu biên dịch được (câu còn lại trả lỗi phân tích đúng như dự đoán không biên dịch được); DSL trùng `pred_dsl` 156/156; số lần đảo trùng `final_new_s0` 155/155 (3 câu có đảo); biểu thức đã thực thi trùng `final_nested` 155/155; tập đáp án đầy đủ của tầng 1 và `tier1.n` trùng đường của bộ chấm (`Context`, `fix_directions`, `execute`) 155/155.

Ba điều phải nói khi dùng bản này:

- Số tiếng Anh ứng với cấu hình của bản demo là dòng `new_s0` của lượt đo D91 (`docs/system.md` mục 21): một hạt giống, một lần chạy.
- **Số tiếng Việt đã báo là của bản `92feb79` trên đồ thị gốc với ba luật, không đo lại.** Trong bản demo câu tiếng Việt dùng bộ phân tích cũ nhưng chạy trên đồ thị gộp, nên đáp án tầng 1 của câu tiếng Việt không ứng với phép đo nào.
- Cạnh soi gương không phải dữ kiện mới: nó lặp lại cạnh gốc, kể cả khi cạnh gốc sai (mẫu kiểm M2 do mô hình chấm: cạnh `impacts` của đồ thị gốc chỉ đúng 5/30). Đồ thị gộp là cách làm quen thuộc, không phải đóng góp mới.

Đã thử thêm (2026-11-12, Claude chính, sau khi subagent viết mã; script thử ở scratchpad, không commit):

- **Container `finhrm-demo:0.1` với B2 thật** (llama-server tắt, câu lấy từ bộ đệm): gửi 156 câu của lượt đo qua `/api/ask` (suy nghĩ, tiếng Anh); 1 câu trả lỗi phân tích (dự đoán không biên dịch được); 141 câu so được thì top-10 của tầng 2 **trùng đúng thứ tự** với 10 nút đầu ngoài tầng 1 của bảng xếp hạng B2 trong lượt đo (`results/finlogicqa/d91/run/tier2_b2.jsonl`, dòng `new_s0`): 141/141; 14 câu không so được bằng cách này (tầng 1 có hơn 50 đáp án nên trang không trả đủ tập, hoặc bảng xếp hạng lưu ngắn hơn). Trong 141 câu có cả câu đã đảo chiều.
- **Trang trong Chrome không giao diện** (máy chủ `--no_tier2`): một DSL nhập tay `subject_to("CMS Energy", Y)` hiện nhãn "suy từ ontology: nghịch đảo của regulates" kèm cạnh gốc; một câu của lượt đo có đảo chiều hiện dòng nhắc kèm truy vấn sau khi đổi; không có lỗi JavaScript trên hai trang này. Chưa xem bằng mắt (bố cục, màu, màn hình nhỏ, giao diện tiếng Anh), chưa thử nhánh thân luật là cạnh soi gương trên dữ liệu thật (ở mức M2 với hai luật này gần như không xảy ra), chưa thử câu tiếng Việt mới qua mô hình.

Subagent đã thử máy chủ ở chế độ mặc định và `--legacy` (`--no_tier2`, bộ đệm LLM, địa chỉ mô hình trỏ vào cổng đóng): `/api/status`, `/api/ask`, `/api/ask_stream`, `/api/dsl` trả đúng.

## Câu hỏi tiếng Việt (D75 (15))

- KG vẫn là FinReflectKG-sub v1 (tiếng Anh). Câu tiếng Việt đi qua cấu hình chính F-vi đã đóng băng ở `3c2d9ff`: prompt D67 với 9 ví dụ dịch tiếng Việt (`data/finlogicqa/vi_v1/fewshot.jsonl`) và dòng hướng dẫn xuất tên thực thể tiếng Anh như trong KG ("Trung Quốc" → `"China"`); cùng vòng kiểm tra D67, không ontology (dev không cho thấy lợi, D75 (8)).
- **Ngôn ngữ câu hỏi:** ô chọn trong ô hỏi: *Tự nhận ngôn ngữ* (mặc định; câu có chữ cái tiếng Việt có dấu hoặc `đ` → nhánh tiếng Việt, `finhrm.queries.lang`), *Tiếng Việt*, *English*. Ngôn ngữ câu hỏi tách khỏi ngôn ngữ giao diện (công tắc VI/EN ở thanh trên). Hộp "Ví dụ" có hai tab Tiếng Việt / English (270 câu dev tiếng Việt do mô hình ngôn ngữ lớn dịch).
- **Hạn chế:** câu tiếng Việt gõ không dấu không được nhận là tiếng Việt và đi nhánh tiếng Anh; chọn *Tiếng Việt* bằng tay. Kể cả khi chọn đúng nhánh, câu không dấu cho DSL kém hơn nhiều: trên tập kiểm tra 121 câu, khớp chính xác 0,360 so với 0,601 khi có dấu (`docs/system.md` 13.3). Một tên tiếng Anh có hai dấu trở lên có thể bị nhận nhầm là tiếng Việt (1/453 câu tiếng Anh của FinLogicQA).
- **Nhãn quan hệ:** tên quan hệ trong DSL, đồ thị truy vấn và dẫn chứng giữ tên tiếng Anh; đường suy luận của đáp án hiện cách đọc ngắn theo ngôn ngữ giao diện ("cạnh tranh với" / "competes with"), lấy từ bảng `docs/dsl.md` mục 1 (`static/i18n.js`). Đặc tả ontology không được dùng cho nhãn hay prompt của nhánh tiếng Việt (D75 (7) h3); bản D91 chỉ dùng nó để dựng đồ thị gộp ở tầng 1.
- Đã thử (2026-11-06, Chrome không giao diện + API): "Những công ty nào cạnh tranh với Apple và hoạt động tại Trung Quốc?" → `?Y . competes_with("Apple", Y) ∧ operates_in(Y, "China")`, tầng 1 eBay kèm hai cạnh chứng cứ, LLM 0,5 s; "Moderna hoạt động ở những thị trường nào?" → `operates_in("Moderna", Y)`, 24 đáp án.

## Chạy

Cần: Docker Desktop đang chạy; image `finhrm-demo:0.1`; llama.cpp và model đã tải (`data/tools/llama.cpp-b12121/`, `data/models/Qwen3-8B-GGUF/`); kho chứng cứ `data/finreflectkg_sub/demo/evidence.parquet`; checkpoint B2 trong `outputs/job03a_B2_kaggle/`.

```bash
# một lần
docker build -t finhrm-demo:0.1 -f docker/Dockerfile.demo docker
python -I -X utf8 scripts/build_display_names.py
python -I -X utf8 scripts/build_demo_evidence.py
python -I -X utf8 scripts/finlogicqa_build.py

# mỗi lần demo (Git Bash, ở gốc repo)
bash scripts/run_demo.sh          # bật llama-server nếu chưa chạy, rồi container; mở http://localhost:8000
NO_LLM=1 bash scripts/run_demo.sh # không bật LLM: vẫn chạy được DSL nhập tay
```

Khởi động container mất khoảng 1 phút (nạp KG, bộ dữ liệu ULTRA và B2). Dừng: Ctrl-C trong cửa sổ container; tắt LLM bằng `taskkill //IM llama-server.exe //F`. GPU laptop: Qwen khoảng 5,5 GB, B2 dưới 1 GB. Container gắn thư mục repo, nên sửa trang (`src/finhrm/demo/static/`) không cần build lại image; tải lại trang là thấy.

Đường dẫn mở thẳng một câu (gửi cho thầy khi demo trên máy này; trang tự cập nhật đường dẫn sau mỗi câu hỏi, nút "Sao chép liên kết"):

```
http://localhost:8000/?qid=pi%2387              câu ví dụ (theo ngôn ngữ giao diện; ?lang=en để lấy bản tiếng Anh), DSL do Qwen sinh
http://localhost:8000/?qid=pi%2387&mode=gold    cùng câu, DSL chuẩn (chế độ oracle)
http://localhost:8000/?q=Which%20places%20does%20Moderna%20operate%20in%3F
http://localhost:8000/?dsl=...[&qtext=...]      DSL nhập sẵn (kèm câu hỏi để hiện làm tiêu đề)
thêm &lang=vi|en (ngôn ngữ câu hỏi), &think=0 (chế độ nhanh), &ui=en (giao diện tiếng Anh)
```

## Trang hiển thị gì

- **Màn hình chào:** ô hỏi ở giữa, 4 câu gợi ý theo ngôn ngữ giao diện, nút mở hộp 270 câu ví dụ, ba thẻ giới thiệu (có dẫn chứng, minh bạch từng bước, tách sự kiện khỏi dự đoán). Câu gợi ý do Claude chọn cho demo, không thuộc FinLogicQA, không dùng để đo; đã kiểm ngày 2026-11-08 bằng bộ phân tích có suy nghĩ: tầng 1 khác rỗng ở cả hai ngôn ngữ (ví dụ "Các đối tác của Moderna hoạt động ở đâu?" và "Where do Moderna's partners operate?" cùng ra `?Y . ∃X : partners_with("Moderna", X) ∧ operates_in(X, Y)`, 97 đáp án). Câu tiếng Anh "What do Tesla's competitors produce?" bị sinh ngược chiều `competes_with` (0 đáp án tầng 1, cùng loại lỗi D80), nên được thay.
- **Ô hỏi:** Enter để gửi, Shift+Enter xuống dòng, phím `/` để nhảy vào ô hỏi. Công tắc **Suy nghĩ / Nhanh** (D71): mặc định *Suy nghĩ* (our method: Qwen3 suy nghĩ trước khi viết DSL, đúng thiết lập D70 (6); đo ngày 2026-11-08 trên RTX 4060 laptop với 15 câu thử không có trong bộ đệm: 4,5–15,1 giây mỗi câu); *Nhanh* là chế độ nhanh (D67, khoảng 1 giây mỗi câu). Nội dung suy nghĩ không hiển thị. Hai chế độ có khóa bộ đệm riêng (cùng `data/cache/nl2dsl/` với các lượt đo). Lựa chọn được nhớ trong trình duyệt.
- **Tiến độ (thời gian thực):** các bước nhận diện ngôn ngữ → chuyển câu hỏi thành truy vấn (mỗi lần sinh của Qwen kèm thời gian hoặc "lấy từ bộ đệm", DSL vừa sinh, mỗi lần vòng kiểm tra D67 bắt lỗi và cho sinh lại kèm thông báo lỗi) → đọc truy vấn và nối thực thể → thực thi chính xác (tầng 1) → dự đoán (tầng 2), mỗi bước có đồng hồ riêng. Sự kiện đến từ `/api/ask_stream`; khi máy chủ đang bận với câu khác, trang ghi "đang chờ". Xong thì khung thu lại thành một dòng "Hoàn tất trong …", bấm để xem lại các bước.
- **Kết quả**, bốn tab, trên cùng là bốn ô số (đáp án có dẫn chứng, dự đoán, thời gian, số thực thể được nối) và các nút: sao chép liên kết, sao chép DSL, sửa truy vấn, hỏi lại ở chế độ kia, tải JSON kết quả.
  - **Đáp án.** *Có dẫn chứng trên đồ thị* (tầng 1): thực thi chính xác trên đồ thị tầng 1 (bản D91: cạnh train + cạnh soi gương theo ontology + closure hai luật; với `--legacy`: cạnh train + closure luật (a), D59); mỗi đáp án (tối đa 50 do máy chủ trả, hiện 12 một lần, ô lọc khi nhiều hơn 6) kèm đường suy luận dạng chuỗi cạnh; cạnh trùng giữa hai nhánh (ví dụ loại `pi`) chỉ hiện một lần; nút "10-K" mở đoạn báo cáo gốc; cạnh suy ra bằng luật hiện tên luật và các cạnh thân. Ghi chú nêu rõ cạnh do LLM trích (kiểm trên mẫu D22 đã duyệt, cách báo ba phần D83: khoảng 66% đúng hoàn toàn, 9% không có cơ sở, phần còn lại có quan hệ thật nhưng ghi chưa chuẩn). *Dự đoán của mô hình* (tầng 2): top-10 của B2 sau khi loại đáp án tầng 1, nhãn "Chưa kiểm chứng"; theo định nghĩa, KG hiện có không có dẫn xuất cho các đáp án này.
  - **Truy vấn.** Câu hỏi, DSL có tô màu cú pháp (quan hệ, thực thể, biến, phép toán), dạng chính tắc, bảng nối thực thể (tên trong truy vấn → thực thể KG, bí danh khớp, độ khớp; cảnh báo khi tên trùng thực thể khác). **D86 (2026-11-08, sửa đổi 2026-11-09):** liên kết mờ có điểm dưới 91 được **cảnh báo** kèm 3 ứng viên gần nhất cho mỗi tên (ở bảng nối thực thể, kèm một dòng nhắc ở tab Đáp án và ở bước nối của khung tiến độ); truy vấn vẫn chạy với thực thể có điểm cao nhất, người dùng có thể thay tên trong trình soạn DSL rồi chạy lại. Bản đầu của D86 từ chối và không chạy tầng 1, tầng 2; đổi vì trên tập test quy tắc từ chối bắt 6/46 liên kết sai nhưng từ chối nhầm 23 liên kết đúng (tên viết tắt đúng như "Mondelez", "Take-Two" cũng có điểm 90), xem `docs/system.md` 20.
  - **Vết suy luận.** DAG của chương trình hậu tố ULTRA (nút j hai tầng trùng nhau, D62 (1)), tự co theo chiều ngang khung; bấm một nút để xem tập chính xác tầng 1 (cỡ, 10 thực thể bậc cao nhất) và top-10 độ thuộc tầng 2. Phép giao/hợp n ngôi được ULTRA tách thành nút nhị phân nên nút đánh số theo chỉ số, không theo tên biến trong DSL; "(∃)" là biến trung gian.
  - **Chi tiết kỹ thuật.** Thời gian theo bước (LLM, tầng 1, tầng 2), mọi lần sinh DSL của vòng kiểm tra (loại lỗi, thông báo, lần được chọn), thông tin hệ thống (model, tầng 2, vòng kiểm tra, KG).
- **Dẫn chứng 10-K:** khung trượt bên phải: cạnh, cách đọc quan hệ, tệp, trang, năm, số lần trích, số công ty nộp, mã bộ ba, đoạn văn có tô tên hai đầu, nút sao chép đoạn.
- **Ví dụ:** hộp 270 câu FinLogicQA (dev) có ô tìm, lọc theo 9 loại, tab ngôn ngữ; mỗi câu có nút "Hỏi" (qua Qwen) và "DSL chuẩn" (chế độ oracle).
- **Truy vấn DSL:** trình soạn có nút chèn ký hiệu (∃ ∧ ∨ ¬ ⁻¹), cú pháp, danh sách 17 quan hệ kèm cách đọc; Ctrl+Enter để chạy; không cần LLM. Lượt chạy từ trình soạn lấy chính DSL làm tiêu đề.
- **Lịch sử:** 40 câu gần nhất ở thanh bên, lưu trong `localStorage` của trình duyệt đang dùng (không lên máy chủ, không dùng chung giữa máy); bấm để chạy lại (câu đã hỏi trong phiên máy chủ trả ngay từ bộ nhớ).
- **Giao diện:** công tắc VI/EN cho mọi nhãn (`static/i18n.js`), chế độ sáng/tối/theo hệ thống, bố cục cho màn hình điện thoại (thanh bên thành menu). Thanh bên ghi trạng thái LLM, tầng 2 và cỡ KG; trang Giới thiệu tóm tắt cách trả lời và giới hạn.
- **Vòng kiểm tra DSL (D67):** DSL của Qwen qua bộ kiểm (cú pháp, ngữ nghĩa, cây, chiều quan hệ theo phạm vi train); lỗi thì Qwen sinh lại, tối đa 2 lần. Tắt bằng `--no_checker` của `scripts/demo_server.py` (bản D63).

## Kiến trúc

`scripts/demo_server.py` (trong container `finhrm-demo`) → `src/finhrm/demo/server.py` (thư viện chuẩn `http.server`, API JSON và NDJSON) → `src/finhrm/demo/engine.py` (LLM qua `host.docker.internal:8080`, cùng prompt và bộ đệm với `scripts/nl2dsl_run.py`; tầng 2 B2 qua `QueryExecutor`; tham số `progress` chỉ báo cáo tiến độ, không đổi request hay kết quả) và `src/finhrm/demo/kg.py` (tầng 1, dẫn xuất, chứng cứ; chỉ NumPy/pandas, test `tests/test_demo_kg.py`). Bản D91 thêm `src/finhrm/demo/kg_merged.py` (`MergedDemoKG`) và `src/finhrm/demo/engine_d91.py` (`D91Engine`), kế thừa hai lớp trên; test `tests/test_d91_demo.py`. Trang: `src/finhrm/demo/static/` (`index.html`, `style.css`, `app.js`, `i18n.js`; HTML/CSS/JS thuần, không thư viện ngoài, đồ thị vẽ bằng SVG). Test máy chủ và tiến độ: `tests/test_demo_stream.py`, `tests/test_demo_think.py`.

| API | Nội dung |
|---|---|
| `GET /api/status` | LLM có kết nối, tầng 2 bật, thông tin KG (bản D91 thêm `version`, `merge_level`, `rules`, số cạnh train / soi gương / suy ra, `direction_fix`, `grammar_depth`, `vi_note`) |
| `GET /api/examples` | 270 câu FinLogicQA EN và VI theo loại, kèm DSL chuẩn |
| `POST /api/ask {"question", "lang", "think"}` | câu hỏi → DSL → hai tầng + vết |
| `POST /api/dsl {"dsl"}` | DSL nhập tay → hai tầng + vết |
| `POST /api/ask_stream`, `/api/dsl_stream` | cùng nội dung gửi; trả NDJSON: mỗi dòng một sự kiện tiến độ (`lang`, `llm` start/done theo lần sinh, `check` retry/done, `link`, `tier1`, `tier2`; `queued`, `memo`), dòng cuối `{"stage": "result", "result": …}` (giống `/api/ask`, `/api/dsl`) hoặc `{"stage": "error", …}` |
| `GET /api/evidence?h=&r=&t=` | đoạn 10-K của một cạnh train |

Đo trên laptop RTX 4060: câu đã có trong bộ đệm LLM khoảng 0,2 s (tầng 1 vài ms, tầng 2 khoảng 0,16 s, lần đầu 1,5 s do khởi động kernel); câu mới ở chế độ nhanh thêm khoảng 1 s cho Qwen, ở chế độ suy nghĩ 4,5–15,1 s (15 câu, đo 2026-11-08).

Kiểm giao diện (2026-11-08): Chrome không giao diện điều khiển qua DevTools, máy chủ chạy trong môi trường `finkg` với tầng 1, bộ đệm LLM và llama-server thật, tầng 2 thay bằng điểm ngẫu nhiên chỉ để xem bố cục (bản chạy thử ở scratchpad, không commit): màn hình chào, tiến độ khi Qwen đang suy nghĩ, bốn tab, dẫn chứng, ví dụ, lỗi cú pháp, tiếng Anh + chế độ tối, màn hình 390 px; không có lỗi JavaScript. Chưa thử trong container với B2 thật sau khi làm lại giao diện.
