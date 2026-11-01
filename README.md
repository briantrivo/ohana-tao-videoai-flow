# 🎬 Tao_VideoAI_Flow: Kỹ Năng Tự Động Hóa Sản Xuất Video AI & Phát Hành Đa Kênh

[![Antigravity](https://img.shields.io/badge/Google-Antigravity%20Skill-4285F4?style=for-the-badge&logo=google)](https://github.com/briantrivo/ohana-tao-videoai-flow)
[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Playwright](https://img.shields.io/badge/Playwright-Automation-2EAD33?style=for-the-badge&logo=playwright)](https://playwright.dev/)
[![Status](https://img.shields.io/badge/Production-Ready-brightgreen?style=for-the-badge)]()

**`Tao_VideoAI_Flow`** là kỹ năng (Skill) mở rộng chuyên nghiệp dành cho **Google Antigravity AI Assistant**. Kỹ năng này đóng gói toàn bộ quy trình vận hành chuẩn (**SOP 7 bước khép kín**) từ sản xuất video AI chất lượng cao trên nền tảng **Google Flow** (`flow.google.com` - công cụ *VŨ TƯ AI - Vlog Creator*), tự động nhận diện giới tính và lồng tiếng tự nhiên theo vùng miền, đến tự động phát hành đồng thời lên **Ohana App** và **Group Zalo**, sau đó tự động gửi báo cáo công việc.

---

## 🌟 Điểm Nổi Bật

1. **Phân tích Nhân vật & Tự động Lồng tiếng theo Giới tính:**
   - 👨 **Nhân vật Nam:** Vùng miền `Miền Nam (Sài Gòn)` $\rightarrow$ Tông giọng `Nam Sài Gòn (Chuẩn)`.
   - 👩 **Nhân vật Nữ:** Vùng miền `Miền Nam (Sài Gòn)` $\rightarrow$ Tông giọng `Nữ Sài Gòn (Chuẩn)`.
2. **Quy trình 5 bước Chuẩn hóa trên Google Flow:**
   - Tự động nạp ý tưởng & gán ảnh vào 3 Slot (Nhân vật, Bối cảnh, Mascot/Sản phẩm).
   - `1. Tạo kịch bản`: Tự động phân tách 5 phân cảnh logic.
   - `2. Tạo chuỗi ảnh`: AI sinh chuỗi storyboard 5 ảnh đồng nhất bằng model *Nano Banana Pro*.
   - `3. Đồng nhất Prompt`: Đồng bộ hóa prompt tạo video kèm thẻ thoại `[DIALOGUE: "..."]`.
   - `4. Xuất video đồng loạt`: Render đồng loạt 5 clip video độc lập (Omni Flash).
   - `Ghép Phim (Render)`: Ghép nối thành video 40 giây hoàn chỉnh chuẩn HD (1280x720).
3. **Phát hành Đa kênh Tự động (Bước 6):**
   - **Ohana Community (6.1 & 6.2):** Tải video lên chế độ *Public Streaming* vào `Group CỘNG ĐỒNG OHANA C` và gửi kèm bài viết nội dung tóm tắt (~50 từ) ngay dưới video.
   - **Zalo Group (6.1 & 6.2):** Tự động điều hướng và đăng video HD kèm bài viết tóm tắt (~50 từ) lên `Group Zalo "OHANA TOÀN QUỐC TEAM TRÍ"`.
4. **Báo cáo Công việc (Bước 7):**
   - Tự động gửi tin nhắn báo cáo xác nhận tiến độ kèm ID bài đăng vào `Group TRỢ LÝ BÁO CÁO CÔNG VIỆC`.

---

## 🔄 Sơ Đồ Quy Trình 7 Bước (SOP Architecture)

```mermaid
flowchart TD
    A["📥 Nhận Yêu Cầu (Ảnh MC, Bối Cảnh, Mascot, Kịch Bản)"] --> B["⚙️ Bước 0: Nhận diện Giới tính & Tông giọng Sài Gòn"]
    B --> C["📝 Bước 1: Tạo kịch bản (5 Phân cảnh)"]
    C --> D["🎨 Bước 2: Tạo chuỗi ảnh Storyboard (Nano Banana Pro)"]
    D --> E["✨ Bước 3: Đồng nhất Prompt & Khẩu hình [DIALOGUE]"]
    E --> F["🎬 Bước 4: Xuất video đồng loạt (Omni Flash)"]
    F --> G["🎞️ Bước 5: Ghép Phim & Trích xuất MP4 (40s HD)"]
    G --> H1["🚀 Bước 6.1 & 6.2: Đăng Video & Content 50 từ lên Ohana"]
    G --> H2["💬 Bước 6.1 & 6.2: Đăng Video & Content 50 từ lên Zalo Group"]
    H1 --> I["📩 Bước 7: Gửi Báo Cáo vào TRỢ LÝ BÁO CÁO CÔNG VIỆC"]
    H2 --> I
```

---

## 💻 Yêu Cầu Hệ Thống

- **Hệ điều hành:** Windows 10 / 11 (64-bit)
- **Môi trường:** Python 3.10 trở lên
- **Trình duyệt:** Google Chrome hoặc Cốc Cốc
- **Phần mềm AI:** [Google Antigravity](https://antigravity.google.com/)

---

## ⚡ Hướng Dẫn Cài Đặt (Dành Cho Bạn Bè)

### Cách 1: Cài đặt tự động 1 lệnh (Khuyên dùng)

Mở **PowerShell** trên máy tính của bạn và chạy lệnh sau:

```powershell
# 1. Clone repository về thư mục Skills của Antigravity
git clone https://github.com/briantrivo/ohana-tao-videoai-flow.git "$HOME\.gemini\config\skills\tao-videoai-flow"

# 2. Di chuyển vào thư mục và chạy script cài đặt tự động
cd "$HOME\.gemini\config\skills\tao-videoai-flow"
.\install.ps1
```

*(Hoặc tải mã nguồn về, giải nén và nhấp đúp chuột vào file `install.bat`)*

### Cách 2: Cài đặt trực tiếp vào Workspace dự án hiện tại

Nếu bạn đang mở một thư mục dự án trong Google Antigravity:

```powershell
# Clone trực tiếp vào thư mục .agents/skills/ của dự án
git clone https://github.com/briantrivo/ohana-tao-videoai-flow.git ".agents\skills\tao-videoai-flow"

# Cài đặt thư viện phụ thuộc
pip install -r ".agents\skills\tao-videoai-flow\requirements.txt"
playwright install chromium
```

---

## ⚙️ Cấu Hình Môi Trường (`config.json`)

Tạo file `config.json` từ file mẫu `config.example.json` (được tạo tự động sau khi cài đặt):

```json
{
  "ohana": {
    "enabled": true,
    "jwt_token": "YOUR_OHANA_JWT_TOKEN",
    "user_id": "6a2b94942f902cff3378ec80",
    "community_dialog_id": "6a79a796d80972000e4a47c9",
    "report_dialog_id": "6ad462cc626f00000f59df9a"
  },
  "zalo": {
    "enabled": true,
    "group_name": "OHANA TOÀN QUỐC TEAM TRÍ"
  },
  "browser": {
    "cdp_url": "http://127.0.0.1:9222",
    "flow_url": "https://flow.google.com/project/YOUR_PROJECT_ID/tool/YOUR_TOOL_ID"
  }
}
```

> **Ghi chú:** Nếu không sử dụng Ohana hoặc Zalo, bạn có thể đặt `"enabled": false` trong phần tương ứng. Skill sẽ tự động bỏ qua bước đó một cách an toàn.

---

## 🚀 Hướng Dẫn Sử Dụng

### 1. Sử dụng trực tiếp trong Google Antigravity (Khuyên dùng)

Sau khi cài đặt, bạn chỉ cần mở Google Antigravity và trò chuyện tự nhiên:

```text
Dùng skill Tao_VideoAI_Flow tạo video cho tôi với nội dung sau:
[Dán nội dung kịch bản hoặc gửi ảnh MC, ảnh sản phẩm kèm theo]
```

Hoặc gọi qua Slash Command:
```text
/tao-videoai-flow [kèm theo nội dung và tệp hình ảnh]
```

Antigravity sẽ tự động:
1. Nhận diện ảnh nhân vật (Nam $\rightarrow$ Nam Sài Gòn, Nữ $\rightarrow$ Nữ Sài Gòn).
2. Điều khiển trình duyệt tự động thực hiện trọn vẹn 5 bước trên Google Flow.
3. Xuất file video hoàn chỉnh ra máy tính.
4. Phát hành lên Ohana & Zalo kèm bài viết tóm tắt (~50 từ).
5. Gửi báo cáo hoàn tất vào nhóm báo cáo.

### 2. Sử dụng độc lập qua Command Line (CLI)

```powershell
python "scripts\generate_vlog_flow.py" `
  --character "input_data\character.jpg" `
  --background "input_data\background.png" `
  --product "input_data\mascot.jpg" `
  --script-file "input_data\content.txt" `
  --output "output_video.mp4" `
  --auto-post
```

---

## 📁 Cấu Trúc Thư Mục Repository

```text
tao-videoai-flow/
├── SKILL.md                  # Hướng dẫn cốt lõi của Skill cho Antigravity AI
├── README.md                 # Tài liệu hướng dẫn chi tiết
├── requirements.txt          # Danh sách thư viện Python phụ thuộc
├── config.example.json       # File cấu hình mẫu
├── install.ps1               # Script cài đặt tự động bằng PowerShell
├── install.bat               # Script cài đặt 1-click cho Windows
├── .gitignore                # Danh sách file loại trừ không đẩy lên Git
├── references/
│   └── sop_google_flow.md    # Tài liệu kỹ thuật tham chiếu chi tiết SOP 7 bước
└── scripts/
    ├── generate_vlog_flow.py # Engine tự động hóa 5 bước trên Google Flow
    └── post_ohana_and_report.py # Script phát hành đa kênh lên Ohana & Zalo
```

---

## 📄 License & Tác giả

- **Phát triển bởi:** Brian Trí Võ ([@briantrivo](https://github.com/briantrivo))
- **Hệ sinh thái:** Ohana AI Ecosystem
- **Giấy phép:** MIT License
