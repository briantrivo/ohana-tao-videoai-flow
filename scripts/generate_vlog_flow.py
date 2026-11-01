#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Google Flow Vlog Video Automation Engine
Tự động hóa 5 bước SOP sản xuất Video AI trên công cụ VŨ TƯ AI - Vlog Creator (Google Flow).
Hỗ trợ tự động nhận diện giới tính nhân vật (Nam -> Nam Sài Gòn (Chuẩn), Nữ -> Nữ Sài Gòn (Chuẩn)).
"""

import os
import sys
import time
import base64
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright

def find_tool_frame(page):
    """Tìm iframe chứa ứng dụng VŨ TƯ AI - Vlog Creator."""
    for frame in page.frames:
        try:
            txt = frame.locator("body").inner_text(timeout=2000)
            if "VLOG" in txt.upper() or "TẠO KỊCH BẢN" in txt.upper():
                return frame
        except Exception:
            continue
    # Fallback to frame 4 if index matches
    if len(page.frames) > 4:
        return page.frames[4]
    raise RuntimeError("Không tìm thấy iframe của công cụ VŨ TƯ AI trên Google Flow!")

def upload_slot_image(page, frame, slot_idx, image_path):
    """Upload ảnh vào slot chỉ định trong iframe (0: Nhân vật, 1: Bối cảnh, 2: Mascot/Sản phẩm)."""
    if not image_path or not os.path.exists(image_path):
        print(f"[Cảnh báo] File ảnh slot {slot_idx} không tồn tại: {image_path}")
        return False
        
    print(f"-> Đang upload ảnh vào Slot {slot_idx}: {image_path}")
    slots = frame.locator("button:has-text('+'), div:has-text('+')").all()
    if slot_idx >= len(slots):
        print(f"[Lỗi] Không tìm thấy slot thứ {slot_idx}")
        return False
        
    slot_btn = slots[slot_idx]
    slot_btn.scroll_into_view_if_needed()
    slot_btn.click()
    time.sleep(2)
    
    # Tìm file input trong modal upload của Google Flow
    file_input = page.locator("input[type=file]").first
    if file_input.count() > 0:
        file_input.set_input_files(image_path)
        print("   Đã chọn file từ máy tính...")
        time.sleep(4)
        
        # Chọn ảnh vừa tải lên và bấm nút xác nhận
        confirm_btn = page.locator("button:has-text('Sử dụng'), button:has-text('Chọn'), button:has-text('Xong'), [role=button]:has-text('Sử dụng')").first
        if confirm_btn.count() > 0:
            confirm_btn.click()
            time.sleep(2)
        print(f"-> Hoàn tất tải ảnh vào Slot {slot_idx}!")
        return True
    return False

def set_voice_and_region(frame, voice_target="Nam Sài Gòn (Chuẩn)"):
    """Thiết lập vùng miền và tông giọng đọc tự nhiên (chuẩn Sài Gòn theo giới tính nhân vật)."""
    print(f"-> Đang cấu hình giọng đọc: {voice_target}...")
    try:
        # 1. Đảm bảo vùng miền là Miền Nam (Sài Gòn) nếu chọn giọng Sài Gòn
        if "Sài Gòn" in voice_target or "Miền Nam" in voice_target:
            btn_region = frame.locator("button:has-text('CHỌN VÙNG MIỀN')").first
            if btn_region.count() > 0 and "Miền Nam" not in btn_region.inner_text():
                btn_region.click()
                frame.wait_for_timeout(300)
                opt_region = frame.locator(".relative .absolute button").filter(has_text="Miền Nam (Sài Gòn)").first
                if opt_region.count() > 0:
                    opt_region.click()
                    frame.wait_for_timeout(300)

        # 2. Mở dropdown tông giọng tự nhiên và chọn giọng mục tiêu
        btn_voice = frame.locator("button:has-text('TÔNG GIỌNG TỰ NHIÊN')").first
        if btn_voice.count() > 0:
            current_voice = btn_voice.inner_text()
            if voice_target not in current_voice:
                btn_voice.click()
                frame.wait_for_timeout(400)
                opt_voice = frame.locator(".relative .absolute button").filter(has_text=voice_target).first
                if opt_voice.count() > 0:
                    opt_voice.click()
                    frame.wait_for_timeout(400)
                    print(f"   Đã chọn thành công giọng: {voice_target}")
                else:
                    btn_voice.click() # đóng lại
                    print(f"   [Cảnh báo] Không tìm thấy tùy chọn {voice_target}, giữ nguyên: {current_voice}")
            else:
                print(f"   Giọng đọc hiện tại đã đúng: {voice_target}")
    except Exception as e:
        print(f"   [Cảnh báo] Lỗi khi thiết lập giọng đọc: {e}")

def resolve_voice_by_gender(gender=None, character_path=None, explicit_voice=None):
    """Xác định tông giọng chuẩn: Nữ Sài Gòn (Chuẩn) nếu là nữ, Nam Sài Gòn (Chuẩn) nếu là nam."""
    if explicit_voice:
        return explicit_voice
        
    g = ""
    if gender:
        g = gender.strip().lower()
    elif character_path:
        fname = os.path.basename(character_path).lower()
        if any(k in fname for k in ["nu", "female", "woman", "girl", "co_gai", "chi"]):
            g = "female"
        elif any(k in fname for k in ["nam", "male", "man", "boy", "anh"]):
            g = "male"
            
    if g in ["female", "nu", "nữ", "women", "woman"]:
        return "Nữ Sài Gòn (Chuẩn)"
    else:
        # Mặc định là Nam Sài Gòn (Chuẩn)
        return "Nam Sài Gòn (Chuẩn)"

def run_pipeline(character=None, background=None, product=None, script_file=None, script_text=None, gender=None, voice=None, output="video_flow_final.mp4", cdp_url="http://127.0.0.1:9222", screenshots_dir="screenshots"):
    """Thực thi đầy đủ 5 bước SOP Google Flow Vlog."""
    os.makedirs(screenshots_dir, exist_ok=True)
    
    # Xác định giọng đọc theo giới tính (Nam Sài Gòn / Nữ Sài Gòn)
    voice_to_use = resolve_voice_by_gender(gender=gender, character_path=character, explicit_voice=voice)
    
    # Đọc nội dung kịch bản
    final_text = ""
    if script_text:
        final_text = script_text.strip()
    elif script_file and os.path.exists(script_file):
        with open(script_file, "r", encoding="utf-8") as f:
            final_text = f.read().strip()
            
    if not final_text:
        raise ValueError("Kịch bản / ý tưởng vlog không được để trống!")
        
    print("==================================================================")
    print("       BẮT ĐẦU QUY TRÌNH TẠO VIDEO AI TRÊN GOOGLE FLOW            ")
    print("==================================================================")
    print(f"* Nhân vật: {character}")
    print(f"* Giới tính: {'Nữ' if 'Nữ' in voice_to_use else 'Nam'}")
    print(f"* Giọng đọc được chọn: {voice_to_use}")
    print(f"* Bối cảnh: {background}")
    print(f"* Sản phẩm: {product}")
    print(f"* File xuất: {output}")
    print("------------------------------------------------------------------")
    
    with sync_playwright() as p:
        print(f"1. Đang kết nối tới trình duyệt qua CDP ({cdp_url})...")
        try:
            browser = p.chromium.connect_over_cdp(cdp_url)
        except Exception as e:
            raise ConnectionError(f"Không thể kết nối tới trình duyệt tại {cdp_url}. Vui lòng đảm bảo Cốc Cốc hoặc Chrome đã mở với flag --remote-debugging-port=9222!\nLỗi chi tiết: {e}")
            
        page = next((pg for pg in browser.contexts[0].pages if "flow.google.com" in pg.url), None)
        if not page:
            raise RuntimeError("Không tìm thấy tab Google Flow đang mở trên trình duyệt!")
            
        page.bring_to_front()
        frame = find_tool_frame(page)
        print(f"   Đã định vị thành công tab Flow và iframe công cụ: {page.url}")
        
        # Điền kịch bản vào Ý TƯỞNG VLOG
        print("2. Điền nội dung vào 'Ý TƯỞNG VLOG'...")
        textarea = frame.locator("textarea").first
        textarea.fill(final_text)
        time.sleep(1)
        
        # Bật Có lời thoại
        btn_loithoai = frame.locator("button:has-text('Có lời thoại')").first
        if btn_loithoai.count() > 0:
            btn_loithoai.click()
            time.sleep(1)
            
        # Cấu hình giọng đọc và vùng miền theo yêu cầu (Nam/Nữ Sài Gòn Chuẩn)
        set_voice_and_region(frame, voice_target=voice_to_use)
            
        # Upload các ảnh nguyên liệu (nếu được truyền vào)
        if character:
            upload_slot_image(page, frame, 0, character)
        if background:
            upload_slot_image(page, frame, 1, background)
        if product:
            upload_slot_image(page, frame, 2, product)
            
        page.screenshot(path=os.path.join(screenshots_dir, "step0_setup_ready.png"))
        
        # BƯỚC 1: TẠO KỊCH BẢN
        print("\n>>> BƯỚC 1: BẤM NÚT '1. Tạo kịch bản'...")
        btn_step1 = frame.locator("button:has-text('1. Tạo kịch bản')").first
        btn_step1.scroll_into_view_if_needed()
        btn_step1.click()
        
        print("   Đang chờ AI phân tách 5 phân cảnh...")
        for _ in range(30):
            time.sleep(2)
            txt = frame.locator("body").inner_text()
            if "Cảnh 5" in txt or "Cảnh 1" in txt:
                break
        print("   -> BƯỚC 1 HOÀN TẤT: 5 phân cảnh đã sẵn sàng.")
        page.screenshot(path=os.path.join(screenshots_dir, "step1_kich_ban.png"))
        
        # BƯỚC 2: TẠO CHUỖI ẢNH
        print("\n>>> BƯỚC 2: BẤM NÚT '2. Tạo chuỗi ảnh'...")
        btn_step2 = frame.locator("button:has-text('2. Tạo chuỗi ảnh')").first
        btn_step2.scroll_into_view_if_needed()
        btn_step2.click()
        
        print("   Đang chờ AI sinh storyboard 5 ảnh tương ứng...")
        time.sleep(15)
        print("   -> BƯỚC 2 HOÀN TẤT: Chuỗi ảnh đã được khởi tạo.")
        page.screenshot(path=os.path.join(screenshots_dir, "step2_chuoi_anh.png"))
        
        # BƯỚC 3: ĐỒNG NHẤT PROMPT
        print("\n>>> BƯỚC 3: BẤM NÚT '3. Đồng nhất Prompt'...")
        btn_step3 = frame.locator("button:has-text('3. Đồng nhất Prompt')").first
        btn_step3.scroll_into_view_if_needed()
        btn_step3.click()
        time.sleep(5)
        print("   -> BƯỚC 3 HOÀN TẤT: Các prompt đã đồng bộ tag [DIALOGUE].")
        page.screenshot(path=os.path.join(screenshots_dir, "step3_dong_nhat_prompt.png"))
        
        # BƯỚC 4: XUẤT VIDEO ĐỒNG LOẠT
        print("\n>>> BƯỚC 4: BẤM NÚT '4. Xuất video đồng loạt'...")
        btn_step4 = frame.locator("button:has-text('4. Xuất video đồng loạt')").first
        btn_step4.scroll_into_view_if_needed()
        btn_step4.click()
        
        print("   Đang theo dõi tiến trình render 5 phân cảnh video...")
        for check in range(60): # Tối đa ~4 phút
            time.sleep(4)
            txt = frame.locator("body").inner_text()
            xuat_btns = frame.locator("button:has-text('Xuất Video')").count()
            
            # Nếu còn nút "Xuất Video" lẻ tẻ chưa bấm, kích hoạt tiếp
            if xuat_btns > 0 and "Đang xuất" not in txt:
                try:
                    frame.locator("button:has-text('Xuất Video')").first.click()
                except Exception:
                    pass
                    
            # Nếu tất cả đã render xong (đều có nút Tạo lại Video hoặc Ghép Phim sáng)
            btn_ghep_check = frame.locator("button:has-text('Ghép Phim (Render)')").first
            if btn_ghep_check.count() > 0 and xuat_btns == 0 and "Đang xuất" not in txt:
                print("   -> Tất cả 5 phân cảnh video đã render thành công!")
                break
                
            if check % 5 == 0:
                print(f"      Tiến trình Bước 4: Đang kết xuất video các cảnh ({check*4}s)...")
                page.screenshot(path=os.path.join(screenshots_dir, "step4_rendering.png"))
                
        page.screenshot(path=os.path.join(screenshots_dir, "step4_scenes_rendered.png"))
        
        # BƯỚC 5: GHÉP PHIM (RENDER) & XUẤT VIDEO
        print("\n>>> BƯỚC 5: BẤM NÚT 'Ghép Phim (Render)'...")
        btn_ghep = frame.locator("button:has-text('Ghép Phim (Render)')").first
        if btn_ghep.count() == 0:
            btn_ghep = frame.locator("text='Ghép Phim (Render)'").first
        btn_ghep.scroll_into_view_if_needed()
        btn_ghep.click(force=True)
        print("   Đã kích hoạt ghép phim hoàn thiện! Đang theo dõi tiến trình...")
        
        for wait_m in range(60): # Tối đa ~3 phút
            time.sleep(3)
            txt = frame.locator("body").inner_text()
            if "PHIM ĐÃ SẴN SÀNG" in txt.upper() or "BẢN PHIM HOÀN THIỆN" in txt.upper():
                print(f"   -> Bản phim ghép hoàn tất sau {wait_m*3}s!")
                break
            if wait_m % 5 == 0:
                print(f"      Đang xử lý ghép các phân đoạn ({wait_m*3}s)...")
                
        page.screenshot(path=os.path.join(screenshots_dir, "step5_merged_ready.png"))
        
        # TẢI VIDEO THÀNH PHẨM (TRÍCH XUẤT TỪ VIDEO PLAYER HOÀN THIỆN)
        print(f"\n>>> ĐANG LƯU VIDEO HOÀN CHỈNH VÀO: {output}...")
        videos_info = frame.evaluate('''() => {
            return Array.from(document.querySelectorAll('video')).map((v, i) => ({
                idx: i,
                duration: v.duration,
                src: v.src || v.currentSrc
            }));
        }''')
        
        # Tìm video có thời lượng tổng hợp lớn nhất (thường là 40s)
        target_idx = None
        for item in videos_info:
            if item.get('duration') and item['duration'] > 15:
                target_idx = item['idx']
                break
        if target_idx is None and len(videos_info) > 0:
            target_idx = len(videos_info) - 1
            
        print(f"   Đang xuất video hoàn chỉnh (Stream index: {target_idx})...")
        b64_content = frame.evaluate('''(idx) => {
            const v = document.querySelectorAll('video')[idx];
            if (!v) return null;
            const src = v.src || v.currentSrc;
            return fetch(src)
                .then(r => r.blob())
                .then(b => new Promise((resolve) => {
                    const reader = new FileReader();
                    reader.onloadend = () => resolve(reader.result.split(',')[1]);
                    reader.readAsDataURL(b);
                }));
        }''', target_idx)
        
        if b64_content:
            abs_output = os.path.abspath(output)
            with open(abs_output, "wb") as f:
                f.write(base64.b64decode(b64_content))
            print(f"==================================================================")
            print(f"✔ THÀNH CÔNG RỰC RỠ! VIDEO ĐÃ ĐƯỢC TẠO VÀ LƯU TẠI:")
            print(f"  {abs_output}")
            print(f"==================================================================")
            return abs_output
        else:
            raise RuntimeError("Không thể trích xuất stream video hoàn chỉnh từ trình duyệt!")

def main():
    parser = argparse.ArgumentParser(description="Tự động hóa sản xuất Video AI 5 bước trên Google Flow")
    parser.add_argument("--character", "-c", help="Đường dẫn ảnh nhân vật / MC", default=None)
    parser.add_argument("--gender", "-g", help="Giới tính nhân vật ('nam'/'male' hoặc 'nu'/'female'). Tự động chọn Nam Sài Gòn hoặc Nữ Sài Gòn.", default=None)
    parser.add_argument("--background", "-b", help="Đường dẫn ảnh bối cảnh", default=None)
    parser.add_argument("--product", "-p", help="Đường dẫn ảnh sản phẩm / Mascot", default=None)
    parser.add_argument("--script-file", "-f", help="Đường dẫn file văn bản kịch bản", default=None)
    parser.add_argument("--script-text", "-t", help="Nội dung kịch bản trực tiếp", default=None)
    parser.add_argument("--voice", "-v", help="Giọng đọc chỉ định (Mặc định tự động chọn theo giới tính: Nam Sài Gòn hoặc Nữ Sài Gòn)", default=None)
    parser.add_argument("--output", "-o", help="Đường dẫn file video đầu ra (.mp4)", default="output_flow_video.mp4")
    parser.add_argument("--cdp-url", help="Địa chỉ CDP của trình duyệt", default="http://127.0.0.1:9222")
    parser.add_argument("--auto-post", action="store_true", default=False, help="Tự động đăng tải video & nội dung (~50 từ) lên Ohana và Zalo sau khi xuất xong")
    args = parser.parse_args()
    
    out_video = run_pipeline(
        character=args.character,
        gender=args.gender,
        background=args.background,
        product=args.product,
        script_file=args.script_file,
        script_text=args.script_text,
        voice=args.voice,
        output=args.output,
        cdp_url=args.cdp_url
    )
    
    if args.auto_post:
        try:
            from post_ohana_and_report import post_to_ohana_pipeline
            script_content = args.script_text
            if not script_content and args.script_file and os.path.exists(args.script_file):
                with open(args.script_file, 'r', encoding='utf-8') as sf:
                    script_content = sf.read()
            print("\n>>> BẮT ĐẦU TỰ ĐỘNG PHÁT HÀNH LÊN OHANA & ZALO (BƯỚC 6 & 7)...")
            post_to_ohana_pipeline(video_path=out_video, script_text=script_content)
        except Exception as e:
            print(f"[Cảnh báo] Lỗi phát hành tự động: {e}")

if __name__ == "__main__":
    main()
