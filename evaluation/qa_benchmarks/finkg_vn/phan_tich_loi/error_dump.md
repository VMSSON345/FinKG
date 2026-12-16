# main2: câu không khớp chặt

## v2-2p-07 (2p), n_answers 3
- Q: Các công ty con của Tổng Công ty Viglacera - CTCP đang có những công ty liên kết, liên doanh nào?
- gold: `?Y . ∃X : associate_of(Y, X) ∧ subsidiary_of(X, "Tổng Công ty Viglacera - CTCP")`
  - `main2`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.00 link_only 0.0 err not_tree
    DSL: `?Y . ∃Z : subsidiary_of(Y, "Tổng Công ty Viglacera - CTCP") ∧ associate_of(Y, Z)`
    ent: {"Tổng Công ty Viglacera - CTCP": {"node": "co:VGC", "score": 100.0, "kind": "exact", "nickname": false}}
  - `kbb2`: strict 1.0 relaxed 1.0 exec 1.0 f1 1.00 link_only 0.0 err -
    DSL: `?Y . ∃X : associate_of(Y, X) ∧ subsidiary_of(X, "Tổng Công ty Viglacera - CTCP")`
    ent: 

## v2-2p-11 (2p), n_answers 1
- Q: Các công ty liên kết, liên doanh của Vietnam Airlines (HVN) được kiểm toán bởi những hãng nào?
- gold: `?Y . ∃X : audited_by(X, Y) ∧ associate_of(X, "Tổng Công ty Hàng không Việt Nam - CTCP")`
  - `main2`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.00 link_only 0.0 err -
    DSL: `?Y . ∃X : associate_of("HVN", X) ∧ audited_by(X, Y)`
    ent: {"HVN": {"node": "co:HVN", "score": 100.0, "kind": "exact", "nickname": false}}
  - `kbb2`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.00 link_only 0.0 err -
    DSL: `?Y . associate_of(Y, "Tổng Công ty Hàng không Việt Nam - CTCP")`
    ent: 

## v2-3p-02 (3p), n_answers 1
- Q: Hãng kiểm toán nào kiểm toán cho các đơn vị thuộc nhóm công ty của những doanh nghiệp có trụ sở chính tại An Giang?
- gold: `?Y . ∃X, Z : audited_by(X, Y) ∧ in_group(X, Z) ∧ headquartered_in(Z, "An Giang")`
  - `main2`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.00 link_only 0.0 err -
    DSL: `?W . ∃X, Y, Z : headquartered_in(X, "An Giang") ∧ in_group(X, Y) ∧ in_group(Z, Y) ∧ audited_by(Z, W)`
    ent: {"An Giang": {"node": "province:an giang", "score": 100.0, "kind": "exact", "nickname": false}}
  - `kbb2`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.50 link_only 0.0 err -
    DSL: `?Y . ∃X : audited_by(X, Y) ∧ headquartered_in(X, "An Giang")`
    ent: 

## v2-3p-07 (3p), n_answers 7
- Q: Chủ tịch Hội đồng quản trị của các đơn vị ghi nhận doanh nghiệp đặt trụ sở tại Hà Nội là công ty liên kết, liên doanh gồm những ai?
- gold: `?Y . ∃X, Z : chairman_of(Y, X) ∧ associate_of(Z, X) ∧ headquartered_in(Z, "Hà Nội")`
  - `main2`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.00 link_only 0.0 err semantic
    DSL: `?Y . ∃X : chairman_of(Y, X) ∧ (subsidiary_of(X, Z) ∨ associate_of(X, Z)) ∧ headquartered_in(Z, "Hà Nội")`
    ent: {"Hà Nội": {"node": "province:ha noi", "score": 100.0, "kind": "exact", "nickname": false}}
  - `kbb2`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.00 link_only 0.0 err no_candidate
    DSL: ``
    ent: 

## v2-3p-08 (3p), n_answers 2
- Q: Những doanh nghiệp nào thuộc nhóm công ty của công ty liên kết, liên doanh của các công ty ngành Xây dựng theo phân ngành của HNX?
- gold: `?Y . ∃X, Z : in_group(Y, X) ∧ associate_of(X, Z) ∧ in_sector(Z, "Xây dựng")`
  - `main2`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.00 link_only 0.0 err -
    DSL: `?Z . ∃Y, X : in_group(Z, Y) ∧ associate_of(X, Y) ∧ in_sector(X, "Xây dựng")`
    ent: {"Xây dựng": {"node": "sector:HNX:Xây dựng", "score": 100.0, "kind": "exact", "nickname": false}}
  - `kbb2`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.00 link_only 0.0 err no_candidate
    DSL: ``
    ent: 

## v2-ip-04 (ip), n_answers 1
- Q: Các công ty con của PV Power (POW) được Deloitte Việt Nam kiểm toán thuộc những ngành nào?
- gold: `?Y . ∃X : in_sector(X, Y) ∧ audited_by(X, "Deloitte Việt Nam") ∧ subsidiary_of(X, "Tổng Công ty Điện lực Dầu khí Việt Nam - CTCP")`
  - `main2`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.00 link_only 0.0 err not_tree
    DSL: `?Y . ∃X, Z : subsidiary_of(Y, X) ∧ subsidiary_of(X, "PV Power") ∧ audited_by(Y, "Deloitte Việt Nam") ∧ in_sector(Y, Z)`
    ent: {"PV Power": {"node": "co:POW", "score": 100.0, "kind": "ticker_question", "nickname": false}, "Deloitte Việt Nam": {"node": "auditor:Deloitte Việt Nam", "score": 100.0, "kind": "exact", "nickname": false}}
  - `kbb2`: strict 1.0 relaxed 1.0 exec 1.0 f1 1.00 link_only 0.0 err -
    DSL: `?Y . ∃X : in_sector(X, Y) ∧ subsidiary_of(X, "Tổng Công ty Điện lực Dầu khí Việt Nam - CTCP") ∧ audited_by(X, "Deloitte Việt Nam")`
    ent: 

## v2-ip-07 (ip), n_answers 1
- Q: Những đơn vị nào là công ty liên kết, liên doanh của các công ty thuộc ngành VNIndustrials (VNAllshare) do Petrolimex kiểm soát, trực tiếp hoặc gián tiếp?
- gold: `?Y . ∃X : associate_of(Y, X) ∧ in_sector(X, "VNIndustrials") ∧ controls("Tập đoàn Xăng dầu Việt Nam", X)`
  - `main2`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.00 link_only 0.0 err -
    DSL: `?Y . ∃X : associate_of(Y, X) ∧ controls(X, "Petrolimex") ∧ in_sector(X, "VNIndustrials")`
    ent: {"Petrolimex": {"node": "co:PLX", "score": 100.0, "kind": "exact", "nickname": true}, "VNIndustrials": {"node": "sector:VNIndustrials", "score": 100.0, "kind": "exact", "nickname": false}}
  - `kbb2`: strict 1.0 relaxed 1.0 exec 1.0 f1 1.00 link_only 0.0 err -
    DSL: `?Y . ∃X : associate_of(Y, X) ∧ in_sector(X, "VNIndustrials") ∧ controls("Tập đoàn Xăng dầu Việt Nam", X)`
    ent: 

## v2-up-04 (up), n_answers 19
- Q: Các đơn vị thuộc nhóm công ty của Tập đoàn GELEX hoặc là công ty mẹ của Viglacera Tiên Sơn (VIT) đang có những công ty liên kết, liên doanh nào?
- gold: `?Y . ∃X : associate_of(Y, X) ∧ (in_group(X, "Công ty Cổ phần Tập đoàn GELEX") ∨ subsidiary_of("CÔNG TY CỔ PHẦN VIGLACERA TIÊN SƠN", X))`
  - `main2`: strict 0.0 relaxed 1.0 exec 1.0 f1 1.00 link_only 0.0 err -
    DSL: `?Y . ∃X : associate_of(Y, X) ∧ (in_group(X, "Tập đoàn GELEX") ∨ controls(X, "Viglacera Tiên Sơn (VIT)"))`
    ent: {"Tập đoàn GELEX": {"node": "co:GEX", "score": 90.0, "kind": "fuzzy", "nickname": false}, "Viglacera Tiên Sơn (VIT)": {"node": "co:VIT", "score": 100.0, "kind": "ticker_paren", "nickname": false}}
  - `kbb2`: strict 1.0 relaxed 1.0 exec 1.0 f1 1.00 link_only 0.0 err -
    DSL: `?Y . ∃X : associate_of(Y, X) ∧ (in_group(X, "Công ty Cổ phần Tập đoàn GELEX") ∨ subsidiary_of("CÔNG TY CỔ PHẦN VIGLACERA TIÊN SƠN", X))`
    ent: 

## v2-up-07 (up), n_answers 19
- Q: Những đơn vị nào là công ty liên kết, liên doanh của công ty mẹ của Viglacera Hạ Long (VHL) hoặc của công ty con thuộc Tập đoàn GELEX?
- gold: `?Y . ∃X : associate_of(Y, X) ∧ (subsidiary_of("CTCP Viglacera Hạ Long", X) ∨ subsidiary_of(X, "Công ty Cổ phần Tập đoàn GELEX"))`
  - `main2`: strict 0.0 relaxed 0.0 exec 1.0 f1 1.00 link_only 0.0 err -
    DSL: `?X . ∃Y, Z : ( associate_of(X, Y) ∧ subsidiary_of("Viglacera Hạ Long (VHL)", Y) ) ∨ ( associate_of(X, Z) ∧ controls("Tập đoàn GELEX", Z) )`
    ent: {"Viglacera Hạ Long (VHL)": {"node": "co:VHL", "score": 100.0, "kind": "ticker_paren", "nickname": false}, "Tập đoàn GELEX": {"node": "co:GEX", "score": 90.0, "kind": "fuzzy", "nickname": false}}
  - `kbb2`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.73 link_only 0.0 err -
    DSL: `?Y . ∃X : associate_of(Y, X) ∧ (subsidiary_of(X, "CTCP Viglacera Hạ Long") ∨ subsidiary_of(X, "Công ty Cổ phần Tập đoàn GELEX"))`
    ent: 

## v2-up-10 (up), n_answers 24
- Q: Những doanh nghiệp nào là công ty con của các công ty đặt trụ sở tại Điện Biên hoặc của các công ty con thuộc Tập đoàn Xăng dầu Việt Nam?
- gold: `?Y . ∃X : subsidiary_of(Y, X) ∧ (headquartered_in(X, "Điện Biên") ∨ subsidiary_of(X, "Tập đoàn Xăng dầu Việt Nam"))`
  - `main2`: strict 0.0 relaxed 0.0 exec 1.0 f1 1.00 link_only 0.0 err -
    DSL: `?Y . ∃X : (subsidiary_of(Y, X) ∧ headquartered_in(X, "Điện Biên")) ∨ (subsidiary_of(Y, X) ∧ subsidiary_of(X, "Tập đoàn Xăng dầu Việt Nam"))`
    ent: {"Điện Biên": {"node": "province:dien bien", "score": 100.0, "kind": "exact", "nickname": false}, "Tập đoàn Xăng dầu Việt Nam": {"node": "co:PLX", "score": 100.0, "kind": "exact", "nickname": false}}
  - `kbb2`: strict 1.0 relaxed 1.0 exec 1.0 f1 1.00 link_only 0.0 err -
    DSL: `?Y . ∃X : subsidiary_of(Y, X) ∧ (headquartered_in(X, "Điện Biên") ∨ subsidiary_of(X, "Tập đoàn Xăng dầu Việt Nam"))`
    ent: 

## v2-2in-04 (2in), n_answers 4
- Q: Tìm các công ty do FAC kiểm toán nhưng không có Công ty Cổ phần Công nghệ Sài Gòn Viễn Đông (SVT) là công ty liên kết, liên doanh.
- gold: `?Y . audited_by(Y, "FAC") ∧ ¬associate_of("Công ty Cổ phần Công nghệ Sài Gòn Viễn Đông", Y)`
  - `main2`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.89 link_only 0.0 err -
    DSL: `?Y . audited_by(Y, "FAC") ∧ ¬associate_of(Y, "Công ty Cổ phần Công nghệ Sài Gòn Viễn Đông")`
    ent: {"FAC": {"node": "auditor:FAC", "score": 100.0, "kind": "exact", "nickname": false}, "Công ty Cổ phần Công nghệ Sài Gòn Viễn Đông": {"node": "co:SVT", "score": 100.0, "kind": "ticker_question", "nickname": false}}
  - `kbb2`: strict 1.0 relaxed 1.0 exec 1.0 f1 1.00 link_only 0.0 err -
    DSL: `?Y . audited_by(Y, "FAC") ∧ ¬associate_of("Công ty Cổ phần Công nghệ Sài Gòn Viễn Đông", Y)`
    ent: 

## v2-2in-11 (2in), n_answers 40
- Q: Những doanh nghiệp nào thuộc ngành VNMaterials (VNAllshare) ngoại trừ các công ty kiểm soát, trực tiếp hoặc gián tiếp Phân bón và Hóa chất Dầu khí Miền Trung (PCE)?
- gold: `?Y . in_sector(Y, "VNMaterials") ∧ ¬controls(Y, "CTCP Phân bón và Hóa chất Dầu khí Miền Trung")`
  - `main2`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.99 link_only 0.0 err -
    DSL: `?Y . in_sector(Y, "VNMaterials") ∧ ¬controls("Phân bón và Hóa chất Dầu khí Miền Trung", Y)`
    ent: {"VNMaterials": {"node": "sector:VNMaterials", "score": 100.0, "kind": "exact", "nickname": false}, "Phân bón và Hóa chất Dầu khí Miền Trung": {"node": "co:PCE", "score": 100.0, "kind": "ticker_question", "nickname": false}}
  - `kbb2`: strict 1.0 relaxed 1.0 exec 1.0 f1 1.00 link_only 0.0 err -
    DSL: `?Y . in_sector(Y, "VNMaterials") ∧ ¬controls(Y, "CTCP Phân bón và Hóa chất Dầu khí Miền Trung")`
    ent: 

## v2-3in-01 (3in), n_answers 27
- Q: Những doanh nghiệp có trụ sở tại Hồ Chí Minh thuộc ngành VNIndustrials (VNAllshare) nào không phải là công ty liên kết, liên doanh của Gemadept (GMD)?
- gold: `?Y . headquartered_in(Y, "Hồ Chí Minh") ∧ in_sector(Y, "VNIndustrials") ∧ ¬associate_of(Y, "Công ty Cổ phần Tập đoàn GEMADEPT")`
  - `main2`: strict 0.0 relaxed 0.0 exec 1.0 f1 1.00 link_only 0.0 err -
    DSL: `?Y . headquartered_in(Y, "Hồ Chí Minh") ∧ in_sector(Y, "VNIndustrials") ∧ ¬subsidiary_of(Y, "GMD") ∧ ¬associate_of(Y, "GMD")`
    ent: {"Hồ Chí Minh": {"node": "province:ho chi minh", "score": 100.0, "kind": "exact", "nickname": false}, "VNIndustrials": {"node": "sector:VNIndustrials", "score": 100.0, "kind": "exact", "nickname": false}, "GMD": {"node": "co:GMD", "score": 100.0, "kind": "exact", "nickname": false}}
  - `kbb2`: strict 1.0 relaxed 1.0 exec 1.0 f1 1.00 link_only 0.0 err -
    DSL: `?Y . headquartered_in(Y, "Hồ Chí Minh") ∧ in_sector(Y, "VNIndustrials") ∧ ¬associate_of(Y, "Công ty Cổ phần Tập đoàn GEMADEPT")`
    ent: 

## v2-inp-02 (inp), n_answers 15
- Q: Người đứng đầu điều hành của các doanh nghiệp thuộc ngành Vận tải kho bãi của HNX mà không có Giao nhận Vận tải Ngoại thương (VNT) là công ty liên kết, liên doanh gồm những ai?
- gold: `?Y . ∃X : ceo_of(Y, X) ∧ in_sector(X, "Vận tải kho bãi") ∧ ¬associate_of("CTCP Giao nhận Vận tải Ngoại thương", X)`
  - `main2`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.00 link_only 0.0 err not_tree
    DSL: `?Y . ∃X : (in_sector(X, "Vận tải kho bãi") ∧ ¬associate_of(X, "VNT")) ∧ (ceo_of(Y, X) ∨ chairman_of(Y, X))`
    ent: {"Vận tải kho bãi": {"node": "sector:HNX:Vận tải kho bãi", "score": 100.0, "kind": "exact", "nickname": false}, "VNT": {"node": "co:VNT", "score": 100.0, "kind": "exact", "nickname": false}}
  - `kbb2`: strict 1.0 relaxed 1.0 exec 1.0 f1 1.00 link_only 0.0 err -
    DSL: `?Y . ∃X : ceo_of(Y, X) ∧ in_sector(X, "Vận tải kho bãi") ∧ ¬associate_of("CTCP Giao nhận Vận tải Ngoại thương", X)`
    ent: 

## v2-inp-12 (inp), n_answers 38
- Q: Ai là người đứng đầu điều hành của các doanh nghiệp ngành VNMaterials (VNAllshare) ngoại trừ công ty đứng đầu nhóm công ty của Bao bì Dầu khí Việt Nam (PBP)?
- gold: `?Y . ∃X : ceo_of(Y, X) ∧ in_sector(X, "VNMaterials") ∧ ¬in_group("CTCP Bao bì Dầu khí Việt Nam", X)`
  - `main2`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.99 link_only 0.0 err -
    DSL: `?Y . ∃X : ceo_of(Y, X) ∧ in_sector(X, "VNMaterials") ∧ ¬in_group(X, "PBP")`
    ent: {"VNMaterials": {"node": "sector:VNMaterials", "score": 100.0, "kind": "exact", "nickname": false}, "PBP": {"node": "co:PBP", "score": 100.0, "kind": "exact", "nickname": false}}
  - `kbb2`: strict 1.0 relaxed 1.0 exec 1.0 f1 1.00 link_only 0.0 err -
    DSL: `?Y . ∃X : ceo_of(Y, X) ∧ in_sector(X, "VNMaterials") ∧ ¬in_group("CTCP Bao bì Dầu khí Việt Nam", X)`
    ent: 

## v2-pin-02 (pin), n_answers 1
- Q: Đơn vị nào là công ty liên kết, liên doanh của công ty mẹ của An Tiến Industries (HII), nhưng không phải là công ty liên kết, liên doanh của An Phát Holdings (APH)?
- gold: `?Y . ∃X : associate_of(Y, X) ∧ subsidiary_of("Công ty Cổ phần An Tiến Industries", X) ∧ ¬associate_of(Y, "Công ty Cổ phần Tập đoàn An Phát Holdings")`
  - `main2`: strict 0.0 relaxed 1.0 exec 1.0 f1 1.00 link_only 0.0 err -
    DSL: `?Y . ∃X : associate_of(Y, X) ∧ controls(X, "An Tiến Industries (HII)") ∧ ¬associate_of(Y, "An Phát Holdings (APH)")`
    ent: {"An Tiến Industries (HII)": {"node": "co:HII", "score": 100.0, "kind": "ticker_paren", "nickname": false}, "An Phát Holdings (APH)": {"node": "co:APH", "score": 100.0, "kind": "ticker_paren", "nickname": false}}
  - `kbb2`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.00 link_only 0.0 err -
    DSL: `?Y . ∃X : subsidiary_of(X, Y) ∧ associate_of(X, "Công ty Cổ phần An Tiến Industries") ∧ ¬associate_of(Y, "Công ty Cổ phần Tập đoàn An Phát Holdings")`
    ent: 

## v2-pin-05 (pin), n_answers 1
- Q: Doanh nghiệp nào đang kiểm soát, trực tiếp hoặc gián tiếp các công ty thuộc ngành VNFinancials (VNAllshare), nhưng không phải là công ty đứng đầu nhóm công ty của Bảo hiểm Quân đội (MIG)?
- gold: `?Y . ∃X : controls(Y, X) ∧ in_sector(X, "VNFinancials") ∧ ¬in_group("Tổng Công ty Cổ phần Bảo hiểm Quân đội", Y)`
  - `main2`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.67 link_only 0.0 err -
    DSL: `?X . ∃Y : controls(X, Y) ∧ in_sector(Y, "VNFinancials") ∧ ¬in_group(X, "Bảo hiểm Quân đội (MIG)")`
    ent: {"VNFinancials": {"node": "sector:VNFinancials", "score": 100.0, "kind": "exact", "nickname": false}, "Bảo hiểm Quân đội (MIG)": {"node": "co:MIG", "score": 100.0, "kind": "ticker_paren", "nickname": false}}
  - `kbb2`: strict 1.0 relaxed 1.0 exec 1.0 f1 1.00 link_only 0.0 err -
    DSL: `?Y . ∃X : controls(Y, X) ∧ in_sector(X, "VNFinancials") ∧ ¬in_group("Tổng Công ty Cổ phần Bảo hiểm Quân đội", Y)`
    ent: 

## v2-pin-10 (pin), n_answers 7
- Q: Ai là người đứng đầu điều hành của các công ty thuộc ngành Hoạt động chuyên môn, khoa học và công nghệ;hành chính và dịch vụ hỗ trợ của HNX, trừ người đứng đầu điều hành của Tập đoàn Giáo dục Trí Việt (CAR)?
- gold: `?Y . ∃X : ceo_of(Y, X) ∧ in_sector(X, "Hoạt động chuyên môn, khoa học và công nghệ;hành chính và dịch vụ hỗ trợ") ∧ ¬ceo_of(Y, "Công ty cổ phần Tập đoàn Giáo dục Trí Việt")`
  - `main2`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.93 link_only 0.0 err -
    DSL: `?Y . ∃X : ceo_of(Y, X) ∧ in_sector(X, "Hoạt động chuyên môn, khoa học và công nghệ; hành chính và dịch vụ hỗ trợ") ∧ ¬subsidiary_of(X, "Tập đoàn Giáo dục Trí Việt")`
    ent: {"Hoạt động chuyên môn, khoa học và công nghệ; hành chính và dịch vụ hỗ trợ": {"node": "sector:HNX:Hoạt động chuyên môn, khoa học và công nghệ;hành chính và dịch vụ hỗ trợ", "score": 99.31, "kind": "fuzzy", "nickname": false}, "Tập đoàn Giáo dục Trí Việt": {"node": "co:CAR", "score": 100.0, "kind": "ticker_question", "nickname": false}}
  - `kbb2`: strict 1.0 relaxed 1.0 exec 1.0 f1 1.00 link_only 0.0 err -
    DSL: `?Y . ∃X : ceo_of(Y, X) ∧ in_sector(X, "Hoạt động chuyên môn, khoa học và công nghệ;hành chính và dịch vụ hỗ trợ") ∧ ¬ceo_of(Y, "Công ty cổ phần Tập đoàn Giáo dục Trí Việt")`
    ent: 

## v2-pin-11 (pin), n_answers 22
- Q: Những doanh nghiệp nào là công ty mẹ của các công ty niêm yết trên HNX, nhưng bản thân không thuộc ngành VNMaterials của VNAllshare?
- gold: `?Y . ∃X : subsidiary_of(X, Y) ∧ listed_on(X, "HNX") ∧ ¬in_sector(Y, "VNMaterials")`
  - `main2`: strict 0.0 relaxed 1.0 exec 1.0 f1 1.00 link_only 0.0 err -
    DSL: `?Y . ∃X : controls(Y, X) ∧ listed_on(X, "HNX") ∧ ¬in_sector(Y, "VNMaterials")`
    ent: {"HNX": {"node": "exchange:HNX", "score": 100.0, "kind": "exact", "nickname": false}, "VNMaterials": {"node": "sector:VNMaterials", "score": 100.0, "kind": "exact", "nickname": false}}
  - `kbb2`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.00 link_only 0.0 err -
    DSL: `?Y . ∃X : associate_of(Y, X) ∧ listed_on(X, "HNX") ∧ ¬in_sector(Y, "VNMaterials")`
    ent: 

# main1: câu link_only hoặc khác main2 về strict

## v2-2i-05
- Q: Tìm các doanh nghiệp do Deloitte Việt Nam kiểm toán đồng thời chịu sự kiểm soát, trực tiếp hoặc gián tiếp của Đạm Phú Mỹ (DPM).
- anchors: [('auditor:Deloitte Việt Nam', 'Deloitte Việt Nam'), ('co:DPM', 'Tổng Công ty Phân bón và Hóa chất Dầu khí - Công ty Cổ phần')]
  - `main1`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.00 link_only 1.0 err -
    DSL: `?Y . audited_by(Y, "Deloitte Việt Nam") ∧ controls("Đạm Phú Mỹ", Y)`
    ent: {"Deloitte Việt Nam": {"node": "auditor:Deloitte Việt Nam", "score": 100.0, "kind": "exact"}, "Đạm Phú Mỹ": {"node": "co:PMP", "score": 90.0, "kind": "fuzzy"}}
  - `main2`: strict 1.0 relaxed 1.0 exec 1.0 f1 1.00 link_only 0.0 err -
    DSL: `?Y . audited_by(Y, "Deloitte Việt Nam") ∧ controls("Đạm Phú Mỹ", Y)`
    ent: {"Deloitte Việt Nam": {"node": "auditor:Deloitte Việt Nam", "score": 100.0, "kind": "exact", "nickname": false}, "Đạm Phú Mỹ": {"node": "co:DPM", "score": 100.0, "kind": "ticker_question", "nickname": false}}

## v2-ip-11
- Q: Những ai là Chủ tịch HĐQT của các công ty do CPA Việt Nam kiểm toán và chịu sự kiểm soát, trực tiếp hoặc gián tiếp của Petrolimex?
- anchors: [('auditor:CPA Việt Nam', 'CPA Việt Nam'), ('co:PLX', 'Tập đoàn Xăng dầu Việt Nam')]
  - `main1`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.00 link_only 1.0 err -
    DSL: `?Y . ∃X : audited_by(X, "CPA Việt Nam") ∧ controls("Petrolimex", X) ∧ chairman_of(Y, X)`
    ent: {"CPA Việt Nam": {"node": "auditor:CPA Việt Nam", "score": 100.0, "kind": "exact"}, "Petrolimex": {"node": "co:PGC", "score": 95.0, "kind": "fuzzy"}}
  - `main2`: strict 1.0 relaxed 1.0 exec 1.0 f1 1.00 link_only 0.0 err -
    DSL: `?Y . ∃X : audited_by(X, "CPA Việt Nam") ∧ controls("Petrolimex", X) ∧ chairman_of(Y, X)`
    ent: {"CPA Việt Nam": {"node": "auditor:CPA Việt Nam", "score": 100.0, "kind": "exact", "nickname": false}, "Petrolimex": {"node": "co:PLX", "score": 100.0, "kind": "exact", "nickname": true}}

## v2-2u-02
- Q: Những đơn vị nào thuộc nhóm công ty của Transimex (TMS) hoặc là công ty liên kết, liên doanh của Vinafreight (VNF)?
- anchors: [('co:TMS', 'Công ty Cổ phần Transimex'), ('co:VNF', 'CTCP Vinafreight')]
  - `main1`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.95 link_only 1.0 err -
    DSL: `?Y . in_group(Y, "Transimex (TMS)") ∨ associate_of(Y, "Vinafreight (VNF)")`
    ent: {"Transimex (TMS)": {"node": "co:TMS", "score": 90.0, "kind": "fuzzy"}, "Vinafreight (VNF)": {"node": "co:NAF", "score": 90.0, "kind": "fuzzy"}}
  - `main2`: strict 1.0 relaxed 1.0 exec 1.0 f1 1.00 link_only 0.0 err -
    DSL: `?Y . in_group(Y, "Transimex (TMS)") ∨ associate_of(Y, "Vinafreight (VNF)")`
    ent: {"Transimex (TMS)": {"node": "co:TMS", "score": 100.0, "kind": "ticker_paren", "nickname": false}, "Vinafreight (VNF)": {"node": "co:VNF", "score": 100.0, "kind": "ticker_paren", "nickname": false}}

## v2-2u-08
- Q: Tìm các đơn vị do Kinh Bắc (KBC) kiểm soát, trực tiếp hoặc gián tiếp hoặc là công ty liên kết, liên doanh của SaigonTel (SGT).
- anchors: [('co:KBC', 'Tổng Công ty Phát triển Đô Thị Kinh Bắc – Công ty Cổ phần'), ('co:SGT', 'Công ty Cổ phần Công nghệ Viễn thông Sài Gòn')]
  - `main1`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.87 link_only 0.0 err -
    DSL: `?Y . controls("Kinh Bắc", Y) ∨ associate_of("SaigonTel", Y)`
    ent: {"Kinh Bắc": {"node": "co:KBC", "score": 90.0, "kind": "fuzzy"}, "SaigonTel": {"node": "org:dautubatdongsansaigontel", "score": 90.0, "kind": "fuzzy"}}
  - `main2`: strict 1.0 relaxed 1.0 exec 1.0 f1 1.00 link_only 0.0 err -
    DSL: `?Y . controls("Kinh Bắc", Y) ∨ associate_of(Y, "SaigonTel")`
    ent: {"Kinh Bắc": {"node": "co:KBC", "score": 100.0, "kind": "ticker_question", "nickname": false}, "SaigonTel": {"node": "co:SGT", "score": 100.0, "kind": "ticker_question", "nickname": false}}

## v2-2u-11
- Q: Những doanh nghiệp nào có trụ sở tại Bà Rịa - Vũng Tàu hoặc chịu sự kiểm soát, trực tiếp hoặc gián tiếp của DIC Corp (DIG)?
- anchors: [('province:ba ria vung tau', 'Bà Rịa - Vũng Tàu'), ('co:DIG', 'Tổng Công ty Cổ phần Đầu tư Phát triển Xây dựng')]
  - `main1`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.69 link_only 0.0 err -
    DSL: `?Y . headquartered_in(Y, "Bà Rịa - Vũng Tàu") ∨ controls(Y, "DIC Corp")`
    ent: {"Bà Rịa - Vũng Tàu": {"node": "province:ba ria vung tau", "score": 100.0, "kind": "exact"}, "DIC Corp": {"node": "org:dautuphattriendothivakhucongnghiepdic", "score": 85.5, "kind": "fuzzy"}}
  - `main2`: strict 1.0 relaxed 1.0 exec 1.0 f1 1.00 link_only 0.0 err -
    DSL: `?Y . headquartered_in(Y, "Bà Rịa - Vũng Tàu") ∨ controls("DIC Corp", Y)`
    ent: {"Bà Rịa - Vũng Tàu": {"node": "province:ba ria vung tau", "score": 100.0, "kind": "exact", "nickname": false}, "DIC Corp": {"node": "co:DIG", "score": 100.0, "kind": "ticker_question", "nickname": false}}

## v2-up-03
- Q: Những ai là Chủ tịch HĐQT của các công ty ngành Khai khoáng và Dầu khí của HNX hoặc là công ty liên kết, liên doanh của Petrolimex?
- anchors: [('sector:HNX:Khai khoáng và Dầu khí', 'Khai khoáng và Dầu khí'), ('co:PLX', 'Tập đoàn Xăng dầu Việt Nam')]
  - `main1`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.95 link_only 1.0 err -
    DSL: `?Y . ∃X : chairman_of(Y, X) ∧ (in_sector(X, "Khai khoáng và Dầu khí") ∨ associate_of(X, "Petrolimex"))`
    ent: {"Khai khoáng và Dầu khí": {"node": "sector:HNX:Khai khoáng và Dầu khí", "score": 100.0, "kind": "exact"}, "Petrolimex": {"node": "co:PGC", "score": 95.0, "kind": "fuzzy"}}
  - `main2`: strict 1.0 relaxed 1.0 exec 1.0 f1 1.00 link_only 0.0 err -
    DSL: `?Y . ∃X : chairman_of(Y, X) ∧ (in_sector(X, "Khai khoáng và Dầu khí") ∨ associate_of(X, "Petrolimex"))`
    ent: {"Khai khoáng và Dầu khí": {"node": "sector:HNX:Khai khoáng và Dầu khí", "score": 100.0, "kind": "exact", "nickname": false}, "Petrolimex": {"node": "co:PLX", "score": 100.0, "kind": "exact", "nickname": true}}

## v2-up-08
- Q: Ai giữ chức người đứng đầu điều hành tại các công ty do PwC Việt Nam kiểm toán hoặc là công ty liên kết, liên doanh của Petrolimex?
- anchors: [('auditor:PwC Việt Nam', 'PwC Việt Nam'), ('co:PLX', 'Tập đoàn Xăng dầu Việt Nam')]
  - `main1`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.96 link_only 1.0 err -
    DSL: `?Y . ∃X : (audited_by(X, "PwC Việt Nam") ∨ associate_of(X, "Petrolimex")) ∧ ceo_of(Y, X)`
    ent: {"PwC Việt Nam": {"node": "auditor:PwC Việt Nam", "score": 100.0, "kind": "exact"}, "Petrolimex": {"node": "co:PGC", "score": 95.0, "kind": "fuzzy"}}
  - `main2`: strict 1.0 relaxed 1.0 exec 1.0 f1 1.00 link_only 0.0 err -
    DSL: `?Y . ∃X : (audited_by(X, "PwC Việt Nam") ∨ associate_of(X, "Petrolimex")) ∧ ceo_of(Y, X)`
    ent: {"PwC Việt Nam": {"node": "auditor:PwC Việt Nam", "score": 100.0, "kind": "exact", "nickname": false}, "Petrolimex": {"node": "co:PLX", "score": 100.0, "kind": "exact", "nickname": true}}

## v2-up-12
- Q: Các doanh nghiệp niêm yết trên sàn HNX hoặc thuộc nhóm công ty của Petrolimex hoạt động trong những ngành nào?
- anchors: [('exchange:HNX', 'HNX'), ('co:PLX', 'Tập đoàn Xăng dầu Việt Nam')]
  - `main1`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.93 link_only 1.0 err -
    DSL: `?Y . ∃X : (listed_on(X, "HNX") ∨ in_group(X, "Petrolimex")) ∧ in_sector(X, Y)`
    ent: {"HNX": {"node": "exchange:HNX", "score": 100.0, "kind": "exact"}, "Petrolimex": {"node": "co:PGC", "score": 95.0, "kind": "fuzzy"}}
  - `main2`: strict 1.0 relaxed 1.0 exec 1.0 f1 1.00 link_only 0.0 err -
    DSL: `?Y . ∃X : (listed_on(X, "HNX") ∨ in_group(X, "Petrolimex")) ∧ in_sector(X, Y)`
    ent: {"HNX": {"node": "exchange:HNX", "score": 100.0, "kind": "exact", "nickname": false}, "Petrolimex": {"node": "co:PLX", "score": 100.0, "kind": "exact", "nickname": true}}

## v2-3in-04
- Q: Đơn vị nào do Petrolimex kiểm soát, trực tiếp hoặc gián tiếp và được KPMG Việt Nam kiểm toán nhưng không niêm yết trên sàn HOSE?
- anchors: [('co:PLX', 'Tập đoàn Xăng dầu Việt Nam'), ('auditor:KPMG Việt Nam', 'KPMG Việt Nam'), ('exchange:HOSE', 'HOSE')]
  - `main1`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.00 link_only 1.0 err -
    DSL: `?Y . controls("Petrolimex", Y) ∧ audited_by(Y, "KPMG Việt Nam") ∧ ¬listed_on(Y, "HOSE")`
    ent: {"Petrolimex": {"node": "co:PGC", "score": 95.0, "kind": "fuzzy"}, "KPMG Việt Nam": {"node": "auditor:KPMG Việt Nam", "score": 100.0, "kind": "exact"}, "HOSE": {"node": "exchange:HOSE", "score": 100.0, "kind": "exact"}}
  - `main2`: strict 1.0 relaxed 1.0 exec 1.0 f1 1.00 link_only 0.0 err -
    DSL: `?Y . controls("Petrolimex", Y) ∧ audited_by(Y, "KPMG Việt Nam") ∧ ¬listed_on(Y, "HOSE")`
    ent: {"Petrolimex": {"node": "co:PLX", "score": 100.0, "kind": "exact", "nickname": true}, "KPMG Việt Nam": {"node": "auditor:KPMG Việt Nam", "score": 100.0, "kind": "exact", "nickname": false}, "HOSE": {"node": "exchange:HOSE", "score": 100.0, "kind": "exact", "nickname": false}}

## v2-3in-07
- Q: Các công ty niêm yết trên HOSE do Petrolimex kiểm soát, trực tiếp hoặc gián tiếp mà không có trụ sở chính ở Hồ Chí Minh là những công ty nào?
- anchors: [('exchange:HOSE', 'HOSE'), ('co:PLX', 'Tập đoàn Xăng dầu Việt Nam'), ('province:ho chi minh', 'Hồ Chí Minh')]
  - `main1`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.00 link_only 1.0 err -
    DSL: `?Y . listed_on(Y, "HOSE") ∧ controls("Petrolimex", Y) ∧ ¬headquartered_in(Y, "Hồ Chí Minh")`
    ent: {"HOSE": {"node": "exchange:HOSE", "score": 100.0, "kind": "exact"}, "Petrolimex": {"node": "co:PGC", "score": 95.0, "kind": "fuzzy"}, "Hồ Chí Minh": {"node": "province:ho chi minh", "score": 100.0, "kind": "exact"}}
  - `main2`: strict 1.0 relaxed 1.0 exec 1.0 f1 1.00 link_only 0.0 err -
    DSL: `?Y . listed_on(Y, "HOSE") ∧ controls("Petrolimex", Y) ∧ ¬headquartered_in(Y, "Hồ Chí Minh")`
    ent: {"HOSE": {"node": "exchange:HOSE", "score": 100.0, "kind": "exact", "nickname": false}, "Petrolimex": {"node": "co:PLX", "score": 100.0, "kind": "exact", "nickname": true}, "Hồ Chí Minh": {"node": "province:ho chi minh", "score": 100.0, "kind": "exact", "nickname": false}}

## v2-pin-01
- Q: Những doanh nghiệp nào thuộc nhóm công ty của các đơn vị ngành VNUtilities (VNAllshare), nhưng không phải là công ty con của Nước – Môi trường Bình Dương (Biwase)?
- anchors: [('sector:VNUtilities', 'VNUtilities'), ('co:BWE', 'Công ty Cổ phần - Tổng Công ty Nước – Môi trường Bình Dương')]
  - `main1`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.72 link_only 0.0 err -
    DSL: `?Y . ∃X : in_group(Y, X) ∧ in_sector(X, "VNUtilities") ∧ ¬subsidiary_of("Biwase", Y)`
    ent: {"VNUtilities": {"node": "sector:VNUtilities", "score": 100.0, "kind": "exact"}, "Biwase": {"node": "org:nuocbiwasebinhphuoc", "score": 90.0, "kind": "fuzzy"}}
  - `main2`: strict 1.0 relaxed 1.0 exec 1.0 f1 1.00 link_only 0.0 err -
    DSL: `?Y . ∃X : in_group(Y, X) ∧ in_sector(X, "VNUtilities") ∧ ¬subsidiary_of(Y, "Biwase")`
    ent: {"VNUtilities": {"node": "sector:VNUtilities", "score": 100.0, "kind": "exact", "nickname": false}, "Biwase": {"node": "co:BWE", "score": 100.0, "kind": "exact", "nickname": true}}

# kbb2: câu không khớp chặt mà main2 khớp

## v2-1p-05 (1p)
- Q: Đơn vị nào là công ty đứng đầu nhóm công ty của Công ty Cổ phần Dịch vụ Tổng hợp Sài Gòn (Savico)?
- gold: `?Y . in_group("Công ty Cổ phần Dịch vụ Tổng hợp Sài Gòn", Y)`
  - `kbb2`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.00 link_only 0.0 err -
    DSL: `?Y . headquartered_in(Y, "Hồ Chí Minh")`
    ent: 
  - n_executed 30 votes 6

## v2-2p-09 (2p)
- Q: Liệt kê các công ty mẹ có công ty con đặt trụ sở chính ở Hà Nội.
- gold: `?Y . ∃X : subsidiary_of(X, Y) ∧ headquartered_in(X, "Hà Nội")`
  - `kbb2`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.00 link_only 0.0 err -
    DSL: `?Y . ∃X : associate_of(Y, X) ∧ headquartered_in(X, "Hà Nội")`
    ent: 
  - n_executed 6 votes 6

## v2-3p-01 (3p)
- Q: Những đơn vị nào là công ty liên kết, liên doanh của các công ty liên kết, liên doanh thuộc doanh nghiệp ngành VNReal Estate (VNAllshare)?
- gold: `?Y . ∃X, Z : associate_of(Y, X) ∧ associate_of(X, Z) ∧ in_sector(Z, "VNReal Estate")`
  - `kbb2`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.00 link_only 0.0 err no_candidate
    DSL: ``
    ent: 
  - n_executed 162 votes None

## v2-3p-03 (3p)
- Q: Ai là người đứng đầu điều hành của các công ty liên kết, liên doanh thuộc những doanh nghiệp niêm yết trên sàn HOSE?
- gold: `?Y . ∃X, Z : ceo_of(Y, X) ∧ associate_of(X, Z) ∧ listed_on(Z, "HOSE")`
  - `kbb2`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.00 link_only 0.0 err no_candidate
    DSL: ``
    ent: 
  - n_executed 0 votes None

## v2-3p-04 (3p)
- Q: Các công ty đứng đầu nhóm công ty của những doanh nghiệp đặt trụ sở tại Đồng Nai thuộc những ngành nào?
- gold: `?Y . ∃X, Z : in_sector(X, Y) ∧ in_group(Z, X) ∧ headquartered_in(Z, "Đồng Nai")`
  - `kbb2`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.00 link_only 0.0 err -
    DSL: `?Y . ∃X : in_group(X, Y) ∧ headquartered_in(X, "Đồng Nai")`
    ent: 
  - n_executed 6 votes 6

## v2-3p-06 (3p)
- Q: Người đứng đầu điều hành của công ty đứng đầu nhóm công ty của các doanh nghiệp niêm yết trên HNX là những ai?
- gold: `?Y . ∃X, Z : ceo_of(Y, X) ∧ in_group(Z, X) ∧ listed_on(Z, "HNX")`
  - `kbb2`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.00 link_only 0.0 err -
    DSL: `?Y . ∃X : ceo_of(Y, X) ∧ in_group(X, "Tập đoàn Công nghiệp Cao su Việt Nam - Công ty Cổ phần")`
    ent: 
  - n_executed 4 votes 4

## v2-3p-09 (3p)
- Q: Ai giữ chức Chủ tịch HĐQT tại các công ty liên kết, liên doanh của những doanh nghiệp có trụ sở ở Hồ Chí Minh?
- gold: `?Y . ∃X, Z : chairman_of(Y, X) ∧ associate_of(X, Z) ∧ headquartered_in(Z, "Hồ Chí Minh")`
  - `kbb2`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.00 link_only 0.0 err no_candidate
    DSL: ``
    ent: 
  - n_executed 0 votes None

## v2-3p-10 (3p)
- Q: Các công ty do những đơn vị được BDO Việt Nam kiểm toán kiểm soát, trực tiếp hoặc gián tiếp thì do hãng kiểm toán nào kiểm toán?
- gold: `?Y . ∃X, Z : audited_by(X, Y) ∧ controls(Z, X) ∧ audited_by(Z, "BDO Việt Nam")`
  - `kbb2`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.00 link_only 0.0 err no_candidate
    DSL: ``
    ent: 
  - n_executed 0 votes None

## v2-3p-11 (3p)
- Q: Trụ sở chính của các công ty con thuộc những doanh nghiệp niêm yết trên sàn HNX nằm ở những tỉnh thành nào?
- gold: `?Y . ∃X, Z : headquartered_in(X, Y) ∧ subsidiary_of(X, Z) ∧ listed_on(Z, "HNX")`
  - `kbb2`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.20 link_only 0.0 err -
    DSL: `?Y . ∃X : headquartered_in(X, Y) ∧ subsidiary_of(X, "Tập đoàn Công nghiệp Cao su Việt Nam - Công ty Cổ phần")`
    ent: 
  - n_executed 4 votes 4

## v2-3p-12 (3p)
- Q: Cho biết người đứng đầu điều hành của các đơn vị thuộc nhóm công ty của những doanh nghiệp niêm yết trên HNX.
- gold: `?Y . ∃X, Z : ceo_of(Y, X) ∧ in_group(X, Z) ∧ listed_on(Z, "HNX")`
  - `kbb2`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.00 link_only 0.0 err -
    DSL: `?Y . ∃X : ceo_of(Y, X) ∧ in_group(X, "Tập đoàn Công nghiệp Cao su Việt Nam - Công ty Cổ phần")`
    ent: 
  - n_executed 6 votes 6

## v2-ip-01 (ip)
- Q: Những doanh nghiệp nào là công ty mẹ của các đơn vị vừa do Deloitte Việt Nam kiểm toán, vừa thuộc ngành Công nghiệp theo phân ngành của HNX?
- gold: `?Y . ∃X : subsidiary_of(X, Y) ∧ audited_by(X, "Deloitte Việt Nam") ∧ in_sector(X, "Công nghiệp")`
  - `kbb2`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.00 link_only 0.0 err -
    DSL: `?Y . ∃X : associate_of(Y, X) ∧ audited_by(X, "Deloitte Việt Nam") ∧ in_sector(X, "Công nghiệp")`
    ent: 
  - n_executed 6 votes 6

## v2-up-01 (up)
- Q: Ai là người đứng đầu điều hành của các doanh nghiệp thuộc ngành VNEnergy (VNAllshare) hoặc do PV GAS kiểm soát, trực tiếp hoặc gián tiếp?
- gold: `?Y . ∃X : ceo_of(Y, X) ∧ (in_sector(X, "VNEnergy") ∨ controls("Tổng Công ty Khí Việt Nam - Công ty Cổ phần", X))`
  - `kbb2`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.53 link_only 1.0 err -
    DSL: `?Y . ∃X : ceo_of(Y, X) ∧ (in_sector(X, "Công ty Cổ phần Đầu tư Thương mại Bất động sản An Dương Thảo Điền") ∨ controls("Tổng Công ty Khí Việt Nam - Công ty Cổ phần", X))`
    ent: 
  - n_executed 6 votes 6

## v2-3in-07 (3in)
- Q: Các công ty niêm yết trên HOSE do Petrolimex kiểm soát, trực tiếp hoặc gián tiếp mà không có trụ sở chính ở Hồ Chí Minh là những công ty nào?
- gold: `?Y . listed_on(Y, "HOSE") ∧ controls("Tập đoàn Xăng dầu Việt Nam", Y) ∧ ¬headquartered_in(Y, "Hồ Chí Minh")`
  - `kbb2`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.00 link_only 0.0 err -
    DSL: `?Y . ∃X : subsidiary_of(Y, X) ∧ controls("Tập đoàn Xăng dầu Việt Nam", X) ∧ listed_on(X, "HOSE") ∧ ¬headquartered_in(X, "Hồ Chí Minh")`
    ent: 
  - n_executed 6 votes 5

## v2-inp-05 (inp)
- Q: Các công ty đặt trụ sở tại Hồ Chí Minh nhưng không thuộc ngành VNMaterials (VNAllshare) được kiểm toán bởi những hãng nào?
- gold: `?Y . ∃X : audited_by(X, Y) ∧ headquartered_in(X, "Hồ Chí Minh") ∧ ¬in_sector(X, "VNMaterials")`
  - `kbb2`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.00 link_only 0.0 err no_candidate
    DSL: ``
    ent: 
  - n_executed 0 votes None

## v2-inp-11 (inp)
- Q: Các đơn vị thuộc nhóm công ty của PV GAS nhưng không niêm yết trên sàn HNX đặt trụ sở chính tại những tỉnh thành nào?
- gold: `?Y . ∃X : headquartered_in(X, Y) ∧ in_group(X, "Tổng Công ty Khí Việt Nam - Công ty Cổ phần") ∧ ¬listed_on(X, "HNX")`
  - `kbb2`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.00 link_only 0.0 err no_candidate
    DSL: ``
    ent: 
  - n_executed 0 votes None

## v2-pin-01 (pin)
- Q: Những doanh nghiệp nào thuộc nhóm công ty của các đơn vị ngành VNUtilities (VNAllshare), nhưng không phải là công ty con của Nước – Môi trường Bình Dương (Biwase)?
- gold: `?Y . ∃X : in_group(Y, X) ∧ in_sector(X, "VNUtilities") ∧ ¬subsidiary_of(Y, "Công ty Cổ phần - Tổng Công ty Nước – Môi trường Bình Dương")`
  - `kbb2`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.08 link_only 0.0 err -
    DSL: `?Y . in_sector(Y, "VNUtilities") ∧ ¬subsidiary_of(Y, "Bình Dương")`
    ent: 
  - n_executed 48 votes 6

## v2-pin-04 (pin)
- Q: Những ai là người đứng đầu điều hành của các công ty con thuộc Tổng Công ty IDICO - CTCP, trừ người đứng đầu điều hành của Tư vấn Đầu tư IDICO (INC)?
- gold: `?Y . ∃X : ceo_of(Y, X) ∧ subsidiary_of(X, "Tổng Công ty IDICO - CTCP") ∧ ¬ceo_of(Y, "Công ty cổ phần Tư vấn Đầu tư IDICO")`
  - `kbb2`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.80 link_only 0.0 err -
    DSL: `?Y . ∃X : ceo_of(Y, X) ∧ subsidiary_of(X, "Tổng Công ty IDICO - CTCP") ∧ ¬ceo_of("Công ty cổ phần Tư vấn Đầu tư IDICO", X)`
    ent: 
  - n_executed 6 votes 6

## v2-pin-08 (pin)
- Q: Những đơn vị nào là công ty đứng đầu nhóm công ty của các doanh nghiệp do Deloitte Việt Nam kiểm toán, nhưng không phải là công ty mẹ của Phân bón và Hóa chất Dầu khí Tây Nam Bộ (PSW)?
- gold: `?Y . ∃X : in_group(X, Y) ∧ audited_by(X, "Deloitte Việt Nam") ∧ ¬subsidiary_of("CTCP Phân bón và Hóa chất Dầu khí Tây Nam Bộ", Y)`
  - `kbb2`: strict 0.0 relaxed 0.0 exec 0.0 f1 0.92 link_only 0.0 err -
    DSL: `?Y . ∃X : in_group(X, Y) ∧ audited_by(X, "Deloitte Việt Nam") ∧ ¬subsidiary_of(Y, "CTCP Phân bón và Hóa chất Dầu khí Tây Nam Bộ")`
    ent: 
  - n_executed 6 votes 6
