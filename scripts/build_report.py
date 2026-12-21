"""基于项目内封面模板生成实验报告 docx。

封面严格保留模板原始版式、校徽图片与下划线横线，仅替换值文字；
正文按课程报告小节组织，排版参考规范学术报告：
黑体标题、宋体小四正文、首行缩进两字符、1.5 倍行距，图表编号居中。

用法：
    python scripts/build_report.py
"""
import os
import docx
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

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


def _find_para(doc, key):
    for p in doc.paragraphs:
        if key in p.text:
            return p
    return None


def _set_value_keep_underline(para, value):
    """保留标签 run、占位空格 run 及其下划线，仅把首个非空白值 run 替换为新值。"""
    runs = para.runs[1:]
    if not runs:
        return
    for r in runs:
        if r.text.strip():
            r.text = (" " + value) if r.text.startswith(" ") else value
            return
    runs[0].text = value


def _clear_value_keep_spaces(para):
    """清空首个非空白值 run 的文字，但保留占位空格 run 与下划线横线。"""
    for r in para.runs:
        if r.text.strip():
            r.text = " "
            return


def fill_cover(doc):
    # 标题（保留原楷体加粗居中格式，仅替换文字）
    title_p = _find_para(doc, "机器学习")
    if title_p is not None and title_p.runs:
        title_p.runs[0].text = COVER["title"]
        for r in title_p.runs[1:]:
            r.text = ""

    _set_value_keep_underline(_find_para(doc, "姓"), COVER["name"])
    _set_value_keep_underline(_find_para(doc, "学"), COVER["sid"])

    # 专业在模板中折成两段：首段写完整专业名，续行清空文字但保留下划线横线
    major_first = next(
        (p for p in doc.paragraphs
         if "专" in p.text and "业" in p.text and "班级" not in p.text),
        None,
    )
    if major_first is not None:
        _set_value_keep_underline(major_first, COVER["major"])
        el = major_first._element.getnext()
        while el is not None and el.tag == qn("w:p"):
            txt = "".join(t.text or "" for t in el.iter(qn("w:t")))
            if "班级" in txt:
                break
            from docx.text.paragraph import Paragraph
            _clear_value_keep_spaces(Paragraph(el, doc))
            el = el.getnext()

    _set_value_keep_underline(_find_para(doc, "专业班级"), COVER["klass"])
    _set_value_keep_underline(_find_para(doc, "指导老师"), COVER["teacher"])

    # 日期段原值分散在多个 run（2026 / 6 / 21），仅把月份“6”改为“12”，其余保留
    date_p = _find_para(doc, "提交日期")
    if date_p is not None:
        for r in date_p.runs:
            if r.text.strip() == "6":
                r.text = "12"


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
    footer = doc.sections[0].footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    fld1 = OxmlElement("w:fldChar")
    fld1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    fld2 = OxmlElement("w:fldChar")
    fld2.set(qn("w:fldCharType"), "end")
    run._element.append(fld1)
    run._element.append(instr)
    run._element.append(fld2)
    _set_run_font(run, cn="宋体", en="Times New Roman", size=10.5)


def _set_table_borders(table):
    tblPr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{edge}")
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
    add_body(doc, "4、熟悉开源计算机视觉项目的二次开发流程，完成模块分层、配置管理、依赖与文档整理、演示产物归档以及版本管理等工程化工作。")

    # 二、实验准备
    add_section(doc, "二、实验准备")
    add_sub(doc, "（1）实验素材与数据")
    add_body(doc, "实验样例从公开城市交通样例中选取，为一段城市街景车流视频，共 498 帧、时长 16.6 秒，分辨率 1226×370，帧率 30fps，画面中包含汽车、行人、自行车、公交车、卡车等 COCO 数据集常见类别，覆盖本项目关注的机动车、非机动车与行人。系统不使用模型训练环节，直接在预训练检测模型上进行推理与计数功能扩展。")

    add_sub(doc, "（2）实验所采用的模型与算法")
    add_body(doc, "检测模型采用 Ultralytics YOLO11n。YOLO 属于单阶段检测器，将输入图像划分为网格，每个网格直接预测若干边界框及其类别置信度，一次前向推理即可输出全部检测结果，相比两阶段检测在速度上更有优势，适合视频实时处理。YOLO11n 为 nano 轻量规格，模型参数与体积较小，在笔记本 GPU 上推理速度较快，便于演示与调试。")
    add_body(doc, "每个检测框附带置信度分数，低于设定阈值的框被过滤；再通过非极大值抑制（NMS）按框间交并比（IoU）剔除同一目标的重复框，保留得分最高的检测结果。跟踪环节采用框架内置的 ByteTrack 多目标跟踪算法，在逐帧检测结果基础上进行跨帧数据关联，为持续出现的目标分配稳定的跟踪编号（track ID），并对置信度较低的检测框也保留参与关联，以减少目标短暂遮挡或模糊后出现的编号切换。")
    add_body(doc, "跨线计数在跟踪结果之上完成：维护每个跟踪目标上一帧的中心点坐标，比较其当前帧与上一帧中心点相对于检测线的上下位置，判断是否穿越检测线以及穿越方向；已经计数过的跟踪编号记入去重集合，避免同一目标被重复统计。")

    add_sub(doc, "（3）运行环境与评估方式")
    add_body(doc, "运行环境为笔记本电脑，GPU 为 NVIDIA GeForce RTX 4060 Laptop（8GB 显存），操作系统 Windows；Python 3.10.22，PyTorch 2.14.1+cu126（CUDA 12.6），Ultralytics 8.4.239，OpenCV 5.1.0，NumPy 2.2.6，Pillow，跟踪关联依赖 lap，界面使用 Python 自带 Tkinter，权重下载使用 requests。")
    add_body(doc, "结果评估以跨线计数是否按跟踪 ID 去重、类别统计是否正确、检测框与轨迹等可视化是否清晰、结果视频与计数明细 CSV 是否完整导出为主要依据。")

    # 三、实验内容
    add_section(doc, "三、实验内容")
    add_sub(doc, "（1）项目结构与环境搭建")
    add_body(doc, "在 E 盘建立独立项目目录，源码按功能模块分层组织：src/utils.py 负责配置加载、归一化坐标换算、类别配色与中英文类别名映射；src/detector.py 负责模型加载与 YOLO 检测、ByteTrack 跟踪封装；src/counter.py 负责跨线判断、跟踪 ID 去重、分类统计与计数记录；src/drawer.py 负责检测框、跟踪轨迹、检测线与计数面板绘制；src/pipeline.py 串联读取、检测跟踪、计数、绘制与结果导出流程；src/gui.py 提供 Tkinter 图形交互界面。apps 目录提供本地视频、摄像头与图形界面三个启动入口，scripts 目录提供权重下载、离线批处理、报告生成与远端同步脚本。")
    add_body(doc, "模型路径、置信度阈值、NMS IoU 阈值、跟踪器、检测线坐标、计数方向、关注类别与输出开关等参数统一抽取到 configs/config.yaml，代码中不写死参数，便于复现与调整。环境复用 conda 的 torch 环境，检测到 CUDA 可用后使用 GPU 推理；模型权重 yolo11n.pt 存放于 models 目录，不纳入版本管理。")

    add_sub(doc, "（2）检测与跟踪模块")
    add_body(doc, "逐帧调用模型的 track 接口，传入置信度阈值、NMS IoU 阈值、关注类别与跟踪器配置；从返回结果中提取跟踪编号（track ID）、类别编号、置信度、检测框坐标（xyxy）与中心点坐标，并按配置限定的 COCO 类别过滤，组装为统一的目标字典供后续计数与绘制使用。类别编号通过配置映射为类别名，界面与 CSV 中可对照查看。检测设备优先使用 CUDA，当环境不可用 GPU 时自动回退到 CPU 推理，保证流程在无 GPU 机器上也能运行。")

    add_sub(doc, "（3）跨线计数模块")
    add_body(doc, "检测线以归一化坐标配置，运行时按当前帧宽高换算为像素坐标；支持单向（从上向下或从下向上）与双向计数。对每个跟踪目标，模块维护其上一帧中心点坐标，比较前后帧中心点在检测线上下的位置变化判定穿越方向：中心点由线上方移到下方记为向下穿越，由下方移到上方记为向上穿越。已计数编号进入去重集合，同一跟踪编号只统计一次；计数结果按类别字典分别累加，并记录帧号、跟踪编号、类别、方向与中心点坐标，供导出核对。")

    add_sub(doc, "（4）可视化与结果导出")
    add_body(doc, "画面中绘制检测框、类别与置信度标签、跟踪编号、短时跟踪轨迹、红色检测线与左上角计数面板；不同类别使用固定配色，轨迹保留最近若干帧中心点并随目标消失及时清理，避免字典无限增长。面板实时显示分类别数量与总数。处理完成后导出标注结果视频与计数明细 CSV，CSV 采用带 BOM 的 UTF-8 编码，便于表格软件直接打开。")

    add_sub(doc, "（5）双输入适配与图形界面")
    add_body(doc, "主流程同时支持本地视频文件与摄像头实时采集，视频路径与摄像头索引作为输入源传入同一套主流程。Tkinter 界面提供选择视频、输入摄像头索引、启动与停止按钮，以及状态提示、画面显示区与计数结果区；视频处理在后台线程运行，通过界面线程定时刷新画面与计数文本，避免阻塞界面。")

    add_sub(doc, "（6）工程化整理与版本管理")
    add_body(doc, "为保证项目可复现、可交接，对代码与产物进行了工程化整理：依赖清单 requirements.txt 列明本机已实测的主要依赖及版本；README.md 说明项目简介、功能特性、技术栈、目录结构、环境准备、运行方式、配置说明与样例结果。")
    add_body(doc, "目录按源码、启动入口、脚本、配置、素材、演示产物、报告与封面模板分别归档；结果视频、演示截图与计数明细分别存入 docs/ 与 screenshots/，模型权重与运行中间产物通过 .gitignore 排除，不纳入版本库。项目使用 Git 进行版本管理，本地提交后推送到 GitHub 远端仓库，保留可追溯的项目历史。")

    add_sub(doc, "（7）运行结果与分析")
    add_body(doc, "对街景样例视频逐帧处理，全片 498 帧，平均每帧约检出 6.5 个目标，峰值约 12 个。从类别出现次数看，汽车出现次数最多，其次为卡车、公交车、行人，自行车与摩托车较少；跟踪过程中同一目标在相邻帧之间保持同一编号，为跨线去重提供了依据。")
    add_body(doc, "跨线计数累计 16 个，其中汽车 15 个、卡车 1 个，计数明细共 16 条，记录了每条记录对应的帧号、编号、类别、方向与中心坐标，分类别计数结果如表 1 所示，检测计数画面如图 1 所示。")
    add_body(doc, "调试过程中，最初置信度阈值偏高时远处与较小目标存在漏检，适当调低置信度阈值后检出数量有所增加；检测线位置与计数方向经过调整，最终采用双向计数、检测线置于画面中部。从结果看，近处、轮廓清晰的车辆检测框与跟踪编号稳定；远处小目标、部分遮挡目标仍可能漏检或出现编号切换，这与轻量模型的表达能力以及街景中的遮挡条件有关。后续可通过更换更大规格模型、补充跟踪丢失处理与检测线区域约束进一步提升计数稳定性。")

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
    add_body(doc, "通过本次实验，我梳理了从目标检测、多目标跟踪到跨线计数的完整链路，理解了跟踪 ID 在去重计数中的作用：单帧检测无法判断目标是否运动、是否穿越检测线，结合稳定的跟踪 ID 后才能比较前后帧位置并避免重复统计。同时，按模块分层组织代码、把参数抽到配置文件、整理依赖与使用文档并归档演示产物，也让我体会到工程化整理对项目可复现与可交接的重要性。")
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
