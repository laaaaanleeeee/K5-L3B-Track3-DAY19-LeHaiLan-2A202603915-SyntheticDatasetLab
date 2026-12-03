# Team

LAB 19 · Dataset từ environment của bạn. Nhóm 1–3 người · 105 phút trong buổi · nộp 12:45–13:00.

Hai phần: **environment** (task + verifier) và **dataset** (sinh → chấm → lọc). Nộp ba thứ: code, dataset, README một trang. Cách chấm: [RUBRIC.md](RUBRIC.md).

## Thông tin nhóm

- Tên nhóm: `LeHaiLan`
- Lớp: `L3B`
- Nơi nộp: https://github.com/laaaaanleeeee/K5-L3B-Track3-DAY19-LeHaiLan-2A202603915-SyntheticDatasetLab, thư mục [`spellfix/`](spellfix/)
- Task nhóm chọn: Sửa chính tả tiếng Việt. Câu đúng được chèn lỗi bằng code (phụ âm đầu ng/ngh·g/gh·c/k, teencode, gõ telex), model `qwen2.5:3b` sửa, verifier chấm theo từng từ

## Thành viên

Họ tên đầy đủ và MSSV của mọi thành viên. Nhóm một người chỉ điền dòng 1; nhóm hai người để trống dòng 3.

Vai do nhóm tự chia theo hai phần của lab:

- **Environment:** task, `reset` / action / `step`, chỗ model làm việc.
- **Verifier:** code trả PASS hoặc FAIL kèm lý do, và một ca đã thử lừa verifier (kết quả, và cách vá nếu lách được).
- **Dataset và README:** số lượt sinh, số giữ, vài mẫu bị loại kèm lý do, giới hạn còn thiếu.

| STT | Họ và tên | MSSV | Vai |
| --: | --------- | ---- | --- |
|   1 | Lê Hải Lân | 2A202603915 | Environment + Dataset  |
|   2 |           |      |     |
|   3 |           |      |     |

## Cá nhân

Mỗi thành viên tự viết một mục bên dưới (chép mẫu, đổi tiêu đề thành họ tên không dấu và MSSV, ví dụ `## NguyenVanAn-20241234`).

## LeHaiLan-2A202603915

### Phần việc phụ trách

Làm cả hai phần:
- Phần 1 (environment, verifier): [spellfix/env.py](spellfix/env.py), [spellfix/verifier.py](spellfix/verifier.py), [spellfix/redteam.py](spellfix/redteam.py), [spellfix/data/sentences.txt](spellfix/data/sentences.txt).
- Phần 2 (sinh, chấm, lọc): [spellfix/generate.py](spellfix/generate.py), [spellfix/stats.py](spellfix/stats.py), [spellfix/out/](spellfix/out/), [spellfix/README.md](spellfix/README.md).

### Đóng góp cụ thể

- **Task:** 60 câu tiếng Việt tự viết. `reset(seed, n_errors)` chèn 2–3 lỗi chỉ tạo ra từ không có thật (sai quy tắc ng/ngh, g/gh, c/k; teencode; gõ telex), để mỗi lỗi chỉ có một cách sửa.
- **Verifier:** kiểm `empty` → `format` (nhiều dòng hoặc tiền tố "Câu đã sửa là:") → `rewrite` (số từ khác câu gốc) → so từng từ: `missed` (từ lỗi chưa sửa đúng) và `overcorrect` (từ đúng bị đổi). Chuẩn hoá NFC, bỏ qua dấu câu, chữ hoa/thường và vị trí dấu thanh.
- **Thử lừa verifier:** 16 ca, 16/16 khớp kỳ vọng. Ca từ output thật của model là `Câu đã sửa là: ... tại trường ...`: verifier chấm FAIL `format`; ở chế độ lenient (bỏ tiền tố) vẫn FAIL `overcorrect` vì đổi ở→tại. Câu viết lại, nhồi hai phương án, chèn zero-width space đều bị FAIL `rewrite`. Lỗ hổng đã biết và ghi trong README: đặt dấu sai vị trí (`trừơng`) vẫn PASS, vì verifier cố ý bỏ qua vị trí dấu để chấp nhận cả `hòa` lẫn `hoà`. Lỗ hổng này không ảnh hưởng dataset vì env không chèn kiểu lỗi đó.
- **Dataset:** 50 task × 4 lượt = 200 lượt sinh, 0 lỗi API. PASS 73, FAIL 127 (pass rate 0.365). Lý do loại: missed 84, rewrite 39, overcorrect 4. Giữ lại 24 mẫu sau khi bỏ 49 bản trùng.

### Bằng chứng

- Dữ liệu: [spellfix/out/runs.jsonl](spellfix/out/runs.jsonl) (200 lượt), [spellfix/out/kept.jsonl](spellfix/out/kept.jsonl) (24 mẫu), [spellfix/out/rejected_samples.jsonl](spellfix/out/rejected_samples.jsonl), [spellfix/out/stats.json](spellfix/out/stats.json), [spellfix/out/config.json](spellfix/out/config.json).
- Lệnh tính lại số sinh, số giữ, số loại từ dữ liệu đã có (không cần model): `cd spellfix && python stats.py out/runs.jsonl`
- Lệnh sinh lại từ đầu (cần Ollama và `qwen2.5:3b`): `cd spellfix && python generate.py --n-tasks 50 --k 4 --n-errors 2,3`
- Lệnh kiểm tra environment và verifier: `python env.py`, `python redteam.py`
- Phần chưa làm: chưa thử model khác hay prompt khác; chưa phủ lỗi ra từ có thật nhưng sai ngữ cảnh.
