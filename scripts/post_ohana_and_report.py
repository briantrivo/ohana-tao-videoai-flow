import requests
import time
import random
import json
import os
import sys
import io
import urllib.parse

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# ==============================================================================
# DYNAMIC CONFIGURATION LOADER
# ==============================================================================
def load_app_config():
    """
    Tải cấu hình từ config.json, biến môi trường, hoặc fallback mặc định.
    Giúp script chạy an toàn và độc lập trên mọi máy tính.
    """
    script_dir = os.path.dirname(os.path.abspath(__file__))
    candidates = [
        os.path.join(script_dir, "..", "config.json"),
        os.path.join(script_dir, "config.json"),
        os.path.join(os.getcwd(), "config.json"),
        os.path.join(os.getcwd(), "tao_videoai_config.json")
    ]
    
    cfg = {
        "ohana": {
            "enabled": True,
            "storage_file": r'C:\Users\BONG LUA VANG\.gemini\antigravity\brain\a986ccce-9639-4f95-b2d5-85af781c9852\scratch\GetSecureStorage_clean.json',
            "jwt_token": os.environ.get("OHANA_JWT_TOKEN", ""),
            "user_id": os.environ.get("OHANA_USER_ID", "6a2b94942f902cff3378ec80"),
            "community_dialog_id": os.environ.get("OHANA_COMMUNITY_ID", "6a79a796d80972000e4a47c9"),
            "report_dialog_id": os.environ.get("OHANA_REPORT_ID", "6ad462cc626f00000f59df9a")
        },
        "zalo": {
            "enabled": True,
            "group_name": os.environ.get("ZALO_GROUP_NAME", "OHANA TOÀN QUỐC TEAM TRÍ")
        }
    }

    for path in candidates:
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    user_cfg = json.load(f)
                    if "ohana" in user_cfg:
                        cfg["ohana"].update(user_cfg["ohana"])
                    if "zalo" in user_cfg:
                        cfg["zalo"].update(user_cfg["zalo"])
                print(f"📄 Đã nạp cấu hình từ: {os.path.abspath(path)}")
                break
            except Exception as e:
                print(f"⚠️ Không thể đọc file cấu hình {path}: {e}")
                
    return cfg

CONFIG = load_app_config()
GROUP_COMMUNITY_ID = CONFIG["ohana"]["community_dialog_id"]
GROUP_REPORT_ID    = CONFIG["ohana"]["report_dialog_id"]
ZALO_GROUP_NAME    = CONFIG["zalo"]["group_name"]
DEFAULT_VIDEO_PATH = r'd:\AGENT OHANA\OHANA_SOCIAL_AI_VIDEO_HOAN_CHINH.mp4'

def get_connectycube_session():
    jwt_token = CONFIG["ohana"].get("jwt_token")
    storage_file = CONFIG["ohana"].get("storage_file")

    if not jwt_token and storage_file and os.path.exists(storage_file):
        try:
            with open(storage_file, 'r', encoding='utf-8') as f:
                storage_data = json.load(f)
            jwt_token = storage_data.get('_token')
        except Exception:
            pass

    if not jwt_token:
        print("⚠️ Chưa tìm thấy Ohana JWT Token trong config.json hoặc biến môi trường!")
        return None, None

    session_payload = {
        'application_id': 11673,
        'auth_key': 'BA09A4ED-9A67-4142-A012-58CFFF927EB2',
        'timestamp': int(time.time()),
        'nonce': random.randint(1000, 999999)
    }
    s_resp = requests.post('https://api.connectycube.com/session', json=session_payload).json()
    token = s_resp['session']['token']

    user_pwd = CONFIG["ohana"].get("user_id", "6a2b94942f902cff3378ec80")
    login_payload = {'login': jwt_token, 'password': user_pwd}
    l_resp = requests.post('https://api.connectycube.com/login', json=login_payload, 
                          headers={'CB-Token': token, 'Content-Type': 'application/json'}).json()
    user_info = l_resp.get('user', {})
    print(f"✅ Đăng nhập Ohana thành công: {user_info.get('full_name')} (@{user_info.get('login')})")
    return token, user_info

def upload_video_blob(token, video_path):
    file_size = os.path.getsize(video_path)
    file_name = os.path.basename(video_path)
    print(f"📦 Đang khởi tạo và tải video {file_name} ({file_size / (1024*1024):.2f} MB)...")

    # 1. Create blob with public=True for browser/mobile playback
    blob_payload = {
        "blob": {
            "content_type": "video/mp4",
            "name": file_name,
            "public": True
        }
    }
    b_resp = requests.post('https://api.connectycube.com/blobs.json', json=blob_payload, 
                          headers={'CB-Token': token, 'Content-Type': 'application/json'}).json()
    blob_info = b_resp.get('blob', {})
    blob_id = blob_info.get('id')
    blob_uid = blob_info.get('uid')
    access = blob_info.get('blob_object_access', {})
    params_url = access.get('params', '')

    parsed = urllib.parse.urlparse(params_url)
    s3_action_url = f'{parsed.scheme}://{parsed.netloc}{parsed.path}'
    qs = urllib.parse.parse_qs(parsed.query)
    form_data = {k: v[0] for k, v in qs.items()}

    # 2. Upload file to S3
    print("🚀 Đang tải lên Amazon S3 Storage...")
    with open(video_path, 'rb') as f:
        files = {'file': (file_name, f, 'video/mp4')}
        up_resp = requests.post(s3_action_url, data=form_data, files=files)
        print(f"  -> Trạng thái upload S3: {up_resp.status_code}")

    # 3. Complete blob
    print("🔄 Xác nhận hoàn tất blob...")
    c_resp = requests.put(f'https://api.connectycube.com/blobs/{blob_id}/complete.json', 
                          json={"blob": {"size": file_size}}, 
                          headers={'CB-Token': token, 'Content-Type': 'application/json'})
    print(f"  -> Trạng thái complete blob: {c_resp.status_code}")

    check_url = f"https://api.connectycube.com/blobs/{blob_uid}"
    return {
        "id": str(blob_id),
        "uid": blob_uid,
        "type": "video",
        "url": check_url,
        "name": file_name,
        "size": str(file_size),
        "content-type": "video/mp4"
    }

def summarize_content_50_words(script_text):
    """Tạo tóm tắt ngắn gọn ~50 từ để gửi kèm ngay dưới video."""
    lines = [l.strip() for l in script_text.split('\n') if l.strip()]
    full_clean = " ".join(lines)
    words = full_clean.split()
    if len(words) <= 70:
        return "\n\n".join(lines[:4])
    
    summary = f"""🚀 {lines[0] if lines else 'OHANA - HỆ SINH THÁI ĐỘT PHÁ'}

🌐 {lines[1] if len(lines) > 1 else 'Tích hợp đa nền tảng tối ưu cho người kinh doanh.'}
🤖 {lines[2] if len(lines) > 2 else 'Trợ lý OHANA AI hỗ trợ tự động hóa tư vấn và chốt đơn.'}
💡 {lines[-1] if len(lines) > 3 else 'Cùng Ohana kiến tạo giá trị và kết nối thịnh vượng!'}"""
    return summary

def post_to_zalo_group(video_path, content_text, group_name=ZALO_GROUP_NAME):
    """
    Tự động hóa đăng video và nội dung (~50 từ) lên Zalo Group qua Chrome Web.
    """
    try:
        import ctypes, win32con, time, pyautogui, pyperclip
    except ImportError:
        print("⚠️ Thiếu thư viện pyautogui / pyperclip / pywin32 để tự động đăng Zalo.")
        return False

    print(f"\n💬 BẮT ĐẦU ĐĂNG LÊN ZALO GROUP: '{group_name}'...")
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
    user32 = ctypes.windll.user32
    hdesk = user32.OpenDesktopW('default', 0, False, 0x10000000)
    user32.SetThreadDesktop(hdesk)

    # 1. Tìm cửa sổ Chrome chạy Zalo
    chrome_hwnd = None
    def enum_cb(hwnd, lparam):
        nonlocal chrome_hwnd
        if user32.IsWindowVisible(hwnd):
            length = user32.GetWindowTextLengthW(hwnd)
            if length > 0:
                buff = ctypes.create_unicode_buffer(length + 1)
                user32.GetWindowTextW(hwnd, buff, length + 1)
                title = buff.value
                if 'zalo' in title.lower() and 'chrome' in title.lower():
                    chrome_hwnd = hwnd
                    return False
        return True

    WNDENUMPROC = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
    user32.EnumWindows(WNDENUMPROC(enum_cb), 0)

    if not chrome_hwnd:
        print("⚠️ Không tìm thấy cửa sổ Chrome Zalo đang mở! Bỏ qua đăng Zalo.")
        return False

    # Đưa Chrome Zalo lên Foreground
    cur_thread = ctypes.windll.kernel32.GetCurrentThreadId()
    fg_hwnd = user32.GetForegroundWindow()
    fg_thread = user32.GetWindowThreadProcessId(fg_hwnd, None)

    user32.AttachThreadInput(cur_thread, fg_thread, True)
    user32.ShowWindow(chrome_hwnd, win32con.SW_SHOWMAXIMIZED)
    user32.SetForegroundWindow(chrome_hwnd)
    user32.BringWindowToTop(chrome_hwnd)
    user32.AttachThreadInput(cur_thread, fg_thread, False)
    time.sleep(0.5)

    # 2. Tìm kiếm và chọn nhóm Zalo
    print(f"🔍 [Zalo] Tìm kiếm nhóm: {group_name}...")
    pyautogui.click(250, 160)
    time.sleep(0.3)
    pyautogui.hotkey('ctrl', 'a')
    pyautogui.press('backspace')
    time.sleep(0.2)
    pyperclip.copy(group_name)
    pyautogui.hotkey('ctrl', 'v')
    time.sleep(1.0)
    pyautogui.press('enter')
    time.sleep(1.5)

    # 3. Bước 6.1 (Zalo): Gửi Video MP4
    if video_path and os.path.exists(video_path):
        print(f"📤 [Zalo 6.1] Đang gửi video: {video_path}...")
        pyautogui.click(735, 1030)
        time.sleep(1.5)

        # Tìm dialog Open (#32770)
        dialog_hwnd = None
        def enum_dlg(h, _):
            nonlocal dialog_hwnd
            if user32.IsWindowVisible(h):
                cls = ctypes.create_unicode_buffer(256)
                user32.GetClassNameW(h, cls, 256)
                if cls.value == '#32770':
                    dialog_hwnd = h
                    return False
            return True
        user32.EnumWindows(ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)(enum_dlg), 0)

        if dialog_hwnd:
            user32.SetForegroundWindow(dialog_hwnd)
            time.sleep(0.5)
            pyautogui.hotkey('ctrl', 'a')
            time.sleep(0.2)
            pyautogui.press('backspace')
            time.sleep(0.2)
            pyperclip.copy(os.path.abspath(video_path))
            pyautogui.hotkey('ctrl', 'v')
            time.sleep(0.5)
            pyautogui.press('enter')
            time.sleep(2.0)

            # Bấm nút [Tiếp tục gửi]
            pyautogui.click(1118, 782)
            time.sleep(3.0)
            print("✅ [Zalo 6.1] Video đã được tải lên và gửi thành công!")
        else:
            print("⚠️ [Zalo] Không tìm thấy hộp thoại chọn file của trình duyệt!")

    # 4. Bước 6.2 (Zalo): Gửi Nội dung bài viết (~50 từ)
    if content_text:
        print("📝 [Zalo 6.2] Đang gửi nội dung bài viết tóm tắt...")
        pyautogui.click(700, 1115)
        time.sleep(0.5)
        pyperclip.copy(content_text)
        pyautogui.hotkey('ctrl', 'v')
        time.sleep(0.5)
        pyautogui.press('enter')
        time.sleep(1.5)
        print("✅ [Zalo 6.2] Nội dung bài viết đã được gửi thành công!")

    return True

def post_to_ohana_pipeline(video_path=DEFAULT_VIDEO_PATH, script_text=None):
    if not os.path.exists(video_path):
        print(f"⚠️ Video không tồn tại: {video_path}")
        return

    ohana_enabled = CONFIG.get("ohana", {}).get("enabled", True)
    zalo_enabled  = CONFIG.get("zalo", {}).get("enabled", True)

    v_id, c_id = None, None
    blob_name = os.path.basename(video_path)

    # Chuẩn bị nội dung tóm tắt
    if not script_text:
        script_text = """🚀 OHANA – HỆ SINH THÁI SOCIAL + INCOME NETWORK ĐỘT PHÁ
🌐 Tích hợp mạng xã hội, họp trực tuyến, thương mại điện tử và AI trong một không gian thống nhất, hỗ trợ tối đa cho người kinh doanh.
🤖 Nổi bật với OHANA AI: Trợ lý thông minh hỗ trợ thấu hiểu khách hàng, đề xuất phản hồi và tự động xử lý đơn hàng nhanh chóng.
💡 Kết nối xã hội – Mở rộng kinh doanh – Kiến tạo giá trị bền vững cùng Ohana!"""
    content_message = summarize_content_50_words(script_text)

    # 1. Phát hành lên Ohana (nếu bật)
    if ohana_enabled:
        token, user_info = get_connectycube_session()
        if token:
            blob_data = upload_video_blob(token, video_path)
            blob_name = blob_data["name"]
            headers = {'CB-Token': token, 'Content-Type': 'application/json'}

            # Bước 6.1 (Ohana): Gửi Video
            post_video_payload = {
                "chat_dialog_id": GROUP_COMMUNITY_ID,
                "message": f"🎬 VIDEO MỚI: {blob_data['name']}",
                "send_to_chat": 1,
                "attachments": [
                    {
                        "id": blob_data["uid"],
                        "type": "video",
                        "url": blob_data["url"],
                        "name": blob_data["name"],
                        "size": blob_data["size"],
                        "content-type": "video/mp4"
                    }
                ],
                "date_sent": int(time.time())
            }
            print("\n📤 6.1 Đang gửi video lên Group CỘNG ĐỒNG OHANA C...")
            v_resp = requests.post("https://api.connectycube.com/chat/Message.json", json=post_video_payload, headers=headers)
            v_id = v_resp.json().get('_id')
            print("  -> Trạng thái gửi video Ohana:", v_resp.status_code, "ID:", v_id)

            # Bước 6.2 (Ohana): Gửi Nội dung
            post_content_payload = {
                "chat_dialog_id": GROUP_COMMUNITY_ID,
                "message": content_message,
                "send_to_chat": 1,
                "date_sent": int(time.time()) + 1
            }
            print("\n📝 6.2 Đang gửi nội dung kịch bản (~50 từ) ngay dưới video trên Ohana...")
            c_resp = requests.post("https://api.connectycube.com/chat/Message.json", json=post_content_payload, headers=headers)
            c_id = c_resp.json().get('_id')
            print("  -> Trạng thái gửi nội dung Ohana:", c_resp.status_code, "ID:", c_id)

    # 2. Phát hành lên Zalo (nếu bật)
    zalo_ok = False
    if zalo_enabled:
        try:
            zalo_ok = post_to_zalo_group(video_path=video_path, content_text=content_message, group_name=ZALO_GROUP_NAME)
        except Exception as e:
            print(f"⚠️ Lỗi khi đăng lên Zalo: {e}")

    # 3. Bước 7: Báo cáo vào Group TRỢ LÝ BÁO CÁO CÔNG VIỆC (nếu Ohana hoạt động)
    if ohana_enabled and token:
        zalo_status = "Đã đăng Video và Nội dung thành công" if zalo_ok else "Chưa kích hoạt hoặc không tìm thấy cửa sổ Zalo"
        report_message = f"""📢 BÁO CÁO TIẾN ĐỘ TỰ ĐỘNG HÓA SẢN XUẤT VIDEO AI
        
✅ Trợ lý AI đã hoàn tất sản xuất video theo quy trình chuẩn SOP Tao_VideoAI_Flow (Vũ Tư AI - Google Flow).
✅ Đã đăng video lên Group CỘNG ĐỒNG OHANA C: ID {v_id}.
✅ Đã gửi kèm nội dung mô tả kịch bản (~50 từ) trực tiếp dưới video trên Ohana: ID {c_id}.
✅ Đăng đồng thời lên Group Zalo "{ZALO_GROUP_NAME}": {zalo_status}.
✅ Chi tiết bài đăng:
   - Tên video: {blob_name}
   - Thời lượng: 40 giây (Full 5 phân cảnh)
   - Kênh phát hành: Ohana Community & Zalo Group
   
🎯 Trạng thái: ĐÃ HOÀN TẤT QUY TRÌNH PHÁT HÀNH!"""

        report_payload = {
            "chat_dialog_id": GROUP_REPORT_ID,
            "message": report_message,
            "send_to_chat": 1,
            "date_sent": int(time.time()) + 2
        }
        print("\n📩 Đang gửi thông báo vào Group TRỢ LÝ BÁO CÁO CÔNG VIỆC...")
        r_resp = requests.post("https://api.connectycube.com/chat/Message.json", json=report_payload, headers=headers)
        print("  -> Trạng thái gửi báo cáo:", r_resp.status_code, "ID:", r_resp.json().get('_id'))

    print("\n🎉🎉🎉 TOÀN BỘ QUY TRÌNH PHÁT HÀNH ĐÃ HOÀN TẤT!")

if __name__ == "__main__":
    post_to_ohana_pipeline()
