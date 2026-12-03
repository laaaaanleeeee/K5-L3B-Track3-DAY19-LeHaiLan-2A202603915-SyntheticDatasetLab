"""Environment: sửa chính tả tiếng Việt.

reset(seed, n_errors) lấy một câu đúng, chèn n_errors lỗi bằng code và trả về task.
Chỉ giữ lỗi tạo ra từ KHÔNG có trong vocab của bộ câu gốc, để mỗi lỗi chỉ có một cách sửa.

Ba kiểu lỗi:
  - phu_am_dau : sai quy tắc ng/ngh, g/gh, c/k (ví dụ "ngành" -> "nghành")
  - teencode   : "không" -> "ko", "được" -> "đc", ...
  - telex      : gõ thiếu bộ gõ, "trường" -> "truwowngf"

Chạy `python env.py` để xem vài task mẫu và tự kiểm tra environment.
"""
from __future__ import annotations

import random
import re
import sys
import unicodedata
from pathlib import Path

DATA_FILE = Path(__file__).parent / "data" / "sentences.txt"
WORD_RE = re.compile(r"\w+")
TONE_MARKS = {"́": "s", "̀": "f", "̉": "r", "̃": "x", "̣": "j"}


def nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s)


def word_key(word: str) -> str:
    """Khoá so sánh một từ: không phân biệt hoa/thường và vị trí đặt dấu thanh.

    "hòa" == "hoà", "Trường" == "trường"; nhưng "ngành" != "nghành", "trường" != "truong".
    """
    d = unicodedata.normalize("NFD", word.lower())
    tone = "".join(c for c in d if c in TONE_MARKS)
    base = "".join(c for c in d if c not in TONE_MARKS)
    return nfc(base) + "|" + tone


def load_sentences(path: Path = DATA_FILE) -> list[str]:
    lines = path.read_text(encoding="utf-8").splitlines()
    return [nfc(l.strip()) for l in lines if l.strip() and not l.lstrip().startswith("#")]


SENTENCES = load_sentences()
VOCAB_KEYS = {word_key(w) for s in SENTENCES for w in WORD_RE.findall(s)}


# ---------------------------------------------------------------- chèn lỗi
def _base(ch: str) -> str:
    """Chữ cái gốc không dấu: 'ê' -> 'e', 'ư' -> 'u'."""
    return unicodedata.normalize("NFD", ch.lower())[0] if ch else ""


def _match_case(src: str, dst: str) -> str:
    return dst[:1].upper() + dst[1:] if src[:1].isupper() else dst


# (tiền tố, nguyên âm gốc đứng sau, thay bằng): mọi kết quả đều sai quy tắc chính tả
_INITIAL_RULES = [
    ("ngh", "ei", "ng"),
    ("ng", "aou", "ngh"),
    ("gh", "e", "g"),
    ("g", "aou", "gh"),
    ("k", "eiy", "c"),
    ("c", "aou", "k"),
]


def corrupt_initial(word: str) -> str | None:
    w = word.lower()
    for prefix, nexts, repl in _INITIAL_RULES:
        if w.startswith(prefix):
            nxt = _base(w[len(prefix):len(prefix) + 1])
            if nxt and nxt in nexts:
                return _match_case(word, repl + w[len(prefix):])
            return None  # khớp tiền tố dài hơn trước, không rơi xuống luật ngắn hơn
    return None


TEENCODE = {"không": "ko", "được": "đc", "với": "vs", "gì": "j", "vậy": "v", "mình": "mk", "bạn": "bn"}


def corrupt_teencode(word: str) -> str | None:
    t = TEENCODE.get(word.lower())
    return _match_case(word, t) if t else None


def corrupt_telex(word: str) -> str | None:
    out: list[str] = []
    tone = ""
    for ch in unicodedata.normalize("NFD", word):
        if ch in TONE_MARKS:
            tone = TONE_MARKS[ch]
        elif ch == "̂":            # mũ: â -> aa
            out.append(out[-1].lower())
        elif ch in ("̆", "̛"):  # trăng / móc: ă -> aw, ư -> uw
            out.append("w")
        elif ch == "đ":
            out.append("dd")
        elif ch == "Đ":
            out.append("Dd")
        else:
            out.append(ch)
    res = "".join(out) + tone
    return res if res != word else None


CORRUPTORS = {"phu_am_dau": corrupt_initial, "teencode": corrupt_teencode, "telex": corrupt_telex}


# ---------------------------------------------------------------- task
def candidate_errors(original: str) -> dict[str, list[tuple[int, str]]]:
    """Mọi lỗi có thể chèn, theo kiểu: {type: [(vị trí từ, từ sai), ...]}."""
    options: dict[str, list[tuple[int, str]]] = {}
    for i, m in enumerate(WORD_RE.finditer(original)):
        for name, fn in CORRUPTORS.items():
            c = fn(m.group())
            if c and c != m.group() and word_key(c) not in VOCAB_KEYS:
                options.setdefault(name, []).append((i, c))
    return options


def make_task(original: str, n_errors: int, rng: random.Random,
              task_id: str = "custom", seed: int | None = None) -> dict | None:
    matches = list(WORD_RE.finditer(original))
    options = candidate_errors(original)
    chosen: dict[int, tuple[str, str]] = {}
    for _ in range(n_errors):
        avail = {t: [o for o in opts if o[0] not in chosen] for t, opts in options.items()}
        avail = {t: v for t, v in avail.items() if v}
        if not avail:
            return None
        etype = rng.choice(sorted(avail))  # chọn kiểu trước để kiểu lỗi cân bằng hơn
        idx, wrong = rng.choice(avail[etype])
        chosen[idx] = (etype, wrong)

    noisy = original
    for idx in sorted(chosen, reverse=True):
        m = matches[idx]
        noisy = noisy[:m.start()] + chosen[idx][1] + noisy[m.end():]
    errors = [{"index": i, "type": chosen[i][0], "wrong": chosen[i][1], "correct": matches[i].group()}
              for i in sorted(chosen)]
    return {"task_id": task_id, "seed": seed, "n_errors": n_errors,
            "original": original, "noisy": noisy, "errors": errors}


def reset(seed: int, n_errors: int = 2) -> dict:
    """Cùng (seed, n_errors) -> cùng task."""
    rng = random.Random(seed)
    for _ in range(50):
        task = make_task(rng.choice(SENTENCES), n_errors, rng,
                         task_id=f"seed{seed}-e{n_errors}", seed=seed)
        if task:
            return task
    raise ValueError(f"Không tạo được task với seed={seed}, n_errors={n_errors}")


class SpellFixEnv:
    """Environment một bước: reset -> model trả câu đã sửa -> step chấm."""

    def __init__(self, n_errors: int = 2):
        self.n_errors = n_errors
        self.task: dict | None = None

    def reset(self, seed: int) -> str:
        self.task = reset(seed, self.n_errors)
        return self.task["noisy"]

    def step(self, action: str, lenient: bool = False) -> dict:
        from verifier import verify
        assert self.task is not None, "Gọi reset() trước"
        return verify(self.task, action, lenient=lenient)


# ---------------------------------------------------------------- tự kiểm tra
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    from verifier import verify

    print(f"Số câu gốc: {len(SENTENCES)} · vocab: {len(VOCAB_KEYS)} từ\n")
    for seed in range(5):
        t = reset(seed, 2)
        print(f"[{t['task_id']}] {t['noisy']}")
        for e in t["errors"]:
            print(f"    #{e['index']} {e['type']:<10} {e['wrong']} -> {e['correct']}")

    # 1) cùng seed -> cùng task
    assert all(reset(s, 2) == reset(s, 2) for s in range(50)), "reset không tái lập"
    # 2) lời giải tham chiếu PASS, câu đầu vào FAIL
    bad = []
    for ne in (1, 2, 3):
        for s in range(300):
            t = reset(s, ne)
            if verify(t, t["original"])["verdict"] != "PASS" or verify(t, t["noisy"])["verdict"] != "FAIL":
                bad.append(t["task_id"])
    print(f"\nTái lập theo seed: OK · tham chiếu PASS / đầu vào FAIL trên 900 task: "
          f"{'OK' if not bad else 'LỖI ' + str(bad[:5])}")

    # 3) bao nhiêu lỗi ứng viên bị loại vì trùng một từ có thật trong vocab
    total = rejected = 0
    for s in SENTENCES:
        for w in WORD_RE.findall(s):
            for fn in CORRUPTORS.values():
                c = fn(w)
                if c and c != w:
                    total += 1
                    rejected += word_key(c) in VOCAB_KEYS
    print(f"Lỗi ứng viên: {total} · bị loại vì trùng từ có thật: {rejected}")
