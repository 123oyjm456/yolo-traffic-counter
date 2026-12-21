"""结果绘制：检测框、跟踪轨迹、检测线、实时计数面板。"""
import cv2

from .utils import line_pixels, color_for


class Drawer:
    def __init__(self, cfg: dict):
        self.line_cfg = cfg["line"]
        self.trails = {}   # tid -> 最近中心点列表

    def draw(self, frame, tracks, snapshot, width, height):
        self._draw_line(frame, width, height)
        self._update_and_draw_trails(frame, tracks)

        for t in tracks:
            x1, y1, x2, y2 = t["bbox"]
            color = color_for(t["cls_name"])
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            label = f"{t['cls_name']} #{t['tid']} {t['conf']:.2f}"
            cv2.putText(
                frame, label, (x1, max(0, y1 - 8)),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1, cv2.LINE_AA
            )

        self._draw_panel(frame, snapshot)
        return frame

    def _draw_line(self, frame, width, height):
        p1, p2 = line_pixels(self.line_cfg, width, height)
        cv2.line(frame, p1, p2, (0, 0, 255), 2)
        # 线标签置于右端下方，避免与左上计数面板、类别标签重叠
        tx = max(p2[0] - 150, p1[0] + 5)
        ty = p2[1] + 18
        cv2.putText(frame, "COUNT LINE", (tx, ty),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2, cv2.LINE_AA)

    def _update_and_draw_trails(self, frame, tracks):
        keep = 15
        alive = set()
        for t in tracks:
            tid = t["tid"]
            alive.add(tid)
            self.trails.setdefault(tid, []).append(t["center"])
            if len(self.trails[tid]) > keep:
                self.trails[tid].pop(0)
            pts = self.trails[tid]
            for i in range(1, len(pts)):
                cv2.line(frame, pts[i - 1], pts[i], color_for(t["cls_name"]), 1)
        # 清理已消失目标的轨迹，避免字典无限增长
        for tid in list(self.trails.keys()):
            if tid not in alive:
                del self.trails[tid]

    def _draw_panel(self, frame, snapshot):
        counts = snapshot["counts"]
        total = snapshot["total"]
        panel_h = 30 + 24 * (len(counts) + 1)
        overlay = frame.copy()
        cv2.rectangle(overlay, (10, 10), (230, 10 + panel_h), (30, 30, 30), -1)
        cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)

        y = 34
        cv2.putText(frame, f"TOTAL: {total}", (20, y),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2, cv2.LINE_AA)
        y += 24
        for name, cnt in counts.items():
            cv2.putText(frame, f"{name}: {cnt}", (20, y),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1, cv2.LINE_AA)
            y += 24
