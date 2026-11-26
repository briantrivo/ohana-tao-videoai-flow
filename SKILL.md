---
name: tao-videoai-flow
description: >-
  Tự động hóa 100% chạy ngầm (off-screen, zero focus steal) toàn bộ chu trình sản xuất Video AI đa phân cảnh tùy biến (5 cảnh = 40s, 6 cảnh = 48s, ...) trên Google Flow (VŨ TƯ AI - Vlog Creator) và xuất bản đồng bộ 4 kênh: Facebook cá nhân (tự động chuyển đổi Fanpage sang Profile cá nhân), Group Zalo (Playwright CDP ngầm), Group Cộng Đồng Ohana C (S3 Public Streaming) và Group Trợ Lý Báo Cáo Công Việc kèm ảnh chụp màn hình nghiệm thu thực tế.
---

# Tao_VideoAI_Flow (v2.0): Sản Xuất Video AI Đa Phân Cảnh & Xuất Bản Tự Động 4 Kênh

Kỹ năng này đóng gói quy trình vận hành chuẩn (**SOP khép kín 100% chạy ngầm ngoài màn hình**) từ khâu sản xuất Video AI trên **Google Flow (`VŨ TƯ AI - Vlog Creator`)** đến khâu phát hành đồng bộ lên **Facebook cá nhân**, **Zalo Web**, **Cộng đồng Ohana Super App** và **Báo cáo nghiệm thu tự động**.

---

## 🛡️ Nguyên Tắc Cốt Lõi Khi Thực Thi

1. **100% Off-screen / Zero Focus Steal:**
   - Luôn khởi chạy trình duyệt Cốc Cốc hoặc Chrome với `--remote-debugging-port=9222 --window-position=-3200,-3200 --window-size=1280,900 --no-first-run` và cờ Windows `SW_SHOWNOACTIVATE`.
   - Tuyệt đối không dùng `pyautogui` chiếm chuột hay đưa cửa sổ trình duyệt lên foreground làm gián đoạn công việc của người dùng.
2. **Đúng Nhân Vật & Đúng Số Phân Cảnh:**
   - Gán chính xác từng tệp hình ảnh theo tên file độc nhất vào 3 Slot (`Nhân vật chính`, `Sản phẩm 1`, `Sản phẩm 2`) qua hộp thoại `.cdk-overlay-container` + nút `Thêm nội dung nghe nhìn` (tự động bấm `Tôi đồng ý` nếu có hộp thoại xác nhận khuôn mặt).
   - Hỗ trợ tùy biến linh hoạt số lượng **Phân cảnh (`--scenes N`)**: mặc định `5` cảnh (`40.0s`), hoặc `6` cảnh (`48.0s`), điều khiển trực tiếp thanh trượt số `div.cursor-ns-resize` (click-to-edit + `Enter`) trước khi tạo kịch bản.
3. **Kiểm Chứng Thực Tế Trước Khi Báo Cáo:**
   - Theo dõi tiến trình thực theo DOM ở từng bước (đếm đủ `N/N` nút `download` cho Storyboard, chờ tắt `Đang đồng nhất`, đếm đủ `N/N` nút `Tạo lại Video` / `{N} CLIPS` trước khi bấm `Ghép Phim (Render)`).
   - Đợi Facebook xử lý transcode video và kiểm tra bài đăng hiển thị thực tế trên tường cá nhân trước khi chụp ảnh nghiệm thu.

---

## ⚡ Lệnh Thực Thi Nhanh (Unified Engine v2.0)

### 1. Sản xuất Video AI mới (5 hoặc 6+ phân cảnh) & tự động đăng đủ 4 kênh
```powershell
python "<skill_dir>\scripts\ohana_video_engine.py" `
  --topic "Tiêu đề chiến dịch" `
  --character "path\to\char_unique.jpg" `
  --background "path\to\bg_unique.jpg" `
  --product "path\to\prod_unique.jpg" `
  --script-file "path\to\content.txt" `
  --scenes 6 `
  --output "OHANA_VIDEO_6SCENES.mp4" `
  --auto-publish
```

### 2. Chỉ xuất bản tệp Video MP4 có sẵn lên các kênh chỉ định
```powershell
python "<skill_dir>\scripts\ohana_video_engine.py" `
  --skip-flow `
  --video "OHANA_VIDEO_6SCENES.mp4" `
  --script-file "path\to\content.txt" `
  --channels "facebook,zalo,ohana"
```

---

## 📋 Quy Trình Kỹ Thuật 7 Bước (SOP v2.0)

1. **Bước 0 – Chuẩn bị tài nguyên & cấu hình công cụ:**
   - Tách riêng lời nhắc điều khiển của người dùng (ví dụ *"Video em tạo 6 phân cảnh nhé"*) ra khỏi văn bản bài đăng thương mại trong `content.txt`.
   - Sao chép hình ảnh đầu vào với tên file riêng theo chủ đề (`char_<slug>.jpg`, `bg_<slug>.jpg`, `prod_<slug>.jpg`) để tránh trùng lặp trong thư viện media Google Flow.
   - Mở trực tiếp URL công cụ `VŨ TƯ AI` (`browser.flow_url` trong `config.json`), định vị iframe qua từ khóa `"NHÂN VẬT & SẢN PHẨM"` hoặc `"Ý TƯỞNG VLOG"`.
   - Chọn `Có lời thoại`, vùng miền `Miền Nam (Sài Gòn)`, giọng đọc tự động theo giới tính (`Nam Sài Gòn (Chuẩn)` hoặc `Nữ Sài Gòn (Chuẩn)`), và đặt `PHÂN CẢNH = N`.
2. **Bước 1 – Tạo kịch bản (`1. Tạo kịch bản`):**
   - Bấm nút tạo kịch bản và chờ xuất hiện đủ `Cảnh N` (không bỏ qua bước này khi chạy chủ đề mới).
3. **Bước 2 – Tạo chuỗi ảnh (`2. Tạo chuỗi ảnh` – Nano Banana Pro):**
   - Chờ số nút `download` đạt `>= N` và trạng thái `"Đang tạo"` kết thúc hoàn toàn.
4. **Bước 3 – Đồng nhất Prompt (`3. Đồng nhất Prompt`):**
   - Chờ trạng thái `"Đang đồng nhất"` kết thúc cho toàn bộ `N/N` cảnh; kích hoạt bổ sung các nút `Auto Prompt` còn mở (với timeout ngắn `1000ms`).
5. **Bước 4 – Xuất video đồng loạt (`4. Xuất video đồng loạt` – Omni Flash):**
   - Chờ số nút `Tạo lại Video` đạt `>= N` (hoặc `{N} CLIPS` trên Timeline) và hết trạng thái render.
6. **Bước 5 – Ghép Phim (`Ghép Phim (Render)`) & Trích xuất MP4:**
   - Chờ thẻ `<video>` hoàn thiện đạt thời lượng `>= (N * 8 - 5)` giây (ví dụ `>= 35s` cho 5 cảnh / 40s; `>= 43s` cho 6 cảnh / 48s), tải luồng MP4 về ổ cứng.
7. **Bước 6 & 7 – Xuất bản 4 kênh & Báo cáo nghiệm thu:**
   - **Facebook cá nhân:** Đóng popup chat Messenger; nếu đang ở chế độ Fanpage (không thấy `"Bạn đang nghĩ gì?"`), tự động mở menu tài khoản góc phải trên chuyển về đúng tên Profile cá nhân (`facebook.profile_name`), tải MP4 + toàn văn bài viết, bấm `Đăng`, đợi transcode và chụp ảnh nghiệm thu.
   - **Zalo Web (`chat.zalo.me`):** Tìm nhóm `zalo.group_name`, tải MP4 qua `expect_file_chooser`, xác nhận `Tiếp tục gửi`, gửi bản tóm tắt ~50 từ bên dưới và chụp ảnh nghiệm thu.
   - **Ohana Community & Báo Cáo:** Tải MP4 lên ConnectyCube S3 với `public: true`, đăng video + tóm tắt ~50 từ vào `community_dialog_id`, gửi báo cáo tổng hợp kèm Message ID vào `report_dialog_id`.

Chi tiết cấu trúc DOM và cách xử lý các tình huống biên xem thêm tại `references/sop_google_flow.md`.
