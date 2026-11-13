# DSL truy vấn FinLogic (D63 (1))

Ngôn ngữ truy vấn mà bộ phân tích câu hỏi (LLM) sinh ra và hệ thống thực thi. Gốc: EBNF Phụ lục C bản thảo khóa luận của thầy. Mã: `src/finhrm/queries/dsl.py` (phân tích, kiểm tra, biên dịch, sinh văn bản, sinh GBNF), `src/finhrm/queries/linker.py` (nối thực thể), test `tests/test_dsl.py`.

## 1. Cú pháp

```
query    ::= "?" VAR "." [ "∃" varlist ":" ] formula
varlist  ::= VAR { "," VAR }
formula  ::= conj { "∨" conj }
conj     ::= literal { "∧" literal }
literal  ::= [ "¬" ] atom | "(" formula ")"
atom     ::= RELATION [ "⁻¹" ] "(" term "," term ")"
term     ::= VAR | ENTITY
VAR      ::= chữ in hoa, có thể kèm số: X, Y, Z1
RELATION ::= một trong 17 quan hệ của FinReflectKG-sub v1
ENTITY   ::= tên bề mặt trong ngoặc kép, ví dụ "Apple Inc.", "Germany"
```

Khác Phụ lục C ở một điểm: `ENTITY` là **tên bề mặt** như trong câu hỏi, không phải mã thực thể. LLM không biết mã; bộ nối thực thể (mục 4) ánh xạ tên sang KG sau khi phân tích.

`r(a, b)` nghĩa là cạnh `(a, +r, b)` của v1, ví dụ `regulates("FERC", "CMS Energy")`. `r⁻¹(a, b)` ≡ `r(b, a)`.

| Quan hệ | `r(a, b)` nghĩa là |
|---|---|
| `acquires` | a mua (đã mua) b |
| `announces` | a công bố b (sản phẩm, kết quả, kế hoạch, sự kiện) |
| `causes_shortage_of` | a gây thiếu hụt b |
| `competes_with` | a cạnh tranh với b |
| `depends_on` | a phụ thuộc b |
| `has_stake_in` | a nắm cổ phần trong b |
| `impacted_by` | a chịu tác động của b |
| `impacts` | a tác động tới b |
| `invests_in` | a đầu tư vào b |
| `involved_in` | a liên quan tới b (sự kiện, giao dịch, vụ kiện) |
| `member_of` | a là thành viên của b |
| `operates_in` | a hoạt động ở b (nơi, thị trường, ngành) |
| `partners_with` | a hợp tác với b |
| `produces` | a sản xuất b |
| `regulates` | a quản lý b |
| `subject_to` | a chịu sự điều chỉnh của b |
| `supplies` | a cung cấp b |

## 2. Ràng buộc ngữ nghĩa và biên dịch

Kiểm sau phân tích cú pháp (Phụ lục C): biến đáp án không bị lượng từ ∃ và có trong ít nhất một nguyên tử khẳng định; mọi biến dùng đều được khai báo; mọi nguyên tử phủ định nằm trong một hội có literal khẳng định. **Không** kiểm domain/range (v1 không có ràng buộc kiểu).

Bộ biên dịch đưa công thức về **cây truy vấn** gốc ở biến đáp án: mỗi nguyên tử nối biến đang xét với một thực thể (điểm neo) hoặc một biến khác (nút trung gian, biên dịch đệ quy); các literal cùng biến thành phép giao; `∨` thành phép hợp; `¬` thành phần bù của phép chiếu. Cây này chuyển được sang cấu trúc lồng của ULTRA (tầng 2, `to_nested`) và chương trình hậu tố của `SymbolicExecutor` (tầng 1, `to_postfix`). Báo lỗi `not_tree` khi công thức có chu trình, biến không có ràng buộc, hoặc ràng buộc không nối với biến đáp án.

Phủ định chỉ hỗ trợ trên nguyên tử có đầu kia là thực thể (`2in`, `3in`, `inp`, `pin`). `pni` (phủ định một chuỗi hai bước) không viết được trong cú pháp này: với ∃ đặt ở đầu, `¬` chỉ đứng trước một nguyên tử nên `∃X : ¬(r1(A,X) ∧ r2(X,Y))` không có trong ngôn ngữ, và `∃X : r1(A,X) ∧ ¬r2(X,Y)` mang nghĩa khác. FinLogicQA v1 chưa có loại phủ định (D63 (4)).

## 3. Dạng chuẩn và các mức khớp

Dạng chuẩn: biểu thức `("e", ent) | ("p", rel, con) | ("n", con) | ("i", (con...)) | ("u", (con...))` sau khi gộp giao/hợp lồng cùng loại và sắp xếp các nhánh. Khớp chính xác = dạng chuẩn bằng nhau (gồm thực thể đã nối); khớp cấu trúc = bằng nhau khi thay mọi thực thể bằng 0. DSL chuẩn của một truy vấn BetaE do `to_text` sinh (biến trung gian X, Z, W, …).

Ví dụ (loại `up`):

```
What are the things announced by the entities that are among the entities that operate in Life Insurance Industry or among the entities that invest in Healthcare?
?Y . ∃X : announces(X, Y) ∧ (operates_in(X, "Life Insurance Industry") ∨ invests_in(X, "Healthcare"))
```

## 4. Nối thực thể

Bí danh: tên mọi thực thể v1 bỏ tiền tố họ; với 556 công ty nộp `co:<mã>` thêm mã chứng khoán, tên hiển thị và tên bỏ hậu tố pháp lý ("Inc.", "Corporation", …). Tên hiển thị: `scripts/build_display_names.py` từ Wikipedia (danh sách S&P 500, rev 1383776342; lịch sử thành phần, rev 1383679373), 464 từ bảng thành phần, 79 từ bảng thay đổi, 13 ghi tay; kết quả `data/finreflectkg_sub/names/co_display.tsv`.

So khớp: trùng bí danh sau khi viết thường trước; nếu không, rapidfuzz WRatio trên mọi bí danh, lấy top-1. Hai thực thể trùng tên hoàn toàn (đồng âm, ví dụ `sector:information` và `goods:information`) thì chọn thực thể có bậc cao hơn trên đồ thị train. Câu hỏi không phân biệt được đồng âm nên ngay DSL chuẩn cũng chỉ khớp chính xác 264/270 (97,8%) trên FinLogicQA EN v1; mức "khớp so với oracle" so với DSL chuẩn đã qua cùng bộ nối để tách lỗi này khỏi lỗi của LLM.

Tên thực thể trong câu hỏi và DSL chuẩn (`linker.surface`): tên hiển thị cho `co:*`; với nơi, cơ quan, ngành, thị trường: viết hoa chữ đầu mỗi từ, từ viết tắt ≤ 4 ký tự và từ có dấu chấm (U.S.) viết hoa toàn bộ.

## 5. Ngữ pháp GBNF (llama.cpp)

Sinh bằng `dsl.gbnf(Relations(rel2id))`. Ràng buộc cấu trúc và tên quan hệ; thực thể là chuỗi tự do 1–80 ký tự không chứa `"` và xuống dòng; biến là một chữ hoa kèm tối đa một chữ số; khoảng trắng tùy chọn đúng một dấu cách.
