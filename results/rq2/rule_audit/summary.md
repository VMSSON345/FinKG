# Manual audit of rule set (a), 60 derived edges (D60 (c)) — final (user-reviewed)

Sample `results/rq2/rule_audit/sample_seed20261105.tsv`, columns `label_final` / `body_wrong_final`, commit `bc16740-dirty`. Strict = dung / all and lenient = dung / (dung + sai) on rows whose body edge is supported by the text; body_wrong rate on all rows. 95% Wilson CI.

| rule | n | body wrong | rate [CI] | body ok | dung / sai / ? | strict [CI] | lenient [CI] |
|---|---|---|---|---|---|---|---|
| regulated_subject | 20 | 9 | 0.45 [0.26, 0.66] | 11 | 11 / 0 / 0 | 1.00 [0.74, 1.00] | 1.00 [0.74, 1.00] |
| acquire_stake | 20 | 4 | 0.20 [0.08, 0.42] | 16 | 14 / 2 / 0 | 0.88 [0.64, 0.97] | 0.88 [0.64, 0.97] |
| invest_stake | 20 | 10 | 0.50 [0.30, 0.70] | 10 | 4 / 6 / 0 | 0.40 [0.17, 0.69] | 0.40 [0.17, 0.69] |
| all | 60 | 23 | 0.38 [0.27, 0.51] | 37 | 29 / 8 / 0 | 0.78 [0.63, 0.89] | 0.78 [0.63, 0.89] |

Labels changed by the user's review: 1 / 60 (body_wrong flags changed: 2).
