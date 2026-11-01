---
name: tao-videoai-flow
description: >-
  Tự động hóa toàn diện quy trình sản xuất video AI trên Google Flow (VŨ TƯ AI - Vlog Creator) và phát hành lên hệ sinh thái Ohana & Zalo. Tự động nhận diện giới tính nhân vật (Nam -> Nam Sài Gòn (Chuẩn), Nữ -> Nữ Sài Gòn (Chuẩn)), nhận đầu vào (ảnh nhân vật, bối cảnh, sản phẩm/mascot, kịch bản), xuất bản video 40 giây hoàn chỉnh, tự động dùng tài khoản @trivo.brian đăng video và gửi kèm bài viết nội dung tóm tắt (~50 từ) lên Group CỘNG ĐỒNG OHANA C và đồng thời đăng lên Group Zalo "OHANA TOÀN QUỐC TEAM TRÍ", sau đó gửi thông báo xác nhận vào Group TRỢ LÝ BÁO CÁO CÔNG VIỆC.
---

# Tao_VideoAI_Flow: Tự Động Hóa Sản Xuất Video AI & Đăng Tải Lên Ohana & Zalo

Kỹ năng này đóng gói toàn bộ quy trình vận hành chuẩn (SOP 7 bước khép kín) từ sản xuất video AI trên **Google Flow** (`flow.google.com`) đến tự động phát hành video kèm bài viết nội dung tóm tắt (~50 từ) đồng thời trên hệ thống **Ohana App** và **Group Zalo "OHANA TOÀN QUỐC TEAM TRÍ"**, sau đó tự động gửi báo cáo tiến độ.

---

## 🎯 Điểm Nổi Bật

1. **Phân tích Nhân vật & Đồng bộ Giọng đọc Tự động:**
   - 👨 **Nhân vật Nam:** Vùng miền `Miền Nam (Sài Gòn)` -> Tông giọng `Nam Sài Gòn (Chuẩn)`.
   - 👩 **Nhân vật Nữ:** Vùng miền `Miền Nam (Sài Gòn)` -> Tông giọng `Nữ Sài Gòn (Chuẩn)`.
2. **Quy trình Sản xuất 5 bước trên Google Flow:** Tạo kịch bản -> Tạo chuỗi ảnh -> Đồng nhất Prompt -> Xuất video đồng loạt -> Ghép Phim (Render 40 giây chuẩn FastStart).
3. **Phát hành Đa kênh Đồng bộ (Bước 6):**
   - **Bước 6.1: Gửi Video:**
     - Ohana: Dùng tài khoản Ohana **`@trivo.brian`** đăng video trực tiếp lên **`Group CỘNG ĐỒNG OHANA C`** (chuẩn Public Streaming không lỗi quyền).
     - Zalo: Tự động gửi file video hoàn chỉnh vào **`Group Zalo "OHANA TOÀN QUỐC TEAM TRÍ"`**.
   - **Bước 6.2: Gửi Nội dung Bài viết tóm tắt (~50 từ):**
     - Gửi kèm tin nhắn nội dung kịch bản tóm tắt (~50 từ) ngay dưới video ở cả 2 kênh (**Group CỘNG ĐỒNG OHANA C** và **Group Zalo "OHANA TOÀN QUỐC TEAM TRÍ"**) giúp thành viên nắm bắt thông điệp tức thì.
4. **Báo cáo Tự động (Bước 7):**
   - Gửi thông báo xác nhận tiến độ kèm mã Message ID bài đăng vào **`Group TRỢ LÝ BÁO CÁO CÔNG VIỆC`**.

---

## 📥 Dữ liệu đầu vào (Inputs)

1. **Ảnh Nhân vật (`--character`):** Chân dung người dẫn dắt / MC.
2. **Giới tính (`--gender`):** (Tùy chọn) `nam` hoặc `nu` nếu muốn chỉ định trực tiếp.
3. **Ảnh Bối cảnh (`--background`):** Văn phòng, sân khấu hoặc phòng thu ảo.
4. **Ảnh Sản phẩm / Mascot (`--product`):** Mascot đại diện, logo hoặc hình ảnh sản phẩm.
5. **Kịch bản / Nội dung (`--script-text` hoặc `--script-file`):** Đoạn văn bản ý tưởng 5 phân cảnh.
6. **Tự động đăng bài (`--auto-post`):** Bật cờ đăng lên Ohana & Zalo sau khi xuất video (mặc định: `True`).

---

## 📤 Dữ liệu đầu ra (Outputs)

- **File Video MP4 hoàn thiện:** `OHANA_SOCIAL_AI_VIDEO_HOAN_CHINH.mp4` (40 giây chuẩn HD 1280x720, giọng Sài Gòn tự nhiên).
- **Bài đăng Video & Content trên Ohana:** Đã đăng tệp video và bài viết tóm tắt (~50 từ) vào **`Group CỘNG ĐỒNG OHANA C`**.
- **Bài đăng Video & Content trên Zalo:** Đã đăng tệp video và bài viết tóm tắt (~50 từ) vào **`Group Zalo "OHANA TOÀN QUỐC TEAM TRÍ"`**.
- **Tin nhắn báo cáo:** Đã gửi báo cáo xác nhận vào **`Group TRỢ LÝ BÁO CÁO CÔNG VIỆC`**.

---

## ⚡ Cách kích hoạt và sử dụng nhanh (Quick Start)

```powershell
# Chạy quy trình sản xuất và tự động đăng tải trọn gói lên Ohana & Zalo
python ".agents\skills\tao-videoai-flow\scripts\generate_vlog_flow.py" `
  --character "input_data/character_nam.jpg" `
  --background "input_data/background.jpg" `
  --product "input_data/mascot.jpg" `
  --script-file "input_data/content.txt" `
  --output "D:\AGENT OHANA\OHANA_SOCIAL_AI_VIDEO_HOAN_CHINH.mp4" `
  --auto-post
```

---

## 📋 Chi tiết Quy trình 7 Bước Khép Kín

### 1. Bước 0: Chuẩn bị & Nhận diện Giọng đọc
- Nạp kịch bản vào ô `Ý TƯỞNG VLOG`, bật `Có lời thoại`.
- Nhận diện giới tính nhân vật:
  - Nếu là Nam: `Miền Nam (Sài Gòn)` -> `Nam Sài Gòn (Chuẩn)`.
  - Nếu là Nữ: `Miền Nam (Sài Gòn)` -> `Nữ Sài Gòn (Chuẩn)`.
- Gắn ảnh vào 3 slot: Slot 0 (Nhân vật), Slot 1 (Bối cảnh), Slot 2 (Sản phẩm).

### 2. Bước 1: Tạo kịch bản (`1. Tạo kịch bản`)
- AI phân tích và chia đều kịch bản thành 5 phân cảnh logic với thẻ thoại và chỉ định giọng đọc.

### 3. Bước 2: Tạo chuỗi ảnh (`2. Tạo chuỗi ảnh`)
- AI sử dụng model Nano Banana Pro tạo chuỗi 5 ảnh storyboard đồng nhất phong cách.

### 4. Bước 3: Đồng nhất Prompt (`3. Đồng nhất Prompt`)
- Đồng bộ hóa prompt tạo video của cả 5 cảnh với cú pháp `[DIALOGUE: "..."]` và các tag khuôn mặt.

### 5. Bước 4: Xuất video đồng loạt (`4. Xuất video đồng loạt`)
- Render 5 clip video độc lập (mỗi clip 8 giây) bằng model Omni Flash.

### 6. Bước 5: Ghép Phim (Render) & Xuất File
- Nối liền 5 cảnh thành video hoàn chỉnh 40 giây (`0:00 / 0:40`).
- Trích xuất trực tiếp stream MP4 từ player và lưu vào đĩa cứng.

### 7. Bước 6: Đăng Video & Nội dung (~50 từ) lên Ohana & Zalo
- **6.1. Đăng Video:**
  - **Trên Ohana:** Đăng nhập tài khoản Ohana **`@trivo.brian`** qua ConnectyCube API. Tải file video lên storage với chế độ `"public": true`, gửi tin nhắn đính kèm video vào **`Group CỘNG ĐỒNG OHANA C`** (`dialog_id: 6a79a796d80972000e4a47c9`).
  - **Trên Zalo:** Tự động điều hướng đến **`Group Zalo "OHANA TOÀN QUỐC TEAM TRÍ"`**, tải file video lên và nhấn gửi dạng tệp video MP4.
- **6.2. Đăng Nội dung Tóm tắt (~50 từ):**
  - **Trên Ohana:** Gửi tiếp tin nhắn bài viết tóm tắt nội dung video khoảng 50 từ ngay bên dưới video.
  - **Trên Zalo:** Gửi tiếp tin nhắn bài viết tóm tắt nội dung video khoảng 50 từ ngay bên dưới video.

### 8. Bước 7: Báo cáo vào Group TRỢ LÝ BÁO CÁO CÔNG VIỆC
- Gửi tin nhắn xác nhận hoàn thành vào **`Group TRỢ LÝ BÁO CÁO CÔNG VIỆC`** (`dialog_id: 6ad462cc626f00000f59df9a`):
  - Xác nhận video đã được sản xuất xong.
  - Xác nhận video và bài viết tóm tắt (~50 từ) đã được đăng thành công lên **Group CỘNG ĐỒNG OHANA C**.
  - Xác nhận video và bài viết tóm tắt (~50 từ) đã được đăng thành công lên **Group Zalo "OHANA TOÀN QUỐC TEAM TRÍ"**.
  - Thông báo hoàn tất toàn bộ quy trình.
