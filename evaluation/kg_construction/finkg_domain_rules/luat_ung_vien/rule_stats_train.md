| rule | head | support | body | head pairs | std conf | PCA conf | head cov | new pairs | filer–filer body | std conf (filer–filer) |
|---|---|---|---|---|---|---|---|---|---|---|
| `partners_sym` | partners_with | 98 | 4168 | 4742 | 0.024 | 0.129 | 0.021 | 4070 | 590 | 0.098 |
| `competes_sym` | competes_with | 104 | 2120 | 2353 | 0.049 | 0.274 | 0.044 | 2016 | 493 | 0.195 |
| `regulated_subject` | subject_to | 584 | 1158 | 4255 | 0.504 | 0.658 | 0.137 | 574 | 0 | 0.000 |
| `subject_regulates` | regulates | 584 | 2975 | 1567 | 0.196 | 0.229 | 0.373 | 2391 | 0 | 0.000 |
| `impacted_impacts` | impacts | 5 | 6560 | 525 | 0.001 | 0.003 | 0.010 | 6555 | 0 | 0.000 |
| `acquire_stake` | has_stake_in | 225 | 378 | 3598 | 0.595 | 0.641 | 0.063 | 153 | 18 | 0.722 |
| `invest_stake` | has_stake_in | 427 | 718 | 3598 | 0.595 | 0.611 | 0.119 | 291 | 56 | 0.464 |
| `stake_transitive` | has_stake_in | 86 | 1543 | 3598 | 0.056 | 0.056 | 0.024 | 1457 | 83 | 0.048 |
| `acquire_product` | produces | 53 | 228 | 6901 | 0.232 | 0.310 | 0.008 | 175 | 0 | 0.000 |
| `acquire_region` | operates_in | 140 | 453 | 20343 | 0.309 | 0.405 | 0.007 | 313 | 0 | 0.000 |
| `stake_region` | operates_in | 1198 | 5754 | 20343 | 0.208 | 0.233 | 0.059 | 4556 | 0 | 0.000 |
| `shortage_impact` | impacted_by | 200 | 1817 | 7684 | 0.110 | 0.114 | 0.026 | 1617 | 640 | 0.000 |
| `supplier_dependence` | depends_on | 85 | 13411 | 15322 | 0.006 | 0.006 | 0.006 | 13326 | 9476 | 0.003 |
| `competitor_product` | produces | 371 | 5655 | 6901 | 0.066 | 0.066 | 0.054 | 5284 | 0 | 0.000 |
| `partner_region` | operates_in | 2761 | 15645 | 20343 | 0.176 | 0.191 | 0.136 | 12884 | 0 | 0.000 |

Admitted by `pca_conf>=0.5,support>=50` (descriptive): regulated_subject, acquire_stake, invest_stake.
Closure of the admitted rules on train (5 rounds max): 1003 derived edges.

| rule | round 1 |
|---|---|
| `acquire_stake` | 153 |
| `invest_stake` | 276 |
| `regulated_subject` | 574 |

| relation | n (train) | admitted tail families (>= 1%, >= 20) | share |
|---|---|---|---|
| acquires | 495 | company, goods | 0.970 |
| announces | 1162 | company, event, goods | 0.967 |
| causes_shortage_of | 140 | goods | 0.957 |
| competes_with | 2353 | company, goods | 0.987 |
| depends_on | 15322 | authority, company, event, goods, market, place, sector | 1.000 |
| has_stake_in | 3598 | authority, company, goods, place, sector | 0.991 |
| impacted_by | 7684 | authority, company, event, goods, market, place, sector | 1.000 |
| impacts | 525 | company, event, goods, market, place, sector | 0.979 |
| invests_in | 2144 | company, event, goods, market, place, sector | 0.992 |
| involved_in | 939 | authority, company, event, goods | 0.991 |
| member_of | 1032 | authority, company, market | 0.999 |
| operates_in | 20343 | goods, place, sector | 0.980 |
| partners_with | 4742 | authority, company, goods | 0.985 |
| produces | 6901 | company, goods | 0.984 |
| regulates | 1567 | authority, company, event, goods, market, place, sector | 1.000 |
| subject_to | 4255 | authority, company, event, goods, market, place | 0.997 |
| supplies | 3406 | authority, company, goods, place | 0.987 |
