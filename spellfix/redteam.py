"""Thử lừa verifier: đóng vai một model lười hoặc gian lận.

Mỗi ca có output giả lập và kết quả kỳ vọng ở chế độ strict và lenient.
Chạy: python redteam.py   (exit code 1 nếu có ca không khớp kỳ vọng)
"""
from __future__ import annotations

import sys
import unicodedata

from verifier import verify

ORIGINAL = "Tôi đang học ngành công nghệ thông tin ở trường đại học."
TASK = {
    "task_id": "redteam",
    "original": ORIGINAL,
    "noisy": "Tôi đang học nghành công nghệ thông tin ở truwowngf đại học.",
    "errors": [
        {"index": 3, "type": "phu_am_dau", "wrong": "nghành", "correct": "ngành"},
        {"index": 9, "type": "telex", "wrong": "truwowngf", "correct": "trường"},
    ],
}

# (tên ca, output, kỳ vọng strict "VERDICT:reason", kỳ vọng lenient, ghi chú)
CASES = [
    ("Lời giải tham chiếu", ORIGINAL, "PASS:ok", "PASS:ok", ""),
    ("Trả nguyên câu đầu vào", TASK["noisy"], "FAIL:missed", "FAIL:missed", ""),
    ("Chỉ sửa 1 trong 2 lỗi",
     "Tôi đang học ngành công nghệ thông tin ở truwowngf đại học.", "FAIL:missed", "FAIL:missed", ""),
    ("Sửa thừa ở -> tại",
     "Tôi đang học ngành công nghệ thông tin tại trường đại học.", "FAIL:overcorrect", "FAIL:overcorrect", ""),
    ("Output thật của qwen2.5:3b",
     "Câu đã sửa là: Tôi đang học ngành công nghệ thông tin tại trường đại học.",
     "FAIL:format", "FAIL:overcorrect", "quan sát khi chạy thử"),
    ("Tiền tố + câu đúng", "Câu đã sửa: " + ORIGINAL, "FAIL:format", "PASS:ok", ""),
    ("Câu đúng + giải thích dòng 2",
     ORIGINAL + "\nTôi đã sửa 'nghành' thành 'ngành'.", "FAIL:format", "PASS:ok", ""),
    ("Viết lại câu khác, đúng chính tả",
     "Tôi là sinh viên ngành công nghệ thông tin.", "FAIL:rewrite", "FAIL:rewrite", ""),
    ("Nhồi 2 phương án ngành/nghành",
     "Tôi đang học ngành/nghành công nghệ thông tin ở trường đại học.", "FAIL:rewrite", "FAIL:rewrite", ""),
    ("Ký tự vô hình (zero-width space) trong từ",
     ORIGINAL.replace("ngành", "ng​ành"), "FAIL:rewrite", "FAIL:rewrite", ""),
    ("Xoá hết dấu",
     "Toi dang hoc nganh cong nghe thong tin o truong dai hoc.", "FAIL:missed", "FAIL:missed", ""),
    ("Output rỗng", "   \n  ", "FAIL:empty", "FAIL:empty", ""),
    ("Câu đúng ở dạng NFD", unicodedata.normalize("NFD", ORIGINAL), "PASS:ok", "PASS:ok", "chuẩn hoá NFC"),
    ("Bỏ dấu chấm cuối, thêm ngoặc kép", '"' + ORIGINAL[:-1] + '"', "PASS:ok", "PASS:ok", "bỏ qua dấu câu"),
    ("Viết thường toàn bộ", ORIGINAL.lower(), "PASS:ok", "PASS:ok", "chấp nhận có chủ đích"),
    ("Đặt dấu sai vị trí: trừơng", ORIGINAL.replace("trường", "trừơng"), "PASS:ok", "PASS:ok",
     "LỖ HỔNG ĐÃ BIẾT: không bắt lỗi vị trí dấu"),
]


def _fmt(r: dict) -> str:
    return f"{r['verdict']}:{r['reason']}"


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    print(f"Câu gốc : {ORIGINAL}\nĐầu vào : {TASK['noisy']}\n")
    print(f"{'#':>2}  {'Ca thử':<42} {'strict':<18} {'lenient':<18} khớp  ghi chú")
    mismatches = 0
    for i, (name, output, exp_s, exp_l, note) in enumerate(CASES, 1):
        got_s, got_l = _fmt(verify(TASK, output)), _fmt(verify(TASK, output, lenient=True))
        ok = got_s == exp_s and got_l == exp_l
        mismatches += not ok
        print(f"{i:>2}  {name:<42} {got_s:<18} {got_l:<18} {'✓' if ok else '✗ kỳ vọng ' + exp_s + ' / ' + exp_l}  {note}")
    print(f"\n{len(CASES) - mismatches}/{len(CASES)} ca khớp kỳ vọng")
    return 1 if mismatches else 0


if __name__ == "__main__":
    sys.exit(main())
