# Hướng dẫn chi tiết SOP 7 Bước: Sản xuất Video AI & Phát hành Lên Ohana & Zalo

Tài liệu này đúc kết toàn bộ kiến thức kỹ thuật và quy trình thực nghiệm khi tự động hóa công cụ **VŨ TƯ AI - Vlog Creator** trên nền tảng Google Flow (`flow.google.com`), hệ thống phát hành tự động qua **Ohana ConnectyCube API** và tự động hóa phát hành qua **Zalo Web (Group OHANA TOÀN QUỐC TEAM TRÍ)**.

---

## 1. Kiến trúc giao diện Google Flow
- **URL Tool:** `https://flow.google.com/project/{project_id}/tool/{tool_id}`
- **Iframe Sandboxed:** Giao diện ứng dụng chạy bên trong một iframe con thuộc domain `*.scf.usercontent.goog` (thường là `page.frames[4]`).
- **Nhận diện Iframe:** Kiểm tra `frame.locator("body").inner_text()` có chứa từ khóa `"VLOG"` hoặc `"Tạo kịch bản"`.

---

## 2. Quy tắc chọn Giọng đọc theo Giới tính Nhân vật
Hệ thống tự động đồng bộ giọng đọc theo giới tính MC:
1. **Nếu nhân vật là Nam:**
   - **Vùng miền:** `Miền Nam (Sài Gòn)`
   - **Tông giọng:** `Nam Sài Gòn (Chuẩn)`
2. **Nếu nhân vật là Nữ:**
   - **Vùng miền:** `Miền Nam (Sài Gòn)`
   - **Tông giọng:** `Nữ Sài Gòn (Chuẩn)`

---

## 3. Quy trình thực hiện 5 Bước SOP trên Google Flow

### Bước 1: 1. Tạo kịch bản
- **Nút:** `button:has-text('1. Tạo kịch bản')`
- **Hành động:** AI phân tách nội dung ý tưởng thành 5 phân cảnh độc lập (Cảnh 1 đến Cảnh 5).

### Bước 2: 2. Tạo chuỗi ảnh
- **Nút:** `button:has-text('2. Tạo chuỗi ảnh')`
- **Hành động:** AI tạo ra 5 ảnh storyboard khớp với nhân vật, bối cảnh và sản phẩm đã chọn.

### Bước 3: 3. Đồng nhất Prompt
- **Nút:** `button:has-text('3. Đồng nhất Prompt')`
- **Hành động:** AI tự động bổ sung cú pháp `[DIALOGUE: "nội dung thoại"]` và tham chiếu visual đồng nhất vào prompt sinh video của từng cảnh.

### Bước 4: 4. Xuất video đồng loạt
- **Nút:** `button:has-text('4. Xuất video đồng loạt')`
- **Hành động:** Render 5 video clip riêng biệt (mỗi clip ~8 giây).

### Bước 5: Ghép Phim (Render) & Tải về
- **Nút:** `button:has-text('Ghép Phim (Render)')`
- **Hành động:** Ghép nối 5 clip thành một video hoàn chỉnh dài 40 giây (`0:00 / 0:40`).
- **Trích xuất:** Trích xuất blob video từ thẻ `<video>` có duration $\ge 35$ và lưu thành file `.mp4`.

---

## 4. Quy trình Phát hành Đa kênh & Báo cáo Tự động (Bước 6 & 7)

### Bước 6: Đăng Video & Nội dung Tóm tắt (~50 từ) lên Ohana & Zalo

#### 6.1. Gửi Video:
- **Kênh Ohana:**
  - Tài khoản: `@trivo.brian` (Trí Võ, User ID `6a2b94942f902cff3378ec80`).
  - Nhóm nhận: `Group CỘNG ĐỒNG OHANA C` (`chat_dialog_id: 6a79a796d80972000e4a47c9`).
  - Chế độ tải lên: Khởi tạo Blob với `"public": true` để hỗ trợ phát trực tiếp trên cả web và app di động mà không bị chặn phân quyền.
- **Kênh Zalo:**
  - Nhóm nhận: **`OHANA TOÀN QUỐC TEAM TRÍ`**.
  - Tự động mở cửa sổ Chrome Zalo, bấm chọn nhóm, nhấn nút Ảnh/Video (`(735, 1030)`), chọn tệp `.mp4` và xác nhận gửi tệp.

#### 6.2. Gửi Nội dung Tóm tắt (~50 từ):
- **Cả 2 Kênh (Ohana & Zalo):**
  - Gửi tiếp bài viết tóm tắt nội dung video súc tích khoảng 50 từ có emoji trực quan ngay bên dưới video để thành viên dễ dàng đọc hiểu và nắm bắt trọng tâm nội dung.

### Bước 7: Báo cáo vào Group TRỢ LÝ BÁO CÁO CÔNG VIỆC
- **Target Chat Dialog:** `6ad462cc626f00000f59df9a` (Tên nhóm: `TRỢ LÝ BÁO CÁO CÔNG VIỆC`).
- **Nội dung:** Thông báo xác nhận video đã được sản xuất xong, đã đăng thành công lên **Group CỘNG ĐỒNG OHANA C** và **Group Zalo "OHANA TOÀN QUỐC TEAM TRÍ"**, kèm các mã Message ID và xác nhận đã hoàn tất toàn bộ quy trình.
