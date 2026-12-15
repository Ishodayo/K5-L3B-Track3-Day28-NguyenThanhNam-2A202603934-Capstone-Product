"""Demo một ca trọn chuỗi (nhịp 2, 3 của DEMO_SCRIPT).

    python -m stretch.demo_case C-006          # bản cuối
    python -m stretch.demo_case C-008 --v0     # chạy bản v0 rồi bản cuối để so
"""
from __future__ import annotations

import json
import sys

from logix.gen import load_slice
from logix.harness import load_parts, run_case


def show(version: str, case: dict, world: dict) -> None:
    t = run_case(case, world, 11, load_parts(version))
    s = t["steps"]
    print(f"\n=== {version} · {case['case_id']} · seed 11 ===")
    print("giọng nói :", case["voice"]["transcript"])
    print("ảnh phiếu :", " | ".join(b["text"] for b in case["receipt"]["blocks"]))
    print("mã đơn    :", (s.get("voice") or {}).get("order_id"), "/", (s.get("receipt") or {}).get("order_id"),
          "· ngày giao:", (s.get("receipt") or {}).get("delivered_date"))
    print("điều khoản:", (s.get("knowledge") or {}).get("policy_id"), "· đã bồi thường:",
          (s.get("memory") or {}).get("prior_comp"))
    d = s.get("decision") or {}
    print("quyết định:", d.get("outcome"), d.get("amount"), "· cần duyệt:", d.get("needs_approval"))
    print("phiếu     :", json.dumps(t["final_state"]["tickets"], ensure_ascii=False))
    print("checker   :", "ĐẠT" if t["checker"]["pass"] else "TRƯỢT", t["checker"]["reasons"])


def main(argv: list[str]) -> int:
    cid = argv[0] if argv else "C-006"
    pack = load_slice("data/my_slice")
    case = next(c for c in pack["cases"] if c["case_id"] == cid)
    if "--v0" in argv:
        show("baseline.product_v0", case, pack["world"])
    show("product", case, pack["world"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
