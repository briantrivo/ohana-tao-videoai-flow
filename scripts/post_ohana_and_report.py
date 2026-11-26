#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CLI Wrapper phát hành video có sẵn lên đồng bộ 4 kênh:
Facebook cá nhân, Group Zalo (CDP Off-screen), Cộng Đồng Ohana C & Báo Cáo Công Việc.
"""

import os
import sys
import argparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ohana_video_engine import load_config, publish_all_channels


def post_to_ohana_pipeline(video_path, script_text="", summary_text=None, topic=None, scenes=5, channels="facebook,zalo,ohana", config_path=None):
    cfg = load_config(config_path)
    return publish_all_channels(
        video_path=video_path,
        script_text=script_text,
        summary_text=summary_text,
        topic=topic,
        scenes=scenes,
        channels=channels,
        cfg=cfg,
    )


def main():
    parser = argparse.ArgumentParser(description="Phát hành Video AI lên 4 kênh (Facebook, Zalo, Ohana C & Báo cáo)")
    parser.add_argument("--video", "-v", required=True, help="Đường dẫn file video MP4 cần đăng")
    parser.add_argument("--script-file", "-f", help="Đường dẫn file nội dung bài viết đầy đủ", default=None)
    parser.add_argument("--script-text", "-t", help="Nội dung bài viết trực tiếp", default="")
    parser.add_argument("--summary-text", help="Nội dung tóm tắt ~50 từ cho Zalo & Ohana", default=None)
    parser.add_argument("--topic", help="Tiêu đề chiến dịch trong báo cáo", default=None)
    parser.add_argument("--scenes", "-s", type=int, default=5, help="Số phân cảnh của video (để ghi nhận báo cáo)")
    parser.add_argument("--channels", default="facebook,zalo,ohana", help="Các kênh xuất bản (facebook,zalo,ohana)")
    parser.add_argument("--config", help="Đường dẫn file config.json", default=None)
    args = parser.parse_args()

    text = args.script_text
    if not text and args.script_file and os.path.exists(args.script_file):
        with open(args.script_file, "r", encoding="utf-8") as sf:
            text = sf.read().strip()

    post_to_ohana_pipeline(
        video_path=args.video,
        script_text=text,
        summary_text=args.summary_text,
        topic=args.topic,
        scenes=args.scenes,
        channels=args.channels,
        config_path=args.config,
    )


if __name__ == "__main__":
    main()
