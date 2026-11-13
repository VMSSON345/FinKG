# Ontology của FinKG-VN v1

**Ngày:** 2026-11-11 (phiên 34). **Trạng thái:** nháp của Claude; người dùng đồng ý phạm vi bằng một câu (D93 (gx)); danh sách 18 câu hỏi năng lực được người dùng đồng ý giữ nguyên, kể cả VQ12 ra rỗng (một câu cho cả nhóm, D93 (hg)); người dùng chưa duyệt từng mục của tài liệu.
**Đặc tả máy đọc được:** `configs/data/finkg_vn_ontology.yaml` (lớp, quan hệ, đặc tính, phép kiểm, câu hỏi năng lực, hai bảng đối chiếu). **Tệp OWL:** `results/finkg_vn/ontology/finkg_vn.ttl`.
**Số liệu:** sinh lại bằng `python -I -X utf8 scripts/finkg_vn_ontology.py stats | export | dl-check` → `results/finkg_vn/ontology/` (`stats.{json,md}`, `export_summary.json`, `robot_*.txt`, `dl_check/`).
**Quyết định liên quan:** D93 (7), (8), (dn), (en), (gf), (gm), (gp)–(hc); D94; ontology của FinKG ở `docs/ontology.md` (D73).

## 0. Mục đích, phạm vi, câu hỏi năng lực

**Mục đích.** Mô tả nhóm quan hệ **sở hữu – kiểm soát, lãnh đạo, kiểm toán, niêm yết** giữa các công ty niêm yết Việt Nam, tức đúng nhóm mà ontology của FinKG không dựng được từ 10-K (`docs/ontology.md` mục 9, kết luận): công ty con, công ty liên kết, người đứng đầu, hãng kiểm toán. Hai ontology bổ sung cho nhau; không ontology nào thay được ontology kia.

**Phạm vi.** Công ty có mã trên HOSE hoặc HNX cuối năm 2024 (bản dựng lại của danh sách niêm yết) và các thực thể báo cáo tài chính năm của chúng nêu tên. Ảnh chụp chính là năm 2024 (4.839 nút, 6.872 cạnh lưu, 5.194 cạnh suy ra); đồ thị ba năm 2022–2024 dùng cùng lược đồ, cạnh gắn năm (5.888 nút, 17.326 dòng cạnh), không có cạnh sàn, ngành và cạnh suy ra cho hai năm cũ. **Ngoài phạm vi:** cổ đông lớn, thành viên hội đồng quản trị (người dùng quyết không thêm, D93 (gp)), vay nợ, nhà cung cấp và khách hàng lớn, số liệu tài chính.

**Điểm khác FinKG cần biết khi đọc các số đo.** Ở FinKG, loại thực thể do mô hình đọc từ văn bản nên "mức tuân thủ miền" là phép đo thật (9/15 quan hệ đạt ≥ 0,90). Ở FinKG-VN, loại nút do script dựng đồ thị gán theo cách dựng, nên mức tuân thủ bằng 1 theo cấu trúc và **không phải phép đo**. Phép đo có nghĩa ở đây là các đặc tính đếm trên dữ liệu (mục 5) và số đo chất lượng trích xuất theo lớp (`docs/finkg_vn_quality_rules.md`).

**Câu hỏi năng lực** (18 câu, chọn tay; số phủ chỉ mô tả danh sách này). Mọi câu DSL qua `dsl.parse` / `dsl.check`; 12 câu viết được bằng DSL đã được thực thi trên ảnh chụp 2024 (cạnh lưu cộng cạnh suy ra) bằng hai cách độc lập (hàm tập hợp của script và `SymbolicExecutor`), kết quả trùng 12/12.

| | Câu hỏi | Loại | Trả lời được | Số đáp án |
|---|---|---|---|---|
| VQ01 | FPT có những công ty con nào? | `1p` | có | 97 |
| VQ02 | Công ty liên kết, liên doanh của REE là những công ty nào? | `1p` | có | 19 |
| VQ03 | Ai là chủ tịch hội đồng quản trị của Vinamilk cuối năm 2024? | `1p` | có | 1 |
| VQ04 | Ai đứng đầu điều hành Hòa Phát cuối năm 2024? | `1p` | có | 1 |
| VQ05 | Công ty niêm yết nào có trụ sở ở Đà Nẵng và do Ernst & Young Việt Nam kiểm toán? | `2i` | có | 1 |
| VQ06 | Công ty ngành VNFinancials nào do KPMG Việt Nam kiểm toán? | `2i` | có | 9 |
| VQ07 | Các công ty con của GELEX do những hãng nào kiểm toán? | `2p` | có, thiếu | 1 |
| VQ08 | Những công ty nào nằm trong nhóm công ty của Masan? | `1p`, suy ra | có | 70 |
| VQ09 | Viglacera nằm trong nhóm công ty nào? | `1p`, suy ra | có | 1 |
| VQ10 | Petrolimex kiểm soát những công ty nào, trực tiếp hoặc gián tiếp? | `1p`, suy ra | có | 97 |
| VQ11 | Công ty niêm yết nào có trụ sở ở Quảng Ninh nhưng không do AASC kiểm toán? | `2in` | có | 5 |
| VQ12 | Công ty con nào của Tập đoàn Công nghiệp Cao su Việt Nam dùng chung hãng kiểm toán với tập đoàn? | `pi` | viết được, **0 đáp án** | 0 |
| VQ13 | Công ty con nào của Petrolimex mà tỷ lệ sở hữu dưới 50%? | thuộc tính | chỉ bằng thuộc tính cạnh | – |
| VQ14 | Hãng kiểm toán của FPT năm 2022 và năm 2024 có khác nhau không? | thuộc tính | chỉ bằng năm của cạnh | – |
| VQ15 | Ai là cổ đông lớn (trên 5%) của FPT? | `1p` | không | – |
| VQ16 | Hòa Phát vay những ngân hàng nào? | `1p` | không | – |
| VQ17 | Khách hàng lớn (trên 10% doanh thu) của FPT là ai? | `1p` | không | – |
| VQ18 | Ai là thành viên hội đồng quản trị của FPT? | `1p` | không | – |

Phủ: 12/18 viết được bằng DSL (11 có đáp án), 2 chỉ trả lời được ngoài DSL, 4 không có dữ liệu. Trong sáu câu của Chương 3 mà ontology FinKG không trả lời được (`docs/ontology.md` mục 0), ba dạng trả lời được ở đây cho công ty Việt Nam (công ty con VQ01, người đứng đầu điều hành VQ04, công ty liên kết VQ02); cổ đông lớn (VQ15) vẫn không.

Hai câu lộ giới hạn của dữ liệu, giữ lại vì vậy:
- **VQ07** chỉ ra một hãng vì chỉ ba công ty con của GELEX là nút có mã (VGC, VIT, VHL); công ty con niêm yết mà bảng bí danh không nối được (như GEE) không có cạnh kiểm toán nối vào chuỗi.
- **VQ12** ra rỗng: trong đồ thị, tập đoàn và năm công ty con có mã của nó (DPR, GTA, HRC, PHR, TRC) trỏ tới ba nút hãng kiểm toán có tên khác nhau, nên theo dữ liệu không công ty con nào dùng chung hãng với tập đoàn. Tên hãng của tập đoàn là một tên ngoài danh mục của bộ chấm và có vẻ bị cắt cụt, nên **không khẳng định được** đáp án rỗng là đúng ngoài đời (chưa đối chiếu báo cáo). Giới hạn chung đứng sau: tên hãng ngoài danh mục thành nút riêng theo chuỗi chữ (68 cạnh mang cờ `auditor_not_in_brand_list`), có hãng xuất hiện dưới hai nút. Câu được giữ nguyên dù ra rỗng; không đổi điểm neo sau khi thấy kết quả.

## 1. Lớp

Một nút thuộc đúng một họ, theo tiền tố mã nút. Phân cấp là khái niệm, không lưu trong đồ thị.

| Lớp | Lớp cha | Họ nút (tiền tố) | Số nút 2024 | Định nghĩa |
|---|---|---|---|---|
| Organization | Thing | – | – | pháp nhân: công ty hoặc hãng kiểm toán |
| Company | Organization | `org:` | 2.977 | pháp nhân kinh doanh có tên trong báo cáo; họ `org:` là các công ty không nối được với một mã niêm yết |
| ListedCompany | Company | `co:` | 610 | công ty có mã trên HOSE hoặc HNX cuối 2024; mọi cạnh trích đọc từ báo cáo của một công ty lớp này |
| AuditFirm | Organization | `auditor:` | 31 | hãng ký báo cáo kiểm toán độc lập |
| Person | Thing | `person:` | 1.144 | người giữ chức chủ tịch hoặc đứng đầu điều hành; chỉ có nghĩa trong công ty của người đó, không gộp giữa các công ty |
| Province | Place | `province:` | 52 | tỉnh, thành phố trực thuộc trung ương (trước sắp xếp năm 2025) |
| Exchange | Thing | `exchange:` | 2 | HOSE, HNX |
| VNAllshareSector | Classification | `sector:VN…` | 10 | chỉ số ngành VNAllshare của HOSE (xây theo GICS) |
| HNXSector | Classification | `sector:HNX:` | 13 | nhóm ngành trong danh sách của HNX (bản tải 2026-11-10) |

Rời nhau: {Organization, Person, Place, Exchange, Classification}; {Company, AuditFirm}; {VNAllshareSector, HNXSector}. Hệ quả của việc người không gộp giữa các công ty: câu hỏi "một người giữ chức ở những công ty nào" **không** trả lời được.

## 2. Quan hệ

| Quan hệ | Đầu → đuôi | Nguồn | Cạnh 2024 | Định nghĩa | Đặc tính theo nghĩa | Chất lượng (D94) |
|---|---|---|---|---|---|---|
| `subsidiary_of` | Company → ListedCompany | trích | 2.715 | báo cáo của b liệt kê a là công ty con (trực tiếp hoặc gián tiếp) tại ngày kết thúc năm; không suy từ tỷ lệ | bất đối xứng, phi phản xạ | A ở cả ba lớp (kèm câu bắt buộc của lớp lịch sử) |
| `associate_of` | Company → ListedCompany | trích | 740 | báo cáo của b liệt kê a là công ty liên kết, liên doanh hoặc cơ sở đồng kiểm soát | phi phản xạ | A ở cả ba lớp |
| `chairman_of` | Person → ListedCompany | trích | 596 | a là chủ tịch hội đồng quản trị của b tại ngày kết thúc năm | một người mỗi công ty mỗi năm | A ở cả ba lớp |
| `ceo_of` | Person → ListedCompany | trích | 556 | a đứng đầu điều hành b tại ngày kết thúc năm (định nghĩa rộng, D93 (dn)) | một người mỗi công ty mỗi năm | A lõi; B (cờ `below_recall_threshold`) ở lớp mở rộng và lịch sử |
| `audited_by` | ListedCompany → AuditFirm | trích | 590 | b ký báo cáo kiểm toán độc lập của báo cáo năm của a | một hãng mỗi năm | A ở cả ba lớp |
| `headquartered_in` | ListedCompany → Province | trích | 577 | trụ sở chính đăng ký của a ở b | một tỉnh mỗi năm | A ở cả ba lớp |
| `listed_on` | ListedCompany → Exchange | danh sách | 604 | a niêm yết trên b cuối 2024 (bản dựng lại) | một sàn theo cách dựng | nguồn có cấu trúc; chỉ năm 2024 |
| `in_sector` | ListedCompany → hai lớp ngành | danh sách | 494 | a được xếp vào ngành b | một ngành theo cách dựng | nguồn có cấu trúc; nhánh HNX là nhãn năm 2026; 110/604 mã không có |
| `controls` | ListedCompany → Company | suy ra | 2.737 | a kiểm soát b trực tiếp hoặc qua nhiều tầng | bắc cầu, bất đối xứng | không có mức riêng |
| `in_group` | Company → ListedCompany | suy ra | 2.457 | a nằm trong nhóm công ty của b, b là công ty niêm yết cao nhất của chuỗi kiểm soát **mà đồ thị thấy** | phi phản xạ | không có mức riêng |

Theo nghĩa, công ty mẹ là công ty bất kỳ; trong đồ thị đuôi của `subsidiary_of` luôn là công ty niêm yết lập báo cáo. Tỷ lệ sở hữu và tỷ lệ quyền biểu quyết là **thuộc tính của cạnh** `subsidiary_of`, `associate_of`, không phải quan hệ: tỷ lệ gián tiếp là tích các tỷ lệ, không bắc cầu, và `controls` **không** suy từ tỷ lệ (CLAUDE.md mục 8). Mọi cạnh trích mang năm, ngày kết thúc năm tài chính, tệp và trang nguồn, mức D94 và cờ.

## 3. Luật

```
subsidiary_of(b, a)                           → controls(a, b)
controls(a, b) ∧ controls(b, c)               → controls(a, c)
controls(g, x) ∧ ¬∃y subsidiary_of(g, y)      → in_group(x, g)
```

Chỉ chạy trên ảnh chụp 2024 (`scripts/finkg_vn_rules.py`). Luật thứ ba thay luật hai bậc của bản thảo (Bảng 3.3) theo quyết định của người dùng (D93 (gm)); nó có phủ định nên không phải luật Horn, và kết quả phụ thuộc đồ thị thấy được bao nhiêu: trên mẫu 30 công ty đứng đầu, báo cáo của 4/30 = 0,133 [0,053; 0,297] gọi một pháp nhân khác là công ty mẹ (một lượt đọc do mô hình, không có người; thiên thấp; D93 (gw)), và 13 công ty có hai công ty đứng đầu vì chuỗi bị đứt do nối tên sót (cờ `multi_top`). Trong tệp OWL chỉ có hai tiên đề tương ứng hai luật đầu (`subsidiary_of ⊑ controls⁻¹`, `controls` bắc cầu); luật thứ ba không biểu diễn được trong OWL 2 DL và chỉ ghi dạng chú thích.

## 4. Đối chiếu với ontology của FinKG

| FinKG-VN | FinKG | Mức | Ghi chú |
|---|---|---|---|
| Company, Exchange, Classification, `listed_on` | cùng tên | trùng | `listed_on` chỉ có ở bộ phụ `v1_struct` của FinKG |
| ListedCompany | Filer | gần | cả hai là công ty niêm yết mà báo cáo là nguồn dữ liệu |
| Province | Place | FinKG rộng hơn | Place trộn quốc gia, bang, thành phố |
| VNAllshareSector | GICSSector | gần | rổ chỉ số xây theo GICS, không phải nhãn GICS |
| `in_sector` | `in_gics_sector` | gần | |
| `subsidiary_of` | `has_subsidiary` | gần (nghịch đảo) | ở FinKG chỉ là ứng viên, trượt cổng D73 (8) |
| `associate_of` | `has_stake_in` | liên quan | nghịch đảo và hẹp hơn |
| `headquartered_in` | `operates_in` | FinKG rộng hơn | |
| Person, AuditFirm, HNXSector, `chairman_of`, `ceo_of`, `audited_by`, `controls`, `in_group` | – | không có | FinKG bỏ con người (D8), không có kiểm toán, không có kiểm soát |

Chiều ngược lại, FinKG-VN không có nhóm quan hệ kinh doanh của FinKG (cạnh tranh, cung ứng, phụ thuộc, sản phẩm, quản lý, tác động). Không tiên đề nào nối hai tệp; trong tệp OWL bảng này ghi bằng SKOS (11 dòng).

## 5. Phép kiểm trên dữ liệu (mô tả, không là cổng)

| Phép | Nội dung | Ảnh chụp 2024 | Hai năm cũ |
|---|---|---|---|
| K1 | cạnh có hai đầu đúng miền dự định | 12.066/12.066 (theo cách dựng) | 5.261/5.261; 5.193/5.193 |
| K2 | cặp là công ty con của nhau | 0 | 2022: 1 cặp (ASM – IDI); 2023: 0 |
| K3 | cùng một cặp vừa công ty con vừa liên kết | 0 | 0; 0 |
| K4 | công ty có hơn một chủ tịch cuối năm | 15/581 | 20/525; 8/502 |
| K5 | công ty có hơn một người đứng đầu điều hành | 15/538 | 10/499; 14/465 |
| K6–K9 | hơn một hãng kiểm toán, tỉnh, sàn, ngành | 0 (một tài liệu mỗi mã) | 0 |
| K10 | `controls` có chu trình | không | – |
| K11 | tệp cạnh suy ra so với bao đóng tính lại | trùng 2.737/2.737 | – |
| K12 | mã có hai tỉnh khác nhau trong ba năm | – | 9/558 |
| K13 | cạnh công ty con có tỷ lệ sở hữu dưới 50% | 252/2.533 = 9,9% (182 cạnh không in tỷ lệ) | – |
| K14 | cạnh công ty con có tỷ lệ biểu quyết dưới 50% | 18/2.192 = 0,8% (523 cạnh không in) | – |

Cách đọc: K4, K5 là dấu hiệu trình trích đọc dư (hoặc công ty đổi người trong năm mà bảng in cả hai); các cạnh đó đã mang cờ `multi_chairman`, `multi_ceo`. K12 lẫn chuyển trụ sở thật với đọc sai. K13 **không phải lỗi**: tỷ lệ sở hữu của công ty con gián tiếp là lợi ích của tập đoàn (tích các tỷ lệ) nên có thể dưới 50% dù kiểm soát đủ; K14 mới là các ca kiểm soát không qua đa số phiếu (hoặc cột bị đọc lệch), và là chỗ định nghĩa của ta lệch FIBO (mục 6).

## 6. Ánh xạ sang FIBO

FIBO bản `master_2026Q3`, cùng bản với ontology của FinKG. Một subagent tải 47 tệp RDF của bản phát hành (cùng 12 tệp OMG Commons / LCC bản hiện hành trên omg.org, **không** ghim theo thẻ FIBO) về `data/external/fibo/` và tra trên tệp; Claude kiểm lại 18 IRI bằng `rdflib` trên chính các tệp đó (`results/finkg_vn/ontology/fibo_lookup.{json,md}`, `helper_scripts/verify_fibo.py`). Ghi bằng SKOS, không nhập tiên đề FIBO: nhiều lớp FIBO là **vai trò** (Subsidiary, Auditor, BoardMember).

| Của ta | FIBO | Mức khớp | Ghi chú |
|---|---|---|---|
| Company | `cmns-org:LegalEntity` | gần | dùng lại từ phiên 17 |
| ListedCompany | `fibo-be-le-cb:PubliclyHeldCompany` | gần | dùng lại |
| Exchange | `fibo-fbc-fct-mkt:Exchange` | đúng | dùng lại |
| Classification | `fibo-fnd-arr-cls:IndustrySectorClassifier` | gần | dùng lại |
| Person | `fibo-fnd-aap-ppl:Person` | đúng | |
| AuditFirm | `fibo-be-oac-exec:ExternalAuditor` | gần | FIBO là vai trò, không phải loại tổ chức |
| Province | `cmns-loc:CountrySubdivision` | FIBO rộng hơn | mọi đơn vị hành chính dưới quốc gia |
| `subsidiary_of` | `fibo-be-oac-cctl:isSubsidiaryOf` | gần | **FIBO đòi sở hữu từ 50%** (xem dưới) |
| `controls` | `fibo-be-oac-cctl:isControllingAffiliateOf` | gần | "controls directly, or indirectly through one or more intermediaries" |
| `controls` | `fibo-fnd-rel-rel:controls` | FIBO rộng hơn | "exercises authority or influence over" |
| `in_group` | `fibo-be-oac-cctl:hasGlobalUltimateParent` | liên quan | của ta là công ty cao nhất mà đồ thị thấy, có thể chưa phải cao nhất |
| `chairman_of` | `fibo-be-oac-exec:isDirectorOf` | FIBO rộng hơn | FIBO không có thuật ngữ riêng cho chủ tịch |
| `ceo_of` | `fibo-be-oac-exec:isOfficerOf` | FIBO rộng hơn | FIBO có lớp vai trò ChiefExecutiveOfficer, không có quan hệ riêng |
| `headquartered_in` | `cmns-org:isDomiciledIn` | gần | |
| `listed_on` | `fibo-sec-sec-lst:isTradedOn` | liên quan | dùng lại; FIBO đi qua chứng khoán |
| `in_sector` | `cmns-cls:isClassifiedBy` | FIBO rộng hơn | dùng lại |
| `associate_of`, `audited_by`, hai lớp ngành, tỷ lệ biểu quyết | – | không có | FIBO chỉ có lớp vai trò Affiliate (gồm cả bên kiểm soát và bị kiểm soát), SignificantShareholder, JointVenture; không có quan hệ "được kiểm toán bởi" |

**Chỗ lệch về công ty con (đọc nguyên văn theo D93 (8)).** FIBO: lớp `Subsidiary` là "legal entity that is entirely or majority owned and controlled by another legal entity"; `isSubsidiaryOf` là "is controlled directly, or indirectly through one or more intermediaries and owned at least 50 percent by". Tức FIBO đòi cả kiểm soát lẫn sở hữu từ 50%. FinKG-VN theo việc báo cáo liệt kê là công ty con, tức theo quyền kiểm soát của chuẩn mực kế toán, không theo tỷ lệ vốn. Hai định nghĩa trùng nhau ở phần lớn cạnh và lệch ở các ca kiểm soát dưới đa số: theo K14, 18 trong 2.192 cạnh có in tỷ lệ biểu quyết (0,8%); nếu tính theo tỷ lệ sở hữu thì 9,9% (K13), nhưng con số này gồm cả công ty con gián tiếp. Vì vậy chỉ ghi `skos:closeMatch`, và tỷ lệ sở hữu (ứng với thuộc tính dữ liệu `hasOwnershipPercentage` của FIBO) được giữ làm thuộc tính của cạnh.

**Đọc.** FIBO phủ đúng nhóm khái niệm của FinKG-VN (pháp nhân, kiểm soát, người điều hành, niêm yết): trong 19 thuật ngữ của ta (9 lớp có nút hoặc là lớp phân ngành chung, 10 quan hệ), 15 có thuật ngữ FIBO tương ứng, gồm 13 ở mức đúng, gần hoặc FIBO rộng hơn và 2 ở mức liên quan (`in_group`, `listed_on`); 4 không có (`associate_of`, `audited_by`, hai lớp ngành của Việt Nam). Ở FinKG thì ngược lại: tám quan hệ kinh doanh, vốn chiếm phần lớn số cạnh, không có thuật ngữ FIBO. Phần FIBO không có ở đây là khái niệm của chuẩn mực kế toán (công ty liên kết theo ảnh hưởng đáng kể) và của báo cáo kiểm toán.

## 7. Tệp OWL và phép kiểm

`results/finkg_vn/ontology/finkg_vn.ttl` (Turtle, OWL 2, chỉ có lược đồ): 11 lớp, 10 quan hệ, 18 câu hỏi năng lực, 16 ánh xạ FIBO, 11 ánh xạ sang ontology FinKG; 305 bộ ba; đầu ra tất định. Không gian tên `https://finhrm-kg.example/ontology/finkg-vn#` là tạm.

Lựa chọn mô hình hóa:
- Miền dự định ghi bằng `schema:domainIncludes` / `schema:rangeIncludes`, cùng quy ước với ontology của FinKG.
- Chỉ khai tiên đề **không phụ thuộc năm**: `subsidiary_of` bất đối xứng và phi phản xạ, `associate_of` phi phản xạ, `controls` bắc cầu, `subsidiary_of ⊑ controls⁻¹`. OWL 2 DL không cho khai bất đối xứng hay phi phản xạ trên thuộc tính bắc cầu, nên hai đặc tính đó của `controls` chỉ là chú thích.
- Các đặc tính "một giá trị mỗi năm" (kiểm toán, tỉnh, chủ tịch, người đứng đầu điều hành) **không** khai `owl:FunctionalProperty`: cạnh gắn năm còn thuộc tính OWL thì không, nên một công ty đổi hãng kiểm toán giữa hai năm sẽ bị suy thành hai hãng là một. Chúng được ghi bằng chú thích và đếm ở mục 5.

Kết quả (ROBOT 1.9.11, HermiT, Java 25; kỳ vọng ghi trước ở D93 (gz)):
- `validate-profile --profile DL`: **0 vi phạm**. HermiT trên TBox: nhất quán.
- ABox mẫu (hạt giống 20261127: 240 cạnh lưu, 30 `controls`, 30 `in_group`; 440 cá thể). **Bản A** (TBox như xuất): nhất quán. **Bản B** (đổi sang `rdfs:domain` / `rdfs:range`, giữ tiên đề rời nhau): **nhất quán**, khác FinKG (ở đó bản B không nhất quán vì cạnh không tuân thủ); ở đây điều này chỉ xác nhận loại nút được gán đúng lược đồ, không nói gì về độ đúng của cạnh. **Bản C** (B cộng hai cạnh của cặp ASM – IDI năm 2022, mỗi công ty được báo cáo của công ty kia liệt kê là công ty con): **không nhất quán**, HermiT chỉ ra đúng cặp đó cùng tiên đề bất đối xứng (`dl_check/explain_C.md`). Tức tiên đề bắt được một dị thường có thật của dữ liệu; cả ba kết quả đúng kỳ vọng ghi trước.

## 8. Hạn chế

- Lược đồ nhỏ: 8 quan hệ lưu, đều quanh công ty lập báo cáo; đồ thị là nhiều hình sao rời nhau (cụm liên thông lớn nhất 4,9% số nút của phần sở hữu). Câu hỏi nhiều bước hiếm khi đi xa hơn hai bước.
- Nút không gộp đủ: công ty con niêm yết không nối được với mã (bảng bí danh chỉ nối 129 dòng), hãng kiểm toán ngoài danh mục thành nút riêng, người không gộp giữa các công ty. VQ07 và VQ12 cho thấy hệ quả.
- `in_group` phụ thuộc phần đồ thị thấy được (mục 3). `in_sector` trộn hai hệ phân ngành không so được với nhau.
- Thời gian nằm ở thuộc tính của cạnh, ngoài OWL và ngoài DSL (VQ14).
- Mức tuân thủ miền bằng 1 theo cách dựng; số đo chất lượng thật là các số theo lớp ở `docs/finkg_vn_quality_rules.md`, với nhãn do mô hình ngôn ngữ soạn và kiểm chéo ở các lớp ngoài lớp lõi.
- Đặc tả, câu hỏi năng lực và các mức khớp trong hai bảng đối chiếu do Claude đặt; ánh xạ FIBO do mô hình tra và Claude kiểm IRI trên tệp gốc, **chưa có người am hiểu FIBO xem**.
