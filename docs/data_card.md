# Data card (bản đầu, cập nhật 2026-11-03)

## OCR BCTC kiểm toán năm — TiniX (`ocr_annual_financials/`)

- Nguồn: Hugging Face `tinixai/ocr_annual_financials`, revision ghim `efd2d198d0e0c9f467bbc7a4682cc27aeb4d290f` (cập nhật 2026-05-26). Giấy phép CC BY-NC 4.0.
- Trên HF: 18.231 file `ocr_results/<TICKER>/<YEAR>/<DOC>/<DOC>_extracted.txt`. Local bỏ tiền tố `ocr_results/`.

### Trạng thái khôi phục

| | Trước (2026-11-03, đầu phiên) | Sau `scripts/recover_ocr.py` |
|---|---|---|
| File local | 18.227 | 18.231 |
| Có nội dung | 8.174 (682 mã, chỉ từ A đến LCD) | **18.231 (1.491 mã)** |
| Rỗng (0 byte) | 10.053 | **0** |
| Có trên HF nhưng thiếu ở local | 4 | **0** |

- 10.053 file rỗng được tải bù và 4 file thiếu được tạo, mỗi file kiểm tra kích thước và hash (sha256 LFS hoặc git blob sha1) trước khi ghi đè nguyên tử. Nhật ký: `data/interim/ocr_recovery_log.tsv`.
- 4 file có tên trên HF chứa `?` (tên đã lỗi mã hóa từ phía nguồn): ABB 2021, ACB 2023 (riêng), SHB 2023 (hợp nhất), VPB 2023 (riêng). Đã tạo ở local với `_` thay `?` (`--include-missing`, `docs/decisions.md` D6).
- 4 thư mục local có tên kết thúc bằng dấu chấm (ALV 2020, BMD 2019, NHT 2020 ×2). Win32 tự cắt dấu chấm cuối, nên mọi mã đọc file phải dùng đường dẫn `\\?\` (đã làm trong `recover_ocr.py` và `extract/ocr_doc.py`).
- Một số "mã" không chuẩn (ví dụ `KhoaVietTiep`, `CathayLife`) và 13 quỹ ETF (`FUE…`). Khoảng 18% file FY2024 không phải BCTC kiểm toán chuẩn (công văn giải trình, soát xét). Cần lọc ở Giai đoạn 2A.

## Nguồn bên ngoài (tải 2026-11-03, Giai đoạn 0)

Tất cả nằm dưới `data/external/` (không commit, không sửa). Mỗi nguồn ghi revision để tải lại đúng bản.

### FinReflectKG (`data/external/finreflectkg/`)

- Nguồn: HF `domyn/FinReflectKG`, revision ghim `81819dfb4c95a96963c9a1848466cdf9612d47c0` (cập nhật 2025-10-06). Giấy phép **CC BY-NC 4.0**. Bài: arXiv:2508.17906.
- 103 file `data/train-000xx-of-00103.parquet`, tổng 1,6 GB, một split `train`. Tải bằng `huggingface_hub.snapshot_download(..., revision=...)`.
- 17.513.372 dòng, 743 mã S&P 500, năm nộp 10-K 2014–2024; mỗi năm chỉ khoảng 340–450 mã. Cột: bộ ba, loại thực thể, ngày bắt đầu/kết thúc, `ticker`, `year`, `source_file`, `page_id`, `chunk_id`, `chunk_text`.
- Vấn đề chất lượng phát hiện khi thống kê (chi tiết `docs/finreflectkg_sub.md`): tên quan hệ là chuỗi tự do (khoảng 28 nghìn giá trị khác nhau, tên chuẩn bị lemmatize thành `supply`, `produce`, `face`…); lemmatize làm hỏng một số mã công ty nộp (`ms`→`m`, `are`→`be`, `has`→`have`); nhiều tên `COMP` là tên chung chung hoặc bịa (`abc corp`, `supplier x`, `techco`) không có trong đoạn nguồn.

### FinDKG (`data/external/findkg/repo/`)

- Nguồn: GitHub `xiaohui-victor-li/FinDKG`, commit `bd75205b7ca15681fb071b2f7ac3d1cdf2044118` (2024-07-24), `git clone` nguyên repo (1,5 MB). Giấy phép repo **GPL-3.0**; README dữ liệu ghi "freely available for academic and research purposes". Không chạy mã trong repo.
- Dữ liệu ở `FinDKG_dataset/`: bộ mặc định `FinDKG/` và bộ lớn `FinDKG-full/`. 13.645 thực thể, 15 quan hệ. Dòng = (chủ thể, quan hệ, đối tượng, mã thời gian, cột bỏ qua); thời gian là **tuần**.

| Bộ | train | valid | test | mã thời gian |
|---|---|---|---|---|
| `FinDKG/` | 119.549 | 11.444 | 13.069 | 0–99 / 100–112 / 113–125 |
| `FinDKG-full/` | 222.732 | 9.404 | 10.013 | 0–233 / 234–246 / 247–260 |

- **Sửa thông tin cũ**: `FinDKG-full/time2id.txt` cho thấy mã 0 = tuần 2018-01-07, mã 260 = 2023-01-01. Như vậy dữ liệu phát hành phủ khoảng **2018–2022**, không phải "WSJ 1999–2023" như đã ghi trong `docs/survey.md` và `CLAUDE.md`. Bộ `FinDKG/` (126 tuần) không có file ánh xạ ngày; nếu cùng điểm gốc thì phủ khoảng 01/2018–06/2020 (chưa xác minh).

### FB15k-237 và NELL995 bản BetaE (`data/external/betae/`)

- Nguồn: `http://snap.stanford.edu/betae/KG_data.zip` (repo `snap-stanford/KGReasoning`, bài BetaE NeurIPS 2020), đúng URL mà loader ULTRA dùng. 1.360.923.913 byte, Last-Modified 2020-10-23, **MD5 `d54f92e2e6a64d7f525b8fe366ab3f50`** (khớp giá trị ghi trong `ultra/datasets_query.py`), SHA-256 `85959742a8d525c0026ad95ca154f327649564938142b43c83f1403b6d5d7caf`.
- Giấy phép: repo KGReasoning theo MIT; FB15k-237 gốc (Toutanova & Chen 2015) do Microsoft phát hành, NELL995 từ NELL. Chỉ dùng cho nghiên cứu, trích dẫn nguồn.
- Giải nén `FB15k-237-betae/` và `NELL-betae/` vào `data/external/betae/kg_data/` (bỏ qua bản FB15k và q2b). FB15k-237: 14.505 thực thể, 474 quan hệ (kể cả nghịch đảo), cạnh train/valid/test 544.230 / 35.052 / 40.876, khớp Bảng 7 của bài UltraQuery.
- Các file `*.pkl` được ULTRA đọc bằng `pickle`; chỉ dùng bản đã kiểm MD5.

### FB15k-237+H (`data/external/fb15k237_h/`)

- Nguồn: bài "Is Complex Query Answering Really Complex?" (Gregucci và cộng sự, ICML 2025, arXiv:2410.12537), repo `april-tools/is-cqa-complex` (GPL-3.0), release `benchs-1.0`, file `iscqa-compl-benchmarks-v1.1.zip` (1.513.980.351 byte, SHA-256 `072d6547e0f8bd9362021afb0895f59d097077b1d5043391da88e7eadd027ad0`). Release còn một asset không tên 1,68 GB; không tải.
- README repo ghi cập nhật 2026-10-11: kết quả `2in` và `2nu1p` được tính lại với file easy-answers của benchmark (issue #1). Khi so số với bảng trong README phải dùng bản sau cập nhật.
- Đã giải nén `new_benchmarks/FB15k-237+H/` (730 MB). `train/valid/test.txt` **trùng từng byte** với FB15k-237 bản BetaE; chỉ bộ truy vấn khác.
- Truy vấn test: 16 cấu trúc (đọc bằng unpickler chỉ cho phép kiểu dựng sẵn): 1p 22.804, 2p 936, 3p 1.461, 4p 2.670, 2i 6.692, 3i 9.615, 4i 20.189, pi 1.586, ip 604, 2u 6.695, up 473, 2in 5.000, 3in 3.057, pin 2.093, inp 2.663, pni 5.000. `4p` và `4i` không có trong `struct2type` của loader ULTRA; đã bổ sung qua lớp `FB15k237HLogicalQuery` (`src/finhrm/ultra_compat.py`). Tập train chỉ có 10 loại BetaE (≤ 3 bước); `4p`, `4i` chỉ ở valid/test. Đây là bộ chính cho RQ3 (D10).

### FIT, truy vấn ngoài cây trên FB15k-237 (`data/external/fit/`, tải 2026-11-04, phiên 11)

- Nguồn: Yin và cộng sự, "Rethinking Complex Queries on Knowledge Graphs with Neural Link Predictors" (FIT, ICLR 2024, arXiv:2304.07063); repo `HKUST-KnowComp/FIT` (mã MIT); dữ liệu trên Google Drive của tác giả, thư mục "EFO1 data" (`1g-brfChvzjagWSdg04KXZ1fUfN4ypDAI`). **Giấy phép dữ liệu không ghi** trong README hay thư mục Drive.
- Đã tải: `FB15k-237_real_EFO1.zip` (165.253.070 byte, SHA-256 `bd9ec6fa3521029105f80fc3a0274586a93680ffe3e25fd51734061274b3b28f`), `DNF_evaluate_EFO1.csv` (`92c9f7bd…6dc0`), `DNF_evaluate_c.csv` (`f5d9bd05…85e8`) vào `download/`; giải nén vào `FB15k-237-EFO1_extracted/`. Chỉ đọc bằng Python của mình, không chạy mã trong gói.
- **Đồ thị trùng BetaE:** chỉ số thực thể và quan hệ trùng BetaE (FIT thay mã Freebase bằng tên đọc được); `train_kg.tsv` trùng từng cạnh `train.txt` của BetaE (544.230 cạnh, kể cả nghịch đảo); `valid_kg.tsv` = train ∪ valid; `test_kg.tsv` = train ∪ valid ∪ test. Vậy `ultraquery.pth` không thấy cạnh test của FIT.
- 23 loại công thức (`DNF_evaluate_EFO1.csv`): `type0000`–`type0013` là 14 loại BetaE; mới: `2m`, `2nm`, `im`, `3mp`, `3pm` (đa cạnh), `2il`, `3il` (lá tồn tại), `3c`, `3cm` (chu trình). Mỗi loại mới có 5.000 truy vấn test.
- **Không có valid cho loại mới** (chỉ `valid_type0000`–`valid_type0012`), **không có truy vấn train cho loại mới** (`train_qaa.json` chỉ có các loại BetaE: FIT không huấn luyện trên loại mới). Muốn huấn luyện hoặc chọn mô hình trên truy vấn chu trình thì phải tự sinh train/valid từ đồ thị train/valid (bộ sinh của FIT `sample_query.py` có chế độ `train`/`valid`: valid lấy đáp án dễ trên train, đáp án khó cần cạnh valid; hoặc bộ sinh của mình), và không đụng test FIT cho tới lần chấm duy nhất.
- Định dạng: JSON `{công thức: [[{biến neo/quan hệ: id}, {"f1": [[đáp án dễ]...]}, {"f1": [[đáp án khó]...]}], ...]}`.

### Truy vấn valid ngoài cây tự sinh cho M0d (`data/fb15k237_nontree/`, 2026-11-04, phiên 12)

- D54, D55 (b): 6 loại của FIT (`2m im 3mp 3pm 3c 3cm`), 5.000 truy vấn mỗi loại, sinh bằng `scripts/gen_nontree_valid.py` (commit `168351e`, seed 20261106) trên đồ thị BetaE FB15k-237: đồ thị đánh giá = train + valid, đồ thị trước = train; quy ước FIT (gắn cả mẫu; |đầy đủ| ≤ 300; 1 ≤ |khó| ≤ 100; không trùng). Không đọc dữ liệu hay test của FIT. 17 phút CPU.
- `valid_m0d.json` SHA-256 `725ccc0e9e267c2d8355360a4bf3c80b6b13477d730beba823abc7828f828deb`; thống kê và số lần loại trong `valid_m0d_meta.json`, `gen.log`. Trung bình số đáp án khó 6,6–10,6, dễ 34–99 mỗi truy vấn.
- Gập chéo: `configs/eval/m0d_folds.json` (2.500/2.500 mỗi loại, seed 20261103). Không có truy vấn train cho loại mới (D54).

### Nguồn có cấu trúc cho bộ phụ `v1_struct` (D73, tải 2026-11-06, phiên 17)

- **Wikipedia "List of S&P 500 companies"** (`data/external/sp500_wikipedia/`): revision hiện tại `1383776342` (2026-11-04, `raw.json`, tải phiên 14) và 4 revision cũ tải qua MediaWiki API (bản cuối cùng trước 00:00 UTC ngày 01/01): `1265285344` (2024-12-26, `rev_before_2025-01-01.json`), `1192789360` (2023-12-31), `1130173030` (2022-12-28), `1062834329` (2021-12-30). Cột dùng: Symbol (sàn suy từ template `NyseSymbol`/`NasdaqSymbol`/`BZX link`), GICS Sector, GICS Sub-Industry, CIK. Nhãn GICS/sàn lấy từ revision mới nhất trước 2025-01-01 còn có mã của công ty (quyết định (f) dưới D73); CIK là hợp qua 5 revision. Mọi revision đọc đủ 503–505 dòng. Giấy phép văn bản Wikipedia: CC BY-SA 4.0 (trích dẫn kèm oldid). GICS® là nhãn hiệu của MSCI Inc. và S&P Global; ta chỉ dùng nhãn phân ngành công khai trên Wikipedia, không dùng tài liệu GICS gốc.
- **SEC EDGAR, Exhibit 21** (`data/external/edgar_ex21/`: `submissions/`, `index/`, `docs/`, `company_tickers.json`): 10-K (không 10-K/A) nộp 2022-01-01..2025-12-31 có kỳ kết thúc ≤ 2024-12-31 (D73 ghi chú (1)) của 556 công ty nộp; 2.000 dòng hồ sơ, 1.945 10-K có EX-21, 1.995 tài liệu `EX-21*`; khoảng 4.600 request, ≤ 5 request/giây, User-Agent có tên và email liên hệ (`FINHRM_HTTP_UA`). Manifest (URL, thời điểm tải, sha256 từng file): `data/finreflectkg_sub/v1_struct/manifests/downloads.jsonl`. Hồ sơ EDGAR là tài liệu công khai do SEC phát hành.
### Mã nền ULTRA (`third_party/ultra/`, git submodule)

- `DeepGraphLearning/ULTRA`, commit `427966ad8ed60420eef034063d44f3153addff90` (2025-02-03), giấy phép MIT. Kèm checkpoint `ckpts/ultraquery.pth`, `ultra_3g/4g/50g.pth`.
- **Lưu ý**: `ultraquery.pth` được huấn luyện trên truy vấn `FB15k237LogicalQuery` (README của ULTRA). Đánh giá nó trên FB15k-237 là đánh giá trong phân phối, **không phải zero-shot**. Các checkpoint ULTRA 3g/4g/50g đều đã thấy đồ thị FB15k-237 khi tiền huấn luyện link prediction.

## Bộ dữ liệu dẫn xuất (Giai đoạn 2, cập nhật 2026-11-03)

### FinReflectKG-sub v1 (`data/finreflectkg_sub/v1/`, chưa đóng băng, dựng lại sau D17–D18)

- Dựng từ FinReflectKG (revision `81819dfb`) theo D8, D13–D15, D17–D18 (bỏ `introduces`, sửa chiều `regulates`): `docs/finreflectkg_sub.md` mục 7–9. 14.526 thực thể, 17 quan hệ (34 kể cả nghịch đảo), 84.939 cạnh (train/valid/test 76.608 / 4.159 / 4.172), 556 công ty nộp. Bản ứng viên trước D17 (15.029 thực thể, 18 quan hệ, 88.170 cạnh) đã xóa; đồ thị trước D17 còn ở `data/finreflectkg_sub/build_pre_d17/`. Gói job02 (`dist/finhrm_job02_9a523d1.zip`) chứa bản ứng viên cũ.
- Truy vấn BetaE 14 loại + `4p`, `4i` (valid/test). Định dạng BetaE (pickle chỉ chứa dict/set/tuple/int/str).
- Độ chính xác cạnh: nhãn nháp trên mẫu seed 20261104 tính lại cho đồ thị sau D17–D18 (95 bộ ba): 0,58 [0,48; 0,67] nghiêm / 0,87 [0,79; 0,93] nới (Wilson 95%); mẫu cũ này hơi lạc quan vì đã dùng để chọn D17–D18. **Ước lượng chính thức lấy từ mẫu phân tầng D22** (seed 20261107, 50 cạnh công ty–công ty + 50 cạnh khác, có trọng số 0,21/0,79), **đã duyệt** (D82; nhãn cuối do người dùng thực hiện, có sự hỗ trợ của Claude và của một công cụ AI khác): 0,66 [0,55; 0,75] nghiêm / 0,91 [0,84; 0,97] nới; theo cách chấm trước D30 0,53 / 0,91; tầng công ty–công ty nghiêm 0,34 (`docs/finreflectkg_sub.md` 8.2, `results/finreflectkg_sub/audit_d22/`).
- `build/regulates_dropped.tsv` (D26): các dòng `regulates` bị đảo/bỏ theo D18, kèm đoạn nguồn; đồ thị không đổi (hash `edges.tsv`).
- Tách valid cho cổng D23/D24: `configs/eval/finreflectkg_sub_v1_valid_split.json` (có hash dữ liệu). Nếu `v1` bị sinh lại, file này phải tạo lại.
- Giấy phép theo nguồn: CC BY-NC 4.0.

### FinReflectKG-sub `v1_struct` (`data/finreflectkg_sub/v1_struct/`, bộ phụ, D73, 2026-11-06)

- = v1 (mọi split, không sửa) + 1.713 cạnh từ nguồn có cấu trúc: 528 `in_gics_sector`, 528 `in_gics_sub_industry`, 129 `sub_industry_of`, 528 `listed_on`; 14.669 nút (+11 `gics_sector`, +129 `gics_sub_industry`, +3 `exchange`), 86.652 cạnh. 795 cặp `has_subsidiary` từ EX-21 chỉ là ứng viên (trượt cổng D73 (8)). **Không** chia train/valid/test, không sinh truy vấn, không dùng cho hệ thống/demo; chỉ cho Chương 3 (ontology) và RQ2 (phép đo tương thích). Chi tiết: `docs/finreflectkg_sub.md` mục 11, `docs/ontology.md`.
- `processed/` (`edges.tsv` có cột `source`, `provenance`; `nodes.tsv`; `gics_lookup.tsv`, `gics.tsv`, `exchanges.tsv` (cột `label_after_snapshot`), `has_subsidiary_candidates.tsv` kèm accession và dòng EX-21 (không trong `edges.tsv`); `ex21_names.tsv` mọi tên EX-21 kèm trạng thái nối; `ex21_filings.tsv`), `mappings/` (`entity_matches.tsv`, `exchange_mapping.tsv`), `reports/` (`pilot_results.json` theo quy tắc revision của D73 (1), lượt đầu `pilot_results_run1.json`, G-a theo quyết định (f) `pilot_results_gics_f.json`, `stats.json`), `manifests/` (`downloads.jsonl`, `MANIFEST.sha256`).
- Tái lập (env `finkg`): `FINHRM_HTTP_UA=... python -I scripts/d73_fetch_wikipedia.py`, `... scripts/d73_fetch_edgar.py`, rồi `python -I scripts/d73_pilot.py`, `python -I scripts/d73_build.py` (chỉ sinh lại nhãn GICS/sàn: `python -I scripts/d73_pilot.py --gics-only` trước `d73_build.py`).
- `has_subsidiary` **không đạt cổng chất lượng D73 (8)**: precision nghiêm có trọng số 0,66 (mẫu 1) và 0,82 [0,69; 0,90] (mẫu dự phòng bậc 1 nhiều từ); nhãn cuối do người dùng gán, có sự hỗ trợ của Claude (`results/v1_struct/audit/gate.json`). Nhãn sàn/GICS lấy từ revision mới nhất trước 2025-01-01 (quyết định (f) dưới D73; 5 công ty vào chỉ số sau 2024 dùng revision 2026-11, cờ `label_after_snapshot`); sàn khớp cạnh `member_of` của v1 0,960 (quy tắc cũ 0,954); revision cuối 2024 chậm với 4 công ty đã đổi sàn theo 10-K (CPB, EVRG, EXPD, LIN). Parser EX-21: recall 0,997, precision 0,949 trên 10 tài liệu (gold do Claude subagent, chưa người duyệt).
- Giấy phép: phần v1 theo FinReflectKG (CC BY-NC 4.0); nhãn GICS/sàn từ Wikipedia (CC BY-SA 4.0); EX-21 từ SEC EDGAR (công khai).
### FinDKG v1 (`data/findkg/v1/`, **đóng băng 2026-11-03**, D20)

- **Đóng băng**: `data/findkg/v1/MANIFEST.sha256` (20 file, `sha256sum` định dạng, kiểm bằng `cd data/findkg/v1 && sha256sum -c MANIFEST.sha256`); SHA-256 của chính manifest: `33e4af11ed2f2158ce93bcfc744a08158bf8ab9fc74de0af47012c84472007c3`. Mã sinh dữ liệu: commit `9a523d1` (`scripts/build_findkg.py`, `scripts/gen_queries.py`, `src/finhrm/queries/sampler.py`). Đã kiểm tái lập: chạy lại hai script ở commit đó vào thư mục tạm cho 18/18 file dữ liệu trùng từng byte (`query_stats.json` chỉ khác đường dẫn và thời gian chạy; `gen_queries.log` là log). File đặt thuộc tính chỉ đọc. Cache ULTRA ghi ở `data/findkg/_processed_v1/` (ngoài thư mục đóng băng, không thuộc manifest). Từ đây không sửa `data/findkg/v1`; lỗi nghiêm trọng thì ghi vào `docs/decisions.md` và tạo `v2`.

- `python scripts/build_findkg.py` rồi `python scripts/gen_queries.py --edges data/findkg/build/edges.tsv --split-col split --nodes data/findkg/build/nodes.tsv --out data/findkg/v1` (D16).
- Bản `FinDKG/` (144.062 bộ bốn, bỏ 751 vòng tự thân) → 92.638 bộ ba tĩnh, 9.513 thực thể, 15 quan hệ. Chia theo thời gian gốc: train 81.775 (tuần 0–99), valid 5.521 và test 5.342 bộ ba **mới** (tuần 100–112, 113–125). Đã bỏ 1.306 cạnh valid và 3.093 cạnh test chạm thực thể chưa có trong train (36% cạnh mới của test).
- Truy vấn: train 48.440 mỗi loại EPFO, 4.844 mỗi loại phủ định; valid/test 5.000 mỗi loại (`1p` 6.424 / 5.784). Truy vấn chỉ qua cạnh công ty–công ty rất ít (3–86 mỗi loại).
- Giấy phép theo repo gốc: GPL-3.0.
