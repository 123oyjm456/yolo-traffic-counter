# 基于 YOLO 的行人/车辆多目标检测计数系统

## 一、项目简介

本项目在开源目标检测框架 [Ultralytics YOLO](https://github.com/ultralytics/ultralytics) 基础上进行功能扩展，实现了一个面向视频与摄像头的多目标检测与跨线计数系统。系统使用 YOLO11n 完成目标检测，结合 ByteTrack 多目标跟踪，通过虚拟检测线对穿越画面的行人、车辆等目标进行去重计数，并按类别分别统计，最终输出带标注的结果视频与计数统计 CSV。

参考开源项目：Ultralytics YOLO（https://github.com/ultralytics/ultralytics ）

## 二、功能特性

- 多类别目标检测：支持行人（person）、自行车（bicycle）、汽车（car）、摩托车（motorcycle）、公交车（bus）、卡车（truck）等 COCO 类别
- 多目标跟踪：基于 ByteTrack，为每个目标分配稳定的跟踪 ID
- 跨线计数：可配置虚拟检测线与计数方向（单向 / 双向），依据跟踪 ID 去重，避免同一目标重复统计
- 分类别统计：按类别分别计数并汇总总数
- 结果可视化：绘制检测框、类别与置信度标签、跟踪轨迹、检测线与实时计数面板
- 双输入支持：本地视频文件与摄像头实时采集
- 结果导出：保存标注后的结果视频与计数明细 CSV
- 图形界面：提供 Tkinter 轻量界面，可选源、启动/暂停、实时查看计数与画面

## 三、技术栈

- Python 3.10
- Ultralytics 8.4.239（YOLO11n）
- PyTorch 2.14.1+cu126（CUDA 12.6，GPU 加速）
- OpenCV 5.1.0
- NumPy 2.2.6
- Pillow（GUI 画面渲染）
- Tkinter（GUI，Python 自带）
- PyYAML

## 四、目录结构

```
cv-yolo-traffic-counter/
├── README.md
├── requirements.txt
├── configs/
│   └── config.yaml            # 模型、跟踪、检测线、类别、输出配置
├── src/
│   ├── utils.py                # 配置加载、坐标换算、配色
│   ├── detector.py             # YOLO 检测 + ByteTrack 跟踪封装
│   ├── counter.py              # 跨线计数、去重、分类统计、记录导出
│   ├── drawer.py               # 检测框、轨迹、检测线、计数面板绘制
│   ├── pipeline.py             # 主流程：读取 -> 检测跟踪 -> 计数 -> 导出
│   └── gui.py                  # Tkinter 界面
├── apps/
│   ├── run_video.py            # 命令行：本地视频
│   ├── run_camera.py           # 命令行：摄像头
│   └── app_gui.py              # GUI 启动入口
├── scripts/
│   ├── fetch_model.py          # 从镜像下载权重到 models/
│   ├── run_offline.py          # 离线批处理并输出统计
│   ├── build_report.py         # 生成实验报告 docx
│   └── push_via_api.py         # 通过 GitHub Contents API 同步远端
├── data/
│   ├── videos/                 # 输入素材（街景车流样例）
│   └── output/                 # 结果视频与 CSV（不入库）
├── models/                     # 权重文件（不入库）
├── templates/                  # 报告封面模板底稿
├── screenshots/                # 演示截图
└── docs/                       # 实验报告与演示样例
```

## 五、环境准备

1. 建议使用已配置好的 conda 环境（Python 3.10，已安装 CUDA 版 PyTorch 与 ultralytics）。
2. 安装依赖：

```
pip install -r requirements.txt
```

3. 下载模型权重（GitHub 直连受限时，脚本从国内镜像下载）：

```
python scripts/fetch_model.py
```

权重文件为 `models/yolo11n.pt`。

## 六、运行方式

### 1. 处理本地视频

```
python apps/run_video.py --video data/videos/street_traffic.mp4
```

### 2. 摄像头实时采集

```
python apps/run_camera.py --camera 0
```

### 3. 图形界面

```
python apps/app_gui.py
```

在界面中选择视频或摄像头，点击“启动”，计数面板与画面实时更新。

### 4. 离线批处理（不弹窗，输出统计）

```
python scripts/run_offline.py --video data/videos/street_traffic.mp4
```

## 七、配置说明

`configs/config.yaml` 中可调整：

- `model.conf`：置信度阈值
- `line.p1 / p2`：检测线归一化坐标
- `line.direction`：计数方向（down / up / both）
- `classes`：需要统计的 COCO 类别
- `output`：是否保存视频与 CSV

## 八、演示截图与样例结果

演示截图：

![演示截图](screenshots/demo_screenshot.jpg)

样例素材为一段城市街景车流视频（498 帧、16.6 秒、1226×370、30fps），画面中含汽车、行人、自行车、公交车、卡车等目标。

演示结果视频：`docs/demo_result.mp4`

计数明细样例：`docs/sample_count_result.csv`

## 九、在原开源项目之上的扩展点

- 在官方检测示例基础上接入多目标跟踪与跨线计数逻辑
- 实现基于跟踪 ID 的跨线去重与分类别统计
- 增加检测线、跟踪轨迹与实时计数面板等可视化
- 提供视频/摄像头双输入与图形界面
- 导出结构化计数明细 CSV

## 十、作者

学号：2429020056　姓名：欧阳佳敏
