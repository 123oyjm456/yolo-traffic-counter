"""YOLO 检测 + ByteTrack 跟踪封装。"""
import os
import torch
from ultralytics import YOLO

from .utils import project_root


class Detector:
    """加载 YOLO 模型，对单帧做检测与跟踪，返回结构化目标列表。"""

    def __init__(self, cfg: dict):
        mcfg = cfg["model"]
        self.conf = float(mcfg["conf"])
        self.iou = float(mcfg["iou"])
        self.device = mcfg.get("device", "cuda")
        if self.device == "cuda" and not torch.cuda.is_available():
            self.device = "cpu"

        # 关注的 COCO 类别 id
        self.class_ids = [int(k) for k in cfg["classes"].keys()]
        self.class_name_map = {int(k): v for k, v in cfg["classes"].items()}

        weights = mcfg["weights"]
        local_path = os.path.join(project_root(), "models", weights)
        if os.path.exists(local_path):
            weights = local_path
        self.model = YOLO(weights)
        self.tracker = cfg["tracker"]["tracker"]
        self.persist = bool(cfg["tracker"]["persist"])

    def track(self, frame):
        """返回当前帧目标列表：[{tid, cls_id, cls_name, conf, bbox, center}]。"""
        results = self.model.track(
            frame,
            conf=self.conf,
            iou=self.iou,
            classes=self.class_ids,
            tracker=self.tracker,
            persist=self.persist,
            device=self.device,
            verbose=False,
        )

        tracks = []
        if not results:
            return tracks
        boxes = results[0].boxes
        if boxes is None or boxes.id is None:
            return tracks

        for i in range(len(boxes)):
            tid = int(boxes.id[i].item())
            cls_id = int(boxes.cls[i].item())
            conf = float(boxes.conf[i].item())
            x1, y1, x2, y2 = boxes.xyxy[i].tolist()
            bbox = (int(x1), int(y1), int(x2), int(y2))
            center = (int((x1 + x2) / 2), int((y1 + y2) / 2))
            cls_name = self.class_name_map.get(cls_id, str(cls_id))
            tracks.append(
                {
                    "tid": tid,
                    "cls_id": cls_id,
                    "cls_name": cls_name,
                    "conf": conf,
                    "bbox": bbox,
                    "center": center,
                }
            )
        return tracks
