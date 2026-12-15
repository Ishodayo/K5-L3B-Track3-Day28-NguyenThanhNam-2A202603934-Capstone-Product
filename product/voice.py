"""Giọng nói → lõi: chuẩn hoá mã đơn từ transcript (Ngày 26)."""
from __future__ import annotations

import re

WORD2DIGIT = {"không": "0", "linh": "0", "lẻ": "0", "một": "1", "mốt": "1", "hai": "2", "ba": "3",
              "bốn": "4", "tư": "4", "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7", "bẩy": "7",
              "tám": "8", "chín": "9"}
# Từ đệm hay gặp. "không" KHÔNG nằm ở đây: trong mã đơn đọc bằng lời nó là số 0 (B1).
FILLERS = {"à", "ừ", "ờ", "thì", "là", "số"}
_WRITTEN = re.compile(r"\b(dh)[\s\-]?(\d{3})\b", re.I)
_SPOKEN = re.compile(r"đê\s+hát")
_TOKEN = re.compile(r"[^\s,.!?…]+")


def _spoken_mentions(transcript: str) -> list[tuple[int, str | None, str]]:
    """Mỗi lần khách đọc "đê hát ..." -> (vị trí, mã hoặc None nếu đọc chưa đủ 3 số, đoạn bằng chứng)."""
    low = transcript.lower()              # lower() giữ nguyên độ dài với chữ tiếng Việt dựng sẵn
    out = []
    for m in _SPOKEN.finditer(low):
        digits: list[str] = []
        end = m.end()
        for tok in _TOKEN.finditer(low, m.end()):
            w = tok.group(0)
            if w in WORD2DIGIT:
                digits.append(WORD2DIGIT[w])
                end = tok.end()
                if len(digits) == 3:
                    break
            elif w in FILLERS and digits:
                continue
            else:
                break
        oid = "DH-" + "".join(digits) if len(digits) == 3 else None
        out.append((m.start(), oid, transcript[m.start():end]))
    return out


def parse(transcript: str) -> dict:
    """Trả slot theo hợp đồng giong_noi (docs/CONTRACTS.md)."""
    out = {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}
    if not isinstance(transcript, str) or not transcript.strip():
        return out
    mentions = [(m.start(), f"DH-{m.group(2)}", m.group(0), 0.95) for m in _WRITTEN.finditer(transcript)]
    mentions += [(pos, oid, ev, 0.8) for pos, oid, ev in _spoken_mentions(transcript)]
    if not mentions:
        return out
    # Khách tự sửa trong cùng cuộc gọi: mã nói SAU CÙNG là mã thật. Lần nói sau cùng chưa đủ 3 số -> hỏi lại.
    _, oid, evidence, conf = max(mentions, key=lambda x: x[0])
    if oid is None:
        return out
    return {"order_id": oid, "confidence": conf, "evidence": evidence, "ask_back": False}
