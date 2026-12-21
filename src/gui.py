"""Tkinter 轻量界面：选择视频/摄像头，启动/暂停，实时显示计数与画面。"""
import os
import sys
import threading
import cv2
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.utils import load_config, project_root, cn_name
from src.pipeline import Pipeline


class CounterApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.cfg = load_config(os.path.join(project_root(), "configs", "config.yaml"))
        self.pipe = None
        self.thread = None
        self.source = None          # ("video", path) 或 ("camera", index_str)
        self.photo = None
        self._build_ui()

    def _build_ui(self):
        self.root.title("YOLO 车辆/行人计数系统")
        self.root.geometry("760x640")

        bar = tk.Frame(self.root)
        bar.pack(pady=8, fill=tk.X)

        tk.Button(bar, text="选择视频", width=10, command=self.choose_video).pack(side=tk.LEFT, padx=6)
        tk.Label(bar, text="摄像头:").pack(side=tk.LEFT, padx=(10, 2))
        self.cam_var = tk.StringVar(value="0")
        tk.Entry(bar, textvariable=self.cam_var, width=4).pack(side=tk.LEFT)
        tk.Button(bar, text="用摄像头", width=10, command=self.choose_camera).pack(side=tk.LEFT, padx=6)
        tk.Button(bar, text="启动", width=8, command=self.start).pack(side=tk.LEFT, padx=14)
        tk.Button(bar, text="停止", width=8, command=self.stop).pack(side=tk.LEFT)

        self.status = tk.Label(self.root, text="未开始", anchor="w")
        self.status.pack(fill=tk.X, padx=10)

        self.video_label = tk.Label(self.root, bg="black")
        self.video_label.pack(pady=8)

        self.count_label = tk.Label(self.root, text="", font=("Arial", 12), justify=tk.LEFT)
        self.count_label.pack(pady=6)

    def choose_video(self):
        path = filedialog.askopenfilename(
            title="选择视频",
            filetypes=[("视频", "*.mp4 *.avi *.mov *.mkv"), ("所有文件", "*.*")],
        )
        if path:
            self.source = ("video", path)
            self.status.config(text=f"已选择视频: {os.path.basename(path)}")

    def choose_camera(self):
        self.source = ("camera", self.cam_var.get())
        self.status.config(text=f"使用摄像头索引 {self.cam_var.get()}")

    def start(self):
        if self.source is None:
            messagebox.showwarning("提示", "请先选择视频或摄像头")
            return
        if self.thread and self.thread.is_alive():
            return
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def _run(self):
        kind, src = self.source
        source = src if kind == "video" else int(src)
        try:
            self.pipe = Pipeline(self.cfg, source)
            self.pipe.run(on_frame=self.on_frame, show_window=False)
        except Exception as e:
            messagebox.showerror("运行错误", str(e))

    def on_frame(self, frame, snapshot):
        self.root.after(0, self._update_ui, frame, snapshot)

    def _update_ui(self, frame, snapshot):
        counts = snapshot["counts"]
        total = snapshot["total"]
        text = f"总数: {total}\n" + "    ".join(f"{cn_name(k)}: {v}" for k, v in counts.items())
        self.count_label.config(text=text)

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        im = Image.fromarray(rgb)
        width = 640
        height = int(im.height * width / im.width)
        im = im.resize((width, height))
        self.photo = ImageTk.PhotoImage(im)
        self.video_label.configure(image=self.photo)

    def stop(self):
        if self.pipe is not None:
            self.pipe.stop()
        self.status.config(text="已停止")


def main():
    root = tk.Tk()
    CounterApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
