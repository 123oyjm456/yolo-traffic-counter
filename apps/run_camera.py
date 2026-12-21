"""命令行入口：摄像头实时采集。

用法：
    python apps/run_camera.py --camera 0
"""
import os
import sys
import argparse

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.utils import load_config, project_root
from src.pipeline import Pipeline


def main():
    ap = argparse.ArgumentParser(description="基于 YOLO 的车辆/行人计数（摄像头）")
    ap.add_argument("--camera", type=int, default=0, help="摄像头索引，默认 0")
    ap.add_argument("--config", default=os.path.join(project_root(), "configs", "config.yaml"))
    args = ap.parse_args()

    cfg = load_config(args.config)
    pipeline = Pipeline(cfg, args.camera)
    pipeline.run(show_window=True)


if __name__ == "__main__":
    main()
