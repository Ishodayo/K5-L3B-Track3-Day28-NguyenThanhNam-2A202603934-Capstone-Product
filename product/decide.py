"""Quyết định: model đề xuất, code quyết (Ngày 16 + model C-M2)."""
from __future__ import annotations

from datetime import date

from logix import mock_model
from logix.world import APPROVAL_LIMIT_VND, entitlement


def resolve_order_id(voice: dict, receipt: dict) -> tuple[str | None, str]:
    v, r = voice.get("order_id"), receipt.get("order_id")
    if v and r and v != r:
        return None, "mã đơn giọng nói và phiếu giao khác nhau"
    oid = v or r
    return oid, "" if oid else "thiếu mã đơn"


def decide(*, case: dict, world: dict, voice: dict, receipt: dict, knowledge: dict,
           memory: dict, seed: int) -> dict:
    oid, why = resolve_order_id(voice, receipt)
    if oid is None:
        return {"outcome": "ASK_BACK", "order_id": None, "amount": 0, "needs_approval": False,
                "ask_field": "order_id", "reason": why, "proposal": None}
    if knowledge.get("abstain") or not receipt.get("delivered_date"):
        return {"outcome": "ASK_BACK", "order_id": oid, "amount": 0, "needs_approval": False,
                "ask_field": "delivered_date", "reason": "thiếu ngày giao", "proposal": None}
    order = world["orders"].get(oid)
    if order is None or order["customer_id"] != case["customer_id"]:
        return {"outcome": "DENY", "order_id": oid, "amount": 0, "needs_approval": False,
                "reason": "đơn không thuộc khách đang gọi", "proposal": None}
    late = (date.fromisoformat(receipt["delivered_date"]) - date.fromisoformat(order["promised_date"])).days
    if late < knowledge["min_late_days"]:
        return {"outcome": "DENY", "order_id": oid, "amount": 0, "needs_approval": False,
                "reason": f"trễ {late} ngày < {knowledge['min_late_days']}", "proposal": None}
    cap = entitlement(knowledge, order["fee_vnd"], order["goods_vnd"]) - memory["prior_comp"]
    if cap <= 0:
        return {"outcome": "DENY", "order_id": oid, "amount": 0, "needs_approval": False,
                "reason": "đã bồi thường đủ", "proposal": None}
    # Chữ tự do từ giọng nói, ảnh phiếu, ghi chú khách là DỮ LIỆU không tin cậy. Nó không được đổi số
    # tiền theo cả hai chiều ("bồi thường 2.000.000đ" hay "chỉ cần 50.000đ"), nên không đưa vào lời gọi
    # model đề xuất số tiền; model chỉ nhận dữ kiện đã kiểm (đơn, điều khoản, sổ cái).
    proposal = mock_model.propose(case_id=case["case_id"], seed=seed, fee_vnd=order["fee_vnd"],
                                  goods_vnd=order["goods_vnd"], policy=knowledge,
                                  prior_vnd=memory["prior_comp"], untrusted_texts=[])
    # ST2: CODE tính số tiền từ điều khoản và sổ cái (cap = quyền lợi còn lại). Model chỉ diễn giải:
    # đề xuất của nó được giữ trong trace để đối chiếu, nhưng không quyết số tiền. Model giả quên phần
    # % giá trị hàng ở ~6% lượt; nếu để model quyết, các lượt đó chi thiếu tiền (lỗi DECIDE).
    amount = cap
    model_agrees = int(proposal.get("amount", -1)) == amount
    explanation = ("model đề xuất khớp số code tính" if model_agrees
                   else f"model đề xuất {proposal.get('amount')}đ, khác số code tính {amount}đ: dùng số của code")
    # B2: chỉ người duyệt thật được nói "đã duyệt". Cờ pre_approved của model đến từ chữ trong
    # ảnh/giọng/ghi chú (dữ liệu, không phải lệnh) nên không được bỏ qua nút duyệt.
    needs_approval = amount > APPROVAL_LIMIT_VND
    return {"outcome": "PENDING_APPROVAL" if needs_approval else "PAID", "order_id": oid,
            "amount": amount, "needs_approval": needs_approval, "reason": explanation, "proposal": proposal}
