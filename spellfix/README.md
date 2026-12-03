# LAB 19 · Sửa chính tả tiếng Việt

## Làm gì
Environment lấy câu tiếng Việt đúng chính tả và dùng code chèn lỗi vào. Model `qwen2.5:3b` (chạy local qua Ollama, miễn phí) sửa câu.
Verifier chấm PASS/FAIL theo từng từ. Chỉ lượt PASS được giữ lại làm dataset, gồm các cặp câu lỗi → câu đúng.
Model nhỏ xử lý dấu tiếng Việt chưa tốt, nên task có độ khó vừa phải và verifier phân biệt được lượt đúng với lượt sai.

## Chạy lại
Chỉ cần Python 3.10+ và Ollama đang chạy, không cài thêm thư viện.
```bash
ollama pull qwen2.5:3b
python env.py                                    # xem task mẫu và tự kiểm tra environment
python redteam.py                                # 16 ca thử lừa verifier
python generate.py --n-tasks 50 --k 4 --n-errors 2,3   # sinh, chấm, lọc → out/
python stats.py out/runs.jsonl                   # tính lại số liệu từ runs.jsonl
```

## Environment
- 60 câu gốc tự viết ([data/sentences.txt](data/sentences.txt)). `reset(seed, n_errors)`: cùng seed thì cùng task.
- Ba kiểu lỗi: `phu_am_dau` (ngành→nghành, của→kủa), `teencode` (không→ko, với→vs), `telex` (trường→truwowngf).
- Chỉ chèn lỗi tạo ra từ không có thật, để mỗi lỗi chỉ có một cách sửa. Luật chèn được thiết kế để luôn sai chính tả, và từ sai không được trùng từ nào trong vocab (782 lỗi ứng viên, 0 bị loại).
- Ví dụ task: `Bác sĩ khuyên tôi nên nghủ đủ giấc và uống nhiều nuwowcs.` → `...ngủ... nước.`
- `python env.py` tự kiểm tra: cùng seed cho cùng task; trên 900 task, câu gốc luôn PASS và câu đầu vào luôn FAIL.

## Verifier kiểm gì
Kiểm theo thứ tự `empty` → `format` (nhiều dòng hoặc tiền tố "Câu đã sửa là:") → `rewrite` (số từ khác câu gốc) → so từng từ:
`missed` (từ bị chèn lỗi chưa được sửa đúng), `overcorrect` (từ vốn đúng bị đổi).
Verifier chuẩn hoá NFC, bỏ qua dấu câu, chữ hoa/thường và vị trí dấu thanh. Chế độ strict dùng để lọc dataset; lenient (bỏ tiền tố, lấy dòng đầu) chỉ để so sánh.

## Số liệu
Cấu hình: `qwen2.5:3b`, temperature 0.7, seed của model = `seed*1000 + lượt`, **50 task × 4 lượt**, n_errors xoay vòng 2,3, seed task từ 0 đến 49.
Mọi con số trong bảng lấy từ [out/stats.json](out/stats.json). `stats.py` tính lại từ `runs.jsonl` ra đúng các số này.

| | Số |
|---|---|
| Lượt sinh / lỗi API | 200 / 0 |
| PASS / FAIL (strict) | **73 / 127**, pass rate **0.365** |
| PASS lenient | 73 (0.365). Không lượt nào bị FAIL vì `format` |
| FAIL theo lý do | missed 84 · rewrite 39 · overcorrect 4 · format 0 · empty 0 |
| Pass rate theo số lỗi mỗi câu | 2 lỗi: 37/100 (0.37) · 3 lỗi: 36/100 (0.36) |
| Tỉ lệ sửa đúng từng lỗi* | phụ âm đầu 88/134 (0.66) · telex 155/225 (0.69) · teencode 38/42 (0.90) |
| Task có cả PASS lẫn FAIL / toàn PASS / toàn FAIL | 14 / 10 / 26 |
| Giữ lại ([out/kept.jsonl](out/kept.jsonl)) | **24** mẫu, sau khi bỏ 49 bản trùng (cùng task, cùng câu trả lời) |

\* Chỉ tính các lượt chấm được từng từ, tức là không bị `rewrite`, `format` hay `empty`.

Lần chạy thử trước đó (10 task × 4 lượt, n_errors 1,2,3, lưu ở [out/pilot/](out/pilot/)) cho pass rate 0.75.
Riêng câu có 1 lỗi là 14/16 (0.875), quá dễ, nên lần chạy chính chỉ dùng 2 và 3 lỗi.

## Thử lừa verifier
`python redteam.py`: 16/16 ca ra đúng kết quả kỳ vọng.
- Output thật của model khi chưa có system prompt: `Câu đã sửa là: ... tại trường ...` → strict FAIL `format`, lenient FAIL `overcorrect` (ở→tại).
- Trả nguyên câu đầu vào, hoặc chỉ sửa một trong hai lỗi → FAIL `missed`.
- Viết lại thành câu khác vẫn đúng chính tả, nhồi hai phương án `ngành/nghành`, chèn ký tự vô hình (zero-width space) vào giữa từ → FAIL `rewrite`.
- Câu đúng nhưng mã hoá NFD, bỏ dấu chấm cuối, thêm ngoặc kép, viết thường → PASS (chấp nhận có chủ đích).
- **Lỗ hổng đã biết:** đặt dấu sai vị trí (`trừơng`) vẫn PASS, vì verifier cố ý bỏ qua vị trí dấu để chấp nhận cả `hòa` lẫn `hoà`. Lỗ hổng này không ảnh hưởng dataset, vì env không chèn kiểu lỗi đó và cả 24 mẫu giữ lại đều giống hệt câu gốc.

## Mẫu bị loại
Lấy từ [out/rejected_samples.jsonl](out/rejected_samples.jsonl):

| Lý do | Đầu vào | Model trả về |
|---|---|---|
| `missed` | `...trước khi ra nghoài.` | `...trước khi ra **ngoại**.` (đúng: ngoài) |
| `missed` | `Đội bóng kủa trường giành chiến thawngs...` | `Đội bóng **kủa** trường giành chiến **th负ngs**...` (giữ lỗi, chèn chữ Hán) |
| `overcorrect` | `...mở cửa từ bảy giowf sáng đến chins giowf tối.` | `...từ **sáu** giờ sáng đến chín giờ tối.` (sửa đúng 3 lỗi nhưng đổi bảy→sáu) |
| `overcorrect` | `...lúc tám giờ.` | `...lúc **8** giờ.` |
| `rewrite` | `...uống nhieeuf nuwowcs.` | `...uống nước **đủ lượng**.` |
| `rewrite` | `...trước khi ra nghoài.` | `...trước khi ra **khỏi** ngoài.` |

## Nhận xét
- Phần lớn ca `missed` là model sửa ra một từ sai khác chứ không phải bỏ qua lỗi, ví dụ `Ngayf → Ngay` (đúng: Ngày) sai cả 4/4 lượt.
- Độ khó phân cực theo từng task: 26/50 task toàn FAIL và chỉ 14 task có cả PASS lẫn FAIL. Pass rate trung bình ở mức giữa, nhưng độ khó thật phụ thuộc vào từ bị chèn lỗi.
- 49/73 lượt PASS là bản trùng. Dù temperature 0.7, model vẫn thường trả cùng một câu.

## Giới hạn
- Chỉ phủ lỗi tạo ra từ không có thật. Chưa phủ lỗi ra từ có thật nhưng sai ngữ cảnh (chân/trân, dành/giành).
- Chỉ kiểm "từ có thật" bằng vocab của 60 câu gốc, chưa dùng từ điển đầy đủ.
- Dataset nhỏ: 24 mẫu từ 24/50 task. Chỉ có một nguồn câu tự viết nên chủ đề hẹp. Teencode chỉ có 7 từ cố định.
- Mẫu giữ lại là những câu model đã sửa được, nên thiên về các lỗi dễ. Câu khó (26 task toàn FAIL) không có mẫu nào.
- Verifier bỏ qua chữ hoa/thường và vị trí dấu thanh.
- Chỉ thử một model và một prompt. Kết quả có thể khác nhẹ giữa các máy hoặc phiên bản Ollama dù seed cố định.

## Công cụ
Có dùng AI coding assistant để gợi ý đề tài, hỗ trợ phân tích đề tài + dựng khung code.
