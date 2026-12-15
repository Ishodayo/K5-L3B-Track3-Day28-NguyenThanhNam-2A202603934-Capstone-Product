"""ST2 · So có cặp bản trước ST2 (model quyết số tiền) với bản sau ST2 (code tính, model diễn giải).

Chạy từ gốc repo:  python -m stretch.st2_compare
Ghi results/st2_compare.json. Cùng manifest data/my_slice, cùng 3 seed; thêm fixture công khai P1, P2.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from logix.gen import load_slice
from logix.harness import load_parts, run_slice
from starter.attribution import failure_table
from starter.compare import compare_runs
from starter.full_chain import summarize_runs

LAB = Path(__file__).resolve().parents[1]
PACKS = {"my_slice": LAB / "data" / "my_slice", "P1": LAB / "tests" / "fixtures" / "P1",
         "P2": LAB / "tests" / "fixtures" / "P2"}


def _sha(d: Path) -> str:
    return (d / "manifest.sha256").read_text(encoding="utf-8").strip()


def main() -> int:
    before_parts, after_parts = load_parts("stretch.pre_st2"), load_parts("product")
    out = {}
    for name, d in PACKS.items():
        pack = load_slice(d)
        tb, ta = run_slice(pack, before_parts), run_slice(pack, after_parts)
        sb, sa = summarize_runs(tb), summarize_runs(ta)
        sha = _sha(d)
        cmp = compare_runs(sb, sa, sha, sha, sha)
        out[name] = {
            "manifest_sha256": sha,
            "before_st2": {k: sb[k] for k in ("pass_at_1", "pass_hat_k", "pass_hat_k_ci95", "total_cost_vnd",
                                              "cost_per_solved_vnd")} | {"labels": failure_table(tb)},
            "after_st2": {k: sa[k] for k in ("pass_at_1", "pass_hat_k", "pass_hat_k_ci95", "total_cost_vnd",
                                             "cost_per_solved_vnd")} | {"labels": failure_table(ta)},
            "compare": cmp,
            "model_disagrees_runs": sum(1 for t in ta if "khác số code tính" in
                                        ((t["steps"].get("decision") or {}).get("reason") or "")),
        }
        print(f"{name}: pass^3 {sb['pass_hat_k']} -> {sa['pass_hat_k']}  DECIDE {failure_table(tb)['DECIDE']} -> "
              f"{failure_table(ta)['DECIDE']}  McNemar p={cmp['mcnemar_p']}  "
              f"cost/solved {sb['cost_per_solved_vnd']} -> {sa['cost_per_solved_vnd']}")
    (LAB / "results").mkdir(exist_ok=True)
    (LAB / "results" / "st2_compare.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
