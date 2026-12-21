"""基于第一次实验模板生成本次实验报告，保持封面表格与章节格式对齐。

用法：
    python scripts/build_report.py
"""
import os
import copy
import docx
from docx.oxml.ns import qn

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOC = os.path.join(ROOT, "docs", "2429020056_欧阳佳敏_实验报告.docx")

BLANK = "＿＿＿＿"


def _strip_numpr(p_elem):
    """移除段落的自动编号，改为手写编号。"""
    for numpr in p_elem.findall(".//" + qn("w:numPr")):
        numpr.getparent().remove(numpr)


def _set_run_text(run, text, bold, size=12):
    run.text = text
    run.font.bold = bold
    run.font.size = docx.shared.Pt(size)
    run.font.name = "宋体"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")


def fill_cell(cell, blocks):
    """blocks: [(text, kind)]，kind: heading/sub/body。"""
    # 以现有第一段为标题模板、第二段为正文模板
    heading_tpl = cell.paragraphs[0]._p
    body_tpl = cell.paragraphs[1]._p if len(cell.paragraphs) > 1 else heading_tpl

    # 删除原有全部段落
    for p in list(cell.paragraphs):
        p._p.getparent().remove(p._p)

    for text, kind in blocks:
        tpl = heading_tpl if kind == "heading" else body_tpl
        new_p = copy.deepcopy(tpl)
        _strip_numpr(new_p)
        # 清空 run
        for r in new_p.findall(qn("w:r")):
            new_p.remove(r)
        cell._tc.append(new_p)
        para = cell.paragraphs[-1]
        run = para.add_run()
        bold = kind == "heading"
        _set_run_text(run, text, bold)


def set_simple(cell, text):
    for p in list(cell.paragraphs):
        p._p.getparent().remove(p._p)
    new_p = copy.deepcopy(body_tpl_holder[0])
    for r in new_p.findall(qn("w:r")):
        new_p.remove(r)
    cell._tc.append(new_p)
    para = cell.paragraphs[-1]
    run = para.add_run()
    _set_run_text(run, text, False)


body_tpl_holder = []


def main():
    d = docx.Document(DOC)
    t0, t1 = d.tables[0], d.tables[1]

    # 记录正文模板段落供简单字段复用
    body_tpl_holder.append(copy.deepcopy(t1.rows[4].cells[0].paragraphs[1]._p))

    # 封面表（不确定项留占位，由学生补填）
    set_simple(t0.rows[0].cells[1], BLANK)            # 课程编号
    set_simple(t0.rows[0].cells[3], "计算机视觉")      # 课程名称
    set_simple(t0.rows[1].cells[1], " ")              # 实验学分
    set_simple(t0.rows[1].cells[3], BLANK)            # 任课教师
    # 学号、班级、姓名、联系方式沿用模板

    # 实验信息表
    fill_cell(t1.rows[0].cells[0], [("实验：基于 YOLO 的行人/车辆多目标检测计数系统", "heading")])
    set_simple(t1.rows[1].cells[1], BLANK)            # 实验编号
    set_simple(t1.rows[1].cells[3], "基于 YOLO 的行人/车辆多目标检测计数系统")
    set_simple(t1.rows[2].cells[1], BLANK)            # 指导教师
    set_simple(t1.rows[2].cells[3], "2026.12.21")
    set_simple(t1.rows[3].cells[1], "未分组")
    set_simple(t1.rows[3].cells[3], "无分组")

    # 实验目的和要求
    fill_cell(t1.rows[4].cells[0], [
        ("实验目的和要求", "heading"),
        ("1、了解目标检测与多目标跟踪的基本原理，熟悉 Ultralytics YOLO 框架的模型加载、推理与跟踪接口。", "body"),
        ("2、在开源检测项目基础上完成功能扩展，实现视频与摄像头输入下的多目标检测、跟踪与跨线计数。", "body"),
        ("3、掌握检测结果可视化、分类别统计与结果导出的完整流程，能够独立完成一个小型计算机视觉应用。", "body"),
        ("注意事项：", "body"),
        ("1、实验过程中不随意改动系统与依赖环境的关键配置，模型权重与输出文件统一存放于项目目录。", "body"),
        ("2、按要求完成源码、演示视频与实验文档的提交。", "body"),
    ])

    # 实验设备、软件
    fill_cell(t1.rows[5].cells[0], [
        ("实验设备、软件", "heading"),
        ("笔记本电脑（NVIDIA GeForce RTX 4060 Laptop GPU，8GB 显存）、Windows 10 操作系统。", "body"),
        ("Python 3.10、PyTorch 2.14.1+cu126、Ultralytics 8.4.239、OpenCV 5.1.0、NumPy 2.2.6、Tkinter。", "body"),
    ])

    # 实验内容（步骤、计划、方案）
    fill_cell(t1.rows[6].cells[0], [
        ("实验内容（步骤、计划、方案）", "heading"),
        ("1、调研并选定开源目标检测项目 Ultralytics YOLO，阅读官方文档，了解模型加载、推理与多目标跟踪接口。", "body"),
        ("2、配置 Python 环境，安装 ultralytics、opencv、pyyaml、python-docx 等依赖，下载 YOLO11n 权重到 models 目录。", "body"),
        ("3、实现检测与跟踪模块：调用 model.track() 完成检测与 ByteTrack 跟踪，输出类别、置信度、检测框与跟踪 ID。", "body"),
        ("4、实现跨线计数模块：配置虚拟检测线，依据跟踪 ID 判断目标穿越方向，跨线后计数并去重，按类别分别统计。", "body"),
        ("5、实现可视化与导出：绘制检测框、标签、轨迹、检测线与计数面板，导出标注结果视频与计数明细 CSV。", "body"),
        ("6、实现双输入适配与图形界面：支持本地视频与摄像头，提供 Tkinter 界面选择输入源、启动暂停并实时查看计数。", "body"),
        ("7、在测试视频上运行调试，核对计数结果与导出数据，整理源码、演示素材与文档。", "body"),
    ])

    # 实验原始记录、结果分析
    fill_cell(t1.rows[7].cells[0], [
        ("实验原始记录、结果分析（可以附页）", "heading"),
        ("（一）实验原始记录", "sub"),
        ("本次实验在 E 盘建立独立项目目录，源码按 detector、counter、drawer、pipeline、gui 等模块分层组织。环境复用 conda 的 torch 环境，Python 3.10.22，检测到 CUDA 可用，GPU 为 RTX 4060 Laptop。模型权重 yolo11n.pt 因 GitHub 直连超时，改从国内镜像 hf-mirror 下载至 models 目录。", "body"),
        ("运行离线批处理脚本对测试视频逐帧处理，调用 YOLO 检测并接入 ByteTrack 跟踪，跟踪 ID 稳定分配；计数模块依据检测线判断穿越方向，对已计数 ID 去重并按类别累计；结果视频绘制检测框、ID 标签、跟踪轨迹、红色检测线与左上角计数面板，并导出 count_result.csv。", "body"),
        ("测试视频为俯视广场人群画面，共 62 帧、分辨率 640×360、帧率 30fps；调优后置信度阈值设为 0.25，计数方向设为双向，检测线置于画面中部。", "body"),
        ("（二）实验结果分析", "sub"),
        ("检测效果：YOLO11n 能够在俯视画面中检出多数行人，conf 为 0.25 时平均每帧约检出 17.8 个目标，检测框与类别、置信度标签显示正常；俯视角度目标较小，适当降低置信度阈值后召回有所提升。", "body"),
        ("跟踪效果：ByteTrack 为每个目标分配稳定 ID，同一目标在相邻帧之间保持同一编号，为跨线去重提供了依据。", "body"),
        ("计数效果：跨线计数按跟踪 ID 去重，避免同一目标反复穿越检测线被重复统计；双向计数同时统计向上与向下穿越的目标，CSV 记录包含帧号、跟踪 ID、类别、方向与中心坐标。", "body"),
        ("可视化与导出：计数面板实时显示分类别数量与总数，轨迹与检测线清晰可辨；结果视频与 CSV 均正常生成，结构化记录便于后续核对与统计。", "body"),
        ("遇到的困难：一是 GitHub 权重直连超时，最初模型无法加载，后改用国内镜像下载解决；二是环境中缺少 pyyaml、lap、python-docx 等依赖，按提示逐一补装；三是俯视小目标漏检偏多，通过调低置信度阈值、调整检测线位置与计数方向加以改善。总体上完成了检测、跟踪、计数、可视化与导出的完整流程，达到实验预期。", "body"),
    ])

    # 实验思考题及其解答
    fill_cell(t1.rows[8].cells[0], [
        ("实验思考题及其解答", "heading"),
        ("思考题", "body"),
        ("1、为什么跨线计数需要结合多目标跟踪，而不能只按单帧检测结果计数？", "body"),
        ("答：单帧检测无法判断目标是否运动、是否穿越检测线，也无法区分前后帧是否为同一目标；结合跟踪获得稳定 ID 后，才能比较同一目标前后帧中心位置是否跨线，并对已计数 ID 去重，避免重复统计。", "body"),
        ("2、YOLO 中置信度阈值调高或调低分别有什么影响？", "body"),
        ("答：置信度阈值调高时误检减少，但小目标、遮挡目标更容易漏检；调低阈值可以提升召回、检出更多目标，但可能引入误检，需要在漏检与误检之间根据场景权衡。", "body"),
        ("3、本系统如何区分不同类别目标并分别统计？", "body"),
        ("答：检测模型输出每个目标的 COCO 类别 id，计数模块将其映射为类别名称，维护各品类别计数字典，目标跨线时仅在对应类别上累加，从而实现分类别统计与总数汇总。", "body"),
    ])

    d.save(DOC)
    print("报告已生成:", DOC)


if __name__ == "__main__":
    main()
