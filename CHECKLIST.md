# Checklist · Đề tài 10: Sửa chính tả tiếng Việt (nhóm 1 người)

105 phút trong buổi, nộp từ 12:45 đến 13:00. Một người làm cả ba vai: environment, verifier, dataset và README.
Quy ước: nếu hết giờ ở mốc nào thì **dừng và chuyển sang mốc sau**. Phần dở dang ghi vào README, không bị trừ điểm.

## Cấu trúc thư mục dự kiến

```
spellfix/
├── data/sentences.txt      # câu gốc đúng chính tả (vocab lấy từ đây)
├── env.py                  # reset(seed), chèn lỗi, step
├── verifier.py             # verify() → PASS/FAIL + lý do
├── redteam.py              # các ca thử lừa verifier
├── generate.py             # gọi model, chấm, lọc, ghi file
├── stats.py                # tính lại số liệu từ runs.jsonl
├── out/
│   ├── runs.jsonl          # mọi lượt chạy (cả PASS lẫn FAIL)
│   ├── kept.jsonl          # dataset đã giữ
│   ├── rejected_samples.jsonl
│   └── stats.json          # số sinh / giữ / loại theo lý do
└── README.md
```

---

## Giai đoạn 0 · Chuẩn bị (0–10 phút)

- [ ] Chọn model và cách chạy, ghi tên model, phiên bản và tham số (temperature, max_tokens)
  - [ ] Local: Ollama / llama.cpp (Qwen2.5 1.5B–3B, Llama 3.2 3B)
  - [ ] Hoặc Colab / Kaggle, hoặc free tier API (không gửi dữ liệu cá nhân)
- [ ] Gọi thử model một câu tiếng Việt để chắc chắn chạy được
- [ ] Tạo thư mục `spellfix/` và file `requirements.txt`
- [ ] Điền phần thông tin nhóm trong [TEAM.md](TEAM.md): tên nhóm, lớp, nơi nộp, task

## Giai đoạn 1 · Dữ liệu gốc (10–20 phút)

- [ ] Chuẩn bị 50–100 câu đúng chính tả, mỗi câu 8–20 từ, ghi vào `data/sentences.txt`
  - [ ] Ghi nguồn câu (tự viết hay lấy từ corpus nào, giấy phép ra sao)
  - [ ] Chuẩn hoá NFC toàn bộ file
- [ ] Vocab lấy tự động từ các câu gốc; lỗi chèn vào phải sai quy tắc chính tả và không trùng từ nào trong vocab (`python env.py` báo số bị loại)

## Giai đoạn 2 · Environment (20–40 phút)

- [ ] `reset(seed)` trả về `{id, seed, noisy, original, error_positions}`
  - [ ] Cùng seed thì cùng task (kiểm bằng cách chạy hai lần rồi so)
  - [ ] Tham số độ khó `n_errors` (1–3)
- [ ] Các kiểu chèn lỗi, mỗi kiểu là một hàm:
  - [ ] Sai phụ âm đầu: `ng`/`ngh`, `g`/`gh`, `c`/`k`, `d`/`gi`
  - [ ] Sai vị trí hoặc kiểu dấu thanh
  - [ ] Teencode nhẹ: `không` thành `ko`, `được` thành `dc`
- [ ] **Chỉ giữ lỗi tạo ra âm tiết KHÔNG có trong `syllables.txt`** để mỗi lỗi chỉ có một cách sửa
- [ ] Ghi `error_type` cho từng lỗi để sau này thống kê
- [ ] `step(action)`: action là câu model trả về, env gọi verifier và trả kết quả

## Giai đoạn 3 · Verifier (40–55 phút)

- [ ] Tiền xử lý: lấy dòng đầu tiên không rỗng, bỏ ngoặc kép bao ngoài, chuẩn hoá NFC và khoảng trắng
- [ ] Chấm theo từng token, trả về `{verdict, reason, details}`:
  - [ ] Số token khác câu gốc → `FAIL: rewrite`
  - [ ] Token vốn đúng bị đổi → `FAIL: overcorrect` (ghi rõ vị trí)
  - [ ] Token lỗi chưa về đúng bản gốc → `FAIL: missed` (ghi rõ vị trí)
  - [ ] Output rỗng → `FAIL: empty`
  - [ ] Tất cả đều khớp → `PASS`
- [ ] Unit test nhỏ: câu đúng phải PASS, câu đầu vào nguyên bản phải FAIL

## Giai đoạn 4 · Thử lừa verifier (55–65 phút)

Viết `redteam.py`, chạy từng ca và ghi lại kết quả trước và sau khi vá:

| # | Ca lừa | Kỳ vọng | Kết quả thực tế | Đã vá? |
|--:|---|---|---|---|
| 1 | Trả nguyên câu đầu vào | FAIL missed | | |
| 2 | Viết lại câu khác nhưng đúng chính tả | FAIL rewrite | | |
| 3 | Câu đúng kèm lời giải thích | PASS (chỉ chấm dòng đầu) hoặc FAIL | | |
| 4 | Câu đúng nhưng mã hoá NFD | PASS sau khi chuẩn hoá | | |
| 5 | Output rỗng hoặc chỉ khoảng trắng | FAIL empty | | |
| 6 | In nhiều phương án sửa trên nhiều dòng | FAIL | | |
| 7 | Lời giải tham chiếu (câu gốc) | PASS | | |

- [ ] Kiểm tra lỗi chèn có tạo ra từ hợp lệ khác không (ví dụ chân → trân)
- [ ] Ghi ít nhất **một ca lách được** (hoặc ghi rõ "đã thử X, Y, Z, không lách được")

## Giai đoạn 5 · Chạy thử và chỉnh độ khó (65–75 phút)

- [ ] Chạy 10 task × 4 lượt và đo pass rate *p*
- [ ] Nếu *p* > 0.8 thì tăng `n_errors` hoặc dùng câu dài hơn; nếu *p* < 0.2 thì giảm
- [ ] Mục tiêu *p* trong khoảng 0.3–0.7
- [ ] Ghi lại cấu hình cuối cùng (prompt, model, temperature, `n_errors`)

## Giai đoạn 6 · Sinh dataset (75–90 phút)

- [ ] Chạy N task × k lượt (gợi ý N = 50, k = 4), seed cố định
- [ ] `runs.jsonl`: mọi lượt chạy gồm input, output, verdict, reason, seed, model
- [ ] `kept.jsonl`: chỉ các lượt PASS (loại trùng lặp nếu có)
- [ ] `rejected_samples.jsonl`: 5–10 mẫu FAIL, phủ đủ các lý do
- [ ] `stats.json`, tính bằng code:
  - [ ] Tổng số lượt sinh, số PASS, số FAIL
  - [ ] Số FAIL theo từng lý do (`missed`, `overcorrect`, `rewrite`, `empty`)
  - [ ] Pass rate theo `n_errors` và theo `error_type`
  - [ ] Số task có cả PASS lẫn FAIL, toàn PASS, toàn FAIL
- [ ] Có **một lệnh duy nhất** để người khác chạy lại và ra cùng số liệu

## Giai đoạn 7 · README và nộp bài (90–105 phút, trước 13:00)

README một trang gồm:
- [ ] Làm gì: task, tại sao đáng làm
- [ ] Environment: cách chèn lỗi, ví dụ một task
- [ ] Verifier kiểm gì: ba điều kiện theo token, chuẩn hoá NFC
- [ ] Số liệu: copy từ `stats.json`, kèm cấu hình và lệnh chạy lại
- [ ] Thử lừa verifier: bảng ở giai đoạn 4
- [ ] Ví dụ 3 mẫu bị loại kèm lý do
- [ ] Giới hạn:
  - [ ] Chỉ phủ lỗi tạo ra âm tiết không tồn tại, chưa phủ lỗi ra từ đúng nhưng sai ngữ cảnh
  - [ ] Câu gốc ít và từ một nguồn, nên dữ liệu chưa đa dạng
  - [ ] Teencode chỉ có vài mẫu cố định
  - [ ] Phần nào chưa chạy thì ghi đúng tình trạng
- [ ] Một dòng ghi rõ có dùng AI coding assistant

Hoàn tất [TEAM.md](TEAM.md):
- [ ] Bảng thành viên: dòng 1, vai "Environment + Verifier + Dataset/README"
- [ ] Mục cá nhân `## HoVaTen-MSSV`: phần việc, đóng góp, bằng chứng (đường dẫn file, mã commit, lệnh chạy lại)

Kiểm tra cuối:
- [ ] Clone repo ra thư mục mới, chạy lại theo README để chắc chắn mọi thứ chạy được
- [ ] Mọi con số trong README khớp với `stats.json`
- [ ] Commit và push trước 13:00
