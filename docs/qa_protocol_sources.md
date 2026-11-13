# Nguồn về cách tạo tập câu hỏi và cách chấm của hỏi đáp trên đồ thị tri thức (D93 (in))

Ngày tra: 2026-11-11. Do một subagent Sonnet tra theo `docs/finkg_vn_prompts/lookup_qa_sources.md`; mô hình chính chỉ **kiểm chọn mẫu**: 24 đoạn chép (ở S1–S7 và tệp mã của GrailQA) được dò lại trong văn bản mà subagent đã trích từ PDF, tìm thấy 23 (đoạn "presented to 10 workers" của S1 chưa dò ra vì văn bản hai cột bị cắt dòng); mô hình chính không mở lại nguồn trên mạng và không kiểm số mục, số trang. Mọi câu trích phải được mở lại nguồn trước khi đưa vào khóa luận. Văn bản bài lấy từ PDF của ACL Anthology / arXiv, trích bằng `pdftotext` (có thể lệch dấu gạch, ký tự đặc biệt); số trang theo dòng đầu của bài. Câu chép nguyên văn tiếng Anh; phần còn lại do subagent viết. Số mục và số trang trong ngoặc: chắc chắn với S2 (trích đúng tiêu đề mục) và các trang S1 ghi 1332, 1337; với S1 mục 7, S3, S4, S5, S6, S7 số mục là suy từ vị trí trong văn bản trích, có thể lệch một mục, phải kiểm lại khi trích.

## 1. Bảng tóm tắt

| Mã | Thông tin thư mục đã kiểm | Đối chiếu với "theo trí nhớ" |
|---|---|---|
| S1 | Yushi Wang, Jonathan Berant, Percy Liang. "Building a Semantic Parser Overnight". Proceedings of the 53rd ACL and the 7th IJCNLP (Volume 1: Long Papers), pp. 1332–1342, Beijing, July 2015. ACL Anthology P15-1129. | Tác giả: dung ("Wang, Berant, Liang" là Yushi Wang). Tên bài: dung. ACL 2015: dung. |
| S2 | Yu Gu, Sue Kase, Michelle Vanni, Brian Sadler, Percy Liang, Xifeng Yan, Yu Su. "Beyond I.I.D.: Three Levels of Generalization for Question Answering on Knowledge Bases". Proceedings of the Web Conference 2021 (WWW '21), 19–23 April 2021, Ljubljana, ACM, 12 trang. DOI 10.1145/3442381.3449992. arXiv 2011.07743. | Tên bài: dung. WWW 2021 (nay gọi TheWebConf): dung. "Gu và cộng sự": dung. |
| S3 | Shulin Cao, Jiaxin Shi, Liangming Pan, Lunyiu Nie, Yutong Xiang, Lei Hou, Juanzi Li, Bin He, Hanwang Zhang. "KQA Pro: A Dataset with Explicit Compositional Programs for Complex Question Answering over Knowledge Base". Proceedings of the 60th ACL (Volume 1: Long Papers), pp. 6101–6119, 2022. ACL Anthology 2022.acl-long.422. | Tất cả: dung. |
| S4 | Yu Gu, Xiang Deng, Yu Su. "Don't Generate, Discriminate: A Proposal for Grounding Language Models to Real-World Environments". Proceedings of the 61st ACL (Volume 1: Long Papers), pp. 4928–4949, 2023. ACL Anthology 2023.acl-long.270. | Tất cả: dung. |
| S5 | Tianle Li, Xueguang Ma, Alex Zhuang, Yu Gu, Yu Su, Wenhu Chen. "Few-shot In-context Learning for Knowledge Base Question Answering". Proceedings of the 61st ACL (Volume 1: Long Papers), pp. 6966–6980, 2023. ACL Anthology 2023.acl-long.385. | Tất cả: dung. |
| S6 | Yiheng Shu, Zhiwei Yu, Yuhan Li, Börje F. Karlsson, Tingting Ma, Yuzhong Qu, Chin-Yew Lin. "TIARA: Multi-grained Retrieval for Robust Question Answering over Large Knowledge Bases" (tên trên PDF; Crossref ghi "Large Knowledge Base", số ít). Proceedings of EMNLP 2022, pp. 8108–8121, Abu Dhabi, 7–11 December 2022. ACL Anthology 2022.emnlp-main.555; DOI 10.18653/v1/2022.emnlp-main.555. | Tên bài, tác giả đầu, EMNLP 2022: dung. Lưu ý: mã ACL Anthology không phải 694 (subagent thử trước và trúng bài khác). |
| S7 | Haoran Luo, Haihong E, Zichen Tang, Shiyao Peng, Yikai Guo, Wentai Zhang, Chenghao Ma, Guanting Dong, Meina Song, Wei Lin, Yifan Zhu, Luu Anh Tuan. "ChatKBQA: A Generate-then-Retrieve Framework for Knowledge Base Question Answering with Fine-tuned Large Language Models". Findings of the Association for Computational Linguistics: ACL 2024, pp. 2039–2056, 11–16 August 2024. ACL Anthology 2024.findings-acl.122. | Tên bài: dung. "ACL 2024 (Findings?)": dung, là Findings, không phải kỷ yếu chính. |
| S8 | Xem mục 3 (hai công trình, tra chưa sâu). | |

## 2. Từng công trình

### S1. Overnight (Wang, Berant, Liang 2015)

URL đã đọc: https://aclanthology.org/P15-1129.pdf

**(a) Quy trình.** Ngữ pháp sinh dạng logic kèm câu canonical, rồi crowd viết lại thành câu tự nhiên; đúng như trí nhớ.
- Tóm tắt: "First, we use a simple grammar to generate logical forms paired with canonical utterances." và "We then use crowdsourcing to paraphrase these canonical utterances into natural utterances." (Abstract, tr. 1332.)
- Cách làm AMT (Mục 5): "In each AMT task, a worker is presented with four canonical utterances and is asked to reformulate them in natural language or state that they are incomprehensible. Each canonical utterance was presented to 10 workers." (Mục 5, tr. 1337.)
- Hình 1 của bài nêu bước người dựng miền viết từ điển hạt giống (30 phút), ngữ pháp tổng quát sinh dạng logic và câu canonical, crowd viết lại (5 giờ).

**(b) Có kiểm câu viết lại không.** Không có bước kiểm từng câu bằng một nhóm thứ hai; chỉ có (i) gộp trùng, (ii) công kiểm thủ công theo mẫu sau khi đã thu.
- "Paraphrases that share the same canonical utterance are collapsed, while identical paraphrases that have distinct canonical utterances are deleted. This produced a total of 12,602 examples over all domains." (Mục 5, tr. 1337, từ 18.032 phản hồi.)
- "To estimate the level of noise in the data, we manually judged the correctness of 20 examples in each domain, and found that 17% of the utterances were inaccurate." (Mục 5, tr. 1337.) Nguyên nhân bài nêu: nhập nhằng từ vựng của phía họ và sai sót của người làm.
- Tập câu "viết tự do" của miền Calendar (Mục 7.3): "We collected 186 such queries; 5 were spam and discarded."

**(c) Độ đo.** "We evaluated using accuracy, which is the fraction of examples that yield the correct denotation." (Mục 7, tr. 1339–1340.) Đây là độ chính xác theo đáp án (denotation), không so dạng logic.

### S2. GrailQA (Gu và cộng sự, WWW 2021)

URL đã đọc: https://arxiv.org/abs/2011.07743 (trang tóm tắt), https://arxiv.org/pdf/2011.07743 (toàn văn, bản ACM WWW '21), https://raw.githubusercontent.com/dki-lab/GrailQA/main/utils/logic_form_util.py

**(a) Quy trình** (Mục 3.1, Hình 2): sinh dạng logic canonical → sinh viên cao học kiểm dạng logic → sinh viên cao học viết câu canonical, một sinh viên khác kiểm chéo → crowd (AMT) viết lại → crowd kiểm chéo từng câu viết lại. Gần đúng với trí nhớ, nhưng người viết câu canonical không phải máy mẫu mà là người, và có kiểm ở cả hai chặng.
- "The algorithm guarantees some important properties of the generated logical forms such as well-formedness and non-redundancy." (Mục 3.1, sinh dạng logic canonical.)
- "Each canonical logical form is validated by a graduate student against the criterion – could we reasonably expect a real human user to ask this question? ... The overall approval rate at this step is 86.5%."
- "Each validated canonical logical form is annotated with a canonical question by a graduate student, which is then cross-validated by another student to ensure its fidelity and fluency."
- Viết lại: "A crowd worker is presented with a canonical question ... and is tasked to come up with a plausible and natural paraphrase." Kiểm chéo: "Each paraphrase is then judged by multiple independent workers (the original author is excluded) on its fluency and fidelity (i.e., semantic equivalence) to the corresponding canonical question." Bị loại nếu "fidelity approval rate below 75% or fluency approval rate below 60%"; "Overall 17.4% of paraphrases are discarded."
- Kiểm chất lượng thủ công trên mẫu 100 dạng logic: "3 of the 100 canonical questions have mismatching meaning with the canonical logical form, mostly due to misinterpreting the directionality of some relation, and 12 of the 576 paraphrases do not match the corresponding canonical question, leading to 3% error rate of canonical question annotation, 2.1% error rate of paraphrasing, and 5.6% error rate overall." (Mục 3.2, "Quality".) Lưu ý: lỗi chiều quan hệ cũng là lỗi chính của họ.

**(b) Ai viết câu canonical.** Sinh viên cao học "knowledgeable of KBQA and ... trained with detailed materials about the annotation task" (Mục 3.1). Bài ghi rõ họ tiếp nối Su et al. (2016), nơi toàn bộ do "a handful of expert annotators" làm; GrailQA đưa crowd vào chặng viết lại. Họ gọi người viết là sinh viên cao học (không dùng chữ "expert" cho người viết canonical của bản này).

**(c) Định nghĩa exact match của bộ chấm.**
- Bài (Mục 5.1): "exact match accuracy (EM), i.e., the percentage of questions where the predicted and gold logical forms are semantically equivalent. To determine semantic equivalence, we first convert S-expressions back to graph queries and then determine graph isomorphism. Unlike string-based or set-based EM, our graph isomorphism based EM is both sound and complete." Kèm F1 trên tập đáp án.
- Mã bộ chấm (`utils/logic_form_util.py`, đã đọc, không chạy): hàm `same_logical_form` đổi hai biểu thức thành đồ thị rồi dùng `nx.is_isomorphic` (networkx); đầu tệp có `REVERSE = True  # if REVERSE, then reverse relations are also taken into account for semantic EM`; khi dựng đồ thị từ một quan hệ, mã thêm cạnh với quan hệ nghịch đảo lấy từ tệp `ontology/reverse_properties` nếu có. Kết luận (theo mã): có coi quan hệ nghịch đảo là tương đương, nhưng chỉ với các cặp nghịch đảo có trong `reverse_properties` của Freebase.

**(d) Số câu và chia tập.** "64,331 questions" (tóm tắt, Mục 3). "our training/validation/test sets contain about 70%/10%/20% of the data, which correspond to 44,337, 6,763 and 13,231 questions, respectively. For the validation and test sets, 50% of the questions are from held-out domains not covered in training (zero-shot), 25% of the questions correspond to canonical logical forms not covered in training (compositional), and the rest 25% are randomly sampled from training (i.i.d.)." (Mục 5.1.) Tổng 4.969 dạng logic canonical và 29.457 câu viết lại (Mục 3.2).

### S3. KQA Pro (Cao và cộng sự, ACL 2022)

URL đã đọc: https://aclanthology.org/2022.acl-long.422.pdf

**(a) Quy trình.** Mẫu câu máy sinh từ chương trình → crowd viết lại → crowd kiểm → lọc bằng khoảng cách chỉnh sửa. Đúng như trí nhớ.
- "we follow the synthesizing and paraphrasing pipeline in the literature (Wang et al., 2015a; Cao et al., 2020), first synthesize large-scale (canonical question, KoPL, SPARQL) triples, and then paraphrase the canonical questions to natural language questions (NLQs) via crowdsourcing." (Mục 1.)
- Câu canonical sinh bằng mẫu: "we leverage a varied set of templates to cover all the possible queries through random sampling and recursive composing" (Mục 1; Mục 4.2 có bảng mẫu, "locating" và "asking").
- "we release the generated questions on Amazon Mechanical Turk (AMT) and ask the workers to paraphrase them without changing the original meaning ... We allow workers to mark a question as confusing if they cannot understand it or find logical errors. These instances will be removed from our dataset." (Mục 4.3.)
- Kiểm: "After paraphrasing, we evaluate the quality by 5 other workers. They are asked to check whether the paraphrase keeps the original meaning and give a fluency rating from 1 to 5. We reject those paraphrases which fall into one of the following cases: (1) marked as different from the original canonical question by more than 2 workers; (2) whose average fluency rating is lower than 3; (3) having a very small edit distance with the canonical question." (Mục 4.3.)

**(b) Tỉ lệ bị loại ở bước kiểm.** `khong_tim_thay` trong thân bài (tìm các từ reject, discard, removed, kept trong văn bản trích; không thấy tỉ lệ). Phụ lục chưa đọc kỹ từng dòng; chưa kiểm trang web của bộ dữ liệu.

**(c) Độ đo.** Bảng 5 ghi "Accuracy of different models on KQA Pro test set"; định nghĩa chi tiết của accuracy: `khong_tim_thay` trong phần đã đọc. Chia tập: "randomly split KQA Pro to train/valid/test set by 8/1/1, resulting in three sets with 94,376/11,797/11,797 instances" (Mục 5.1); tổng 117.970 mẫu (Mục 4.4).

### S4. Pangu (Gu, Deng, Su, ACL 2023)

URL đã đọc: https://aclanthology.org/2023.acl-long.270.pdf

**(a) Ý chính.** "We propose Pangu, a generic framework for grounded language understanding that capitalizes on the discriminative ability of LMs instead of their generative ability. Pangu consists of a symbolic agent and a neural LM working in a concerted fashion: The agent explores the environment to incrementally construct valid plans, and the LM evaluates the plausibility of the candidate plans to guide the search process." (Abstract.)

**(b) Dữ liệu và độ đo cho KBQA.** Ba bộ: GrailQA, GraphQ, WebQSP (Mục 4.1: "We experiment with three KBQA datasets of different scale and nature"). Bảng 1 báo EM và F1 cho GrailQA và F1 cho các bộ còn lại ("EM F1" ở đầu cột của Bảng 1; "On GRAILQA, Pangu with Codex achieves an overall F1 of 56.3% with only 10 training examples", Mục 4.4). Câu nêu rõ định nghĩa độ đo trong Mục 4: `khong_tim_thay` (chỉ thấy tên cột bảng).

**(c) Few-shot với LLM.** Có. "Pangu also enables, for the first time, effective few-shot in-context learning for KBQA with large LMs such as Codex." (Abstract.) Cài đặt: "We randomly sample 10/100/1,000 training examples from each dataset and use that as the pool for dynamic retrieval." (Mục 4.3.) Trong ngữ cảnh: 10 ví dụ lấy từ kho bằng độ tương tự BM25 theo câu hỏi (Mục 4.4, "10 in-context examples from the pool using BM25-based utterance similarity").

### S5. KB-BINDER (Li và cộng sự, ACL 2023)

URL đã đọc: https://aclanthology.org/2023.acl-long.385.pdf

**(a) Các bước.**
- "Our framework consists of two stages ... In the first stage, we demonstrate a few KBQA questions and their corresponding logical forms as the exemplary pairs for Codex to generate a draft of an unseen question. The draft is a 'preliminary' logical form likely to contain mistakes in both entities and relations." (Mục 1.)
- Nối: "KB-BINDER binds the 'preliminary' entities to the true entity by using a lexicon-based ..." rồi nối quan hệ trong lân cận thực thể đã nối (Mục 1): "we search through the vicinity of the bound entities to bind the 'preliminary' relations".
- Bỏ phiếu: "we repeat the paradigm for K times and adapt the majority vote strategy to decide the final consistent answer and its logical form. We name the model with self-consistency on the top K drafts as KB-BINDER(K)." (Mục 3.2, "Majority Vote".) Bỏ phiếu theo đáp án/dạng logic có thể thực thi, trên các ứng viên được ràng buộc; trích dẫn nguyên văn chỉ nói "the final consistent answer and its logical form".

**(b) "KB-BINDER (6)" và "-R".** "we test the cases with K = 1 and K = 6, and refer to them as KB-BINDER (1) and KB-BINDER (6)" (Mục 4.3): K là số dự thảo hàng đầu dùng cho bỏ phiếu. "-R": "KB-BINDER(K)-R leverages BM25 to retrieve the most similar N questions with the target one as the demonstrations" thay vì chọn ngẫu nhiên từ tập huấn luyện (Mục 3.2, "Retrieved Exemplars"). Số ví dụ: N = 100 (WebQSP, GraphQA), N = 40 (GrailQA), 5 (MetaQA). Mô hình sinh: code-davinci-002; chạy 3 lần lấy trung bình.

**(c) Dữ liệu và độ đo.** Bốn bộ: GrailQA, WebQSP, GraphQA (GraphQ), MetaQA. Độ đo: EM và F1 cho GrailQA ("Overall EM F1", Bảng 2), F1 cho WebQSP/GraphQA, Hits@1 cho MetaQA ("achieves 99.6 % and 96.4 % Hits@1", Mục 4.4). Họ so với mọi hệ trên bảng xếp hạng chính thức "with the same evaluation matrix" (Mục 4.2). Bài ghi phương sai 3 lần chạy: "47.0(±3.8) and 50.6(±4.5) for GrailQA" (KB-BINDER (1) và (6)). Với GrailQA báo cáo trên tập test ẩn của bảng xếp hạng; ablation dùng 500 mẫu dev.

### S6. TIARA (Shu và cộng sự, EMNLP 2022)

URL đã đọc: https://aclanthology.org/2022.emnlp-main.555.pdf; thư mục từ https://api.crossref.org/works?query.bibliographic=TIARA...

**(a) Ý chính.** "we present a new KBQA model, TIARA, which addresses those issues by applying multi-grained retrieval to help the PLM focus on the most relevant KB contexts, viz., entities, exemplary logical forms, and schema items. Moreover, constrained decoding is used to control the output space and reduce generation errors." (Abstract.)

**(b) Giải mã ràng buộc.** Có. "Directly applying the beam search algorithm in the decoding process may generate invalid operators or schema items. The constrained decoding focuses on reducing generation errors on logical form operators and schema items. For operators, only those operator tokens allowed by the s-expression syntax are considered valid during the generation process. For schema items, their tokens are stored in the trie (prefix tree) ..." (Mục 3.4.)

**(c) Độ đo.** "We use the official scripts to evaluate on both datasets. For GrailQA, we use exact match (EM) and F1 score (F1) as metrics. For WebQSP, we report F1 score and hits@1." (Mục 4.1, "Evaluation Metrics".)

### S7. ChatKBQA (Luo và cộng sự, Findings of ACL 2024)

URL đã đọc: https://aclanthology.org/2024.findings-acl.122.pdf

**(a) Ý chính.** "we introduce ChatKBQA, a novel and simple generate-then-retrieve KBQA framework, which proposes first generating the logical form with finetuned LLMs, then retrieving and replacing entities and relations with an unsupervised retrieval method, to improve both generation and retrieval more directly." (Abstract.) Đây là mô hình ngôn ngữ mở được tinh chỉnh (Llama-2, ChatGLM2, Baichuan2), có huấn luyện, không phải few-shot.

**(b) Nơi đăng.** "Findings of the Association for Computational Linguistics: ACL 2024, pages 2039–2056, August 11-16, 2024" (đầu trang bài).

**(c) Độ đo.** "Following previous work (Shu et al., 2022; Yu et al., 2023), we use F1 score, Hits@1, and Accuracy (Acc) to denote coverage of all the answers, single top-ranked answer, and strict exact-match accuracy, respectively." (Mục 5.1, "Evaluation Metrics".) Dữ liệu: WebQSP và ComplexWebQuestions.

## 3. S8 (tra thêm, chưa sâu; chỉ đọc trang tóm tắt)

Hai công trình có LLM trong khâu tạo hoặc kiểm tập hỏi đáp trên KG. Chỉ đọc tóm tắt, chưa đọc quy trình chi tiết; muốn dùng trong khóa luận phải đọc thân bài.

1. Liangliang Zhang, Zhuorui Jiang, Hongliang Chi, Haoyang Chen, Mohammed Elkoumy, Fali Wang, Qiong Wu, Zhengyi Zhou, Shirui Pan, Suhang Wang, Yao Ma. "Diagnosing and Addressing Pitfalls in KG-RAG Datasets: Toward More Reliable Benchmarking" (KGQAGen). arXiv 2505.23495; ghi chú trên arXiv: "Accepted at NeurIPS 2025 Datasets and Benchmarks Track". URL: https://arxiv.org/abs/2505.23495. Câu chép: "KGQAGen combines structured knowledge grounding, LLM-guided generation, and symbolic verification" và mục tiêu "challenging and verifiable QA instances". Cách gọi nguồn gốc câu: câu do LLM sinh trong vòng lặp; kiểm bằng SPARQL (theo kết quả tìm kiếm, chưa mở thân bài). Câu hỏi bắt nguồn từ đồ thị con quanh thực thể hạt giống, không phải rút bộ ba truy vấn logic. Chi tiết quy trình và cách kiểm: `khong_tim_thay` (mới đọc tóm tắt).
2. Lily Hoang, Fiona Liausvia, Yan Liu, Thanh-Son Nguyen. "Semi-Automated Construction of Complex Knowledge Base Question Answering Dataset Using Large Language Model" (MCQA). ECML-PKDD 2024, pp. 230–248; DOI 10.1007/978-3-031-70362-1_14. URL đã đọc: https://mlanthology.org/ecmlpkdd/2024/hoang2024ecmlpkdd-semiautomated (trang tóm tắt, không phải bản chính). Câu chép: "LLM assists in generating question types, question templates, and SPARQL templates". Bước kiểm câu: `khong_tim_thay` trong trang này.

Nhận định tổng quát về S8: chưa tìm được công trình nào mà (i) câu hỏi do LLM viết lại từ câu mẫu và (ii) có kiểm nghĩa bằng người hoặc mô hình, được ghi đủ trong phần đã đọc. Kết quả tìm kiếm còn nhắc CLR-Fact (arXiv 2407.20564; theo kết quả tìm kiếm: lấy truy vấn logic từ KG, đổi sang ngôn ngữ tự nhiên bằng mẫu quan hệ, chưa mở bài) và Q-NL Verifier (chưa đọc).

## 4. Điều phải sửa so với lời nói theo trí nhớ

Nhận định ban đầu: "rút truy vấn → câu mẫu → người viết lại → người khác kiểm là quy trình phổ biến của các bộ dữ liệu cùng loại". Đối chiếu với S1, S2, S3:

| | Rút truy vấn / sinh dạng logic | Câu mẫu (canonical) | Người viết lại | Có kiểm không, bằng gì |
|---|---|---|---|---|
| S1 Overnight | Ngữ pháp tổng quát sinh dạng logic | Ngữ pháp sinh luôn câu canonical ("clumsily") | Crowd AMT, mỗi câu 10 người | Không có bước kiểm từng câu viết lại. Chỉ gộp trùng và một lần công kiểm tay 20 mẫu mỗi miền sau khi thu, báo 17% câu không chính xác. Một câu 5/186 spam loại ở tập viết tự do. |
| S2 GrailQA | Thuật toán sinh ngẫu nhiên (Su et al.) | Người (sinh viên cao học) viết, người khác kiểm chéo; dạng logic cũng do người kiểm trước (duyệt 86,5%) | Crowd AMT, đến khi đủ 5 câu hợp lệ mỗi câu canonical | Có, hai tầng: sinh viên kiểm chéo câu canonical; crowd kiểm chéo từng câu viết lại về độ đúng nghĩa và độ trôi chảy, loại 17,4%. Thêm kiểm tay trên mẫu 100: lỗi 5,6% (3% câu canonical, 2,1% câu viết lại). |
| S3 KQA Pro | Mẫu + lấy mẫu ngẫu nhiên và ghép đệ quy | Máy sinh từ mẫu | Crowd AMT | Có: 5 người khác kiểm nghĩa và độ trôi chảy; còn lọc câu quá giống câu mẫu theo khoảng cách chỉnh sửa; người viết được phép đánh dấu câu "confusing". Tỉ lệ loại: không tìm thấy. |

Kết luận:
- Phần "rút hoặc sinh truy vấn → câu mẫu → người viết lại" đúng cho cả ba, nhưng ở cả ba, người viết lại là crowd thuê trên AMT, không phải một người đơn lẻ. Cả ba đều có một câu mẫu rõ ràng.
- Phần "người khác kiểm" **không đồng đều**: S2 và S3 có kiểm theo từng câu bằng người khác (crowd, nhiều phiếu, có ngưỡng loại); S1 không kiểm từng câu, chỉ gộp trùng và đo nhiễu thủ công trên mẫu nhỏ sau khi thu. Vì vậy "quy trình phổ biến" chỉ nên nói là "chuỗi sinh – câu mẫu – crowd viết lại là khuôn chung (từ Overnight); bước kiểm chéo có ở GrailQA và KQA Pro nhưng không có ở Overnight".
- Khác với ta: ở ba bộ trên, người viết và người kiểm là crowd nhiều người, số lượng lớn, không phải một tác giả; chỉ GrailQA có người kiểm chuyên (sinh viên cao học) cho dạng logic và câu canonical. Ở ba bộ này không đóng băng hệ thống trước khi đọc câu kiểm tra (đó là việc của người làm mô hình, không phải của người dựng bộ dữ liệu); đừng gán bước này cho họ.
- Điểm có thể dùng làm tiền lệ: lỗi hay gặp ở bước viết câu canonical của GrailQA là sai chiều quan hệ ("mostly due to misinterpreting the directionality of some relation"), giống lỗi đảo chiều của ta; bộ chấm GrailQA tính quan hệ nghịch đảo tương đương nếu có trong bảng nghịch đảo của ontology.
- Độ đo: S1 chính xác theo đáp án; S2 EM (đẳng cấu đồ thị) và F1; S3 accuracy; S4, S5, S6 EM và F1 (và Hits@1 cho một số bộ); S7 F1, Hits@1 và Acc (khớp chính xác chặt). Dùng "khớp chính xác dạng logic + F1 tập đáp án" là phù hợp với S2, S4, S5, S6.

## 5. Không tra được

- S3: tỉ lệ câu viết lại bị loại ở bước kiểm; định nghĩa chi tiết của "accuracy" trong bài (chỉ thấy tiêu đề Bảng 5); phụ lục không đọc từng dòng.
- S4: câu nêu định nghĩa độ đo trong Mục 4 (chỉ thấy tên cột EM, F1 trong Bảng 1 và câu "overall F1 of 56.3%").
- S5: không có câu nào nêu tách bạch "bỏ phiếu theo đáp án" so với "theo dạng logic"; chỉ có câu "decide the final consistent answer and its logical form".
- S8: chưa đọc thân bài KGQAGen và MCQA; không có số về tỉ lệ loại hay người kiểm; CLR-Fact và Q-NL Verifier chỉ thấy trong kết quả tìm kiếm.
- Không bị chặn trang nào: WebFetch trả về arXiv và mlanthology; ACL Anthology PDF được tải trực tiếp (`curl`), WebFetch không đọc được PDF nên phải trích văn bản bằng `pdftotext`. Springer, ACM, DBLP, OpenReview, NeurIPS không thử.
- Số lượt tải trang: khoảng 17 (5 WebFetch, 11 tải trực tiếp gồm 8 PDF, Crossref, 2 tệp GitHub, và 1 WebSearch).
