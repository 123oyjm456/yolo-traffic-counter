"""通用工具：配置加载、坐标换算、类别配色。"""
import os
import yaml


def load_config(config_path: str) -> dict:
    """读取 YAML 配置文件。"""
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def project_root() -> str:
    """返回项目根目录（src 的上一级）。"""
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def line_pixels(cfg_line: dict, width: int, height: int):
    """把归一化检测线坐标换算成像素坐标 (p1, p2)。"""
    p1 = cfg_line["p1"]
    p2 = cfg_line["p2"]
    px1 = int(round(p1[0] * width))
    py1 = int(round(p1[1] * height))
    px2 = int(round(p2[0] * width))
    py2 = int(round(p2[1] * height))
    return (px1, py1), (px2, py2)


# 不同类别对应的绘制颜色（BGR）
CLASS_COLORS = {
    "person": (255, 180, 70),
    "bicycle": (70, 180, 255),
    "car": (70, 90, 255),
    "motorcycle": (180, 70, 255),
    "bus": (70, 255, 180),
    "truck": (255, 70, 90),
}

# 英文 COCO 类别名 -> 中文名（界面展示用，CSV 记录仍保留英文类别名）
CLASS_CN = {
    "person": "行人",
    "bicycle": "自行车",
    "car": "汽车",
    "motorcycle": "摩托车",
    "bus": "公交车",
    "truck": "卡车",
}


def color_for(class_name: str):
    return CLASS_COLORS.get(class_name, (200, 200, 200))


def cn_name(class_name: str) -> str:
    """返回类别中文名，未收录时原样返回。"""
    return CLASS_CN.get(class_name, class_name)
