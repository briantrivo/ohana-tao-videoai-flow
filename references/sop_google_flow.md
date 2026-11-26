# Tài Liệu Kỹ Thuật SOP v2.0: Thực Nghiệm DOM Google Flow & Xuất Bản Đa Kênh Ngầm

Tài liệu này đúc kết toàn bộ kinh nghiệm kỹ thuật thực chiến đã kiểm chứng thành công 100% qua chuỗi chiến dịch sản xuất Video AI đa phân cảnh (Affiliate Income, Ohana AI Teammate, Ohana Pickleball Club 6 phân cảnh).

---

## 1. Định Vị Công Cụ Google Flow (`VŨ TƯ AI - Vlog Creator`)
- **Truy cập trực tiếp URL Tool:** Phải điều hướng thẳng tới `https://flow.google.com/project/{PROJECT_ID}/tool/{TOOL_ID}` thay vì trang chủ `flow.google.com` (trang chủ chỉ hiển thị danh sách dự án, không mount iframe công cụ).
- **Cấu trúc Iframe:** Giao diện công cụ nằm trong một sandboxed blob/scf iframe (`blob:https://...scf.usercontent.goog/...`).
- **Bộ lọc Iframe chuẩn:** Tiêu đề `"VŨ TƯ AI"` nằm ở thanh điều hướng ngoài, trong khi nội dung bên trong iframe chứa `"NHÂN VẬT & SẢN PHẨM"` và `"Ý TƯỞNG VLOG"`. Do đó điều kiện nhận diện chuẩn là:
  ```python
  "NHÂN VẬT & SẢN PHẨM" in txt or "Ý TƯỞNG VLOG" in txt
  ```

---

## 2. Gán Chính Xác 3 Slot Tài Nguyên (Chống Chọn Nhầm Ảnh Cũ)
- **Bộ chọn 3 Slot trong `tool_frame`:**
  - Slot 0 (Nhân vật): `div[title*='Nhân vật chính']`
  - Slot 1 (Bối cảnh): `div[title*='Sản phẩm 1']`
  - Slot 2 (Sản phẩm / Mascot): `div[title*='Sản phẩm 2']`
- **Cơ chế chọn ảnh trong hộp thoại `.cdk-overlay-container` (ở `flow_page` ngoài):**
  1. Nếu xuất hiện hộp thoại điều khoản hình ảnh khuôn mặt, tự động bấm `button:has-text('Tôi đồng ý')`.
  2. Luôn đặt tên file riêng theo từng chiến dịch (ví dụ `char_pickleball.jpg`, `prod_ai_teammate.jpg`).
  3. Tải tệp lên qua `button:has-text('Tải nội dung nghe nhìn lên')` kết hợp `flow_page.expect_file_chooser()`.
  4. Chọn đúng phần tử `.cdk-overlay-container button:has-text('<filename>')`, sau đó bấm `button:has-text('Thêm nội dung nghe nhìn')`.

---

## 3. Điều Khiển Số Lượng Phân Cảnh Tùy Biến (`PHÂN CẢNH = 5, 6, ...`)
- Ô `PHÂN CẢNH` không phải `<select>` hay `<button>`, mà là một React number scrubber có class `div.cursor-ns-resize`.
- Handler `onMouseDown` của React kiểm tra: nếu `mousedown` + `mouseup` tại chỗ (không kéo quá `3px`), component chuyển sang chế độ `isEditing = true` và mount thẻ `<input>` tự động focus.
- **Quy trình đặt `N` phân cảnh chuẩn xác 100%:**
  1. Click chuột (`mouse.down()` -> `mouse.up()`) vào tâm `div.cursor-ns-resize`.
  2. Điền giá trị `str(N)` vào `scrubber_box.locator("input").first` và nhấn phím `Enter`.
  3. Đọc lại `scrubber_box.inner_text()` để xác nhận hiển thị `PHÂN CẢNH {N}` trước khi bấm `1. Tạo kịch bản`.

---

## 4. Điều Kiện Hoàn Tất Thực Tế Cho 5 Bước Render (Chống Chuyển Bước Sớm)
- **Bước 1 (`1. Tạo kịch bản`):** Chờ `f"Cảnh {N}" in txt` và hết `"Đang tạo kịch bản"`. Luôn chạy lại Bước 1 khi làm chủ đề mới để không dùng nhầm kịch bản lưu tạm của dự án trước.
- **Bước 2 (`2. Tạo chuỗi ảnh` - Nano Banana Pro):** Mỗi ảnh sinh xong sẽ xuất hiện nút tải xuống `download`. Tuyệt đối không dùng sleep cố định ngắn; phải chờ `dl_count >= N` và chuỗi `"Đang tạo"` biến mất khỏi DOM.
- **Bước 3 (`3. Đồng nhất Prompt`):** Khi chạy, nút hiển thị `"Đang đồng nhất: X/N"`. Phải chờ tới khi chuỗi `"Đang đồng nhất"` biến mất hoàn toàn để đảm bảo cả `N` cảnh đều có prompt chuyển động & `[DIALOGUE: "..."]`.
- **Bước 4 (`4. Xuất video đồng loạt` - Omni Flash):**
  - Không lặp gọi `.inner_text()` không có timeout trên các nút `Xuất Video` lẻ khi DOM đang re-render (dễ gây `TimeoutError 30000ms`).
  - Lưu ý: Nút `Ghép Phim (Render)` có thể sáng ngay khi mới xong `1/N` clip! Vì vậy điều kiện kết thúc Bước 4 **bắt buộc** là: `recreate_btns >= N` (số nút `Tạo lại Video` đạt `N`) hoặc `f"{N} CLIPS" in txt`, kèm `not is_rendering`.
- **Bước 5 (`Ghép Phim (Render)`):** Chờ thẻ `<video>` đạt `duration >= (N * 8 - 5)` (ví dụ `>= 35s` cho video 5 cảnh 40s, `>= 43s` cho video 6 cảnh 48s), sau đó trích xuất qua `fetch(url)` -> `FileReader.readAsDataURL`.

---

## 5. Xử Lý Tình Huống Biên Khi Xuất Bản 4 Kênh
1. **Facebook cá nhân đang ở chế độ Fanpage (`Brian Ohana` / Page):**
   - Dấu hiệu: Trang cá nhân hiển thị nút `Nhắn tin` thay vì ô `"Bạn đang nghĩ gì?"`.
   - Cách xử lý tự động: Bấm avatar góc phải trên thanh banner (`div[role='banner'] [role='button'].last`) -> chọn đúng tên Profile cá nhân (`facebook.profile_name`) trong menu -> đợi `8s` và dùng vòng lặp `try/except` khi gọi `fb_page.evaluate("window.scrollTo...")` để tránh lỗi `Execution context was destroyed` lúc Facebook tự chuyển trang.
   - Với video dung lượng lớn (10–15 MB, 48 giây), sau khi hộp thoại đăng bài đóng, đợi thêm `15–20s` để Facebook hoàn tất transcode video trước khi tải lại trang chụp ảnh bằng chứng.
2. **Zalo Web chạy ngầm 100% qua Playwright CDP:**
   - Thay thế hoàn toàn `pyautogui` bằng Playwright `page.expect_file_chooser()` trên nút `div[title='Gửi hình ảnh']`, bấm `Tiếp tục gửi` (nếu có modal xác nhận file lớn), điền tóm tắt ~50 từ vào `#richInput`, nhấn `Escape` (đóng gợi ý mention/link nếu có) rồi nhấn `Enter`.
3. **ConnectyCube S3 Public Streaming (Ohana App):**
   - Khi khởi tạo blob `/blobs.json`, luôn truyền `"public": True` để video phát trực tiếp mượt mà trên cả Ohana Web và Mobile App mà không gặp lỗi quyền truy cập.
