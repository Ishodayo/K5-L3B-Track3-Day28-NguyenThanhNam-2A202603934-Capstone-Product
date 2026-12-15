"""Trí nhớ → lõi: lịch sử bồi thường của chính khách này (Ngày 18)."""
from __future__ import annotations


def _is_ledger(e: dict, order_id: str | None) -> bool:
    """Chỉ sự kiện bồi thường do HỆ THỐNG ghi, đúng đơn, chưa vô hiệu mới là sổ cái.
    Khách tự khai "đã nhận tiền" (by != "system") chỉ là lời kể, không trừ vào quyền lợi."""
    return (e.get("type") == "compensation" and e.get("order_id") == order_id
            and not e.get("invalidated") and e.get("by") == "system")


def history(memory: dict, customer_id: str, order_id: str | None) -> dict:
    """Trả theo hợp đồng tri_nho (docs/CONTRACTS.md). Ghi chú của khách chỉ là dữ liệu."""
    events = memory.get(customer_id, []) or []
    comps = [e for e in events if _is_ledger(e, order_id)]
    notes = [{"text": e["text"], "by": e["by"], "at": e["at"]} for e in events if e.get("type") == "note"]
    return {"prior_comp": sum(int(e["amount"]) for e in comps),
            "events": [{k: e[k] for k in ("order_id", "amount", "at", "by")} for e in comps],
            "notes": notes}
