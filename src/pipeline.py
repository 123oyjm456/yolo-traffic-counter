"""主流程：读取视频/摄像头 -> 检测跟踪 -> 跨线计数 -> 绘制 -> 导出。"""
import os
import csv
import cv2

from .detector import Detector
from .counter import Counter
from .drawer import Drawer
from .utils import project_root


class Pipeline:
    def __init__(self, cfg: dict, source, output_dir: str = None):
        self.cfg = cfg
        self.source = source
        self.detector = Detector(cfg)
        self.counter = Counter(cfg)
        self.drawer = Drawer(cfg)

        self.cap = cv2.VideoCapture(source)
        if not self.cap.isOpened():
            raise RuntimeError(f"无法打开输入源: {source}")

        self.width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        src_fps = self.cap.get(cv2.CAP_PROP_FPS)
        self.fps = src_fps if src_fps and src_fps > 1 else float(cfg["output"]["video_fps"])

        self.output_dir = output_dir or os.path.join(project_root(), "data", "output")
        os.makedirs(self.output_dir, exist_ok=True)
        self.writer = None
        self.output_video = None
        self.running = False

    def _init_writer(self):
        if not self.cfg["output"].get("save_video", True):
            return
        self.output_video = os.path.join(self.output_dir, "result.mp4")
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        self.writer = cv2.VideoWriter(self.output_video, fourcc, self.fps, (self.width, self.height))

    def process_frame(self, frame):
        tracks = self.detector.track(frame)
        self.counter.update(tracks, self.width, self.height)
        snapshot = self.counter.snapshot()
        frame = self.drawer.draw(frame, tracks, snapshot, self.width, self.height)
        return frame, snapshot

    def run(self, on_frame=None, show_window=True, window_name="Traffic Counter"):
        self.running = True
        self._init_writer()
        try:
            while self.running:
                ret, frame = self.cap.read()
                if not ret:
                    break
                frame, snapshot = self.process_frame(frame)

                if self.writer is not None:
                    self.writer.write(frame)
                if on_frame is not None:
                    on_frame(frame, snapshot)
                if show_window:
                    cv2.imshow(window_name, frame)
                    if cv2.waitKey(1) & 0xFF == ord("q"):
                        break
        finally:
            self.close()
            if self.cfg["output"].get("save_csv", True):
                self._save_csv()

    def _save_csv(self):
        csv_cfg = self.cfg["output"].get("csv_path")
        if csv_cfg:
            csv_path = csv_cfg if os.path.isabs(csv_cfg) else os.path.join(project_root(), csv_cfg)
            os.makedirs(os.path.dirname(csv_path), exist_ok=True)
        else:
            csv_path = os.path.join(self.output_dir, "count_result.csv")
        with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(["frame", "track_id", "class", "direction", "center_x", "center_y"])
            for r in self.counter.records:
                writer.writerow([r["frame"], r["track_id"], r["class"], r["direction"],
                                r["center_x"], r["center_y"]])

    def stop(self):
        self.running = False

    def close(self):
        self.running = False
        if self.writer is not None:
            self.writer.release()
            self.writer = None
        if self.cap is not None:
            self.cap.release()
        cv2.destroyAllWindows()
