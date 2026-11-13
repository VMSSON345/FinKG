# Các đồ thị tri thức khác đo và đặt ngưỡng chất lượng thế nào (tra nguồn, phiên 31)

Tra ngày 2026-11-11 theo D93 (do). Một subagent Sonnet đọc các tệp PDF nêu ở cột nguồn và chép nguyên văn; Claude
chính **chưa tự đối chiếu lại** với PDF. Trước khi đưa câu trích vào khóa luận phải mở lại nguồn. Tài liệu này chỉ
để viết phần đối chiếu; **ngưỡng 0,9 của FinKG-VN không đổi**.

## 1. Tóm tắt

| Công trình | Cách đo | Con số | Có đo độ phủ không | Có ngưỡng loại không |
|---|---|---|---|---|
| YAGO (2007) | người chấm mẫu ngẫu nhiên theo từng quan hệ, 122–343 dữ kiện mỗi quan hệ, khoảng Wilson α = 5% | "khoảng 95%" (con số nêu ở tóm tắt; bảng báo theo quan hệ) | không | không; là kết quả báo cáo |
| YAGO2 (bản tóm tắt IJCAI 2013) | 26 người chấm 5.864 dữ kiện; chấm tới khi khoảng tin cậy hẹp hơn ±5% | tâm Wilson 95,40% ± 3,69% | không nhắc | không |
| Knowledge Vault (2014) | xác suất đã hiệu chỉnh cho từng bộ ba | 1,6 tỷ bộ ba; 324 triệu ≥ 0,7; 271 triệu ≥ 0,9 ("confident facts") | không | mức cắt 0,9 trên xác suất của mô hình |
| NELL (2010) | người chấm 100 dữ kiện rút từ mỗi giai đoạn trong ba giai đoạn | độ chính xác ước lượng 74% (90%, 71%, 57% theo giai đoạn) | không | không |
| FinReflectKG (2025; D93 (cl)) | bốn luật hình thức, mô hình làm giám khảo so sánh tương đối | 64,8% bộ ba qua cả bốn luật | không | không |

Ba bài tổng quan (Paulheim 2017; Zaveri và cộng sự 2016; Färber và cộng sự 2018), ở các bản đọc được, **không nêu
ngưỡng độ chính xác chuẩn nào**. Công cụ kiểm ontology OOPS! không có ngưỡng số: chỉ xếp lỗi thiết kế theo ba mức
(nghiêm trọng, quan trọng, nhỏ).

## 2. Điều sửa lại so với lời Claude nói theo trí nhớ

- Đúng: YAGO khoảng 95% do người chấm mẫu; Knowledge Vault gọi dữ kiện có xác suất ≥ 0,9 là "confident facts";
  NELL 74%.
- Phải sửa: câu "các công trình trên chỉ báo độ chính xác, không báo độ phủ" đúng với YAGO, Knowledge Vault, NELL,
  FinReflectKG **theo các bản đã đọc**, nhưng **không** được viết thành nhận định chung "độ phủ hiếm khi được đo":
  bài của Paulheim nói việc bổ sung đồ thị thường được đo bằng recall, precision, F-measure, và bài của Färber có đo
  độ đầy đủ so với bộ chuẩn tự dựng.
- Phải thêm: YAGO chỉ chấm các quan hệ suy ra bằng heuristic, và chấm so với đoạn Wikipedia (đúng theo Wikipedia,
  không phải đúng ngoài đời). Con số của Knowledge Vault là xác suất của mô hình, được kiểm hiệu chỉnh, không phải
  tỉ lệ do người chấm.

## 3. Trích nguyên văn (do subagent chép)

**YAGO.** Suchanek, Kasneci, Weikum. "YAGO: A Core of Semantic Knowledge." WWW 2007.
Đọc tại https://suchanek.name/work/publications/www2007.pdf
- Tóm tắt: "Our empirical evaluation of fact correctness shows an accuracy of about 95%."
- Mục 5.1.1: "We presented randomly selected facts of the ontology to human judges… we computed the Wilson interval
  for α = 5%."
- Bảng 1: mỗi quan hệ 122–343 dữ kiện (ví dụ `type` 343 dữ kiện, 94,54% ± 2,36%).

**YAGO2.** Hoffart, Suchanek, Berberich, Weikum. "YAGO2: A Spatially and Temporally Enhanced Knowledge Base from
Wikipedia: Extended Abstract." IJCAI 2013, tr. 3161–3165. Đọc tại https://www.ijcai.org/Proceedings/13/Papers/478.pdf
- Mục 6: "26 judges participated… they evaluated a total number of 5,864 facts… we compute a Wilson confidence
  interval for each evaluated relation. We evaluated until the confidence interval was smaller than ±5%."
- "Wilson center (weighted average over all relations) of 95.40% with a width of ±3.69%."
- Bài đầy đủ (Artificial Intelligence 194 (2013) 28–61) **chưa đọc được**; nguồn thứ cấp nêu cỡ mẫu khác (4.412).

**Knowledge Vault.** Dong, Gabrilovich, Heitz, Horn, Lao, Murphy, Strohmann, Sun, Zhang. "Knowledge Vault: A
Web-Scale Approach to Probabilistic Knowledge Fusion." KDD 2014. Đọc tại https://www.cs.ubc.ca/~murphyk/Papers/kv-kdd14.pdf
- "KV has 1.6B triples, of which 324M have a confidence of 0.7 or higher, and 271M have a confidence of 0.9 or higher."
- Mục 2.1: "About 271M of these facts have an estimated probability of being true above 90%; we call these
  'confident facts'."
- Mục 3.3: "if we collect all the triples that have a predicted probability of 0.9, then we find that about 90% of
  them are indeed true."

**NELL.** Carlson, Betteridge, Kisiel, Settles, Hruschka, Mitchell. "Toward an Architecture for Never-Ending Language
Learning." AAAI 2010. Đọc tại https://www.cs.cmu.edu/~acarlson/papers/carlson-aaai10.pdf
- Tóm tắt: "242,000 beliefs with an estimated precision of 74% after running for 67 days".
- Cách ước lượng: "beliefs from the final KB were randomly sampled and evaluated by several human judges."; 100 dữ
  kiện mỗi giai đoạn, ba giai đoạn (90%, 71%, 57%), lấy trung bình có trọng số.
- Mitchell và cộng sự, "Never-Ending Learning", AAAI 2015 (https://www.cs.cmu.edu/~tom/pubs/NELL_aaai15.pdf): "high
  confidence indicates either that one of NELL's modules assigns a confidence of at least 0.9 to the belief, or that
  multiple modules independently propose the belief."

**Bài tổng quan** (đều đọc ở bản nộp hoặc bản trước xuất bản trên semantic-web-journal.net, không phải bản in):
- Paulheim. "Knowledge graph refinement: A survey of approaches and evaluation methods." Semantic Web 8(3), 489–508,
  2017 (swj1167.pdf): chất lượng "usually measured in recall, precision, and F-measure" (bổ sung) hoặc "accuracy
  and/or AUC" (sửa lỗi); đánh giá hồi cứu "often carried out only on samples".
- Zaveri và cộng sự. "Quality assessment for linked data: A survey." Semantic Web 7(1), 63–93, 2016 (bản nháp 2012,
  swj773.pdf): độ đo "were often not explicitly defined or did not consist of precise statistical measures."
- Färber, Bartscherer, Menne, Rettinger. "Linked data quality of DBpedia, Freebase, OpenCyc, Wikidata, and YAGO."
  Semantic Web 9(1), 77–129, 2018 (swj1465.pdf): "the evaluation of semantic validity is hard, even if a random
  sample set is evaluated manually. Meaningful differences among the KGs might be revealed only when a very large
  sample is evaluated."

**Ontology.** Poveda-Villalón, Suárez-Figueroa, García-Delgado, Gómez-Pérez. "OOPS! (OntOlogy Pitfall Scanner!)" (bản
nộp SWJ, swj989.pdf): không có ngưỡng đạt/trượt bằng số; "depending on the ontology at hand, pitfalls can or cannot
represent an actual error."

## 4. Chưa đối chiếu được

Bài YAGO2 đầy đủ trên Artificial Intelligence; bản in của Zaveri 2016 và Paulheim 2017; bài NELL trên CACM 2018;
bài gốc của Grüninger và Fox về câu hỏi năng lực (chỉ có nguồn thứ cấp); bài OOPS! trên IJSWIS 2014.

## 5. Đặt FinKG-VN vào bối cảnh (nhận định của Claude, chưa duyệt)

- Ngưỡng 0,9 của FinKG-VN là tự đặt (CLAUDE.md mục 6). Nó cùng cỡ với mức cắt 0,9 của Knowledge Vault và thấp hơn
  con số 95% YAGO báo; không công trình nào ở trên coi một con số là chuẩn chung.
- FinKG-VN đòi thêm độ phủ ≥ 0,9 trên tập có nhãn; YAGO, Knowledge Vault, NELL, FinReflectKG không báo độ phủ của
  chính mình.
- FinKG-VN yếu hơn ở hai điểm phải nói rõ: cỡ mẫu (12–24 báo cáo; YAGO2 chấm tới khi khoảng tin cậy hẹp hơn ±5%) và
  nhãn do mô hình ngôn ngữ soạn và kiểm chéo, không có người gán nhãn (YAGO, NELL dùng người chấm).
