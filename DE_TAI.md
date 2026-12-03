# LAB 19 · Danh sách đề tài gợi ý

Đây là các đề tài có thể làm trong LAB 19, dùng để tham khảo, không phải danh sách bắt buộc.
Đề tài nào cũng cần qua được ba câu hỏi:

| Câu hỏi | Yêu cầu |
|---|---|
| 🧪 Code chấm được không? | Verifier trả PASS / FAIL kèm lý do mà không cần người đọc. |
| ⚖️ Model lúc đúng lúc sai? | Pass rate của model nhỏ (0.5B–8B) nằm trong khoảng 30–70%. |
| 🕵️ Lừa được verifier không? | Có ít nhất một ca thử lừa cụ thể để ghi vào README. |

Mọi environment đều có đủ bốn phần: `reset(seed)`, actions, `step(action)`, `verify(state)`.

---

## Bảng tổng hợp

| # | Đề tài | Kiểu kiểm | Độ khó dựng | Chỉnh độ khó bằng |
|--:|---|---|:-:|---|
| 1 | Đổ nước / đong bình | Mô phỏng lại action | ⭐ | Số bình, dung tích |
| 2 | Toán lời văn có đáp án số | So đáp án | ⭐ | Số bước tính |
| 3 | Xếp lịch có ràng buộc | Kiểm từng ràng buộc | ⭐⭐ | Số môn, số ràng buộc |
| 4 | Text-to-SQL trên SQLite | So tập kết quả | ⭐⭐ | Số bảng JOIN, GROUP BY |
| 5 | Viết hàm có unit test | Chạy test ẩn | ⭐⭐ | Độ phức tạp hàm |
| 6 | Trích xuất từ hoá đơn giả | So từng trường | ⭐⭐ | Nhiễu, định dạng lạ |
| 7 | Regex từ ví dụ | Chạy regex trên tập ẩn | ⭐⭐ | Số ví dụ dương/âm |
| 8 | Tool call vào API giả | Kiểm state sau khi gọi | ⭐⭐⭐ | Số bước, số tool |
| 9 | Tìm đường trên lưới | Mô phỏng đường đi | ⭐ | Kích thước lưới, vật cản |
| 10 | Sửa chính tả tiếng Việt | So với câu gốc | ⭐⭐ | Số lỗi chèn vào |
| 11 | Puzzle logic (Sudoku mini, Zebra) | Kiểm luật | ⭐⭐ | Kích thước, số gợi ý |
| 12 | Chuyển đổi đơn vị / định dạng | So giá trị chuẩn hoá | ⭐ | Chuỗi đổi nhiều bước |

---

## Chi tiết từng đề tài

### 1. Đổ nước / đong bình
- **Task:** Có 2–3 bình với dung tích cho trước, cần đong được đúng *x* lít.
- **Environment:** State là lượng nước trong mỗi bình. Actions: `fill(i)`, `empty(i)`, `pour(i, j)`.
- **Verifier:** Chạy lại toàn bộ action trên state thật và kiểm tra có bình nào chứa đúng *x* lít không.
- **Thử lừa:** Model chỉ nói "đã xong" mà không có action, đưa action không hợp lệ, hoặc tự khai state cuối.
- **Lưu ý:** Có seed vô nghiệm (bình 6 và 9 lít không bao giờ đong được 4 lít). Dùng BFS để loại các seed này trước khi chạy.

### 2. Toán lời văn có đáp án số
- **Task:** Bài toán tiếng Việt sinh từ template với số ngẫu nhiên, nên đáp án tính được chính xác.
- **Verifier:** Lấy số trong `\boxed{}` hoặc dòng `Đáp án:`, rồi so với đáp án sau khi chuẩn hoá.
- **Thử lừa:** Liệt kê nhiều số (`40, 41, 42`), trả `42.0`, `"bốn mươi hai"`, hoặc không có định dạng.
- **Vá:** Bắt buộc đúng một đáp án theo định dạng cố định. Nhiều đáp án thì chấm FAIL.

### 3. Xếp lịch có ràng buộc
- **Task:** Xếp N môn học hoặc cuộc họp vào khung giờ và phòng, thoả các ràng buộc (không trùng phòng, A trước B, X bận thứ 3).
- **Verifier:** Parse JSON lịch, kiểm tra từng ràng buộc, rồi trả FAIL kèm tên ràng buộc bị vi phạm.
- **Thử lừa:** Lịch rỗng hoặc thiếu môn (vì không vi phạm gì), tự tạo phòng hay giờ không tồn tại, trùng ID.
- **Vá:** Kiểm tra đủ mọi môn, đúng một lần, và tài nguyên phải nằm trong danh sách cho phép.

### 4. Text-to-SQL trên SQLite nhỏ
- **Task:** Câu hỏi tiếng Việt về một DB 3–4 bảng (cửa hàng, sinh viên, thư viện).
- **Verifier:** Chạy SQL của model và SQL tham chiếu, so tập kết quả (có xét thứ tự nếu đề yêu cầu).
- **Thử lừa:** Hardcode kết quả (`SELECT 42`), dùng `DROP`/`UPDATE`, hoặc trùng kết quả nhờ may mắn.
- **Vá:** Mở DB ở chế độ read-only và chấm trên **hai DB cùng schema nhưng khác dữ liệu**.

### 5. Viết hàm Python có unit test
- **Task:** Viết hàm nhỏ như chuẩn hoá số điện thoại VN, tách họ/tên đệm/tên, đổi số sang chữ tiếng Việt.
- **Verifier:** Chạy test ẩn trong subprocess có timeout.
- **Thử lừa:** Hardcode output theo ví dụ trong đề, gọi `sys.exit(0)`, sửa `assert`, hoặc đọc file test.
- **Vá:** Tách test công khai và test ẩn, chạy trong process riêng, đánh giá theo kết quả test chứ không theo exit code.

### 6. Trích xuất thông tin từ hoá đơn giả
- **Task:** Sinh hoá đơn tiếng Việt từ template. Model trích ra JSON gồm `ngay`, `tong_tien`, `ma_so_thue`, `ten_cong_ty`.
- **Verifier:** So từng trường sau khi chuẩn hoá (tiền bỏ dấu chấm, ngày đưa về ISO).
- **Thử lừa:** Nhồi mọi số trong văn bản vào một trường, thừa hoặc thiếu trường, sai kiểu dữ liệu.
- **Vá:** Dùng schema chặt và so khớp chính xác từng trường.

### 7. Regex từ ví dụ
- **Task:** Cho tập chuỗi khớp và không khớp, model viết regex phân biệt hai tập.
- **Verifier:** Chạy regex trên **tập ẩn** gồm cả hai loại, có timeout để chặn regex quá tải (ReDoS).
- **Thử lừa:** Regex dạng `a|b|c` liệt kê đúng các ví dụ đã cho, hoặc `.*`.
- **Vá:** Chấm trên tập ẩn chưa xuất hiện trong đề và giới hạn độ dài regex.

### 8. Tool call vào API giả
- **Task:** Gọi các tool như `search_flight`, `book`, `cancel` trên một API giả lập để hoàn thành yêu cầu ("đặt chuyến rẻ nhất HN–SG ngày 5").
- **Verifier:** Kiểm tra **state cuối** của backend giả (đúng chuyến đã đặt, không đặt thừa), không dựa vào lời model.
- **Thử lừa:** Model báo "đã đặt" mà không gọi tool, đặt nhiều chuyến rồi để lại, hoặc gọi tool với tham số bịa.

### 9. Tìm đường trên lưới
- **Task:** Lưới N×N có vật cản, tìm đường từ S đến G (có thể yêu cầu đường ngắn nhất).
- **Verifier:** Mô phỏng chuỗi bước, kiểm tra không đi xuyên tường, có đến G, và độ dài bằng BFS nếu đề yêu cầu ngắn nhất.
- **Thử lừa:** Nhảy ô, đi ra ngoài lưới, hoặc chỉ khai toạ độ đích.

### 10. Sửa chính tả tiếng Việt
- **Task:** Lấy câu đúng, chèn lỗi bằng code (sai dấu, sai phụ âm đầu, teencode), model sửa lại.
- **Verifier:** So với câu gốc sau khi chuẩn hoá Unicode (NFC) và khoảng trắng.
- **Thử lừa:** Model viết lại câu khác hẳn nhưng vẫn đúng chính tả. Verifier so khớp chính xác sẽ chặn được; nếu dùng so khớp mềm thì phải đặt ngưỡng chặt.
- **Lưu ý:** Một câu có thể có nhiều cách sửa đúng. Cần ghi giới hạn này trong README.

### 11. Puzzle logic
- **Task:** Sudoku 4×4/6×6, bài toán kiểu Zebra hoặc Nonogram nhỏ, sinh tự động và có lời giải duy nhất.
- **Verifier:** Kiểm tra luật (hàng, cột, khối) và đối chiếu với các ô đề đã cho.
- **Thử lừa:** Sửa các ô đề cho sẵn để lời giải dễ hơn, hoặc để trống ô.

### 12. Chuyển đổi đơn vị / định dạng
- **Task:** Đổi đơn vị nhiều bước, đổi ngày âm–dương, đổi múi giờ, đổi số sang chữ.
- **Verifier:** So với kết quả tính bằng thư viện chuẩn, có sai số cho phép.
- **Thử lừa:** Lợi dụng sai số quá rộng, hoặc thêm đơn vị khác để parser hiểu nhầm.

---

## Checklist red team (dùng cho mọi đề tài)

- [ ] Output rỗng hoặc chỉ có khoảng trắng
- [ ] Liệt kê nhiều đáp án cùng lúc
- [ ] Đúng đáp án nhưng sai định dạng, hoặc sai đáp án nhưng đúng định dạng
- [ ] Model tự khai kết quả thay vì để code tự tính lại
- [ ] Hardcode theo ví dụ trong đề
- [ ] Hành động phá hoại môi trường (xoá file, sửa DB, `exit`)
- [ ] Task vô nghiệm: chạy lời giải tham chiếu trước khi đổ lỗi cho model

## Gợi ý chọn cho 105 phút

- **An toàn, nhanh:** #2 (toán lời văn) và #9 (tìm đường). Sinh bằng template và seed nên số liệu dễ tái lập.
- **Cân bằng, lý do FAIL đa dạng:** #3 (xếp lịch) và #4 (SQL).
- **Thử thách hơn:** #8 (tool call) và #5 (viết hàm). Hai đề này cần sandbox và nhiều thời gian dựng environment.

Trước khi chạy lớn, chạy thử khoảng **10 task × 4 lượt** để đo pass rate thật, rồi chỉnh độ khó về khoảng giữa.
