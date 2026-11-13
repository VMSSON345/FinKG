runs: new_s0 (156), new_s0@goldG (156), frozen_gplus_s0 (156), frozen_gplus_s0@goldG (156), frozen_asis_s0 (156), frozen_asis_s0@goldG (156), frozen_orig2_s0 (156), new_noB_s0 (156), frozen_plusB_s0 (156), new_H3_s0 (156), new_M1_s0 (156), kbb (156), kbb@goldG (156), oracle (156), oracle@goldG (156), new_fast (156), new_s0_H (156)
sample keys ['d78-1p#1702', 'd78-1p#2402', 'd78-1p#426']; sample qids ['d78-1p#1702', 'd78-1p#2402', 'd78-1p#426']

## new_s0: em_merged wrong 24
### t076 | d78-pi#573 | pi | d78_reserve 
Q: What requirements are shared between Baker Hughes and companies operating in ASIA?
gold: ?Y . ∃X : depends_on(X, Y) ∧ operates_in(X, "ASIA") ∧ depends_on("Baker Hughes", Y)
new_s0: ?Y . ∃X : subject_to("Baker Hughes", Y) ∧ operates_in(X, "ASIA") ∧ subject_to(X, Y)  [valid True err  strict False merged False exec False f1 0.0 flips []]
frozen: ?Y . ∃X : subject_to("Baker Hughes", Y) ∧ operates_in(X, "ASIA") ∧ subject_to(X, Y) [merged False exec False]
kbb: ?Y . ∃X : invests_in(X, Y) ∧ operates_in(X, "ASIA") ∧ invests_in("Baker Hughes", Y) [merged False exec False]
### t077 | d78-pi#540 | pi | d78_reserve 
Q: Which operating markets of Federal Realty Investment Trust are also dependencies for firms in Africa?
gold: ?Y . ∃X : depends_on(X, Y) ∧ operates_in(X, "Africa") ∧ operates_in("Federal Realty Investment Trust", Y)
new_s0: ?Y . ∃X : operates_in("Federal Realty Investment Trust", Y) ∧ depends_on(X, Y) ∧ operates_in(X, "Africa") ∧ ¬has_stake_in(X, "Federal Realty Investment Trust")  [valid True err  strict False merged False exec True f1 0.857 flips [[[1, 0, 0, 0], 11, 10]]]
frozen: ?Y . ∃X : operates_in("Federal Realty Investment Trust", Y) ∧ depends_on(X, Y) ∧ operates_in(X, "Africa") ∧ ¬has_stake_in(X, "Federal Realty Investment Trust") [merged False exec True]
kbb: ?Y . ∃X : depends_on(X, Y) ∧ operates_in(X, "Africa") ∧ operates_in("Federal Realty Investment Trust", Y) [merged True exec True]
### t119 | d78-3in#2209 | 3in | d78_reserve 
Q: What factors impact both Moderna and Kroger that are not dependencies for Idexx Laboratories?
gold: ?Y . impacted_by("Moderna", Y) ∧ impacted_by("Kroger", Y) ∧ ¬depends_on("Idexx Laboratories", Y)
new_s0: ?Y . impacts("Moderna", Y) ∧ impacts("Kroger", Y) ∧ ¬depends_on("Idexx Laboratories", Y)  [valid True err  strict False merged False exec False f1 0.0 flips []]
frozen: ?Y . impacts("Moderna", Y) ∧ impacts("Kroger", Y) ∧ ¬depends_on("Idexx Laboratories", Y) [merged False exec False]
kbb: ?Y . impacted_by("Moderna", Y) ∧ impacted_by("Kroger", Y) ∧ ¬depends_on("Idexx Laboratories", Y) [merged True exec True]
### t121 | d78-3in#1244 | 3in | d78_reserve 
Q: What does Eversource Energy depend on that CenterPoint produces, but PPL Corporation does not depend on?
gold: ?Y . depends_on("Eversource Energy", Y) ∧ produces("CenterPoint Energy", Y) ∧ ¬depends_on("PPL Corporation", Y)
new_s0: ?Y . depends_on("Eversource Energy", Y) ∧ produces("CenterPoint", Y) ∧ ¬depends_on("PPL Corporation", Y)  [valid True err  strict False merged False exec False f1 0.0 flips []]
frozen: ?Y . depends_on("Eversource Energy", Y) ∧ produces("CenterPoint", Y) ∧ ¬depends_on("PPL Corporation", Y) [merged False exec False]
kbb: ?Y . depends_on("Eversource Energy", Y) ∧ produces("CenterPoint Energy", Y) ∧ ¬depends_on("PPL Corporation", Y) [merged True exec True]
### n009 | d91-1p#2303 | 1p | new 
Q: Who operates in PJM?
gold: ?Y . operates_in(Y, "PJM")
new_s0: ?Y . operates_in(Y, "PJM")  [valid True err  strict False merged False exec False f1 0.363 flips []]
frozen: ?Y . operates_in(Y, "PJM") [merged False exec False]
kbb: ?Y . operates_in(Y, "PJM") [merged False exec False]
### n019 | d91-2p#67 | 2p | new 
Q: Which groups do companies operating in Virginia belong to?
gold: ?Y . ∃X : member_of(X, Y) ∧ operates_in(X, "Virginia")
new_s0: ?Y . ∃X : member_of(X, Y) ∧ operates_in(X, "Virginia")  [valid True err  strict False merged False exec False f1 0.348 flips []]
frozen: ?Y . ∃X : member_of(X, Y) ∧ operates_in(X, "Virginia") [merged False exec False]
kbb: ?Y . ∃X : member_of(X, Y) ∧ operates_in(X, "Virginia") [merged False exec False]
### n024 | d91-3p#802 | 3p | new 
Q: What are the entities that hold a stake in Paramount Global's partners involved in?
gold: ?Y . ∃X, Z : involved_in(X, Y) ∧ has_stake_in(X, Z) ∧ partners_with("Paramount Global", Z)
new_s0: ?Y . ∃X : has_stake_in(X, Y) ∧ partners_with("Paramount Global", X)  [valid True err  strict False merged False exec False f1 0.0 flips []]
frozen: ?Y . ∃X : has_stake_in(X, Y) ∧ partners_with("Paramount Global", X) [merged False exec False]
kbb:  [merged False exec False]
### n026 | d91-3p#982 | 3p | new 
Q: What is impacted by the entities that rely on Trimble Inc.'s partners?
gold: ?Y . ∃X, Z : impacts(X, Y) ∧ depends_on(X, Z) ∧ partners_with("Trimble Inc.", Z)
new_s0: ?Y . ∃X, Z : impacted_by(X, Y) ∧ depends_on(X, Z) ∧ partners_with("Trimble Inc.", Z)  [valid True err  strict False merged False exec False f1 0.015 flips []]
frozen: ?Y . ∃X, Z : impacted_by(X, Y) ∧ depends_on(X, Z) ∧ partners_with("Trimble Inc.", Z) [merged False exec False]
kbb:  [merged False exec False]
### n046 | d91-3i#2171 | 3i | new 
Q: What does Northrop Grumman produce that both the United States and Paccar invest in?
gold: ?Y . produces("Northrop Grumman", Y) ∧ invests_in("United States", Y) ∧ invests_in("Paccar", Y)
new_s0: ?Y . produces("Northrop Grumman", Y) ∧ invests_in(Y, "United States") ∧ invests_in(Y, "Paccar")  [valid True err  strict False merged False exec True f1 0.0 flips [[[0], 17, 16]]]
frozen: ?Y . produces("Northrop Grumman", Y) ∧ invests_in(Y, "United States") ∧ invests_in(Y, "Paccar") [merged False exec True]
kbb:  [merged False exec False]
### n058 | d91-ip#94 | ip | new 
Q: What do entities operating in both Legal and the Medicaid Program depend on?
gold: ?Y . ∃X : depends_on(X, Y) ∧ operates_in(X, "Legal") ∧ operates_in(X, "Medicaid Program")
new_s0: ?Y . ∃X : depends_on(X, Y) ∧ operates_in("Legal", X) ∧ operates_in("Medicaid Program", X)  [valid True err  strict False merged False exec False f1 0.0 flips [[[0, 0], 22, 23]]]
frozen: ?Y . ∃X : depends_on(X, Y) ∧ operates_in("Legal", X) ∧ operates_in("Medicaid Program", X) [merged False exec False]
kbb:  [merged False exec False]
### n064 | d91-ip#77 | ip | new 
Q: For entities that are subject to a Non-u.s. Jurisdiction and operate in West South Central, what are they subject to?
gold: ?Y . ∃X : subject_to(X, Y) ∧ subject_to(X, "Non-u.s. Jurisdiction") ∧ operates_in(X, "West South Central")
new_s0: ?Y . ∃X : subject_to(X, Y) ∧ operates_in(X, "West South Central") ∧ ¬subject_to(X, "U.S. Jurisdiction")  [valid True err  strict False merged False exec False f1 0.299 flips []]
frozen: ?Y . ∃X : subject_to(X, Y) ∧ operates_in(X, "West South Central") ∧ ¬subject_to(X, "U.S. Jurisdiction") [merged False exec False]
kbb:  [merged False exec False]
### n078 | d91-2u#707 | 2u | new 
Q: What impacts either Diamondback Energy or Uber?
gold: ?Y . impacted_by("Diamondback Energy", Y) ∨ impacted_by("Uber", Y)
new_s0: ?Y . ∃X : impacts(X, Y) ∧ ( (¬subject_to(X, "Federal District Court") ∧ operates_in(X, "California")) )  [valid True err  strict False merged False exec False f1 0.046 flips []]
frozen: ?Y . impacts("Diamondback Energy", Y) ∨ impacts("Uber", Y) [merged False exec False]
kbb: ?Y . impacted_by("Diamondback Energy", Y) ∨ impacted_by("Uber", Y) [merged True exec True]
### n085 | d91-2u#578 | 2u | new 
Q: What either impacts Digital Realty or is something Norwegian Cruise Line Holdings is subject to?
gold: ?Y . impacted_by("Digital Realty", Y) ∨ subject_to("Norwegian Cruise Line Holdings", Y)
new_s0: ?Y . impacts("Digital Realty", Y) ∨ subject_to("Norwegian Cruise Line Holdings", Y)  [valid True err  strict False merged False exec False f1 0.454 flips []]
frozen: ?Y . impacts("Digital Realty", Y) ∨ subject_to("Norwegian Cruise Line Holdings", Y) [merged False exec False]
kbb:  [merged False exec False]
### n086 | d91-2u#1439 | 2u | new 
Q: List the groups Regions Financial Corporation is a member of, together with everything it is subject to.
gold: ?Y . member_of("Regions Financial Corporation", Y) ∨ subject_to("Regions Financial Corporation", Y)
new_s0: ?Y . member_of("Regions Financial Corporation", Y) ∧ subject_to("Regions Financial Corporation", Y)  [valid True err  strict False merged False exec False f1 0.095 flips []]
frozen: ?Y . member_of("Regions Financial Corporation", Y) ∧ subject_to("Regions Financial Corporation", Y) [merged False exec False]
kbb: ?Y . member_of("Regions Financial Corporation", Y) ∨ subject_to("Regions Financial Corporation", Y) [merged True exec True]
### n090 | d91-up#5 | up | new 
Q: What do Albemarle Corporation's partners or the entities operating in SAFI supply?
gold: ?Y . ∃X : supplies(X, Y) ∧ (partners_with("Albemarle Corporation", X) ∨ operates_in(X, "SAFI"))
new_s0: ?Y . ∃X, Z : supplies(X, Y) ∧ partners_with("Albemarle Corporation", X) ∨ (supplies(Z, Y) ∧ operates_in(Z, "SAFI"))  [valid True err  strict False merged False exec True f1 0.611 flips []]
frozen: ?Y . ∃X, Z : supplies(X, Y) ∧ partners_with("Albemarle Corporation", X) ∨ (supplies(Z, Y) ∧ operates_in(Z, "SAFI")) [merged False exec True]
kbb: ?Y . ∃X : supplies(X, Y) ∧ (partners_with("Albemarle Corporation", X) ∨ operates_in(X, "SAFI")) [merged True exec True]
### n096 | d91-up#4 | up | new 
Q: Who announced the things that AES Corporation is involved in or that Invitation Homes announced?
gold: ?Y . ∃X : announces(Y, X) ∧ (involved_in("AES Corporation", X) ∨ announces("Invitation Homes", X))
new_s0: ?Y . ∃X : (involved_in("AES Corporation", X) ∧ announces(Y, X)) ∨ (announces("Invitation Homes", X) ∧ announces(Y, X))  [valid True err  strict False merged False exec True f1 0.947 flips []]
frozen: ?Y . ∃X : announces(Y, X) ∧ (involved_in("AES Corporation", X) ∨ announces("Invitation Homes", X)) [merged True exec True]
kbb: ?Y . ∃X : announces(X, Y) ∧ (invests_in("AES Corporation", X) ∨ announces("Invitation Homes", X)) [merged False exec False]
### n100 | d91-2in#208 | 2in | new 
Q: What impacts Assurant but isn't something EOG Resources depends on?
gold: ?Y . impacted_by("Assurant", Y) ∧ ¬depends_on("EOG Resources", Y)
new_s0: ?Y . impacts("Assurant", Y) ∧ ¬depends_on("EOG Resources", Y)  [valid True err  strict False merged False exec False f1 0.083 flips []]
frozen: ?Y . impacts("Assurant", Y) ∧ ¬depends_on("EOG Resources", Y) [merged False exec False]
kbb: ?Y . impacted_by("Assurant", Y) ∧ ¬depends_on("EOG Resources", Y) [merged True exec True]
### n104 | d91-2in#1818 | 2in | new 
Q: What does Lennox International produce that America does not?
gold: ?Y . produces("Lennox International", Y) ∧ ¬produces("America", Y)
new_s0: ?Y . produces("Lennox International", Y) ∧ ¬produces("United States", Y)  [valid True err  strict False merged False exec False f1 0.941 flips []]
frozen: ?Y . ∃X : produces("Lennox International", Y) ∧ ¬produces(X, "United States") ∧ operates_in(X, "United States") [merged False exec False]
kbb: ?Y . produces("Lennox International", Y) ∧ ¬produces("America", Y) [merged True exec True]
### n111 | d91-3in#759 | 3in | new 
Q: Where do both ConocoPhillips and Chevron Corporation operate, excluding anything that impacts Chevron Corporation?
gold: ?Y . operates_in("ConocoPhillips", Y) ∧ operates_in("Chevron Corporation", Y) ∧ ¬impacted_by("Chevron Corporation", Y)
new_s0: ?Y . ∃Z : operates_in("ConocoPhillips", Y) ∧ operates_in("Chevron Corporation", Y) ∧ ¬impacts(Z, "Chevron Corporation") ∧ ¬impacted_by(Y, Z)  [valid False err unsupported strict False merged False exec False f1 0.0 flips []]
frozen: ?Y . ∃Z : operates_in("ConocoPhillips", Y) ∧ operates_in("Chevron Corporation", Y) ∧ ¬impacted_by("Chevron Corporation", Z) ∧ ¬impacts(Z, "Chevron Corporation") [merged False exec False]
kbb: ?Y . operates_in("ConocoPhillips", Y) ∧ operates_in("Chevron Corporation", Y) ∧ ¬impacted_by("Chevron Corporation", Y) [merged True exec True]
### n122 | d91-inp#243 | inp | new 
Q: What do entities that compete with Mutual Fund but aren't subject to the United States depend on?
gold: ?Y . ∃X : depends_on(X, Y) ∧ competes_with(X, "Mutual Fund") ∧ ¬subject_to(X, "United States")
new_s0: ?Y . ∃X : competes_with("Mutual Fund", X) ∧ ¬subject_to(X, "United States") ∧ depends_on(X, Y)  [valid True err  strict False merged False exec False f1 0.0 flips []]
frozen: ?Y . ∃X : competes_with("Mutual Fund", X) ∧ ¬subject_to(X, "United States") ∧ depends_on(X, Y) [merged False exec False]
kbb:  [merged False exec False]
### n129 | d91-inp#241 | inp | new 
Q: Who do entities operating in Cardiovascular partner with, counting only those not subject to the U.S. Treasury Yield Curve?
gold: ?Y . ∃X : partners_with(X, Y) ∧ operates_in(X, "Cardiovascular") ∧ ¬subject_to(X, "U.S. Treasury Yield Curve")
new_s0: ?Y . ∃X : partners_with(X, Y) ∧ operates_in(X, "Cardiovascular") ∧ ¬subject_to(Y, "U.S. Treasury Yield Curve")  [valid True err  strict False merged False exec False f1 0.888 flips []]
frozen: ?Y . ∃X : partners_with(X, Y) ∧ operates_in(X, "Cardiovascular") ∧ ¬subject_to(Y, "U.S. Treasury Yield Curve") [merged False exec False]
kbb: ?Y . ∃X : partners_with(X, Y) ∧ operates_in(X, "Cardiovascular") ∧ ¬subject_to(X, "U.S. Treasury Yield Curve") [merged True exec True]
### n133 | d91-pin#500 | pin | new 
Q: What do entities operating in Cloud depend on that Clorox doesn't?
gold: ?Y . ∃X : depends_on(X, Y) ∧ operates_in(X, "Cloud") ∧ ¬depends_on("Clorox", Y)
new_s0: ?Y . ∃X : depends_on(X, Y) ∧ operates_in(X, "Cloud") ∧ ¬depends_on("Clorox", Y)  [valid True err  strict False merged False exec False f1 0.0 flips []]
frozen: ?Y . ∃X : depends_on(X, Y) ∧ operates_in(X, "Cloud") ∧ ¬depends_on("Clorox", Y) [merged False exec False]
kbb: ?Y . ∃X : depends_on(X, Y) ∧ invests_in(X, "cloud") ∧ ¬depends_on("Clorox", Y) [merged False exec False]
### n137 | d91-pin#456 | pin | new 
Q: Which partners of entities operating in Salt Lake City, Ut are not entities Aon plc holds a stake in?
gold: ?Y . ∃X : partners_with(X, Y) ∧ operates_in(X, "Salt Lake City, Ut") ∧ ¬has_stake_in("Aon plc", Y)
new_s0: ?Y . ∃X : partners_with(X, Y) ∧ operates_in(X, "Salt Lake City, Utah") ∧ ¬has_stake_in("Aon plc", Y)  [valid True err  strict False merged False exec False f1 0.126 flips []]
frozen: ?Y . ∃X : partners_with(X, Y) ∧ operates_in(X, "Salt Lake City, Utah") ∧ ¬has_stake_in("Aon plc", Y) [merged False exec False]
kbb: ?Y . ∃X : partners_with(X, Y) ∧ operates_in(X, "Salt Lake City, Ut") ∧ ¬has_stake_in("Aon plc", Y) [merged True exec True]
### n141 | d91-pin#493 | pin | new 
Q: What are entities operating in Aerospace And Defense subject to that Arthur J. Gallagher & Co. isn't subject to?
gold: ?Y . ∃X : subject_to(X, Y) ∧ operates_in(X, "Aerospace And Defense") ∧ ¬subject_to("Arthur J. Gallagher & Co.", Y)
new_s0: ?Y . ∃X : operates_in(Y, "Aerospace And Defense") ∧ subject_to(Y, X) ∧ ¬subject_to("Arthur J. Gallagher & Co.", X)  [valid True err  strict False merged False exec False f1 0.0 flips []]
frozen: ?Y . ∃X : operates_in(Y, "Aerospace And Defense") ∧ subject_to(Y, X) ∧ ¬subject_to("Arthur J. Gallagher & Co.", X) [merged False exec False]
kbb: ?Y . ∃X : subject_to(X, Y) ∧ operates_in(X, "Aerospace And Defense") ∧ ¬subject_to("Arthur J. Gallagher & Co.", Y) [merged True exec True]

## frozen_gplus_s0: em_merged wrong 23
t076(pi), t077(pi), t119(3in), t121(3in), n009(1p), n019(2p), n024(3p), n026(3p), n046(3i), n058(ip), n064(ip), n078(2u), n085(2u), n086(2u), n090(up), n100(2in), n104(2in), n111(3in), n122(inp), n129(inp), n133(pin), n137(pin), n141(pin)

## kbb: em_merged wrong 42
t010(1p), t031(3p), t033(3p), t054(3i), t065(ip), t075(pi), t076(pi), n009(1p), n014(2p), n015(2p), n016(2p), n019(2p), n023(3p), n024(3p), n025(3p), n026(3p), n027(3p), n029(3p), n031(3p), n034(2i), n036(2i), n039(2i), n041(2i), n042(2i), n046(3i), n050(3i), n056(ip), n058(ip), n064(ip), n069(pi), n071(pi), n072(pi), n074(pi), n085(2u), n096(up), n101(2in), n112(3in), n118(3in), n122(inp), n133(pin), n135(pin), n139(pin)

## oracle: em_merged wrong 5
### n009 | d91-1p#2303 | 1p | new 
Q: Who operates in PJM?
gold: ?Y . operates_in(Y, "PJM")
oracle: ?Y . operates_in(Y, "PJM")  [valid True err  strict False merged False exec False f1 0.363 flips []]
### n019 | d91-2p#67 | 2p | new 
Q: Which groups do companies operating in Virginia belong to?
gold: ?Y . ∃X : member_of(X, Y) ∧ operates_in(X, "Virginia")
oracle: ?Y . ∃X : member_of(X, Y) ∧ operates_in(X, "Virginia")  [valid True err  strict False merged False exec False f1 0.348 flips []]
### n058 | d91-ip#94 | ip | new 
Q: What do entities operating in both Legal and the Medicaid Program depend on?
gold: ?Y . ∃X : depends_on(X, Y) ∧ operates_in(X, "Legal") ∧ operates_in(X, "Medicaid Program")
oracle: ?Y . ∃X : depends_on(X, Y) ∧ operates_in(X, "Legal") ∧ operates_in(X, "Medicaid Program")  [valid True err  strict False merged False exec False f1 0.0 flips []]
### n122 | d91-inp#243 | inp | new 
Q: What do entities that compete with Mutual Fund but aren't subject to the United States depend on?
gold: ?Y . ∃X : depends_on(X, Y) ∧ competes_with(X, "Mutual Fund") ∧ ¬subject_to(X, "United States")
oracle: ?Y . ∃X : depends_on(X, Y) ∧ competes_with(X, "Mutual Fund") ∧ ¬subject_to(X, "United States")  [valid True err  strict False merged False exec False f1 0.0 flips []]
### n133 | d91-pin#500 | pin | new 
Q: What do entities operating in Cloud depend on that Clorox doesn't?
gold: ?Y . ∃X : depends_on(X, Y) ∧ operates_in(X, "Cloud") ∧ ¬depends_on("Clorox", Y)
oracle: ?Y . ∃X : depends_on(X, Y) ∧ operates_in(X, "Cloud") ∧ ¬depends_on("Clorox", Y)  [valid True err  strict False merged False exec False f1 0.0 flips []]

## new vs frozen differ on em_merged or exec
### n096 | d91-up#4 | up | new 
Q: Who announced the things that AES Corporation is involved in or that Invitation Homes announced?
gold: ?Y . ∃X : announces(Y, X) ∧ (involved_in("AES Corporation", X) ∨ announces("Invitation Homes", X))
new_s0: ?Y . ∃X : (involved_in("AES Corporation", X) ∧ announces(Y, X)) ∨ (announces("Invitation Homes", X) ∧ announces(Y, X))  [valid True err  strict False merged False exec True f1 0.947 flips []]
frozen: ?Y . ∃X : announces(Y, X) ∧ (involved_in("AES Corporation", X) ∨ announces("Invitation Homes", X)) [valid True err  merged True exec True f1 0.947]
identical DSL text new_s0 vs frozen_gplus_s0: 151/156

## flips on new_s0 and frozen_plusB_s0
### t077 | d78-pi#540 | pi | d78_reserve 
Q: Which operating markets of Federal Realty Investment Trust are also dependencies for firms in Africa?
gold: ?Y . ∃X : depends_on(X, Y) ∧ operates_in(X, "Africa") ∧ operates_in("Federal Realty Investment Trust", Y)
new_s0: ?Y . ∃X : operates_in("Federal Realty Investment Trust", Y) ∧ depends_on(X, Y) ∧ operates_in(X, "Africa") ∧ ¬has_stake_in(X, "Federal Realty Investment Trust")  [valid True err  strict False merged False exec True f1 0.857 flips [[[1, 0, 0, 0], 11, 10]]]
before fix: ?Y . ∃X : operates_in("Federal Realty Investment Trust", Y) ∧ depends_on(X, Y) ∧ operates_in(X, "Africa") ∧ ¬has_stake_in(X, "Federal Realty Investment Trust") [merged False exec True f1 0.857]
### n046 | d91-3i#2171 | 3i | new 
Q: What does Northrop Grumman produce that both the United States and Paccar invest in?
gold: ?Y . produces("Northrop Grumman", Y) ∧ invests_in("United States", Y) ∧ invests_in("Paccar", Y)
new_s0: ?Y . produces("Northrop Grumman", Y) ∧ invests_in(Y, "United States") ∧ invests_in(Y, "Paccar")  [valid True err  strict False merged False exec True f1 0.0 flips [[[0], 17, 16]]]
before fix: ?Y . produces("Northrop Grumman", Y) ∧ invests_in(Y, "United States") ∧ invests_in(Y, "Paccar") [merged False exec True f1 0.0]
### n058 | d91-ip#94 | ip | new 
Q: What do entities operating in both Legal and the Medicaid Program depend on?
gold: ?Y . ∃X : depends_on(X, Y) ∧ operates_in(X, "Legal") ∧ operates_in(X, "Medicaid Program")
new_s0: ?Y . ∃X : depends_on(X, Y) ∧ operates_in("Legal", X) ∧ operates_in("Medicaid Program", X)  [valid True err  strict False merged False exec False f1 0.0 flips [[[0, 0], 22, 23]]]
before fix: ?Y . ∃X : depends_on(X, Y) ∧ operates_in("Legal", X) ∧ operates_in("Medicaid Program", X) [merged False exec False f1 0.0]
### t077 | d78-pi#540 | pi | d78_reserve 
Q: Which operating markets of Federal Realty Investment Trust are also dependencies for firms in Africa?
gold: ?Y . ∃X : depends_on(X, Y) ∧ operates_in(X, "Africa") ∧ operates_in("Federal Realty Investment Trust", Y)
frozen_plusB_s0: ?Y . ∃X : operates_in("Federal Realty Investment Trust", Y) ∧ depends_on(X, Y) ∧ operates_in(X, "Africa") ∧ ¬has_stake_in(X, "Federal Realty Investment Trust")  [valid True err  strict False merged False exec True f1 0.857 flips [[[1, 0, 0, 0], 11, 10]]]
before fix: ?Y . ∃X : operates_in("Federal Realty Investment Trust", Y) ∧ depends_on(X, Y) ∧ operates_in(X, "Africa") ∧ ¬has_stake_in(X, "Federal Realty Investment Trust") [merged False exec True f1 0.857]
### n046 | d91-3i#2171 | 3i | new 
Q: What does Northrop Grumman produce that both the United States and Paccar invest in?
gold: ?Y . produces("Northrop Grumman", Y) ∧ invests_in("United States", Y) ∧ invests_in("Paccar", Y)
frozen_plusB_s0: ?Y . produces("Northrop Grumman", Y) ∧ invests_in(Y, "United States") ∧ invests_in(Y, "Paccar")  [valid True err  strict False merged False exec True f1 0.0 flips [[[0], 17, 16]]]
before fix: ?Y . produces("Northrop Grumman", Y) ∧ invests_in(Y, "United States") ∧ invests_in(Y, "Paccar") [merged False exec True f1 0.0]
### n058 | d91-ip#94 | ip | new 
Q: What do entities operating in both Legal and the Medicaid Program depend on?
gold: ?Y . ∃X : depends_on(X, Y) ∧ operates_in(X, "Legal") ∧ operates_in(X, "Medicaid Program")
frozen_plusB_s0: ?Y . ∃X : depends_on(X, Y) ∧ operates_in("Legal", X) ∧ operates_in("Medicaid Program", X)  [valid True err  strict False merged False exec False f1 0.0 flips [[[0, 0], 22, 23]]]
before fix: ?Y . ∃X : depends_on(X, Y) ∧ operates_in("Legal", X) ∧ operates_in("Medicaid Program", X) [merged False exec False f1 0.0]
### n078 | d91-2u#707 | 2u | new 
Q: What impacts either Diamondback Energy or Uber?
gold: ?Y . impacted_by("Diamondback Energy", Y) ∨ impacted_by("Uber", Y)
frozen_plusB_s0: ?Y . impacts("Diamondback Energy", Y) ∨ impacts("Uber", Y)  [valid True err  strict False merged False exec False f1 0.682 flips [[[0], 14, 15]]]
before fix: ?Y . impacts("Diamondback Energy", Y) ∨ impacts("Uber", Y) [merged False exec False f1 0.071]

## four mildly ambiguous questions
### t064 | d78-ip#68 | ip | d78_reserve 
Q: What entities are held by firms operating in Germany that partner with Phillips 66?
gold: ?Y . ∃X : has_stake_in(X, Y) ∧ operates_in(X, "Germany") ∧ partners_with("Phillips 66", X)
new_s0: ?Y . ∃X : has_stake_in(X, Y) ∧ operates_in(X, "Germany") ∧ partners_with(X, "Phillips 66")  [valid True err  strict False merged True exec True f1 0.938 flips []]
### t064 | d78-ip#68 | ip | d78_reserve 
Q: What entities are held by firms operating in Germany that partner with Phillips 66?
gold: ?Y . ∃X : has_stake_in(X, Y) ∧ operates_in(X, "Germany") ∧ partners_with("Phillips 66", X)
frozen_gplus_s0: ?Y . ∃X : has_stake_in(X, Y) ∧ operates_in(X, "Germany") ∧ partners_with(X, "Phillips 66")  [valid True err  strict False merged True exec True f1 0.938 flips []]
### t064 | d78-ip#68 | ip | d78_reserve 
Q: What entities are held by firms operating in Germany that partner with Phillips 66?
gold: ?Y . ∃X : has_stake_in(X, Y) ∧ operates_in(X, "Germany") ∧ partners_with("Phillips 66", X)
kbb: ?Y . ∃X : has_stake_in(X, Y) ∧ operates_in(X, "Germany") ∧ partners_with(X, "Phillips 66")  [valid True err  strict False merged True exec True f1 0.938 flips []]
### t064 | d78-ip#68 | ip | d78_reserve 
Q: What entities are held by firms operating in Germany that partner with Phillips 66?
gold: ?Y . ∃X : has_stake_in(X, Y) ∧ operates_in(X, "Germany") ∧ partners_with("Phillips 66", X)
new_fast: ?Y . ∃X : has_stake_in(X, Y) ∧ operates_in(X, "Germany") ∧ partners_with(X, "Phillips 66")  [valid True err  strict False merged True exec True f1 0.938 flips []]
### t076 | d78-pi#573 | pi | d78_reserve 
Q: What requirements are shared between Baker Hughes and companies operating in ASIA?
gold: ?Y . ∃X : depends_on(X, Y) ∧ operates_in(X, "ASIA") ∧ depends_on("Baker Hughes", Y)
new_s0: ?Y . ∃X : subject_to("Baker Hughes", Y) ∧ operates_in(X, "ASIA") ∧ subject_to(X, Y)  [valid True err  strict False merged False exec False f1 0.0 flips []]
### t076 | d78-pi#573 | pi | d78_reserve 
Q: What requirements are shared between Baker Hughes and companies operating in ASIA?
gold: ?Y . ∃X : depends_on(X, Y) ∧ operates_in(X, "ASIA") ∧ depends_on("Baker Hughes", Y)
frozen_gplus_s0: ?Y . ∃X : subject_to("Baker Hughes", Y) ∧ operates_in(X, "ASIA") ∧ subject_to(X, Y)  [valid True err  strict False merged False exec False f1 0.0 flips []]
### t076 | d78-pi#573 | pi | d78_reserve 
Q: What requirements are shared between Baker Hughes and companies operating in ASIA?
gold: ?Y . ∃X : depends_on(X, Y) ∧ operates_in(X, "ASIA") ∧ depends_on("Baker Hughes", Y)
kbb: ?Y . ∃X : invests_in(X, Y) ∧ operates_in(X, "ASIA") ∧ invests_in("Baker Hughes", Y)  [valid True err  strict False merged False exec False f1 0.074 flips []]
### t076 | d78-pi#573 | pi | d78_reserve 
Q: What requirements are shared between Baker Hughes and companies operating in ASIA?
gold: ?Y . ∃X : depends_on(X, Y) ∧ operates_in(X, "ASIA") ∧ depends_on("Baker Hughes", Y)
new_fast: ?Y . ∃X : (subject_to(X, Y) ∨ regulates(X, Y) ∨ impacts(X, Y)) ∧ (operates_in(X, "ASIA") ∨ member_of(X, "Baker Hughes"))  [valid False err not_tree strict False merged False exec False f1 0.0 flips []]
### t142 | d78-pin#429 | pin | d78_reserve 
Q: Which groups include entities operating in New Zealand that ResMed is not a member of?
gold: ?Y . ∃X : member_of(X, Y) ∧ operates_in(X, "New Zealand") ∧ ¬member_of("ResMed", Y)
new_s0: ?Y . ∃X : member_of(X, Y) ∧ operates_in(X, "New Zealand") ∧ ¬member_of("ResMed", Y)  [valid True err  strict True merged True exec True f1 0.954 flips []]
### t142 | d78-pin#429 | pin | d78_reserve 
Q: Which groups include entities operating in New Zealand that ResMed is not a member of?
gold: ?Y . ∃X : member_of(X, Y) ∧ operates_in(X, "New Zealand") ∧ ¬member_of("ResMed", Y)
frozen_gplus_s0: ?Y . ∃X : member_of(X, Y) ∧ operates_in(X, "New Zealand") ∧ ¬member_of("ResMed", Y)  [valid True err  strict True merged True exec True f1 0.954 flips []]
### t142 | d78-pin#429 | pin | d78_reserve 
Q: Which groups include entities operating in New Zealand that ResMed is not a member of?
gold: ?Y . ∃X : member_of(X, Y) ∧ operates_in(X, "New Zealand") ∧ ¬member_of("ResMed", Y)
kbb: ?Y . ∃X : member_of(X, Y) ∧ operates_in(X, "New Zealand") ∧ ¬member_of("ResMed", Y)  [valid True err  strict True merged True exec True f1 0.954 flips []]
### t142 | d78-pin#429 | pin | d78_reserve 
Q: Which groups include entities operating in New Zealand that ResMed is not a member of?
gold: ?Y . ∃X : member_of(X, Y) ∧ operates_in(X, "New Zealand") ∧ ¬member_of("ResMed", Y)
new_fast: ?Y . ∃X : operates_in(X, "New Zealand") ∧ ¬member_of("ResMed", Y) ∧ member_of(X, Y)  [valid True err  strict True merged True exec True f1 0.954 flips []]
### n048 | d91-3i#296 | 3i | new 
Q: Which places or markets are common to Apollo Global Management, Ameriprise Financial, and KKR & Co.?
gold: ?Y . operates_in("Apollo Global Management", Y) ∧ operates_in("Ameriprise Financial", Y) ∧ operates_in("KKR & Co.", Y)
new_s0: ?Y . operates_in("Apollo Global Management", Y) ∧ operates_in("Ameriprise Financial", Y) ∧ operates_in("KKR & Co.", Y)  [valid True err  strict True merged True exec True f1 0.965 flips []]
### n048 | d91-3i#296 | 3i | new 
Q: Which places or markets are common to Apollo Global Management, Ameriprise Financial, and KKR & Co.?
gold: ?Y . operates_in("Apollo Global Management", Y) ∧ operates_in("Ameriprise Financial", Y) ∧ operates_in("KKR & Co.", Y)
frozen_gplus_s0: ?Y . operates_in("Apollo Global Management", Y) ∧ operates_in("Ameriprise Financial", Y) ∧ operates_in("KKR & Co.", Y)  [valid True err  strict True merged True exec True f1 0.965 flips []]
### n048 | d91-3i#296 | 3i | new 
Q: Which places or markets are common to Apollo Global Management, Ameriprise Financial, and KKR & Co.?
gold: ?Y . operates_in("Apollo Global Management", Y) ∧ operates_in("Ameriprise Financial", Y) ∧ operates_in("KKR & Co.", Y)
kbb: ?Y . operates_in("Apollo Global Management", Y) ∧ operates_in("Ameriprise Financial", Y) ∧ operates_in("KKR & Co.", Y)  [valid True err  strict True merged True exec True f1 0.965 flips []]
### n048 | d91-3i#296 | 3i | new 
Q: Which places or markets are common to Apollo Global Management, Ameriprise Financial, and KKR & Co.?
gold: ?Y . operates_in("Apollo Global Management", Y) ∧ operates_in("Ameriprise Financial", Y) ∧ operates_in("KKR & Co.", Y)
new_fast: ?Y . operates_in("Apollo Global Management", Y) ∧ operates_in("Ameriprise Financial", Y) ∧ operates_in("KKR & Co.", Y)  [valid True err  strict True merged True exec True f1 0.965 flips []]

## merged-correct but strict-wrong on new_s0 (count by type)
{"2p": 2, "3p": 5, "3i": 2, "ip": 1, "up": 3, "inp": 3, "pin": 2, "pi": 1, "2u": 2, "3in": 1}

## exec right but em_merged wrong on new_s0
t077 pi
n046 3i
n090 up
n096 up

## new_fast vs new_s0 em_merged: both/only think/only fast/neither
[101, 31, 8, 16]
