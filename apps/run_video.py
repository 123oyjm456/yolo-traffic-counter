"""命令行入口：处理本地视频文件。

用法：
    python apps/run_video.py --video data/videos/street_traffic.mp4
"""
import os
import sys
import argparse

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.utils import load_config, project_root
from src.pipeline import Pipeline


def main():
    ap = argparse.ArgumentParser(description="基于 YOLO 的车辆/行人计数（视频文件）")
    ap.add_argument("--video", required=True, help="输入视频路径")
    ap.add_argument("--config", default=os.path.join(project_root(), "configs", "config.yaml"))
    args = ap.parse_args()

    cfg = load_config(args.config)
    pipeline = Pipeline(cfg, args.video)
    pipeline.run(show_window=True)


if __name__ == "__main__":
    main()
