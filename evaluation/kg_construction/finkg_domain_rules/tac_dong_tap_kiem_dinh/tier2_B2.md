# RQ2 phase B (GPU part): tier 2 (B2_finreflectkg) with / without hand rules (a), valid FinReflectKG-sub v1

Run `outputs\rq2_tier2\B2`, eval code `c06b84a`, report `c06b84a-dirty`, NVIDIA GeForce RTX 4060 Laptop GPU, limit None. Rules: regulated_subject, acquire_stake, invest_stake; symbolic bodies, K = 3, beta = 1.0, weight = beta * std confidence on train (results/rq2/rule_stats_train.json). One pass equals `evaluate()`: max |RR diff| = 0.

**Macro MRR 16 types: 0.1586 -> 0.1571 with rules; delta -0.15 points, 95% CI [-0.18, -0.13].** Range violations in the top-10 (constrained queries): 0.039 -> 0.040.

## (iv) MRR on hard answers and (iii) range violations, per type

| type | n | MRR one pass | MRR rules | delta (pts) | 95% CI | constrained | viol./top-10 one pass | viol. rules | q. any viol. one pass | q. any viol. rules | hard in top-10 one pass | rules |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1p | 5476 | 0.0789 | 0.0777 | -0.12 | [-0.19, -0.06] | 1.00 | 0.060 | 0.061 | 0.295 | 0.296 | 0.210 | 0.209 |
| 2p | 5000 | 0.0501 | 0.0482 | -0.19 | [-0.34, -0.06] | 1.00 | 0.017 | 0.018 | 0.119 | 0.123 | 0.357 | 0.349 |
| 3p | 5000 | 0.0487 | 0.0462 | -0.25 | [-0.40, -0.10] | 1.00 | 0.009 | 0.009 | 0.070 | 0.071 | 0.492 | 0.478 |
| 4p | 5000 | 0.0456 | 0.0448 | -0.07 | [-0.23, +0.09] | 1.00 | 0.012 | 0.012 | 0.085 | 0.084 | 0.541 | 0.518 |
| 2i | 5000 | 0.3409 | 0.3403 | -0.05 | [-0.11, -0.01] | 1.00 | 0.035 | 0.035 | 0.149 | 0.149 | 0.784 | 0.783 |
| 3i | 5000 | 0.6091 | 0.6089 | -0.02 | [-0.03, -0.01] | 1.00 | 0.042 | 0.042 | 0.144 | 0.144 | 1.045 | 1.045 |
| 4i | 5000 | 0.7761 | 0.7750 | -0.10 | [-0.18, -0.04] | 1.00 | 0.055 | 0.055 | 0.157 | 0.157 | 1.093 | 1.093 |
| ip | 5000 | 0.0480 | 0.0460 | -0.20 | [-0.31, -0.09] | 1.00 | 0.026 | 0.026 | 0.174 | 0.175 | 0.487 | 0.479 |
| pi | 5000 | 0.1470 | 0.1454 | -0.16 | [-0.29, -0.03] | 1.00 | 0.026 | 0.026 | 0.117 | 0.117 | 0.584 | 0.581 |
| 2u-DNF | 5000 | 0.0292 | 0.0268 | -0.24 | [-0.35, -0.15] | 1.00 | 0.018 | 0.018 | 0.122 | 0.119 | 0.142 | 0.136 |
| up-DNF | 5000 | 0.0420 | 0.0403 | -0.17 | [-0.26, -0.09] | 1.00 | 0.011 | 0.011 | 0.075 | 0.075 | 0.284 | 0.273 |
| 2in | 5000 | 0.0249 | 0.0234 | -0.15 | [-0.25, -0.07] | 1.00 | 0.118 | 0.118 | 0.323 | 0.321 | 0.080 | 0.077 |
| 3in | 5000 | 0.2003 | 0.1996 | -0.07 | [-0.13, -0.03] | 1.00 | 0.017 | 0.018 | 0.094 | 0.096 | 0.580 | 0.580 |
| inp | 5000 | 0.0488 | 0.0466 | -0.22 | [-0.36, -0.10] | 1.00 | 0.022 | 0.022 | 0.148 | 0.149 | 0.322 | 0.316 |
| pin | 5000 | 0.0297 | 0.0281 | -0.15 | [-0.28, -0.04] | 1.00 | 0.043 | 0.044 | 0.193 | 0.198 | 0.217 | 0.211 |
| pni | 5000 | 0.0180 | 0.0153 | -0.27 | [-0.41, -0.16] | 1.00 | 0.117 | 0.117 | 0.342 | 0.342 | 0.051 | 0.048 |

## (iii) by last relation (projection targets, all types pooled, n >= 50)

| relation | n | admitted target families | viol./top-10 one pass | viol. rules | MRR one pass | MRR rules |
|---|---|---|---|---|---|---|
| `+depends_on` | 5285 | authority, company, event, goods, market, place, sector | 0.000 | 0.000 | 0.0198 | 0.0197 |
| `+produces` | 4052 | company, goods | 0.041 | 0.041 | 0.0376 | 0.0365 |
| `+operates_in` | 3760 | goods, place, sector | 0.065 | 0.065 | 0.0822 | 0.0822 |
| `+partners_with` | 2446 | authority, company, goods | 0.015 | 0.015 | 0.0257 | 0.0254 |
| `+has_stake_in` | 2346 | authority, company, goods, place, sector | 0.012 | 0.014 | 0.0395 | 0.0159 |
| `+impacted_by` | 2340 | authority, company, event, goods, market, place, sector | 0.000 | 0.000 | 0.1003 | 0.0996 |
| `+supplies` | 1809 | authority, company, goods, place | 0.007 | 0.007 | 0.0252 | 0.0259 |
| `+competes_with` | 1476 | company, goods | 0.014 | 0.015 | 0.0360 | 0.0364 |
| `+invests_in` | 1241 | company, event, goods, market, place, sector | 0.007 | 0.007 | 0.0189 | 0.0194 |
| `+subject_to` | 1202 | authority, company, event, goods, market, place | 0.001 | 0.001 | 0.0702 | 0.0750 |
| `+announces` | 1111 | company, event, goods | 0.030 | 0.030 | 0.0508 | 0.0509 |
| `-depends_on` | 1049 | company | 0.049 | 0.049 | 0.0742 | 0.0741 |
| `-produces` | 879 | company | 0.047 | 0.046 | 0.0690 | 0.0688 |
| `+involved_in` | 659 | authority, company, event, goods | 0.007 | 0.007 | 0.0505 | 0.0485 |
| `-operates_in` | 623 | company | 0.032 | 0.032 | 0.0894 | 0.0895 |
| `-regulates` | 565 | authority | 0.024 | 0.024 | 0.1012 | 0.1021 |
| `-supplies` | 516 | company, goods | 0.019 | 0.019 | 0.0616 | 0.0636 |
| `-has_stake_in` | 509 | company | 0.021 | 0.018 | 0.0780 | 0.0669 |
| `+member_of` | 458 | authority, company, market | 0.015 | 0.016 | 0.1366 | 0.1354 |
| `-partners_with` | 448 | company | 0.025 | 0.025 | 0.0842 | 0.0842 |
| `+regulates` | 415 | authority, company, event, goods, market, place, sector | 0.000 | 0.000 | 0.0431 | 0.0431 |
| `+acquires` | 368 | company, goods | 0.026 | 0.025 | 0.0492 | 0.0485 |
| `+impacts` | 343 | company, event, goods, market, place, sector | 0.009 | 0.011 | 0.0721 | 0.0729 |
| `-subject_to` | 288 | company | 0.031 | 0.068 | 0.0599 | 0.0572 |
| `-impacted_by` | 265 | company | 0.025 | 0.025 | 0.0418 | 0.0417 |
| `-competes_with` | 209 | company, goods | 0.000 | 0.000 | 0.1315 | 0.1331 |
| `-invests_in` | 173 | company | 0.017 | 0.018 | 0.0721 | 0.0714 |
| `+causes_shortage_of` | 128 | goods | 0.052 | 0.052 | 0.0968 | 0.0952 |
| `-announces` | 118 | authority, company | 0.126 | 0.125 | 0.0375 | 0.0389 |
| `-involved_in` | 111 | authority, company | 0.051 | 0.051 | 0.0582 | 0.0581 |
| `-impacts` | 108 | authority, company, event | 0.101 | 0.105 | 0.0630 | 0.0618 |
| `-causes_shortage_of` | 66 | company, event | 0.188 | 0.186 | 0.0580 | 0.0586 |
| `-member_of` | 65 | company | 0.065 | 0.068 | 0.0553 | 0.0557 |
