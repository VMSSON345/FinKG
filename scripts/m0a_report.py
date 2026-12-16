"""M0a report (docs/decisions.md D34): three levels per type, gaps with CIs, gate. NumPy only (finkg env).

  python scripts/m0a_report.py --grid outputs/m0a/betae/m0a_grid.npz --split configs/eval/m0a_betae_folds.json \
      --out results/m0/m0a_betae
Writes <out>.json (summary), <out>_per_type.csv, <out>_per_query.tsv.gz and prints a Markdown table
(MRR on the 0-100 scale).
"""

from __future__ import annotations

import argparse
import gzip
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from finhrm.eval import m0_analysis as A  # noqa: E402


def commit() -> str:
    try:
        h = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
        dirty = subprocess.run(["git", "-C", str(ROOT), "status", "--porcelain", "--untracked-files=no"],
                               capture_output=True, text=True).stdout.strip()
        return h + ("-dirty" if dirty else "")
    except OSError:
        return "unknown"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--grid", required=True)
    ap.add_argument("--split", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--boot", type=int, default=A.B)
    args = ap.parse_args()
    g = np.load(args.grid)
    meta_path = Path(args.grid).with_name("meta.json")
    meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
    if meta.get("limit"):
        print(f"WARNING: grid run used --limit {meta['limit']}: code test only, not a result")
    split = json.loads(Path(args.split).read_text(encoding="utf-8"))
    type_list = split["types"]
    fold_of = {p: 0 for t in type_list for p in split["fold0"][t]}
    fold_of.update({p: 1 for t in type_list for p in split["fold1"][t]})
    if any(fold_of[int(p)] != int(f) for p, f in zip(g["pos"], g["fold"])):
        sys.exit("folds in the grid file differ from the split file")
    types = g["type"].astype(str)
    res = A.analyse(types, g["fold"], g["rr"], g["feats"], type_list, n_boot=args.boot)
    pq = res.pop("_per_query")
    res.update({"grid_file": args.grid, "split": args.split, "grid": meta.get("grid"), "grid_meta": meta,
                "report_commit": commit(), "ci_level": A.CI_LEVEL, "gate_min_diff": A.GATE_MIN_DIFF,
                "bootstrap": {"B": args.boot, "seed": A.BOOT_SEED}})
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.with_suffix(".json").write_bytes((json.dumps(res, indent=1) + "\n").encode("utf-8"))

    lines = ["type,n,mrr_uq,mrr_type,mrr_knn,mrr_oracle,knn_minus_type,ci_lo,ci_hi,type_minus_uq,oracle_minus_type"]
    for t in type_list + ["macro"]:
        gk = res["gate_knn_minus_type"]
        d = gk if t == "macro" else gk["per_type"][t]
        tu = res["type_minus_uq"] if t == "macro" else res["type_minus_uq"]["per_type"][t]
        ot = res["oracle_minus_type"] if t == "macro" else res["oracle_minus_type"]["per_type"][t]
        n = sum(res["n_queries"].values()) if t == "macro" else res["n_queries"][t]
        m = res["mrr"]
        lines.append(",".join([t, str(n)] + [f"{100 * m[l][t]:.3f}" for l in ("uq", "type", "knn", "oracle")]
                              + [f"{100 * d['diff']:.3f}", f"{100 * d['ci'][0]:.3f}", f"{100 * d['ci'][1]:.3f}",
                                 f"{100 * tu['diff']:.3f}", f"{100 * ot['diff']:.3f}"]))
    Path(str(out) + "_per_type.csv").write_bytes(("\n".join(lines) + "\n").encode("utf-8"))
    with gzip.open(str(out) + "_per_query.tsv.gz", "wt", encoding="utf-8", newline="\n") as f:
        f.write("pos\ttype\tfold\trr_uq\trr_type\trr_knn\trr_oracle\tpick_type\tpick_knn\tpick_oracle\n")
        for i in range(len(types)):
            f.write(f"{int(g['pos'][i])}\t{types[i]}\t{int(g['fold'][i])}\t" + "\t".join(
                f"{pq[c][i]:.8g}" for c in ("rr_uq", "rr_type", "rr_knn", "rr_oracle")) + "\t"
                + "\t".join(str(int(pq[c][i])) for c in ("pick_type", "pick_knn", "pick_oracle")) + "\n")

    gk = res["gate_knn_minus_type"]
    print("| type | n | UltraQuery | per type | kNN | oracle | kNN − per type [97.5% CI] |")
    print("|---|---|---|---|---|---|---|")
    for row in lines[1:]:
        c = row.split(",")
        print(f"| {c[0]} | {c[1]} | {float(c[2]):.2f} | {float(c[3]):.2f} | {float(c[4]):.2f} | {float(c[5]):.2f} | "
              f"{float(c[6]):+.2f} [{float(c[7]):+.2f}; {float(c[8]):+.2f}] |")
    print(f"gate: diff {100 * gk['diff']:.2f} (need >= {100 * A.GATE_MIN_DIFF:.1f}), CI low {100 * gk['ci'][0]:.2f} "
          f"(need > 0) -> {'PASS' if gk['pass'] else 'FAIL'}")
    print("k:", res["k"])
    print("per-type grid point:", {k: (meta.get("grid") or [None] * 44)[v] for k, v in res["type_point"].items()})
    return 0


if __name__ == "__main__":
    sys.exit(main())
