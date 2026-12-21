"""GUI 启动入口。

用法：
    python apps/app_gui.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.gui import main


if __name__ == "__main__":
    main()
