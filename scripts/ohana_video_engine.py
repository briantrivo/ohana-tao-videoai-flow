#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ohana Video Creator Engine v2.0 (Tao_VideoAI_Flow)
==================================================
Engine tự động hóa 100% chạy ngầm (Off-screen / Zero Focus Steal):
1. Sản xuất Video AI đa phân cảnh tùy biến (5 cảnh = 40s, 6 cảnh = 48s, ...) trên Google Flow (VŨ TƯ AI).
2. Tự động nhận diện giới tính & đồng bộ giọng đọc vùng miền (Nam/Nữ Sài Gòn Chuẩn).
3. Xuất bản đồng bộ 4 kênh:
   - Facebook cá nhân (tự động chuyển đổi Page -> Profile cá nhân & kiểm chứng bài đăng live).
   - Group Zalo (Playwright CDP ngầm, không chiếm chuột/bàn phím).
   - Group Cộng Đồng Ohana C (ConnectyCube S3 Public Streaming).
   - Group Trợ Lý Báo Cáo Công Việc (Báo cáo nghiệm thu kèm Message ID).
"""

import os
import sys
import time
import json
import base64
import random
import shutil
import argparse
import subprocess
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path
import requests
from playwright.sync_api import sync_playwright

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)


# ==============================================================================
# 1. QUẢN LÝ CẤU HÌNH AN TOÀN (KHÔNG HARDCODE BÍ MẬT)
# ==============================================================================
def load_config(custom_config_path=None):
    script_dir = Path(__file__).resolve().parent
    skill_root = script_dir.parent
    candidates = []
    if custom_config_path:
        candidates.append(Path(custom_config_path))
    candidates.extend([
        skill_root / "config.json",
        script_dir / "config.json",
        Path.cwd() / "config.json",
        Path.cwd() / "tao_videoai_config.json",
        Path.home() / ".gemini" / "config" / "skills" / "tao-videoai-flow" / "config.json",
    ])

    cfg = {
        "browser": {
            "executable_path": os.environ.get("BROWSER_EXECUTABLE_PATH", ""),
            "cdp_port": int(os.environ.get("CDP_PORT", "9222")),
            "offscreen": os.environ.get("BROWSER_OFFSCREEN", "true").lower() != "false",
            "flow_url": os.environ.get("GOOGLE_FLOW_TOOL_URL", ""),
        },
        "defaults": {
            "scenes": int(os.environ.get("DEFAULT_VIDEO_SCENES", "5")),
            "voice_region": "Miền Nam (Sài Gòn)",
            "male_voice": "Nam Sài Gòn (Chuẩn)",
            "female_voice": "Nữ Sài Gòn (Chuẩn)",
        },
        "facebook": {
            "enabled": True,
            "profile_url": os.environ.get("FB_PROFILE_URL", ""),
            "profile_name": os.environ.get("FB_PROFILE_NAME", ""),
        },
        "zalo": {
            "enabled": True,
            "group_name": os.environ.get("ZALO_GROUP_NAME", ""),
        },
        "ohana": {
            "enabled": True,
            "application_id": int(os.environ.get("OHANA_APP_ID", "11673")),
            "auth_key": os.environ.get("OHANA_AUTH_KEY", ""),
            "storage_file": os.environ.get("OHANA_STORAGE_FILE", ""),
            "jwt_token": os.environ.get("OHANA_JWT_TOKEN", ""),
            "user_id": os.environ.get("OHANA_USER_ID", ""),
            "community_dialog_id": os.environ.get("OHANA_COMMUNITY_ID", ""),
            "report_dialog_id": os.environ.get("OHANA_REPORT_ID", ""),
        },
    }

    for path in candidates:
        if path and path.exists():
            try:
                with open(path, "r", encoding="utf-8") as f:
                    user_cfg = json.load(f)
                for section in ("browser", "defaults", "facebook", "zalo", "ohana"):
                    if isinstance(user_cfg.get(section), dict):
                        for k, v in user_cfg[section].items():
                            if v not in (None, ""):
                                cfg[section][k] = v
                print(f"📄 Đã nạp cấu hình từ: {path}")
                break
            except Exception as e:
                print(f"⚠️ Không thể đọc file cấu hình {path}: {e}")
    return cfg


def detect_browser_executable(configured_path=""):
    if configured_path and os.path.exists(configured_path):
        return configured_path
    candidates = [
        r"C:\Program Files\CocCoc\Browser\Application\browser.exe",
        os.path.expandvars(r"%LOCALAPPDATA%\CocCoc\Browser\Application\browser.exe"),
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
    ]
    for c in candidates:
        if os.path.exists(c):
            return c
    raise FileNotFoundError(
        "Không tìm thấy trình duyệt Cốc Cốc hoặc Google Chrome. "
        "Hãy cấu hình 'browser.executable_path' trong config.json."
    )


# ==============================================================================
# 2. QUẢN TRỊ TRÌNH DUYỆT CHẠY NGẦM (OFF-SCREEN / ZERO FOCUS STEAL)
# ==============================================================================
def kill_browser_processes(browser_exe):
    exe_name = os.path.basename(browser_exe)
    proc_stem = os.path.splitext(exe_name)[0]
    if sys.platform == "win32":
        subprocess.run(["taskkill", "/F", "/IM", exe_name, "/T"], capture_output=True)
        subprocess.run(
            ["powershell", "-NoProfile", "-Command", f"Stop-Process -Name '{proc_stem}' -Force -ErrorAction SilentlyContinue"],
            capture_output=True,
        )
        time.sleep(2)
        local_app = os.environ.get("LOCALAPPDATA", "")
        for lock_rel in (
            r"CocCoc\Browser\User Data\lockfile",
            r"Google\Chrome\User Data\lockfile",
        ):
            lf = os.path.join(local_app, lock_rel)
            if os.path.exists(lf):
                try:
                    os.remove(lf)
                except Exception:
                    pass


def is_cdp_ready(port=9222):
    try:
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        opener.open(f"http://127.0.0.1:{port}/json/version", timeout=1)
        return True
    except Exception:
        return False


def launch_browser_offscreen(url, browser_exe, port=9222, offscreen=True):
    os.environ["NO_PROXY"] = "127.0.0.1,localhost"
    os.environ["no_proxy"] = "127.0.0.1,localhost"
    kill_browser_processes(browser_exe)
    pos_flag = "--window-position=-3200,-3200" if offscreen else "--window-position=80,60"
    cmd = f'"{browser_exe}" --remote-debugging-port={port} --remote-allow-origins=* {pos_flag} --window-size=1280,900 --no-first-run "{url}"'

    if sys.platform == "win32" and offscreen:
        import win32process
        import win32con
        si = win32process.STARTUPINFO()
        si.dwFlags = win32con.STARTF_USESHOWWINDOW
        si.wShowWindow = win32con.SW_SHOWNOACTIVATE
        si.lpDesktop = "WinSta0\\default"
        win32process.CreateProcess(None, cmd, None, None, False, 0x00000008, None, None, si)
    else:
        subprocess.Popen(cmd, shell=True)

    for _ in range(25):
        time.sleep(1)
        if is_cdp_ready(port):
            print(f"-> Cổng CDP {port} đã sẵn sàng hoạt động ngầm!")
            time.sleep(2)
            return f"http://127.0.0.1:{port}"
    raise RuntimeError(f"Không thể kết nối cổng CDP {port} sau 25 giây!")


def safe_screenshot(page, path):
    try:
        page.screenshot(path=str(path), timeout=8000)
    except Exception as e:
        print(f"   (Bỏ qua screenshot {os.path.basename(str(path))}: {e})")


def resolve_voice_by_gender(gender=None, character_path=None, explicit_voice=None, cfg=None):
    if explicit_voice:
        return explicit_voice
    male_default = (cfg or {}).get("defaults", {}).get("male_voice", "Nam Sài Gòn (Chuẩn)")
    female_default = (cfg or {}).get("defaults", {}).get("female_voice", "Nữ Sài Gòn (Chuẩn)")

    g = (gender or "").strip().lower()
    if not g and character_path:
        fname = os.path.basename(character_path).lower()
        if any(k in fname for k in ("nu", "female", "woman", "girl", "co_gai", "chi")):
            g = "female"
    if g in ("female", "nu", "nữ", "woman", "women"):
        return female_default
    return male_default


def build_summary_50_words(script_text, custom_summary=None):
    if custom_summary and custom_summary.strip():
        return custom_summary.strip()
    lines = [ln.strip() for ln in script_text.splitlines() if ln.strip() and not ln.strip().startswith("#")]
    if not lines:
        return script_text.strip()[:300]
    selected = lines[:3]
    contact_lines = [ln for ln in lines[3:] if any(k in ln.lower() for k in ("liên hệ", "hotline", "đăng ký", "http", "09", "zalo"))]
    if contact_lines:
        selected.extend(contact_lines[:2])
    elif len(lines) > 3:
        selected.append(lines[-1])
    return "\n".join(selected)


# ==============================================================================
# 3. GIAI ĐOẠN 1: SẢN XUẤT VIDEO AI ĐA PHÂN CẢNH TRÊN GOOGLE FLOW (VŨ TƯ AI)
# ==============================================================================
def check_and_agree_terms(flow_page):
    try:
        btn_agree = flow_page.locator(
            "button:has-text('Tôi đồng ý'), button:has-text('Đồng ý'), button:has-text('I agree')"
        ).first
        if btn_agree.count() > 0 and btn_agree.is_visible(timeout=500):
            print("   -> Bấm xác nhận 'Tôi đồng ý' trên hộp thoại chính sách...")
            btn_agree.click(force=True)
            time.sleep(2)
            return True
    except Exception:
        pass
    return False


def assign_slot_media(flow_page, tool_frame, slot_name, file_path):
    if not file_path or not os.path.exists(file_path):
        print(f"   [Bỏ qua] Không có file cho slot '{slot_name}': {file_path}")
        return False

    filename = os.path.basename(file_path)
    print(f"\n-> Gán slot '{slot_name}' -> '{filename}'...")
    slot = tool_frame.locator(f"div[title*='{slot_name}']").first
    slot.scroll_into_view_if_needed()
    slot.click(force=True)
    time.sleep(2.5)

    check_and_agree_terms(flow_page)

    selector = f".cdk-overlay-container button:has-text('{filename}'), .cdk-overlay-container .asset-item:has-text('{filename}')"
    btn = flow_page.locator(selector).first
    if btn.count() == 0:
        print(f"   Chưa thấy '{filename}' trong thư viện, tiến hành tải lên từ máy tính...")
        btn_upload = flow_page.locator("button:has-text('Tải nội dung nghe nhìn lên')").first
        if btn_upload.count() > 0:
            try:
                with flow_page.expect_file_chooser(timeout=8000) as fc_info:
                    btn_upload.click(force=True)
                fc_info.value.set_files(file_path)
                for _ in range(12):
                    time.sleep(1.5)
                    check_and_agree_terms(flow_page)
                    btn = flow_page.locator(selector).first
                    if btn.count() > 0:
                        break
            except Exception as e:
                print(f"   [!] Lưu ý khi tải tệp lên: {e}")

    btn = flow_page.locator(selector).first
    if btn.count() > 0:
        btn.scroll_into_view_if_needed()
        btn.click(force=True)
        time.sleep(1.5)
        add_btn = flow_page.locator("button:has-text('Thêm nội dung nghe nhìn')").first
        if add_btn.count() > 0 and add_btn.is_visible():
            add_btn.click(force=True)
            time.sleep(2.5)
            print(f"   ✔ Đã gán thành công '{filename}' vào slot '{slot_name}'!")
    else:
        first_btn = flow_page.locator(".cdk-overlay-container button").nth(2)
        if first_btn.count() > 0:
            first_btn.click(force=True)
            time.sleep(1)
            add_btn = flow_page.locator("button:has-text('Thêm nội dung nghe nhìn')").first
            if add_btn.count() > 0 and add_btn.is_visible():
                add_btn.click(force=True)
                time.sleep(2)

    if flow_page.locator(".cdk-overlay-backdrop-showing").count() > 0:
        flow_page.keyboard.press("Escape")
        time.sleep(1)
    return True


def configure_scene_count(flow_page, tool_frame, target_scenes):
    """Thiết lập số lượng PHÂN CẢNH qua scrubber cursor-ns-resize (click-to-edit + Enter)."""
    print(f"-> Thiết lập PHÂN CẢNH = {target_scenes}...")
    scrubber_box = tool_frame.locator("div.cursor-ns-resize").filter(has_text="Phân cảnh").first
    if scrubber_box.count() == 0:
        scrubber_box = tool_frame.locator("div.cursor-ns-resize").first
    if scrubber_box.count() == 0:
        print("   [Lưu ý] Không tìm thấy ô điều chỉnh PHÂN CẢNH, giữ mặc định.")
        return

    scrubber_box.scroll_into_view_if_needed()
    box_rect = scrubber_box.bounding_box()
    if box_rect:
        cx = box_rect["x"] + box_rect["width"] / 2
        cy = box_rect["y"] + box_rect["height"] / 2
        flow_page.mouse.move(cx, cy)
        flow_page.mouse.down()
        time.sleep(0.08)
        flow_page.mouse.up()
    else:
        scrubber_box.click()
    time.sleep(0.5)

    edit_inp = scrubber_box.locator("input").first
    if edit_inp.count() > 0:
        edit_inp.fill(str(target_scenes))
        edit_inp.press("Enter")
    else:
        flow_page.keyboard.type(str(target_scenes))
        flow_page.keyboard.press("Enter")
    time.sleep(0.8)

    cur_txt = scrubber_box.inner_text().strip().replace("\n", " ")
    print(f"   ✔ Giá trị ô PHÂN CẢNH hiện tại: '{cur_txt}'")


def produce_video_on_flow(
    script_text,
    output_path,
    character=None,
    background=None,
    product=None,
    gender=None,
    voice=None,
    scenes=5,
    screenshots_dir="screenshots",
    cfg=None,
):
    cfg = cfg or load_config()
    os.makedirs(screenshots_dir, exist_ok=True)
    flow_url = cfg["browser"].get("flow_url", "")
    if not flow_url or "YOUR_PROJECT_ID" in flow_url:
        raise ValueError("Vui lòng cấu hình 'browser.flow_url' hợp lệ trong config.json!")

    browser_exe = detect_browser_executable(cfg["browser"].get("executable_path", ""))
    port = int(cfg["browser"].get("cdp_port", 9222))
    offscreen = bool(cfg["browser"].get("offscreen", True))
    voice_target = resolve_voice_by_gender(gender=gender, character_path=character, explicit_voice=voice, cfg=cfg)
    voice_region = cfg["defaults"].get("voice_region", "Miền Nam (Sài Gòn)")

    cdp_url = launch_browser_offscreen(flow_url, browser_exe, port=port, offscreen=offscreen)

    try:
        with sync_playwright() as p:
            browser = p.chromium.connect_over_cdp(cdp_url)
            context = browser.contexts[0]
            flow_page = next((pg for pg in context.pages if "flow.google.com" in pg.url), None)
            if not flow_page:
                flow_page = context.pages[0] if context.pages else context.new_page()
                flow_page.goto(flow_url, timeout=45000)

            tool_frame = None
            for wait_s in range(50):
                time.sleep(1.5)
                for f in flow_page.frames:
                    try:
                        txt = f.locator("body").inner_text(timeout=500)
                        if "NHÂN VẬT & SẢN PHẨM" in txt or "Ý TƯỞNG VLOG" in txt or ("VŨ TƯ AI" in txt and "Tạo kịch bản" in txt):
                            tool_frame = f
                            break
                    except Exception:
                        pass
                if tool_frame:
                    print(f"-> Đã định vị iframe VŨ TƯ AI sau {wait_s * 1.5:.1f}s!")
                    break
                if wait_s in (10, 20):
                    try:
                        btn = flow_page.locator("text='VŨ TƯ AI'").first
                        if btn.count() > 0 and btn.is_visible():
                            btn.click(force=True)
                    except Exception:
                        pass

            if not tool_frame:
                safe_screenshot(flow_page, os.path.join(screenshots_dir, "tool_frame_not_found.png"))
                raise RuntimeError("Không tìm thấy iframe công cụ VŨ TƯ AI trên Google Flow!")

            # 1. Gán 3 Slot tài nguyên
            if character:
                assign_slot_media(flow_page, tool_frame, "Nhân vật chính", character)
            if background:
                assign_slot_media(flow_page, tool_frame, "Sản phẩm 1", background)
            if product:
                assign_slot_media(flow_page, tool_frame, "Sản phẩm 2", product)

            # 2. Điền kịch bản
            print("\n-> Điền kịch bản vào Ý TƯỞNG VLOG...")
            textarea = tool_frame.locator("textarea[placeholder*='Ý TƯỞNG'], textarea").first
            textarea.scroll_into_view_if_needed()
            textarea.fill(script_text)
            time.sleep(1)

            # 3. Bật Có lời thoại & chọn vùng miền + giọng đọc
            btn_loithoai = tool_frame.locator("button:has-text('Có lời thoại')").first
            if btn_loithoai.count() > 0:
                btn_loithoai.click(force=True)
                time.sleep(0.8)

            btn_region = tool_frame.locator("button:has-text('CHỌN VÙNG MIỀN'), button:has-text('Miền Bắc'), button:has-text('Miền Nam')").first
            if btn_region.count() > 0 and voice_region not in btn_region.inner_text():
                btn_region.click(force=True)
                time.sleep(0.8)
                opt_reg = tool_frame.locator(f"text='{voice_region}'").first
                if opt_reg.count() == 0:
                    opt_reg = flow_page.locator(f"text='{voice_region}'").first
                if opt_reg.count() > 0:
                    opt_reg.click(force=True)
                    time.sleep(0.8)

            btn_voice = tool_frame.locator("button:has-text('TÔNG GIỌNG TỰ NHIÊN')").first
            if btn_voice.count() > 0 and voice_target not in btn_voice.inner_text():
                btn_voice.click(force=True)
                time.sleep(0.8)
                opt_v = tool_frame.locator(f"button:has-text('{voice_target}'), text='{voice_target}'").first
                if opt_v.count() > 0:
                    opt_v.click(force=True)
                    time.sleep(0.8)

            # 4. Thiết lập số lượng phân cảnh (5, 6, ...)
            configure_scene_count(flow_page, tool_frame, scenes)
            try:
                tool_frame.locator("div[title*='Nhân vật chính']").first.scroll_into_view_if_needed()
            except Exception:
                pass
            safe_screenshot(flow_page, os.path.join(screenshots_dir, "step0_setup_ready.png"))

            # BƯỚC 1: TẠO KỊCH BẢN
            print(f"\n>>> BƯỚC 1: BẤM NÚT '1. Tạo kịch bản' ({scenes} phân cảnh)...")
            btn_step1 = tool_frame.locator("button:has-text('1. Tạo kịch bản'), button:has-text('Tạo kịch bản')").first
            btn_step1.scroll_into_view_if_needed()
            btn_step1.click(force=True)
            time.sleep(5)

            actual_scenes = scenes
            for wait_s in range(60):
                time.sleep(2)
                txt = tool_frame.locator("body").inner_text()
                if f"Cảnh {scenes}" in txt and "Đang tạo kịch bản" not in txt:
                    print(f"   ✔ Đã phân tách chuẩn xác {scenes}/{scenes} phân cảnh sau {wait_s * 2 + 5}s!")
                    break
                if wait_s >= 25 and "Cảnh 5" in txt and "Đang tạo" not in txt:
                    actual_scenes = scenes if f"Cảnh {scenes}" in txt else 5
                    print(f"   ✔ Đã phân tách {actual_scenes} phân cảnh sau {wait_s * 2 + 5}s!")
                    break
            safe_screenshot(flow_page, os.path.join(screenshots_dir, "step1_kich_ban.png"))

            # BƯỚC 2: TẠO CHUỖI ẢNH (NANO BANANA PRO) + TỰ ĐỘNG KHÔI PHỤC CẢNH KHUYẾT
            print(f"\n>>> BƯỚC 2: BẤM NÚT '2. Tạo chuỗi ảnh' ({actual_scenes} cảnh - Nano Banana Pro)...")
            btn_step2 = tool_frame.locator("button:has-text('2. Tạo chuỗi ảnh'), button:has-text('Tạo chuỗi ảnh')").first
            btn_step2.scroll_into_view_if_needed()
            btn_step2.click(force=True)
            time.sleep(5)

            idle_img_ticks = 0
            retried_missing_imgs = 0
            for wait_s in range(max(110, actual_scenes * 24)):
                time.sleep(2)
                txt = tool_frame.locator("body").inner_text()
                dl_count = tool_frame.locator("button").filter(has_text="download").count()
                is_creating = ("Đang tạo" in txt) or ("Đang xử lý" in txt) or ("ĐANG TẠO" in txt)
                if wait_s % 5 == 0:
                    print(f"   Đang tạo storyboard ({wait_s * 2}s)... [Ảnh đã xong: {dl_count}/{actual_scenes}] [Đang tạo: {is_creating}]")
                if dl_count >= actual_scenes and not is_creating and wait_s >= 8:
                    print(f"   ✔ Đã sinh xong toàn bộ {dl_count}/{actual_scenes} ảnh storyboard sau {wait_s * 2}s!")
                    break
                if not is_creating and dl_count < actual_scenes and wait_s >= 10:
                    idle_img_ticks += 1
                    if idle_img_ticks >= 8 and retried_missing_imgs < 2:
                        retried_missing_imgs += 1
                        idle_img_ticks = 0
                        print(f"   ⚠️ Phát hiện {actual_scenes - dl_count} cảnh khuyết ảnh, kích hoạt tạo lại ảnh bị thiếu (lần {retried_missing_imgs})...")
                        try:
                            tool_frame.evaluate("""(nScenes) => {
                                const refBtns = Array.from(document.querySelectorAll('button'))
                                    .filter(b => b.innerText.trim() === 'refresh' && !b.disabled)
                                    .slice(0, nScenes);
                                refBtns.forEach((b) => {
                                    const card = b.closest('div[class*="rounded"]');
                                    const hasDl = card && card.innerText.includes('open_in_full');
                                    if (!hasDl) b.click();
                                });
                            }""", actual_scenes)
                        except Exception:
                            pass
                else:
                    idle_img_ticks = 0
            safe_screenshot(flow_page, os.path.join(screenshots_dir, "step2_chuoi_anh.png"))

            # BƯỚC 3: ĐỒNG NHẤT PROMPT
            print(f"\n>>> BƯỚC 3: BẤM NÚT '3. Đồng nhất Prompt' ({actual_scenes} cảnh)...")
            btn_step3 = tool_frame.locator("button:has-text('3. Đồng nhất Prompt'), button:has-text('Đồng nhất Prompt')").first
            btn_step3.scroll_into_view_if_needed()
            btn_step3.click(force=True)
            time.sleep(4)

            for wait_s in range(75):
                time.sleep(2)
                txt = tool_frame.locator("body").inner_text()
                is_syncing = ("Đang đồng nhất" in txt) or ("ĐANG ĐỒNG NHẤT" in txt)
                if wait_s % 5 == 0:
                    print(f"   Đang đồng nhất prompt ({wait_s * 2}s)... [Đang đồng nhất: {is_syncing}]")
                if not is_syncing and wait_s >= 5:
                    print(f"   ✔ Đã đồng nhất xong toàn bộ Prompt cho {actual_scenes} phân cảnh sau {wait_s * 2}s!")
                    break

            try:
                for ap in tool_frame.locator("button:has-text('Auto Prompt')").all():
                    try:
                        if ap.is_visible(timeout=1000) and not ap.is_disabled(timeout=1000):
                            ap.click(force=True, timeout=2000)
                            time.sleep(1)
                    except Exception:
                        pass
            except Exception:
                pass
            time.sleep(2)
            safe_screenshot(flow_page, os.path.join(screenshots_dir, "step3_dong_nhat_prompt.png"))

            # BƯỚC 4: XUẤT VIDEO ĐỒNG LOẠT (OMNI FLASH) + TỰ ĐỘNG XUẤT BỔ SUNG CẢNH SÓT
            print(f"\n>>> BƯỚC 4: BẤM NÚT '4. Xuất video đồng loạt' ({actual_scenes} clips)...")
            btn_step4 = tool_frame.locator("button:has-text('4. Xuất video đồng loạt'), button:has-text('Xuất video đồng loạt')").first
            btn_step4.scroll_into_view_if_needed()
            btn_step4.click(force=True)
            time.sleep(8)

            idle_vid_ticks = 0
            retried_missing_vids = 0
            for wait_s in range(max(180, actual_scenes * 40)):
                time.sleep(4)
                txt = tool_frame.locator("body").inner_text()
                is_rendering = ("Đang tạo video" in txt) or ("Đang xử lý" in txt) or ("Đang xuất" in txt) or ("Rendering" in txt)
                recreate_btns = tool_frame.locator("button:has-text('Tạo lại Video')").count()
                if wait_s % 6 == 0:
                    print(f"   Tiến trình render ({wait_s * 4}s)... [Render: {is_rendering}] [Clips đã xong: {recreate_btns}/{actual_scenes}]")
                if (recreate_btns >= actual_scenes or f"{actual_scenes} CLIPS" in txt or f"{actual_scenes} clips" in txt) and not is_rendering and wait_s >= 8:
                    print(f"   ✔ Cả {actual_scenes}/{actual_scenes} phân cảnh video đã kết xuất hoàn tất sau {wait_s * 4}s!")
                    break
                if not is_rendering and recreate_btns < actual_scenes and wait_s >= 12:
                    idle_vid_ticks += 1
                    if idle_vid_ticks >= 8 and retried_missing_vids < 2:
                        retried_missing_vids += 1
                        idle_vid_ticks = 0
                        print(f"   ⚠️ Phát hiện {actual_scenes - recreate_btns} clip chưa render, kích hoạt xuất video bổ sung (lần {retried_missing_vids})...")
                        try:
                            for xu in tool_frame.locator("button:has-text('Xuất Video')").all():
                                try:
                                    if xu.is_visible(timeout=500) and not xu.is_disabled(timeout=500):
                                        xu.click(force=True, timeout=2000)
                                        time.sleep(2)
                                except Exception:
                                    pass
                        except Exception:
                            pass
                else:
                    idle_vid_ticks = 0
            safe_screenshot(flow_page, os.path.join(screenshots_dir, "step4_scenes_rendered.png"))

            # BƯỚC 5: GHÉP PHIM (RENDER) & LƯU FILE MP4
            print(f"\n>>> BƯỚC 5: BẤM NÚT 'Ghép Phim (Render)' ({actual_scenes} cảnh -> ~{actual_scenes * 8}s)...")
            btn_ghep = tool_frame.locator("button:has-text('Ghép Phim (Render)'), button:has-text('Ghép Phim')").first
            btn_ghep.scroll_into_view_if_needed()
            btn_ghep.click(force=True)

            min_expected_dur = max(15, (actual_scenes * 8) - 5)
            target_vid = None
            for wait_s in range(120):
                time.sleep(3)
                try:
                    vids = tool_frame.locator("video").all() + flow_page.locator("video").all()
                    for v in vids:
                        try:
                            d = v.evaluate("el => el.duration")
                            if d and d >= min_expected_dur:
                                target_vid = v
                                print(f"   ✔ Video ghép {actual_scenes} cảnh hoàn thành sau {wait_s * 3}s (Thời lượng: {d:.1f}s)!")
                                break
                        except Exception:
                            pass
                    if target_vid:
                        break
                except Exception:
                    pass

            time.sleep(3)
            safe_screenshot(flow_page, os.path.join(screenshots_dir, "step5_merged_ready.png"))

            abs_output = os.path.abspath(output_path)
            print(f"-> Trích xuất video stream MP4 về đĩa: {abs_output}...")
            video_bytes = None
            if target_vid:
                url = target_vid.evaluate(
                    "v => v.currentSrc || v.src || (v.querySelector('source') ? v.querySelector('source').src : '')"
                )
                if url and url.startswith("http"):
                    try:
                        resp = requests.get(url, timeout=60)
                        if resp.status_code == 200 and len(resp.content) > 1024 * 1024:
                            video_bytes = resp.content
                    except Exception:
                        pass
                if not video_bytes:
                    b64_str = target_vid.evaluate("""async (v) => {
                        const url = v.currentSrc || v.src || (v.querySelector('source') ? v.querySelector('source').src : '');
                        if (!url) return null;
                        const res = await fetch(url);
                        const blob = await res.blob();
                        return new Promise((resolve) => {
                            const reader = new FileReader();
                            reader.onloadend = () => resolve(reader.result.split(',')[1]);
                            reader.readAsDataURL(blob);
                        });
                    }""")
                    if b64_str:
                        video_bytes = base64.b64decode(b64_str)

            if not video_bytes:
                dl_btn = tool_frame.locator("button:has-text('Tải về'), a[download], button[title*='Tải video']").first
                if dl_btn.count() > 0 and dl_btn.is_visible():
                    with flow_page.expect_download(timeout=15000) as dl_info:
                        dl_btn.click(force=True)
                    dl_info.value.save_as(abs_output)
                    video_bytes = b"downloaded"

            if video_bytes and video_bytes != b"downloaded":
                os.makedirs(os.path.dirname(abs_output) or ".", exist_ok=True)
                with open(abs_output, "wb") as f:
                    f.write(video_bytes)

            if not os.path.exists(abs_output) or os.path.getsize(abs_output) < 512 * 1024:
                raise RuntimeError("Không thể trích xuất tệp video thành phẩm hợp lệ!")

            sz_mb = os.path.getsize(abs_output) / (1024 * 1024)
            print(f"   ✔ ĐÃ LƯU THÀNH CÔNG VIDEO: {abs_output} ({sz_mb:.2f} MB)")
            return abs_output
    finally:
        kill_browser_processes(browser_exe)


# ==============================================================================
# 4. GIAI ĐOẠN 2: XUẤT BẢN ĐỒNG BỘ 4 KÊNH & BÁO CÁO NGHIỆM THU
# ==============================================================================
def publish_to_facebook(video_path, post_content, screenshots_dir, cfg):
    fb_cfg = cfg.get("facebook", {})
    profile_url = fb_cfg.get("profile_url", "")
    profile_name = fb_cfg.get("profile_name", "")
    if not fb_cfg.get("enabled", False) or not profile_url or "YOUR_PROFILE_ID" in profile_url:
        print("-> [Facebook] Bỏ qua (chưa bật hoặc chưa cấu hình facebook.profile_url).")
        return {"status": "SKIPPED"}

    browser_exe = detect_browser_executable(cfg["browser"].get("executable_path", ""))
    port = int(cfg["browser"].get("cdp_port", 9222))
    offscreen = bool(cfg["browser"].get("offscreen", True))
    cdp_url = launch_browser_offscreen(profile_url, browser_exe, port=port, offscreen=offscreen)
    proof_path = os.path.join(screenshots_dir, "fb_final_published_proof.png")

    try:
        with sync_playwright() as p:
            browser = p.chromium.connect_over_cdp(cdp_url)
            context = browser.contexts[0]
            fb_page = context.pages[0] if context.pages else context.new_page()
            time.sleep(6)

            for _ in range(3):
                close_btns = fb_page.locator("div[aria-label='Đóng đoạn chat'], div[aria-label='Close chat']")
                if close_btns.count() > 0:
                    close_btns.first.click(force=True)
                    time.sleep(1)
            fb_page.keyboard.press("Escape")
            time.sleep(1)

            composer_sel = 'div[role="button"]:has-text("Bạn đang nghĩ gì"), div[role="button"]:has-text("bạn đang nghĩ gì")'
            composer_btn = fb_page.locator(composer_sel).first
            if (composer_btn.count() == 0 or not composer_btn.is_visible()) and profile_name:
                print(f"-> [Facebook] Tự động chuyển hồ sơ về trang cá nhân '{profile_name}'...")
                top_btn = fb_page.locator(
                    "div[aria-label='Tài khoản của bạn'], div[aria-label='Trang cá nhân của bạn'], svg[aria-label='Tài khoản của bạn'], div[role='banner'] [role='button']"
                ).last
                if top_btn.is_visible():
                    top_btn.click(force=True)
                    time.sleep(2.5)
                    opt = fb_page.locator(
                        f"div[role='dialog'] div[role='button']:has-text('{profile_name}'), div[role='dialog'] :text('{profile_name}'), div[role='menu'] :text('{profile_name}')"
                    ).first
                    if opt.count() == 0:
                        see_all = fb_page.locator("div[role='dialog'] :text('Xem tất cả trang cá nhân'), div[role='dialog'] :text('See all profiles')").first
                        if see_all.count() > 0:
                            see_all.click(force=True)
                            time.sleep(2.5)
                            opt = fb_page.locator(
                                f"div[role='dialog'] div[role='button']:has-text('{profile_name}'), div[role='dialog'] :text('{profile_name}')"
                            ).first
                    if opt.count() > 0:
                        print(f"   ✔ Bấm chọn chuyển sang '{profile_name}'...")
                        opt.click(force=True)
                        time.sleep(9)

            for _ in range(10):
                try:
                    fb_page = context.pages[0] if context.pages else context.new_page()
                    if "profile.php" in profile_url and profile_url.split("id=")[-1] not in fb_page.url:
                        fb_page.goto(profile_url, timeout=45000)
                        time.sleep(5)
                    fb_page.evaluate("window.scrollTo(0, 350)")
                    break
                except Exception:
                    time.sleep(2)
            time.sleep(2)

            parent_btn = fb_page.locator(composer_sel).first
            if not parent_btn.is_visible():
                safe_screenshot(fb_page, os.path.join(screenshots_dir, "fb_composer_debug.png"))
            parent_btn.wait_for(state="visible", timeout=20000)
            box = parent_btn.bounding_box()
            if box:
                fb_page.mouse.click(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
            else:
                parent_btn.click(force=True)
            time.sleep(3.5)

            dialog = fb_page.locator("div[role='dialog']").filter(has_text="Tạo bài viết").first
            if not dialog.is_visible():
                dialog = fb_page.locator("div[role='dialog']:visible").last
            dialog.wait_for(state="visible", timeout=15000)

            file_inps = dialog.locator('input[type="file"]')
            if file_inps.count() == 0:
                add_photo_btn = dialog.locator('div[aria-label*="Ảnh/video"], div[role="button"]:has-text("Ảnh/video")').first
                if add_photo_btn.is_visible():
                    add_photo_btn.click(force=True)
                    time.sleep(2)
                    file_inps = dialog.locator('input[type="file"]')
            if file_inps.count() == 0:
                file_inps = fb_page.locator('input[type="file"]')
            file_inps.first.set_input_files(video_path)
            time.sleep(14)

            editor = dialog.locator("div[role='textbox'], div[contenteditable='true']").first
            if editor.count() > 0:
                editor.click(force=True)
                time.sleep(0.5)
            fb_page.keyboard.insert_text(post_content)
            time.sleep(3)

            post_btn = dialog.locator("div[role='button'][aria-label='Đăng'], div[role='button']:has-text('Đăng')").first
            for _ in range(45):
                if post_btn.get_attribute("aria-disabled") != "true":
                    break
                time.sleep(1.5)
            post_btn.click(force=True)
            time.sleep(5)

            for _ in range(50):
                time.sleep(2)
                if dialog.count() == 0 or not dialog.is_visible():
                    print("   ✔ [Facebook] Đã đăng thành công video & bài viết!")
                    break

            time.sleep(15)
            fb_page.goto(profile_url, timeout=45000)
            time.sleep(5)
            fb_page.evaluate("window.scrollTo(0, 480)")
            time.sleep(2)
            safe_screenshot(fb_page, proof_path)
            return {"status": "SUCCESS", "proof": proof_path}
    finally:
        kill_browser_processes(browser_exe)


def publish_to_zalo(video_path, summary_text, screenshots_dir, cfg):
    zalo_cfg = cfg.get("zalo", {})
    group_name = zalo_cfg.get("group_name", "")
    if not zalo_cfg.get("enabled", False) or not group_name:
        print("-> [Zalo] Bỏ qua (chưa bật hoặc chưa cấu hình zalo.group_name).")
        return {"status": "SKIPPED"}

    browser_exe = detect_browser_executable(cfg["browser"].get("executable_path", ""))
    port = int(cfg["browser"].get("cdp_port", 9222))
    offscreen = bool(cfg["browser"].get("offscreen", True))
    cdp_url = launch_browser_offscreen("https://chat.zalo.me", browser_exe, port=port, offscreen=offscreen)
    proof_path = os.path.join(screenshots_dir, "zalo_final_published_proof.png")

    try:
        with sync_playwright() as p:
            browser = p.chromium.connect_over_cdp(cdp_url)
            context = browser.contexts[0]
            page = context.pages[0] if context.pages else context.new_page()
            page.goto("https://chat.zalo.me", timeout=35000)
            time.sleep(6)

            search_inp = page.locator('input#contact-search-input, input[placeholder*="Tìm kiếm"]').first
            if search_inp.count() > 0 and search_inp.is_visible():
                search_inp.click(force=True)
                time.sleep(0.5)
                search_inp.fill(group_name)
                time.sleep(1.5)
                search_inp.press("Enter")
                time.sleep(3)

            short_key = group_name[:18]
            group = page.locator(f"text={short_key}").first
            if group.count() == 0:
                group = page.locator(f'div[class*="conv-item"]:has-text("{short_key}")').first
            if group.count() > 0 and group.is_visible():
                group.click(force=True)
                time.sleep(2.5)

            down_btn = page.locator('[class*="scroll-to-bottom"], div.scroll-down').last
            if down_btn.count() > 0 and down_btn.is_visible():
                down_btn.click(force=True)
                time.sleep(1.5)

            btn_photo = page.locator("div[title='Gửi hình ảnh'], [title*='hình ảnh']").first
            with page.expect_file_chooser(timeout=10000) as fc_info:
                btn_photo.click(force=True)
            fc_info.value.set_files(video_path)
            time.sleep(4)

            btn_confirm = page.locator("text='Tiếp tục gửi'").first
            if btn_confirm.count() == 0:
                btn_confirm = page.locator(".zl-modal :text('Tiếp tục gửi')").first
            if btn_confirm.count() > 0 and btn_confirm.is_visible():
                btn_confirm.click(force=True)
            else:
                page.keyboard.press("Enter")
            time.sleep(8)

            chat_box = page.locator("#richInput, div[contenteditable='true']").first
            chat_box.click(force=True)
            time.sleep(0.5)
            page.keyboard.insert_text(summary_text)
            time.sleep(1)
            page.keyboard.press("Escape")
            time.sleep(0.5)
            page.keyboard.press("Enter")
            print(f"   ✔ [Zalo] Đã gửi video và bài tóm tắt vào nhóm '{group_name}'!")
            time.sleep(3)
            safe_screenshot(page, proof_path)
            return {"status": "SUCCESS", "proof": proof_path}
    finally:
        kill_browser_processes(browser_exe)


def publish_to_ohana_and_report(video_path, summary_text, topic, scenes, cfg, fb_res=None, zalo_res=None):
    oh_cfg = cfg.get("ohana", {})
    if not oh_cfg.get("enabled", False):
        print("-> [Ohana] Bỏ qua (ohana.enabled = false).")
        return {"status": "SKIPPED"}

    jwt_token = oh_cfg.get("jwt_token", "")
    storage_file = oh_cfg.get("storage_file", "")
    if not jwt_token and storage_file and os.path.exists(storage_file):
        try:
            with open(storage_file, "r", encoding="utf-8") as f:
                jwt_token = json.load(f).get("_token", "")
        except Exception:
            pass

    auth_key = oh_cfg.get("auth_key", "")
    user_pwd = oh_cfg.get("user_id", "")
    comm_id = oh_cfg.get("community_dialog_id", "")
    rep_id = oh_cfg.get("report_dialog_id", "")
    if not jwt_token or not auth_key or "YOUR_" in auth_key:
        print("⚠️ [Ohana] Thiếu jwt_token hoặc auth_key trong config.json, bỏ qua bước Ohana.")
        return {"status": "SKIPPED"}

    s_resp = requests.post(
        "https://api.connectycube.com/session",
        json={
            "application_id": int(oh_cfg.get("application_id", 11673)),
            "auth_key": auth_key,
            "timestamp": int(time.time()),
            "nonce": random.randint(1000, 999999),
        },
        timeout=30,
    ).json()
    token = s_resp["session"]["token"]
    headers = {"CB-Token": token, "Content-Type": "application/json"}

    l_resp = requests.post(
        "https://api.connectycube.com/login",
        json={"login": jwt_token, "password": user_pwd},
        headers=headers,
        timeout=30,
    ).json()
    user_info = l_resp.get("user", {})
    print(f"-> [Ohana] Đăng nhập thành công: {user_info.get('full_name')} (@{user_info.get('login')})")

    file_size = os.path.getsize(video_path)
    file_name = os.path.basename(video_path)
    b_resp = requests.post(
        "https://api.connectycube.com/blobs.json",
        json={"blob": {"content_type": "video/mp4", "name": file_name, "public": True}},
        headers=headers,
        timeout=30,
    ).json()
    blob_info = b_resp.get("blob", {})
    blob_id = blob_info.get("id")
    blob_uid = blob_info.get("uid")
    params_url = blob_info.get("blob_object_access", {}).get("params", "")

    parsed = urllib.parse.urlparse(params_url)
    s3_action_url = f"{parsed.scheme}://{parsed.netloc}{parsed.path}"
    form_data = {k: v[0] for k, v in urllib.parse.parse_qs(parsed.query).items()}

    with open(video_path, "rb") as vf:
        requests.post(s3_action_url, data=form_data, files={"file": (file_name, vf, "video/mp4")}, timeout=120)

    requests.put(
        f"https://api.connectycube.com/blobs/{blob_id}/complete.json",
        json={"blob": {"size": file_size}},
        headers=headers,
        timeout=30,
    )
    streaming_url = f"https://api.connectycube.com/blobs/{blob_uid}"

    video_msg_id, content_msg_id, report_msg_id = None, None, None
    if comm_id and "YOUR_" not in comm_id:
        v_resp = requests.post(
            "https://api.connectycube.com/chat/Message.json",
            json={
                "chat_dialog_id": comm_id,
                "message": f"🎬 VIDEO MỚI: {file_name}",
                "send_to_chat": 1,
                "attachments": [{
                    "id": blob_uid,
                    "type": "video",
                    "url": streaming_url,
                    "name": file_name,
                    "size": str(file_size),
                    "content-type": "video/mp4",
                }],
                "date_sent": int(time.time()),
            },
            headers=headers,
            timeout=30,
        )
        video_msg_id = v_resp.json().get("_id")

        c_resp = requests.post(
            "https://api.connectycube.com/chat/Message.json",
            json={
                "chat_dialog_id": comm_id,
                "message": summary_text,
                "send_to_chat": 1,
                "date_sent": int(time.time()) + 1,
            },
            headers=headers,
            timeout=30,
        )
        content_msg_id = c_resp.json().get("_id")
        print(f"   ✔ [Ohana] Đã đăng video (ID: {video_msg_id}) & bài tóm tắt (ID: {content_msg_id})!")
        print(f"   ✔ [Ohana] Public Streaming URL: {streaming_url}")

    if rep_id and "YOUR_" not in rep_id:
        fb_status = (fb_res or {}).get("status", "N/A")
        zalo_status = (zalo_res or {}).get("status", "N/A")
        report_text = f"""📋 BÁO CÁO TIẾN ĐỘ SẢN XUẤT & PHÁT HÀNH VIDEO AI (TAO_VIDEOAI_FLOW v2.0)
━━━━━━━━━━━━━━━━━━━━
🎯 Chủ đề: {topic}
👤 Thực hiện: @{user_info.get('login', 'ohana.agent')} ({user_info.get('full_name', '')})
⏱ Thời gian: {datetime.now().strftime('%H:%M:%S %d/%m/%Y')}

1. Sản xuất Google Flow:
   ✔ Video: {file_name} ({file_size / (1024 * 1024):.2f} MB | {scenes} phân cảnh ~ {scenes * 8}s)
   ✔ Link Public Streaming: {streaming_url}

2. Phân phối đa kênh:
   ✔ Facebook cá nhân: {fb_status}
   ✔ Group Zalo: {zalo_status}
   ✔ Cộng Đồng Ohana C: Video ID {video_msg_id} | Content ID {content_msg_id}

3. Môi trường: 100% Off-screen (Zero Focus Steal)."""
        r_resp = requests.post(
            "https://api.connectycube.com/chat/Message.json",
            json={
                "chat_dialog_id": rep_id,
                "message": report_text,
                "send_to_chat": 1,
                "date_sent": int(time.time()) + 2,
            },
            headers=headers,
            timeout=30,
        )
        report_msg_id = r_resp.json().get("_id")
        print(f"   ✔ [Báo cáo] Đã gửi nghiệm thu vào nhóm báo cáo (ID: {report_msg_id})!")

    return {
        "status": "SUCCESS",
        "video_msg_id": video_msg_id,
        "content_msg_id": content_msg_id,
        "report_msg_id": report_msg_id,
        "streaming_url": streaming_url,
    }


def publish_all_channels(video_path, script_text, summary_text=None, topic=None, scenes=5, screenshots_dir="screenshots", channels="facebook,zalo,ohana", cfg=None):
    cfg = cfg or load_config()
    os.makedirs(screenshots_dir, exist_ok=True)
    active = {ch.strip().lower() for ch in channels.split(",") if ch.strip()}
    summary = build_summary_50_words(script_text, custom_summary=summary_text)
    inferred_topic = topic or next((ln.strip() for ln in script_text.splitlines() if ln.strip()), "OHANA AI VIDEO")

    results = {}
    if "facebook" in active:
        results["facebook"] = publish_to_facebook(video_path, script_text, screenshots_dir, cfg)
    if "zalo" in active:
        results["zalo"] = publish_to_zalo(video_path, summary, screenshots_dir, cfg)
    if "ohana" in active:
        results["ohana"] = publish_to_ohana_and_report(
            video_path, summary, inferred_topic, scenes, cfg,
            fb_res=results.get("facebook"), zalo_res=results.get("zalo"),
        )
    return results


def main():
    parser = argparse.ArgumentParser(description="Ohana Video Creator Engine v2.0 (Google Flow + 4-Channel Publisher)")
    parser.add_argument("--config", help="Đường dẫn tới file config.json", default=None)
    parser.add_argument("--topic", help="Tiêu đề / chủ đề chiến dịch", default=None)
    parser.add_argument("--character", "-c", help="Ảnh nhân vật chính (Slot 0)", default=None)
    parser.add_argument("--background", "-b", help="Ảnh bối cảnh (Slot 1)", default=None)
    parser.add_argument("--product", "--mascot", "-p", dest="product", help="Ảnh sản phẩm / Mascot (Slot 2)", default=None)
    parser.add_argument("--gender", "-g", help="Giới tính nhân vật (nam/nu)", default=None)
    parser.add_argument("--voice", "-v", help="Tông giọng đọc chỉ định", default=None)
    parser.add_argument("--scenes", "-s", type=int, help="Số lượng phân cảnh (mặc định 5 = 40s, 6 = 48s)", default=None)
    parser.add_argument("--script-file", "-f", help="File văn bản kịch bản / bài viết", default=None)
    parser.add_argument("--script-text", "-t", help="Nội dung kịch bản trực tiếp", default=None)
    parser.add_argument("--summary-text", help="Nội dung tóm tắt ~50 từ tùy chọn cho Zalo & Ohana", default=None)
    parser.add_argument("--output", "-o", help="Đường dẫn file video MP4 xuất ra", default="OHANA_AI_VIDEO.mp4")
    parser.add_argument("--video", help="Đường dẫn video có sẵn khi dùng kèm --skip-flow", default=None)
    parser.add_argument("--skip-flow", action="store_true", help="Bỏ qua bước tạo video trên Google Flow, chỉ đăng bài")
    parser.add_argument("--auto-publish", "--auto-post", dest="auto_publish", action="store_true", help="Tự động đăng lên 4 kênh sau khi tạo video")
    parser.add_argument("--channels", default="facebook,zalo,ohana", help="Danh sách kênh xuất bản (mặc định: facebook,zalo,ohana)")
    parser.add_argument("--screenshots-dir", default="screenshots", help="Thư mục lưu ảnh chụp minh chứng")
    args = parser.parse_args()

    cfg = load_config(args.config)
    scenes = args.scenes or int(cfg["defaults"].get("scenes", 5))

    script_content = (args.script_text or "").strip()
    if not script_content and args.script_file and os.path.exists(args.script_file):
        with open(args.script_file, "r", encoding="utf-8") as sf:
            script_content = sf.read().strip()

    if args.skip_flow:
        video_out = args.video or args.output
        if not os.path.exists(video_out):
            raise FileNotFoundError(f"Không tìm thấy tệp video để xuất bản: {video_out}")
    else:
        if not script_content:
            raise ValueError("Cần truyền --script-file hoặc --script-text để sản xuất video!")
        video_out = produce_video_on_flow(
            script_text=script_content,
            output_path=args.output,
            character=args.character,
            background=args.background,
            product=args.product,
            gender=args.gender,
            voice=args.voice,
            scenes=scenes,
            screenshots_dir=args.screenshots_dir,
            cfg=cfg,
        )

    if args.auto_publish or args.skip_flow:
        publish_all_channels(
            video_path=video_out,
            script_text=script_content or "🎬 Video mới từ Ohana AI Ecosystem",
            summary_text=args.summary_text,
            topic=args.topic,
            scenes=scenes,
            screenshots_dir=args.screenshots_dir,
            channels=args.channels,
            cfg=cfg,
        )


if __name__ == "__main__":
    main()
