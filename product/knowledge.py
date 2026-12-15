"""Tri thức → lõi: tra điều khoản còn hiệu lực ở ngày giao (Ngày 17)."""
from __future__ import annotations


def _in_force(p: dict, day: str) -> bool:
    """Hiệu lực cần HAI mốc: valid_from <= day và (chưa hết hạn hoặc day <= valid_to)."""
    vf, vt = p.get("valid_from"), p.get("valid_to")
    return bool(vf) and vf <= day and (vt is None or day <= vt)


def lookup(policies: list[dict], day: str | None) -> dict:
    """Trả điều khoản theo hợp đồng tri_thuc (docs/CONTRACTS.md)."""
    if not day:
        return {"policy_id": None, "abstain": True, "reason": "thiếu ngày giao"}
    # Chỉ policy_db là nguồn sự thật; email/ghi chú khách không phải điều khoản.
    valid = [p for p in policies if p.get("source") == "policy_db" and _in_force(p, day)]
    if not valid:
        return {"policy_id": None, "abstain": True, "reason": "không có điều khoản hiệu lực"}
    best = max(valid, key=lambda p: p["valid_from"])     # nếu chồng lấn, lấy bản mới nhất
    return {**best, "abstain": False}
