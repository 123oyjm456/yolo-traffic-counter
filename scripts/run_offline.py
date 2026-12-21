"""离线批处理：跑完整流程并输出统计，不弹窗。

用法：
    python scripts/run_offline.py --video data/videos/pedestrian_demo.mp4
"""
import os
import sys
import argparse

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.utils import load_config, project_root
from src.pipeline import Pipeline


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--config", default=os.path.join(project_root(), "configs", "config.yaml"))
    args = ap.parse_args()

    cfg = load_config(args.config)
    video = args.video if os.path.isabs(args.video) else os.path.join(project_root(), args.video)
    pipe = Pipeline(cfg, video)
    pipe.run(show_window=False)

    snap = pipe.counter.snapshot()
    print("=== 计数结果 ===")
    print("总数:", snap["total"])
    for k, v in snap["counts"].items():
        print(f"  {k}: {v}")
    print("记录条数:", len(pipe.counter.records))
    print("结果视频:", pipe.output_video)


if __name__ == "__main__":
    main()
