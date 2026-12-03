"""Verifier: chấm câu model sửa, trả PASS/FAIL kèm lý do.

Thứ tự kiểm:
  1. empty       : output rỗng
  2. format      : nhiều dòng, hoặc có tiền tố kiểu "Câu đã sửa là:"   (chỉ ở chế độ strict)
  3. rewrite     : số từ khác câu gốc
  4. missed      : một từ bị chèn lỗi chưa được sửa đúng
     overcorrect : một từ vốn đúng bị đổi
So sánh từng từ bằng env.word_key: bỏ qua hoa/thường, vị trí dấu thanh và dấu câu.

strict (mặc định) dùng để lọc dataset; lenient chỉ để so sánh trong README.
"""
from __future__ import annotations

import re

from env import WORD_RE, nfc, word_key

PREFIX_RE = re.compile(r"^([^:]{1,40}):\s*(.*)$")
PREFIX_KEYWORDS = re.compile(r"sửa|đáp án|kết quả|câu đúng|answer|output|correct", re.IGNORECASE)
QUOTES = "\"'“”‘’«»`"


def _strip_prefix(line: str) -> tuple[str, bool]:
    m = PREFIX_RE.match(line)
    if m and PREFIX_KEYWORDS.search(m.group(1)):
        return m.group(2), True
    return line, False


def extract(output: str | None, lenient: bool = False) -> tuple[str | None, str | None]:
    """Lấy câu trả lời từ output thô. Trả (câu, None) hoặc (None, lý do lỗi)."""
    text = nfc(output or "").strip()
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    if not lines:
        return None, "empty"

    if lenient:
        for line in lines:
            line, _ = _strip_prefix(line)
            line = line.strip().strip(QUOTES).strip()
            if line:
                return line, None
        return None, "empty"

    if len(lines) > 1:
        return None, "format"
    line, had_prefix = _strip_prefix(lines[0])
    if had_prefix:
        return None, "format"
    line = line.strip().strip(QUOTES).strip()
    return (line, None) if line else (None, "empty")


def verify(task: dict, output: str | None, lenient: bool = False) -> dict:
    clean, err = extract(output, lenient)
    if err:
        return {"verdict": "FAIL", "reason": err, "reasons": [err], "output_clean": clean, "details": {}}

    gold = WORD_RE.findall(task["original"])
    pred = WORD_RE.findall(clean)
    if len(gold) != len(pred):
        return {"verdict": "FAIL", "reason": "rewrite", "reasons": ["rewrite"], "output_clean": clean,
                "details": {"gold_len": len(gold), "pred_len": len(pred)}}

    err_idx = {e["index"] for e in task["errors"]}
    fixed, missed, over = [], [], []
    for i, (g, p) in enumerate(zip(gold, pred)):
        ok = word_key(g) == word_key(p)
        if i in err_idx:
            if ok:
                fixed.append(i)
            else:
                missed.append({"index": i, "expected": g, "got": p})
        elif not ok:
            over.append({"index": i, "expected": g, "got": p})

    reasons = (["missed"] if missed else []) + (["overcorrect"] if over else [])
    return {"verdict": "FAIL" if reasons else "PASS",
            "reason": reasons[0] if reasons else "ok",
            "reasons": reasons,
            "output_clean": clean,
            "details": {"fixed": fixed, "missed": missed, "overcorrect": over}}
