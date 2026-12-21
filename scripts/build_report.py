"""基于项目内封面模板生成实验报告 docx。

封面保留模板校徽图片与版式；正文按课程报告小节组织，排版参考规范学术报告：
黑体标题、宋体小四正文、首行缩进两字符、1.5 倍行距，图表编号居中。

用法：
    python scripts/build_report.py
"""
import os
import copy
import docx
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE = os.path.join(ROOT, "templates", "cover_template.docx")
DOC = os.path.join(ROOT, "docs", "2429020056_欧阳佳敏_实验报告.docx")
SHOT = os.path.join(ROOT, "screenshots", "demo_screenshot.jpg")

# ---- 封面信息（依据本人提供信息填写）----
COVER = {
    "name": "欧阳佳敏",
    "sid": "2429020056",
    "major": "人工智能（智慧城市建设与智慧社会治理院士卓越班）",
    "klass": "智城2402",
    "teacher": "文豪",
    "date": "2026 年 12 月 21 日",
    "title": "《计算机视觉》",
}


def _set_run_font(run, cn="宋体", en="Times New Roman", size=12, bold=False):
    run.font.name = en
    run.font.size = Pt(size)
    run.font.bold = bold
    run._element.rPr.rFonts.set(qn("w:eastAsia"), cn)


def _rebuild_line(para, label, value):
    """保留首 run 的字体格式，重建为“标签 + 值”两个 run。"""
    runs = para.runs
    label_run = runs[0]
    # 删除多余 run
    for r in runs[1:]:
        r._element.getparent().remove(r._element)
    label_run.text = label
    _set_run_font(label_run, cn="宋体", en="Times New Roman", size=15, bold=False)
    value_run = para.add_run(value)
    _set_run_font(value_run, cn="宋体", en="Times New Roman", size=15, bold=False)


def _find_para(doc, key):
    for p in doc.paragraphs:
        if key in p.text:
            return p
    return None


def fill_cover(doc):
    # 标题
    title_p = _find_para(doc, "机器学习")
    if title_p is not None and title_p.runs:
        title_p.runs[0].text = COVER["title"]
        for r in title_p.runs[1:]:
            r.text = ""
    # 信息行
    _rebuild_line(_find_para(doc, "姓"), "姓　　名：", COVER["name"])
    _rebuild_line(_find_para(doc, "学"), "学　　号：", COVER["sid"])
    # 专业在模板中折成两段，合并到首段，并清空紧随其后的续行段（排除“专业班级”段）
    major_first = next(
        (p for p in doc.paragraphs
         if "专" in p.text and "业" in p.text and "班级" not in p.text),
        None,
    )
    if major_first is not None:
        _rebuild_line(major_first, "专　　业：", COVER["major"])
        el = major_first._element.getnext()
        while el is not None and el.tag == qn("w:p"):
            txt = "".join(t.text or "" for t in el.iter(qn("w:t")))
            if "班级" in txt:
                break
            for r in list(el.findall(qn("w:r"))):
                el.remove(r)
            el = el.getnext()
    _rebuild_line(_find_para(doc, "专业班级"), "专业班级：", COVER["klass"])
    _rebuild_line(_find_para(doc, "指导老师"), "指导老师：", COVER["teacher"])
    _rebuild_line(_find_para(doc, "提交日期"), "提交日期：", COVER["date"])


# ---- 正文构造辅助 ----

def add_body(doc, text, indent=True):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(4)
    if indent:
        p.paragraph_format.first_line_indent = Pt(24)  # 小四两字符
    run = p.add_run(text)
    _set_run_font(run, cn="宋体", en="Times New Roman", size=12)
    return p


def add_section(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run(text)
    _set_run_font(run, cn="黑体", en="Times New Roman", size=14, bold=True)
    return p


def add_sub(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run(text)
    _set_run_font(run, cn="宋体", en="Times New Roman", size=12, bold=True)
    return p


def add_doc_title(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(12)
    run = p.add_run(text)
    _set_run_font(run, cn="黑体", en="Times New Roman", size=16, bold=True)
    return p


def add_caption(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(8)
    run = p.add_run(text)
    _set_run_font(run, cn="宋体", en="Times New Roman", size=10.5)
    return p


def add_page_number_footer(doc):
    """在页脚居中插入页码域。"""
    footer = doc.sections[0].footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    fld1 = docx.oxml.OxmlElement("w:fldChar")
    fld1.set(qn("w:fldCharType"), "begin")
    instr = docx.oxml.OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    fld2 = docx.oxml.OxmlElement("w:fldChar")
    fld2.set(qn("w:fldCharType"), "end")
    run._element.append(fld1)
    run._element.append(instr)
    run._element.append(fld2)
    _set_run_font(run, cn="宋体", en="Times New Roman", size=10.5)


def _set_table_borders(table):
    tbl = table._tbl
    tblPr = tbl.tblPr
    borders = docx.oxml.OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = docx.oxml.OxmlElement(f"w:{edge}")
        e.set(qn("w:val"), "single")
        e.set(qn("w:sz"), "4")
        e.set(qn("w:space"), "0")
        e.set(qn("w:color"), "000000")
        borders.append(e)
    tblPr.append(borders)


def add_count_table(doc, rows):
    table = doc.add_table(rows=len(rows), cols=2)
    _set_table_borders(table)
    table.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for i, (k, v) in enumerate(rows):
        c0, c1 = table.rows[i].cells
        c0.text = ""
        c1.text = ""
        r0 = c0.paragraphs[0].add_run(k)
        r1 = c1.paragraphs[0].add_run(v)
        bold = k == "合计"
        _set_run_font(r0, cn="宋体", en="Times New Roman", size=12, bold=bold)
        _set_run_font(r1, cn="宋体", en="Times New Roman", size=12, bold=bold)
        c0.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        c1.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    return table


def main():
    doc = docx.Document(TEMPLATE)
    fill_cover(doc)

    # 封面后分页
    doc.add_page_break()

    add_doc_title(doc, "基于 YOLO 的行人/车辆多目标检测计数系统")

    # 一、实验目的
    add_section(doc, "一、实验目的")
    add_body(doc, "1、了解目标检测与多目标跟踪的基本原理，熟悉 Ultralytics YOLO 框架的模型加载、推理与跟踪接口。")
    add_body(doc, "2、在开源检测项目基础上完成功能扩展，实现视频与摄像头输入下的多目标检测、跟踪与跨线计数应用。")
    add_body(doc, "3、掌握检测结果可视化、分类别统计与结果导出的完整流程，能够独立完成一个小型计算机视觉应用。")

    # 二、实验准备
    add_section(doc, "二、实验准备")
    add_sub(doc, "（1）实验素材与数据")
    add_body(doc, "实验样例为一段城市街景车流视频，共 498 帧、时长 16.6 秒，分辨率 1226×370，帧率 30fps，画面中包含汽车、行人、自行车、公交车、卡车等 COCO 数据集常见类别。系统不使用训练环节，直接在预训练检测模型上进行推理与计数扩展。")
    add_sub(doc, "（2）实验所采用的模型与算法")
    add_body(doc, "检测采用 Ultralytics YOLO11n 轻量模型，完成单帧目标定位与类别识别；跟踪采用框架内置的 ByteTrack 多目标跟踪算法，为每个目标分配稳定的跟踪 ID。计数环节依据虚拟检测线，比较同一跟踪目标前后帧中心位置是否穿越检测线，结合跟踪 ID 去重后按类别分别累计。")
    add_sub(doc, "（3）运行环境与评估方式")
    add_body(doc, "运行环境为笔记本电脑，GPU 为 NVIDIA GeForce RTX 4060 Laptop（8GB 显存），操作系统 Windows；Python 3.10.22，PyTorch 2.14.1+cu126（CUDA 12.6），Ultralytics 8.4.239，OpenCV 5.1.0，NumPy 2.2.6，Pillow，界面使用 Python 自带 Tkinter。")
    add_body(doc, "结果评估以跨线计数是否按跟踪 ID 去重、类别统计是否正确、检测框与轨迹等可视化是否清晰、结果视频与计数明细 CSV 是否完整导出为主要依据。")

    # 三、实验内容
    add_section(doc, "三、实验内容")
    add_sub(doc, "（1）项目结构与环境搭建")
    add_body(doc, "在 E 盘建立独立项目目录，源码按功能模块分层组织：detector 负责检测与跟踪封装，counter 负责跨线计数、去重与分类统计，drawer 负责检测框、轨迹、检测线与计数面板绘制，pipeline 为主流程，gui 为图形界面；apps 目录提供视频、摄像头与 GUI 三个启动入口，scripts 目录提供权重下载、离线批处理、报告生成与远端同步脚本。环境复用 conda 的 torch 环境，检测到 CUDA 可用后使用 GPU 推理；模型权重 yolo11n.pt 存放于 models 目录，不纳入版本管理。")
    add_sub(doc, "（2）检测与跟踪模块")
    add_body(doc, "调用 YOLO 模型的 track 接口，传入置信度阈值、NMS IoU 阈值、关注类别与跟踪器配置，逐帧得到检测框、类别、置信度与跟踪 ID，并计算每个目标的中心点坐标，供计数与可视化使用。")
    add_sub(doc, "（3）跨线计数模块")
    add_body(doc, "配置一条横向虚拟检测线（归一化坐标，运行时按帧宽高换算为像素），支持单向与双向计数。对每个跟踪目标，比较其当前帧与上一帧中心在线条上下的位置关系判断穿越方向；已计数的跟踪 ID 记入集合避免重复统计，计数结果按类别字典分别累加，并记录帧号、跟踪 ID、类别、方向与中心坐标，便于导出核对。")
    add_sub(doc, "（4）可视化与结果导出")
    add_body(doc, "画面中绘制检测框、类别与置信度标签、跟踪编号、短时跟踪轨迹、红色检测线与左上角计数面板；面板实时显示分类别数量与总数。处理完成后导出标注后的结果视频与计数明细 CSV（UTF-8 带 BOM，便于表格软件打开）。")
    add_sub(doc, "（5）双输入适配与图形界面")
    add_body(doc, "主流程同时支持本地视频文件与摄像头实时采集；Tkinter 界面可选择输入源、启动与停止，画面与计数结果在界面中实时刷新。")
    add_sub(doc, "（6）运行结果")
    add_body(doc, "对街景样例视频逐帧处理，检测框、跟踪 ID、轨迹、检测线与计数面板显示正常，计数面板随穿越检测线的目标实时更新。全片累计计数 16 个，其中汽车 15 个、卡车 1 个，计数明细共记录 16 条。分类别计数结果如表 1 所示，检测计数画面如图 1 所示。")

    add_count_table(doc, [
        ("类别", "数量（个）"),
        ("行人", "0"),
        ("自行车", "0"),
        ("汽车", "15"),
        ("摩托车", "0"),
        ("公交车", "0"),
        ("卡车", "1"),
        ("合计", "16"),
    ])
    add_caption(doc, "表 1 街景样例视频分类别计数结果")

    if os.path.exists(SHOT):
        doc.add_picture(SHOT, width=Cm(14))
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_caption(doc, "图 1 街景车流检测计数结果画面")

    # 四、实验心得
    add_section(doc, "四、实验心得")
    add_body(doc, "通过本次实验，我梳理了从目标检测、多目标跟踪到跨线计数的完整链路，理解了跟踪 ID 在去重计数中的作用：单帧检测无法判断目标是否运动、是否穿越检测线，结合稳定的跟踪 ID 后才能比较前后帧位置并避免重复统计。")
    add_body(doc, "实验中遇到的主要困难有：一是模型权重最初从 GitHub 直连下载超时，后改用国内镜像下载解决；二是环境中缺少 PyYAML、lap、Pillow 等依赖，按提示逐一补齐；三是远处与较小目标存在漏检，通过适当调低置信度阈值、调整检测线位置与计数方向加以改善。总体上完成了检测、跟踪、计数、可视化与导出的完整流程，达到了实验预期。")

    # 参考文献
    add_section(doc, "参考文献")
    refs = [
        "[1] Ultralytics. Ultralytics YOLO 开源仓库与使用文档[EB/OL]. https://github.com/ultralytics/ultralytics.",
        "[2] Redmon J, Farhadi A. YOLOv3: An Incremental Improvement[J]. arXiv preprint arXiv:1804.02767, 2018.",
        "[3] Zhang Y, Sun P, Jiang Y, et al. ByteTrack: Multi-Object Tracking by Associating Every Detection Box[J]. arXiv preprint arXiv:2110.06864, 2021.",
    ]
    for r in refs:
        p = doc.add_paragraph()
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.first_line_indent = Pt(0)
        run = p.add_run(r)
        _set_run_font(run, cn="宋体", en="Times New Roman", size=12)

    # 附录
    add_section(doc, "附录：运行方式")
    add_body(doc, "安装依赖：pip install -r requirements.txt", indent=False)
    add_body(doc, "下载权重：python scripts/fetch_model.py", indent=False)
    add_body(doc, "处理本地视频：python apps/run_video.py --video data/videos/street_traffic.mp4", indent=False)
    add_body(doc, "摄像头采集：python apps/run_camera.py --camera 0", indent=False)
    add_body(doc, "图形界面：python apps/app_gui.py", indent=False)
    add_body(doc, "离线批处理：python scripts/run_offline.py --video data/videos/street_traffic.mp4", indent=False)

    add_page_number_footer(doc)
    os.makedirs(os.path.dirname(DOC), exist_ok=True)
    doc.save(DOC)
    print("报告已生成:", DOC)


if __name__ == "__main__":
    main()
