"""从国内镜像下载 YOLO 权重到 models/，绕过 GitHub Release 直连受限问题。

用法：
    python scripts/fetch_model.py
"""
import os
import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS_DIR = os.path.join(ROOT, "models")
os.makedirs(MODELS_DIR, exist_ok=True)

# (文件名, 镜像下载地址)
SOURCES = {
    "yolo11n.pt": "https://hf-mirror.com/Ultralytics/YOLO11/resolve/main/yolo11n.pt",
}


def fetch(name: str, url: str):
    dst = os.path.join(MODELS_DIR, name)
    if os.path.exists(dst) and os.path.getsize(dst) > 1e5:
        print(f"已存在，跳过: {dst}")
        return
    print(f"下载 {name} ...")
    r = requests.get(url, timeout=120, stream=True)
    r.raise_for_status()
    with open(dst, "wb") as f:
        for chunk in r.iter_content(chunk_size=1 << 16):
            f.write(chunk)
    print(f"保存: {dst} ({os.path.getsize(dst) / 1024 / 1024:.2f} MB)")


if __name__ == "__main__":
    for name, url in SOURCES.items():
        fetch(name, url)
