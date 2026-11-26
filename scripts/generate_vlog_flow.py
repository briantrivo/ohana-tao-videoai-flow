#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CLI Wrapper tương thích ngược cho Bước 0-5 (Sản xuất Video AI trên Google Flow)
và tùy chọn --auto-post lên toàn bộ 4 kênh (Facebook, Zalo, Ohana C, Báo Cáo).
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ohana_video_engine import main

if __name__ == "__main__":
    main()
