# Hướng dẫn chấm mẫu kiểm tra FinReflectKG-sub

Dùng cho mẫu phân tầng D22 (`data/finreflectkg_sub/audit/strat_seed20261107/`) và các mẫu sau. Hai mẫu trước (`dev_seed20261103`, `test_seed20261104`) được chấm trước khi có văn bản này, theo cùng các nhãn nhưng không có định nghĩa quan hệ viết ra; khác biệt có chủ ý là `depends_on` (D19) và hai điểm của D30 (`supplies` có đuôi là sản phẩm, `impacted_by` giả định), xem dưới.

**Phiên bản.** v1 (phiên 5): nhãn nháp `audit_draft_claude.tsv`. v2 (D30, phiên 6, sửa sau khi đã thấy nhãn nháp v1): `supplies` nhận đuôi là sản phẩm/dịch vụ; rủi ro giả định ghi thành `impacted_by` là `correct`; thêm cột `hypothetical` và `supplies_tail_product`. Nhãn v2: `audit_draft_claude_v2.tsv`. Script `scripts/finreflectkg_audit_strat_score.py --pre-d30` tính lại theo cách cũ (dòng `correct` có `hypothetical = yes` hoặc `supplies_tail_product = yes` thành `partial`), để báo cả hai số.

## Đơn vị chấm

Một dòng = một cạnh `(đầu, quan hệ, đuôi)` của đồ thị cuối, kèm **một** dòng FinReflectKG gốc làm đại diện và đoạn nguồn của dòng đó. Chỉ chấm theo đoạn nguồn này (không dùng hiểu biết bên ngoài để cứu một cạnh mà đoạn nguồn không nói). Tên nút là tên sau bước gộp (`head_display`, `tail_display`); `co:<mã>` là công ty nộp 10-K. Cạnh `regulates` có `flipped_rows > 0` là cạnh đã đảo chiều theo D18: chấm theo chiều hiện tại của cạnh (cơ quan ở đầu).

## Các cột

- `head_ok`, `tail_ok` (yes/no): nút đầu/đuôi chỉ đúng thực thể được nhắc trong đoạn nguồn (kể cả sau bước gộp tên: gộp nhầm công ty mẹ với công ty con, hay hai thực thể khác nhau, là `no`).
- `relation_ok` (yes/partial/no): đoạn nguồn có nói đúng quan hệ này, đúng chiều không.
- `verdict`:
  - `correct`: đoạn nguồn ủng hộ rõ cạnh, đúng chiều, hai đầu đúng thực thể, nhãn quan hệ đúng theo định nghĩa dưới.
  - `partial`: giữa hai thực thể có một quan hệ thật được đoạn nguồn nói tới, nhưng nhãn không chính xác (bên thuê ghi thành `partners_with`, rủi ro chi phí ghi thành `depends_on` mà không có ý "dùng/phụ thuộc"), hoặc ngược chiều với quan hệ có hướng, hoặc một đầu quá mơ hồ dù có trong đoạn nguồn, hoặc chỉ là dự định/khả năng chưa xảy ra (trừ `impacted_by`, xem định nghĩa dưới).
  - `incorrect`: đoạn nguồn không nói quan hệ nào như vậy giữa hai thực thể, hoặc một đầu sai thực thể, hoặc đầu/đuôi vô nghĩa.
- `error_type`: `none` (khi `correct`), `relation_mislabeled`, `relation_unsupported`, `direction_reversed`, `tail_too_vague`, `head_too_vague`, `tail_wrong`, `head_wrong`, `merge_error`, `other`.
- `depends_on_uses_only` (yes/no/na): chỉ với `depends_on`: `yes` nếu đoạn nguồn chỉ cho thấy đầu **dùng** đuôi mà không có ý phụ thuộc/dựa vào; `na` với quan hệ khác. Cột này cho phép tính lại theo định nghĩa hẹp của hai mẫu trước.
- `hypothetical` (yes/no/na), D30: với `impacted_by`, `yes` nếu đoạn nguồn chỉ nói đầu **có thể** bị đuôi ảnh hưởng (rủi ro giả định: "could be adversely affected by…", "may be disrupted by…"), `no` nếu ảnh hưởng đã xảy ra hoặc được khẳng định; `na` với quan hệ khác.
- `supplies_tail_product` (yes/no/na), D30: với `supplies`, `yes` nếu đuôi là sản phẩm/dịch vụ mà đầu cung cấp (không phải khách hàng), `no` nếu đuôi là khách hàng/bên nhận; `na` với quan hệ khác.
- `label_source` (chỉ ở file nhãn v2): `v1` nếu chép từ `audit_draft_claude.tsv`, `regraded_d30` nếu chấm lại theo D30.
- `note`: một câu, trích ngắn đoạn nguồn làm căn cứ.

## Định nghĩa quan hệ (đầu → đuôi)

| Quan hệ | Đúng khi đoạn nguồn nói |
|---|---|
| `has_stake_in` | đầu sở hữu vốn/lợi ích sở hữu trong đuôi (công ty con, liên doanh, khoản đầu tư cổ phần). Nắm trái phiếu, khoản vay, phơi nhiễm tín dụng: `partial` (nhãn sai). |
| `acquires` | đầu mua (đã mua hoặc đã ký thỏa thuận mua) đuôi hoặc tài sản/mảng của đuôi. |
| `supplies` | đầu cung cấp hàng hóa/dịch vụ cho đuôi (đầu là nhà cung cấp), **hoặc** (D30) đuôi là sản phẩm/dịch vụ mà đầu cung cấp (`supplies_tail_product = yes`). Ngược chiều (đầu là bên mua/bên nhận): `partial`. Lưu ý: với đuôi là sản phẩm, `supplies` chồng lên `produces`; đuôi lẫn họ công ty và hàng hóa. |
| `depends_on` | **D19**: đầu dùng hoặc phụ thuộc vào đuôi (nhà cung cấp, đầu vào, công nghệ, hạ tầng, khách hàng lớn). Chỉ có rủi ro về giá/chi phí của đuôi mà không có ý dùng hay phụ thuộc: `partial`. |
| `partners_with` | hợp tác, liên minh, liên doanh, thỏa thuận hợp tác thương mại hai chiều. Quan hệ mua–bán, thuê–cho thuê thuần túy: `partial` (nhãn sai). |
| `competes_with` | đầu cạnh tranh với đuôi (đối thủ được nêu). |
| `invests_in` | đầu bỏ vốn vào đuôi (dự án, khu vực, công nghệ, công ty). |
| `produces` | đầu sản xuất, phát triển hoặc cung cấp sản phẩm/dịch vụ đuôi như sản phẩm của mình. |
| `operates_in` | đầu có hoạt động (cơ sở, bán hàng, kinh doanh) tại địa điểm/thị trường/ngành đuôi. Chỉ là nơi đăng ký thành lập: `partial`. |
| `member_of` | đầu là thành viên của đuôi (chỉ số, hiệp hội, tập đoàn, mạng lưới). |
| `regulates` | đầu (cơ quan) quản lý, giám sát, cấp phép cho đuôi. |
| `subject_to` | đầu chịu sự điều chỉnh của đuôi (luật, quy định, cơ quan, thuế). |
| `involved_in` | đầu là một bên trong đuôi (vụ kiện, sự kiện, chương trình, giao dịch). |
| `impacted_by` | đầu bị đuôi ảnh hưởng (sự kiện, rủi ro, yếu tố). D30: rủi ro giả định ("could be disrupted by…") cũng là `correct`, ghi `hypothetical = yes`. |
| `impacts` | đầu ảnh hưởng tới đuôi. |
| `causes_shortage_of` | đầu (sự kiện, yếu tố) gây thiếu hụt đuôi. |
| `announces` | đầu công bố đuôi (sản phẩm, giao dịch, chương trình). |

Nhãn do Claude subagent chấm là **nháp**; người dùng duyệt từng dòng (cột `reviewer`) trước khi số được báo cáo.
