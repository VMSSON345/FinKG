# FinKG-VN v1 graph build (D93 (en)-(eo))

nodes: auditor 31, co 610, exchange 2, org 2977, person 1144, province 52, sector 10
edge rows (kept extractor + structured): 6635; removed: 0 {}
pass rate (extracted rows without R or F flag): 5182/5774 = 0.897

| relation / layer | rows | triples |
|---|---|---|
| associate_of/core | 353 | 353 |
| associate_of/ext | 387 | 387 |
| audited_by/core | 116 | 116 |
| audited_by/ext | 474 | 474 |
| ceo_of/core | 115 | 115 |
| ceo_of/ext | 441 | 441 |
| chairman_of/core | 117 | 117 |
| chairman_of/ext | 479 | 479 |
| headquartered_in/core | 113 | 113 |
| headquartered_in/ext | 464 | 464 |
| in_sector/core | 90 | 90 |
| in_sector/ext | 167 | 167 |
| listed_on/core | 116 | 116 |
| listed_on/ext | 488 | 488 |
| subsidiary_of/core | 1682 | 1682 |
| subsidiary_of/ext | 1033 | 1033 |

| pass rate by relation | rows | pass | rate |
|---|---|---|---|
| associate_of | 740 | 665 | 0.899 |
| audited_by | 590 | 590 | 1.000 |
| ceo_of | 556 | 523 | 0.941 |
| chairman_of | 596 | 566 | 0.950 |
| headquartered_in | 577 | 577 | 1.000 |
| subsidiary_of | 2715 | 2261 | 0.833 |

flags: acting 9, alias:S1 129, alias_self 1, auditor_not_in_brand_list 68, below_recall_threshold 441, count_mismatch 509, deputy_in_charge 4, director_as_head 87, fy_not_dec31 70, jv 31, multi_ceo 33, multi_chairman 30, name_suspect 25, title_glued 100
alias: {'linked_S1': 129, 'linked_S3': 0, 'candidate_rows': 7, 'self': 1, 'ambiguous': 0, 'not_in_table': 3318, 'dropped_empty_key': 0}
inferred: {'controls_base': 2715, 'controls_transitive': 22, 'in_group_2': 280}; controls depth {1: 2715, 2: 22}
structure subgraph: {'nodes': 3397, 'edges_distinct': 3455, 'share_degree_1': 0.8136591109802768, 'share_in_largest_component': 0.048866647041507214, 'note': 'computed on extracted subsidiary_of and associate_of edges only, undirected, distinct pairs'}
listed_on core mismatch: {'core_compared': 116, 'mismatch': 0, 'tickers': []}
co nodes without sector: 347/604
reports without count statement: {'sub': 387, 'ass': 497} of 601
note: headquartered_in has no page in the extractor output: page 0 is stored and rule R3 is not applied to it (D93 (eu) (2))
