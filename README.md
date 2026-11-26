# 🎬 Tao_VideoAI_Flow (v2.0): Kỹ Năng Sản Xuất Video AI Đa Phân Cảnh & Xuất Bản Tự Động 4 Kênh

[![Antigravity](https://img.shields.io/badge/Google-Antigravity%20Skill%20v2.0-4285F4?style=for-the-badge&logo=google)](https://github.com/briantrivo/ohana-tao-videoai-flow)
[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Playwright](https://img.shields.io/badge/Playwright-Offscreen%20CDP-2EAD33?style=for-the-badge&logo=playwright)](https://playwright.dev/)
[![License](https://img.shields.io/badge/License-MIT-brightgreen?style=for-the-badge)](./LICENSE)

**`tao-videoai-flow` (v2.0)** là bộ kỹ năng (Skill) & AI Agent chuyên sâu dành cho **Google Antigravity**. Bộ công cụ tự động hóa **100% chạy ngầm ngoài màn hình (Off-screen / Zero Focus Steal)** toàn bộ quy trình từ sản xuất Video AI đa phân cảnh tùy biến (`5 cảnh = 40s`, `6 cảnh = 48s`, ...) trên **Google Flow (`VŨ TƯ AI - Vlog Creator`)** đến phát hành đồng bộ lên **4 kênh**: **Facebook cá nhân**, **Group Zalo**, **Cộng Đồng Ohana C** và **Nhóm Báo Cáo Công Việc**.

---

## 🌟 Điểm Nâng Cấp Đột Phá Trong Phiên Bản v2.0

1. **👻 100% Chạy Ngầm Ngoài Màn Hình (Zero Focus Steal):**
   - Khởi chạy trình duyệt Cốc Cốc / Chrome qua cổng CDP ở tọa độ ngoài màn hình (`--window-position=-3200,-3200` + `SW_SHOWNOACTIVATE`).
   - Loại bỏ hoàn toàn thao tác chiếm chuột/bàn phím (`pyautogui`), giúp bạn thoải mái làm việc khác trên máy tính trong lúc AI dựng phim và đăng bài.
2. **🎞️ Tùy Biến Số Lượng Phân Cảnh Linh Hoạt (`--scenes N`):**
   - Hỗ trợ tự động điều chỉnh thanh trượt số lượng cảnh (`cursor-ns-resize`) trên Google Flow: tạo video **5 phân cảnh (40 giây)**, **6 phân cảnh (48 giây)** hoặc theo yêu cầu chiến dịch.
3. **🧑 Bảo Đảm Tuyệt Đối Tính Nhất Quán Nhân Vật (3-Slot Media Engine):**
   - Gán chính xác ảnh Nhân vật chính (`Slot 0`), Bối cảnh (`Slot 1`), Sản phẩm/Mascot (`Slot 2`) theo tên tệp định danh, tự động xác nhận hộp thoại điều khoản khuôn mặt và kiểm đếm tiến độ thực (`N/N` ảnh Storyboard Nano Banana Pro & `N/N` clip Omni Flash).
4. **🚀 Phát Hành Tự Động Trọn Gói 4 Kênh + Chụp Ảnh Nghiệm Thu Live:**
   - **Kênh 1 – Facebook cá nhân:** Tự động đóng popup chat, tự động nhận diện và chuyển đổi từ chế độ Fanpage về đúng trang cá nhân chỉ định, đăng Video MP4 kèm bài viết đầy đủ và chụp ảnh minh chứng trên tường cá nhân.
   - **Kênh 2 – Group Zalo (`chat.zalo.me`):** Gửi trực tiếp tệp Video MP4 chất lượng cao kèm bản tóm tắt ~50 từ qua Playwright CDP ngầm.
   - **Kênh 3 – Cộng Đồng Ohana C:** Upload S3 chế độ `Public Streaming` (`public: true`) kèm bài tóm tắt ~50 từ.
   - **Kênh 4 – Nhóm Báo Cáo Công Việc:** Gửi báo cáo nghiệm thu chi tiết kèm dung lượng, thời lượng, link streaming và các mã Message ID.

---

## 🔄 Kiến Trúc Quy Trình Khép Kín (SOP v2.0)

```mermaid
flowchart TD
    A["📥 Đầu vào: Ảnh Nhân vật, Bối cảnh, Sản phẩm + Nội dung"] --> B["⚙️ Bước 0: Khởi chạy CDP Ngầm + Chọn Giọng Sài Gòn + Đặt N Phân cảnh"]
    B --> C["📝 Bước 1: Tạo kịch bản (Đủ N/N cảnh)"]
    C --> D["🎨 Bước 2: Tạo chuỗi ảnh Storyboard (Nano Banana Pro - Đủ N/N ảnh)"]
    D --> E["✨ Bước 3: Đồng nhất Prompt & Khẩu hình [DIALOGUE]"]
    E --> F["🎬 Bước 4: Xuất video đồng loạt (Omni Flash - Đủ N/N Clips)"]
    F --> G["🎞️ Bước 5: Ghép Phim Render & Xuất MP4 (40s / 48s+ Full HD)"]
    G --> H1["🌐 Kênh 1: Facebook Cá Nhân (Auto Profile Switch + Full Post)"]
    G --> H2["💬 Kênh 2: Group Zalo (CDP Off-screen + Tóm tắt ~50 từ)"]
    G --> H3["📱 Kênh 3: Cộng Đồng Ohana C (S3 Public Stream + Tóm tắt ~50 từ)"]
    H1 --> I["📋 Kênh 4: Gửi Báo Cáo Nghiệm Thu & Ảnh Minh Chứng Live"]
    H2 --> I
    H3 --> I
```

---

## ⚡ Hướng Dẫn Cài Đặt Nhanh

### Cách 1: Cài đặt tự động vào Antigravity Global Skills (Khuyên dùng)

Mở **PowerShell** và chạy:

```powershell
git clone https://github.com/briantrivo/ohana-tao-videoai-flow.git "$HOME\.gemini\config\skills\tao-videoai-flow"
cd "$HOME\.gemini\config\skills\tao-videoai-flow"
.\install.ps1
```

*(Hoặc tải ZIP giải nén và nhấp đúp vào `install.bat`)*

### Cách 2: Tích hợp trực tiếp vào Workspace dự án

```powershell
git clone https://github.com/briantrivo/ohana-tao-videoai-flow.git ".agents\skills\tao-videoai-flow"
pip install -r ".agents\skills\tao-videoai-flow\requirements.txt"
playwright install chromium
```

---

## ⚙️ Cấu Hình Bảo Mật (`config.json`)

Sao chép `config.example.json` thành `config.json` (tệp `config.json` đã được đưa vào `.gitignore` để bảo vệ tuyệt đối thông tin cá nhân & token):

```json
{
  "browser": {
    "executable_path": "",
    "cdp_port": 9222,
    "offscreen": true,
    "flow_url": "https://flow.google.com/project/YOUR_PROJECT_ID/tool/YOUR_TOOL_ID"
  },
  "defaults": {
    "scenes": 5,
    "voice_region": "Miền Nam (Sài Gòn)",
    "male_voice": "Nam Sài Gòn (Chuẩn)",
    "female_voice": "Nữ Sài Gòn (Chuẩn)"
  },
  "facebook": {
    "enabled": true,
    "profile_url": "https://www.facebook.com/profile.php?id=YOUR_PROFILE_ID",
    "profile_name": "Tên Trang Cá Nhân Của Bạn"
  },
  "zalo": {
    "enabled": true,
    "group_name": "OHANA TOÀN QUỐC TEAM TRÍ"
  },
  "ohana": {
    "enabled": true,
    "application_id": 11673,
    "auth_key": "YOUR_CONNECTYCUBE_AUTH_KEY",
    "storage_file": "",
    "jwt_token": "YOUR_OHANA_JWT_TOKEN",
    "user_id": "YOUR_OHANA_USER_ID",
    "community_dialog_id": "YOUR_COMMUNITY_DIALOG_ID",
    "report_dialog_id": "YOUR_REPORT_DIALOG_ID"
  }
}
```

> **Lưu ý:** Bạn có thể bật/tắt độc lập từng kênh bằng khóa `"enabled": true/false` trong `facebook`, `zalo` hoặc `ohana`.

---

## 🚀 Cách Sử Dụng

### 1. Gọi trực tiếp bằng Slash Command trong Google Antigravity

Đính kèm ảnh nhân vật / sản phẩm vào khung chat Antigravity và gõ:

```text
/tao-videoai-flow Video em tạo 6 phân cảnh luôn nhé.
[Dán nội dung bài viết / kịch bản tiếp thị tại đây]
```

### 2. Chạy bằng dòng lệnh CLI (`ohana_video_engine.py`)

```powershell
# Sản xuất video 6 phân cảnh (48s) và tự động xuất bản trọn gói 4 kênh
python "scripts\ohana_video_engine.py" `
  --topic "Chiến dịch Ohana Pickleball Club" `
  --character "input\char_mc.jpg" `
  --background "input\bg_scene.jpg" `
  --product "input\banner_product.jpg" `
  --script-file "input\content.txt" `
  --scenes 6 `
  --output "OHANA_VIDEO_6SCENES.mp4" `
  --auto-publish

# Chỉ đăng video MP4 có sẵn lên Facebook và Zalo
python "scripts\ohana_video_engine.py" `
  --skip-flow `
  --video "OHANA_VIDEO_6SCENES.mp4" `
  --script-file "input\content.txt" `
  --channels "facebook,zalo"
```

---

## 📁 Cấu Trúc Thư Mục

```text
ohana-tao-videoai-flow/
├── SKILL.md                        # Chỉ dẫn kích hoạt Skill chuẩn Antigravity
├── README.md                       # Tài liệu hướng dẫn cài đặt & sử dụng
├── LICENSE                         # Giấy phép MIT
├── requirements.txt                # Thư viện Python phụ thuộc
├── config.example.json             # Mẫu cấu hình an toàn (không chứa token thật)
├── install.ps1 / install.bat       # Bộ cài đặt tự động 1 chạm cho Windows
├── agents/
│   └── ohana-video-creator.md      # Định nghĩa AI Agent Persona chuyên trách
├── references/
│   └── sop_google_flow.md          # Cẩm nang kỹ thuật DOM, CDP & xử lý biên thực chiến
└── scripts/
    ├── ohana_video_engine.py       # Engine hợp nhất v2.0 (Google Flow N-cảnh + 4 Kênh)
    ├── generate_vlog_flow.py       # CLI wrapper tương thích ngược cho luồng dựng video
    └── post_ohana_and_report.py    # CLI wrapper phát hành đa kênh độc lập
```

---

## 📄 Tác Giả & Bản Quyền

- **Phát triển bởi:** Brian Trí Võ ([@briantrivo](https://github.com/briantrivo))
- **Hệ sinh thái:** Astronixa Ohana AI Ecosystem
- **Giấy phép:** MIT License
