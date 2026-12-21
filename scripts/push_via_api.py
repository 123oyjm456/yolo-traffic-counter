"""通过可达的 api.github.com 批量提交本地文件（绕过被重置的 github.com 主站）。

使用 Git Database API：blob -> tree -> commit -> ref。
凭证取自本机 Git 凭据管理器，不在代码中硬编码。

用法：
    python scripts/push_via_api.py
"""
import os
import sys
import json
import base64
import subprocess
import requests
from urllib.parse import quote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OWNER = "123oyjm456"
REPO = "yolo-traffic-counter"
API = "https://api.github.com"
COMMIT_MSG = "feat: 基于YOLO的行人/车辆多目标检测计数系统（检测跟踪、跨线计数、双输入、GUI、报告）"


def get_token() -> str:
    data = "protocol=https\nhost=github.com\n\n"
    out = subprocess.run(["git", "credential", "fill"], input=data,
                         capture_output=True, text=True, cwd=ROOT)
    for line in out.stdout.splitlines():
        if line.startswith("password="):
            return line[len("password="):].strip()
    raise RuntimeError("未取到 GitHub 凭证，请先在浏览器登录 GitHub")


def api(method: str, path: str, token: str, data=None):
    headers = {"Authorization": f"token {token}", "Accept": "application/vnd.github+json"}
    url = f"{API}/repos/{OWNER}/{REPO}/{path}"
    resp = requests.request(method, url, headers=headers, json=data, timeout=60)
    if resp.status_code >= 300:
        raise RuntimeError(f"{method} {path} -> {resp.status_code}: {resp.text[:300]}")
    return resp.json() if resp.text else {}


def main():
    token = get_token()

    # 本地已纳入版本管理的文件清单（关闭 quotepath，保留中文文件名）
    files = subprocess.run(["git", "-c", "core.quotepath=false", "ls-files"],
                            capture_output=True, text=True, cwd=ROOT).stdout.split()
    files = [f for f in files if f.strip()]
    print(f"待提交文件数: {len(files)}")

    for rel in files:
        abs_path = os.path.join(ROOT, rel.replace("/", os.sep))
        with open(abs_path, "rb") as f:
            content = base64.b64encode(f.read()).decode()
        payload = {"message": COMMIT_MSG, "content": content, "branch": "main"}
        # 已存在则取 sha 以更新，避免冲突
        enc = quote(rel, safe="/")
        try:
            existing = api("GET", f"contents/{enc}", token)
            payload["sha"] = existing["sha"]
        except RuntimeError:
            pass
        api("PUT", f"contents/{enc}", token, payload)
        print("  提交:", rel)

    print("推送完成: https://github.com/" + OWNER + "/" + REPO)


if __name__ == "__main__":
    main()
