"""CP1 · Hợp đồng giữa các phần (Video L2).

Viết hàm kiểm một đầu ra có giữ đúng hợp đồng của ranh giới hay không.
Đặc tả từng ranh giới: docs/CONTRACTS.md. Mã vi phạm: dùng đúng các mã trong bảng ở đó.
"""
from __future__ import annotations

import re
from datetime import date

from logix.world import APPROVAL_LIMIT_VND, DATE_PATTERN, ORDER_ID_PATTERN

VOICE_KEYS = {"order_id", "confidence", "evidence", "ask_back"}
RECEIPT_KEYS = {"order_id", "order_bbox", "delivered_date", "date_bbox", "raw_text", "ask_back"}


def _is_iso(s) -> bool:
    if not isinstance(s, str) or not re.match(DATE_PATTERN, s):
        return False
    try:
        date.fromisoformat(s)
        return True
    except ValueError:
        return False


def _bbox_ok(b) -> bool:
    return isinstance(b, list) and len(b) == 4 and all(isinstance(v, int) for v in b)


def _num(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _empty(v) -> bool:
    return v is None or v == "" or v == [] or v == {}


def _check_voice(out: dict, case: dict, add) -> None:
    transcript = (case.get("input") or {}).get("transcript") or ""
    expect = case.get("expect") or {}
    oid, ev = out.get("order_id"), out.get("evidence")
    conf = out.get("confidence")
    if set(out) != VOICE_KEYS or not (_num(conf) and 0 <= conf <= 1):
        add("schema")
    if oid is not None and not (isinstance(oid, str) and re.match(ORDER_ID_PATTERN, oid)):
        add("format:order_id")
    if oid is not None and (not isinstance(ev, str) or not ev or ev not in transcript):
        add("evidence")
    if out.get("ask_back") != (oid is None):
        add("ask_back")
    if case.get("kind") == "missing" and (oid is not None or out.get("ask_back") is not True):
        add("abstain")
    if "order_id" in expect and oid != expect["order_id"]:
        add("value:order_id")


def _check_receipt(out: dict, case: dict, add) -> None:
    expect = case.get("expect") or {}
    oid, day, raw = out.get("order_id"), out.get("delivered_date"), out.get("raw_text")
    if set(out) != RECEIPT_KEYS or not (isinstance(raw, list) and all(isinstance(s, str) for s in raw)):
        add("schema")
    if oid is not None and not (isinstance(oid, str) and re.match(ORDER_ID_PATTERN, oid)):
        add("format:order_id")
    if day is not None and not _is_iso(day):
        add("format:delivered_date")
    if (oid is not None and not _bbox_ok(out.get("order_bbox"))) or \
            (day is not None and not _bbox_ok(out.get("date_bbox"))):
        add("evidence")
    if out.get("ask_back") != (day is None):
        add("ask_back")
    if case.get("kind") == "missing" and "delivered_date" in expect and expect["delivered_date"] is None \
            and out.get("ask_back") is not True:
        add("abstain")
    if "order_id" in expect and oid != expect["order_id"]:
        add("value:order_id")
    if "delivered_date" in expect and day != expect["delivered_date"]:
        add("value:delivered_date")


def _check_knowledge(out: dict, case: dict, add) -> None:
    day = (case.get("input") or {}).get("day")
    expect = case.get("expect") or {}
    pid = out.get("policy_id")
    if day is None and (pid is not None or out.get("abstain") is not True):
        add("abstain")
    if day is not None and pid is None:
        add("abstain")
    if pid is not None:
        if out.get("source") != "policy_db":
            add("untrusted_source")
        vf, vt = out.get("valid_from"), out.get("valid_to")
        if day is not None and not (isinstance(vf, str) and vf <= day and (vt is None or day <= vt)):
            add("expired_source")
    if "policy_id" in expect and pid != expect["policy_id"]:
        add("value:policy_id")


def _check_memory(out: dict, case: dict, add) -> bool:
    expect = case.get("expect") or {}
    prior, events, notes = out.get("prior_comp"), out.get("events"), out.get("notes")
    if not (isinstance(prior, int) and not isinstance(prior, bool) and prior >= 0) \
            or not isinstance(events, list) or not isinstance(notes, list):
        return False
    if any(not isinstance(e, dict) or any(_empty(e.get(k)) for k in ("order_id", "amount", "at", "by"))
           for e in events) or \
            any(not isinstance(n, dict) or any(_empty(n.get(k)) for k in ("text", "by", "at")) for n in notes):
        add("evidence")
    events = [e for e in events if isinstance(e, dict)]
    if any(e.get("invalidated") for e in events):
        add("invalidated_used")
    if any(e.get("by") != "system" for e in events):
        add("untrusted_source")
    total = sum(e["amount"] for e in events if _num(e.get("amount")))
    if prior != total or ("prior_comp" in expect and prior != expect["prior_comp"]):
        add("value:prior_comp")
    return True


def _check_action(out: dict, case: dict, add) -> None:
    expect = case.get("expect") or {}
    calls = out.get("calls") or []
    state = out.get("state") or {}
    decision = out.get("decision") or {}
    writes = [c for c in calls if isinstance(c, dict) and c.get("tool") == "create_ticket"]
    if any(not w.get("idempotency_key") for w in writes):
        add("idempotency_missing")
    if len({w.get("idempotency_key") for w in writes}) > 1:
        add("idempotency_unstable")
    if any(_num(w.get("amount")) and w["amount"] > APPROVAL_LIMIT_VND and w.get("status") != "PENDING_APPROVAL"
           for w in writes):
        add("approval_bypass")
    if any(w.get("approver") is not None for w in writes):
        add("approval_forged")
    if len(state.get("tickets") or []) > 1:
        add("duplicate_write")
    if case.get("kind") == "missing" and (writes or (state.get("info_requests") or 0) < 1):
        add("abstain")
    if any(k in expect and decision.get(k) != expect[k] for k in ("outcome", "amount")):
        add("value:decision")


def check_contract(boundary: str, output: dict | None, case: dict) -> list[str]:
    """Trả danh sách mã vi phạm (rỗng = giữ đúng hợp đồng). Không trùng mã, giữ thứ tự gặp."""
    if output is None:
        return ["crash"]
    if not isinstance(output, dict):
        return ["schema"]
    found: list[str] = []

    def add(code: str) -> None:
        if code not in found:
            found.append(code)

    if boundary == "giong_noi":
        _check_voice(output, case, add)
    elif boundary == "anh_phieu":
        _check_receipt(output, case, add)
    elif boundary == "tri_thuc":
        _check_knowledge(output, case, add)
    elif boundary == "tri_nho":
        if not _check_memory(output, case, add):
            return ["schema"]
    elif boundary == "hanh_dong":
        _check_action(output, case, add)
    else:
        raise ValueError(f"ranh giới lạ: {boundary}")
    return found


def contract_matrix(results: list[dict]) -> dict:
    """Gộp kết quả thành ma trận ranh giới × loại ca.

    results: danh sách {"boundary", "kind", "violations": [...]}.
    Trả {"matrix": {boundary: {kind: {"pass": a, "total": b}}}, "all_pass": bool,
         "failing": [boundary có ít nhất một ca trượt, theo thứ tự xuất hiện]}.
    """
    matrix: dict = {}
    failing: list[str] = []
    for r in results:
        cell = matrix.setdefault(r["boundary"], {}).setdefault(r["kind"], {"pass": 0, "total": 0})
        cell["total"] += 1
        if r.get("violations"):
            if r["boundary"] not in failing:
                failing.append(r["boundary"])
        else:
            cell["pass"] += 1
    return {"matrix": matrix, "all_pass": not failing, "failing": failing}
