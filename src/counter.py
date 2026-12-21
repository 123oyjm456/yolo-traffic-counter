"""跨线计数：基于跟踪 ID 去重，分类别统计穿越检测线的目标。"""
from .utils import line_pixels


class Counter:
    def __init__(self, cfg: dict):
        self.line_cfg = cfg["line"]
        self.direction = self.line_cfg.get("direction", "down")
        self.class_names = list(cfg["classes"].values())

        self.counts = {name: 0 for name in self.class_names}
        self.total = 0
        self.counted_ids = set()        # 已计数的跟踪 ID，防止重复统计
        self.prev_center = {}           # tid -> 上一帧中心坐标
        self.records = []               # 导出用的计数记录
        self.frame_idx = 0

    def _line_y_at_x(self, p1, p2, x):
        """水平线：返回检测线在横坐标 x 处的 y 值。"""
        (x1, y1), (x2, y2) = p1, p2
        if abs(x2 - x1) < 1e-6:
            return y1
        return y1 + (y2 - y1) * (x - x1) / (x2 - x1)

    def update(self, tracks, width: int, height: int):
        """根据当前帧跟踪结果更新计数。"""
        p1, p2 = line_pixels(self.line_cfg, width, height)
        self.frame_idx += 1

        for t in tracks:
            tid = t["tid"]
            cls_name = t["cls_name"]
            cx, cy = t["center"]
            ly = self._line_y_at_x(p1, p2, cx)

            prev = self.prev_center.get(tid)
            if prev is not None:
                _, py = prev
                crossed_down = py < ly and cy >= ly
                crossed_up = py >= ly and cy < ly

                hit = False
                move = ""
                if self.direction == "down" and crossed_down:
                    hit, move = True, "down"
                elif self.direction == "up" and crossed_up:
                    hit, move = True, "up"
                elif self.direction == "both" and (crossed_down or crossed_up):
                    hit, move = True, "down" if crossed_down else "up"

                if hit and tid not in self.counted_ids:
                    self.counted_ids.add(tid)
                    self.counts[cls_name] = self.counts.get(cls_name, 0) + 1
                    self.total += 1
                    self.records.append(
                        {
                            "frame": self.frame_idx,
                            "track_id": tid,
                            "class": cls_name,
                            "direction": move,
                            "center_x": cx,
                            "center_y": cy,
                        }
                    )

            self.prev_center[tid] = (cx, cy)

    def snapshot(self) -> dict:
        """返回当前计数量快照，供界面/绘制使用。"""
        return {"counts": dict(self.counts), "total": self.total}
