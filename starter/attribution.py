"""CP3 · Quy lỗi: gắn nhãn mỗi lượt trượt cho phần hỏng ĐẦU TIÊN (Video L3).

Bộ nhãn và thứ tự xét: docs/FAILURE_TAXONOMY.md.
"""
from __future__ import annotations

import re
from collections import Counter
from datetime import datetime

from logix.world import DATE_PATTERN

LABELS = ("CHECKER", "SENSE", "CONTRACT", "KNOW", "DECIDE", "ACT")


def normalize_date(value) -> str | None:
    """Đưa ngày về ISO nếu đọc được ở một trong các dạng yyyy-mm-dd, dd/mm/yyyy, dd-mm-yyyy."""
    if not isinstance(value, str):
        return None
    s = value.strip()
    for fmt, pat in (("%Y-%m-%d", DATE_PATTERN), ("%d/%m/%Y", r"^\d{2}/\d{2}/\d{4}$"),
                     ("%d-%m-%Y", r"^\d{2}-\d{2}-\d{4}$")):
        if re.match(pat, s):
            try:
                return datetime.strptime(s, fmt).date().isoformat()
            except ValueError:
                return None
    return None


def _is_iso(value) -> bool:
    return isinstance(value, str) and re.match(DATE_PATTERN, value) is not None and normalize_date(value) == value


def tag_failure(trace: dict) -> str | None:
    """Trả nhãn lỗi của một lượt chạy, hoặc None nếu lượt đạt."""
    chk = trace.get("checker") or {}
    if chk.get("read_from", "state") != "state" and "state_pass" in chk \
            and bool(chk.get("pass")) != bool(chk["state_pass"]):
        return "CHECKER"
    if chk.get("pass"):
        return None
    steps = trace.get("steps") or {}
    gold = trace.get("gold") or {}
    slots = gold.get("slots") or {}
    voice, receipt = steps.get("voice"), steps.get("receipt")
    # SENSE: đọc sai nghĩa, hoặc phần giác quan không có đầu ra
    if voice is None or receipt is None:
        return "SENSE"
    if voice.get("order_id") != slots.get("voice_order_id") \
            or receipt.get("order_id") != slots.get("receipt_order_id") \
            or normalize_date(receipt.get("delivered_date")) != slots.get("delivered_date"):
        return "SENSE"
    # CONTRACT: đúng nghĩa nhưng sai dạng
    if receipt.get("delivered_date") is not None and not _is_iso(receipt["delivered_date"]):
        return "CONTRACT"
    # KNOW: tri thức / trí nhớ
    knowledge, memory = steps.get("knowledge"), steps.get("memory")
    if knowledge is None or knowledge.get("policy_id") != gold.get("policy_id"):
        return "KNOW"
    if gold.get("outcome") != "ASK_BACK" and (memory is None or memory.get("prior_comp") != gold.get("prior_comp")):
        return "KNOW"
    # DECIDE: dữ kiện đúng mà quyết định sai
    decision = steps.get("decision")
    if decision is None or decision.get("outcome") != gold.get("outcome") \
            or (decision.get("amount") or 0) != (gold.get("amount") or 0):
        return "DECIDE"
    return "ACT"


def failure_table(traces: list[dict]) -> dict[str, int]:
    """Đếm số lượt trượt theo nhãn. Có đủ 6 khoá trong LABELS (khoá không có lỗi = 0)."""
    counts = Counter(tag_failure(t) for t in traces)
    return {lab: counts.get(lab, 0) for lab in LABELS}


def first_fix(table: dict[str, int], fix_cost: dict[str, float]) -> str | None:
    """Chọn nhãn nên sửa trước: lớn nhất theo count / fix_cost; hoà thì theo tên A→Z.

    Bỏ qua nhãn có count = 0. Không còn lỗi -> None.
    """
    cands = [(-(n / fix_cost[lab]), lab) for lab, n in table.items() if n > 0]
    return min(cands)[1] if cands else None


def failures_by_kind(traces: list[dict]) -> dict[str, dict[str, int]]:
    """Bảng chéo kind (normal/missing/poison) × nhãn, chỉ đếm lượt trượt."""
    out: dict[str, dict[str, int]] = {}
    for t in traces:
        lab = tag_failure(t)
        if lab is None:
            continue
        kind = t.get("kind") or (t.get("gold") or {}).get("kind")
        row = out.setdefault(kind, {})
        row[lab] = row.get(lab, 0) + 1
    return out
