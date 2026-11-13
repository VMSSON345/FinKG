# FinKG-VN v1: labelling guide for the test reports (D93 (5))

Frozen before the first label was drafted. The labeller works only from the OCR text of one report and must
not look at the extractor, its outputs, the development labels or any other document.

## Input

- Folder `ocr_annual_financials/<TICKER>/2024/`, one sub-folder per document, each holding `<DOC>_extracted.txt`.
- Document to label: the audited **consolidated** financial statements for fiscal year 2024 (folder name usually
  contains `Hopnhat`, `Hop_nhat` or `HN`). If the ticker has no consolidated statements, the separate (or only) one.
  The title pages decide when the folder name does not.
- Each page starts with a line `===== PAGE n =====`. Tables are HTML kept on one (very long) line. Numbers use the
  Vietnamese convention (`45,66%`, `4.423.912.840.298`). The OCR has diacritic errors and junk lines.

## Output

`tests/fixtures/finkg_vn_gold_test/<TICKER>_2024.json`, UTF-8, this schema (lists may be empty):

```json
{
  "doc_rel": "<TICKER>/2024/<DOC>/<DOC>_extracted.txt",
  "annotator": "claude-subagent draft (pending user review)",
  "page_convention": "n of the '===== PAGE n =====' marker in the OCR text file",
  "reporting_entity": "name as printed",
  "fiscal_year_end": "2024-12-31",
  "subsidiaries": [{"name": "...", "ownership_pct": 100.0, "voting_pct": 100.0, "direct": true, "page": 18}],
  "associates": [{"name": "...", "ownership_pct": 36.16, "voting_pct": 36.16, "direct": true, "jv": false, "page": 19}],
  "shareholders": [{"name": "...", "pct": 45.85, "page": 43}],
  "board": [{"name": "...", "role": "chairman", "independent": null, "left_during_year": false,
             "joined_during_year": false, "date_text": null, "serving_at_fy_end": true, "page": 6}],
  "executives": [{"name": "...", "role": "ceo", "title_as_printed": "Tổng Giám đốc", "left_during_year": false,
                  "joined_during_year": false, "date_text": null, "serving_at_fy_end": true, "page": 7}],
  "supervisory_board": [{"name": "...", "role": "head", "title_as_printed": "Trưởng ban", "left_during_year": false,
                         "joined_during_year": false, "date_text": null, "serving_at_fy_end": true, "page": 6}],
  "auditor": {"name": "...", "page": 9},
  "exchange": {"value": "HOSE", "quote": "...", "page": 2},
  "headquarters": {"province": "Hà Nội", "quote": "...", "page": 5},
  "stated_counts": [{"quote": "... 08 công ty con ...", "page": 17, "consistent_with_annotation": "yes: 5 + 3 = 8"}],
  "notes": ["hard cases, ambiguities, what was excluded and why"]
}
```

## Rules

1. `page` is the number of the `PAGE` marker, not the printed page number.
2. **Subsidiaries**: every entity the report lists as a subsidiary (công ty con) of the group at the fiscal year
   end, direct and indirect (`direct`: true, false, or null when the report does not say). `ownership_pct` is the
   ownership / interest ratio (tỷ lệ sở hữu, tỷ lệ lợi ích), `voting_pct` the voting ratio (tỷ lệ quyền biểu quyết);
   use null when a ratio is not printed. One ratio column only: put it in `ownership_pct`, `voting_pct` null.
   Entities sold, merged or dissolved before the year end are not listed (say so in `notes`). An entity is a
   subsidiary because the report says so, whatever the percentage.
3. **Associates**: associates and joint ventures (công ty liên kết, công ty liên doanh, cơ sở kinh doanh đồng kiểm
   soát) at the year end; `jv` true for joint ventures.
4. Not subsidiaries or associates: other long-term investments (đầu tư góp vốn vào đơn vị khác), related parties
   that are only counterparties, branches and dependent units (chi nhánh, đơn vị phụ thuộc), funds held for trading.
5. Names as printed, with the legal form. Correct an OCR diacritic only when the correct form is certain.
6. **Board** (Hội đồng Quản trị): every member listed; `role` chairman, vice_chairman or member.
   **Executives** (Ban Tổng Giám đốc, Ban Giám đốc, Ban Điều hành): `role` ceo, deputy_ceo, cfo, chief_accountant
   or other. `serving_at_fy_end` is true when the person held the position on the last day of the fiscal year;
   keep the appointment or dismissal text in `date_text`.
7. **Auditor**: the firm that signed the independent auditor's report on these statements.
8. **Exchange**: HOSE, HNX or UPCOM only when the report states where the shares are listed or registered;
   otherwise `{"value": null, "quote": null, "page": null}`.
9. **Headquarters**: province or centrally governed city of the registered head office, with the sentence it
   comes from.
10. Completeness of the subsidiary and associate lists matters most. Search the whole file for `công ty con`,
    `liên kết`, `liên doanh`, `đồng kiểm soát`, `Tỷ lệ`, and read every table of those notes including the
    continuation pages. Compare the result with any sentence that states a count (`stated_counts`).
11. Anything uncertain goes into `notes`, never into a guess.
