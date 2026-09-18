"""
table_engine.py - Clinical Table Component Engine for Medical Presentations
Constructs professional, formatted comparison and criteria tables matching the slide template palette.
"""

from pptx.util import Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

COLOR_TEAL = RGBColor(52, 119, 133)       # #347785 Template Primary Teal
COLOR_GOLD = RGBColor(240, 179, 35)      # #F0B323 Template Accent Gold
COLOR_LIGHT_MINT = RGBColor(234, 248, 246) # #EAF8F6 Template Mint Accent
COLOR_ALT_BG = RGBColor(246, 248, 251)   # #F6F8FB Light Card BG
COLOR_WHITE = RGBColor(255, 255, 255)
COLOR_TEXT_MAIN = RGBColor(34, 34, 34)
COLOR_TEXT_MUTED = RGBColor(120, 128, 140)

FONT_NAME = "微软雅黑"


def set_table_font(font_name: str):
    global FONT_NAME
    if font_name:
        FONT_NAME = font_name


def style_table_cell(cell, text: str, font_size: int = 10, is_header: bool = False, bold: bool = False, align=PP_ALIGN.LEFT, bg_color: RGBColor = None):
    if bg_color:
        cell.fill.solid()
        cell.fill.fore_color.rgb = bg_color
    cell.margin_left = Pt(6)
    cell.margin_right = Pt(6)
    cell.margin_top = Pt(4)
    cell.margin_bottom = Pt(4)

    p = cell.text_frame.paragraphs[0]
    p.text = text
    p.alignment = align
    p.font.name = FONT_NAME
    p.font.size = Pt(font_size)
    p.font.bold = bold or is_header
    p.font.color.rgb = COLOR_WHITE if is_header else COLOR_TEXT_MAIN
    try:
        from pptx.oxml import parse_xml
        for r in p.runs:
            r.font.name = FONT_NAME
            rPr = r._r.get_or_add_rPr()
            ea = rPr.find("{http://schemas.openxmlformats.org/drawingml/2006/main}ea")
            if ea is None:
                ea = parse_xml(f'<a:ea xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" typeface="{FONT_NAME}"/>')
                rPr.append(ea)
            else:
                ea.set("typeface", FONT_NAME)
    except Exception:
        pass


def add_five_r_principles_table(slide, left: int, top: int, width: int, height: int):
    """Generates 5R Principles Table for pediatric respiratory medication."""
    rows = 6
    cols = 3
    shape = slide.shapes.add_table(rows, cols, left, top, width, height)
    table = shape.table

    # Column widths
    table.columns[0].width = int(width * 0.22)
    table.columns[1].width = int(width * 0.38)
    table.columns[2].width = int(width * 0.40)

    headers = ["合理用药维度 (5R)", "临床核心评估要求", "中国指南推荐要点"]
    for j, h in enumerate(headers):
        style_table_cell(table.cell(0, j), h, font_size=11, is_header=True, align=PP_ALIGN.CENTER, bg_color=COLOR_TEAL)

    data = [
        ("合适的患者 (Right Patient)", "准确诊断哮喘，评估表型、共病及依从性风险", "区分学龄前喘息与典型哮喘；关注青春期心理与行为特点"),
        ("合适的药物 (Right Drug)", "早期规范抗炎，依病情阶梯选择ICS、二联或三联", "轻中度优先推荐抗炎缓解策略；重度控制不佳考虑闭合三联"),
        ("合适的剂量 (Right Dose)", "控制水平驱动，维持最低有效剂量，平衡疗效与安全", "CAMP证实长期规范使用低中剂量ICS不累积影响成年最终身高"),
        ("合适的给药途径 (Right Route)", "吸入疗法为首选，依据患儿吸气流速与配合度选择装置", "共悬浮pMDI对吸气流速依赖低，全肺沉积均一，适配合适储雾罐"),
        ("合适的疗程 (Right Duration)", "坚持规范全程管理，定期评估（1~3个月动态调整）", "避免因症状暂时好转过早减停药，维持肺功能正常增长轨迹")
    ]

    for i, row in enumerate(data):
        row_idx = i + 1
        bg = COLOR_LIGHT_MINT if i % 2 == 1 else COLOR_WHITE
        style_table_cell(table.cell(row_idx, 0), row[0], font_size=10, bold=True, align=PP_ALIGN.CENTER, bg_color=bg)
        style_table_cell(table.cell(row_idx, 1), row[1], font_size=9.5, bg_color=bg)
        style_table_cell(table.cell(row_idx, 2), row[2], font_size=9.5, bg_color=bg)


def add_clinical_trials_comparison_table(slide, left: int, top: int, width: int, height: int):
    """Generates 4-Study Landmark Clinical Trial Head-to-Head Comparison Table."""
    rows = 5
    cols = 5
    shape = slide.shapes.add_table(rows, cols, left, top, width, height)
    table = shape.table

    table.columns[0].width = int(width * 0.16)
    table.columns[1].width = int(width * 0.21)
    table.columns[2].width = int(width * 0.21)
    table.columns[3].width = int(width * 0.21)
    table.columns[4].width = int(width * 0.21)

    headers = ["研究名称", "研究人群与设计", "干预方案", "主要临床终点", "核心循证结论"]
    for j, h in enumerate(headers):
        style_table_cell(table.cell(0, j), h, font_size=10.5, is_header=True, align=PP_ALIGN.CENTER, bg_color=COLOR_TEAL)

    data = [
        ("START 研究 (Lancet 2003)", "≥5岁轻度持续哮喘 (n=7,241, 随访3-5年)", "低剂量布地奈德 vs 安慰剂", "首次严重发作时间、FEV1变化", "早期抗炎使急性发作风险下降44%，长期肺功能维持更优"),
        ("CAMP 研究 (NEJM 2000)", "5-12岁轻中度哮喘 (n=1,041, 随访4-6年)", "布地奈德 vs 奈多罗米 vs 安慰剂", "气道高反应性(PC20)、肺功能与身高", "持续抗炎显著改善PC20与急诊率；成年身高平均差异仅1.2cm且不累积"),
        ("CARE 研究 (Lancet 2025)", "5-15岁轻度哮喘 (n=358, 随访52周)", "布地奈德-福莫特罗(AIR) vs 沙丁胺醇", "重度哮喘发作年化发生率", "抗炎缓解(AIR)策略使儿童严重急性发作风险降低45% (RR=0.55)"),
        ("KALOS/LOGOS (JACI/Lancet 2024)", "≥12岁中重度哮喘 (闭合三联RCTs)", "布地格福(BGF) vs ICS/LABA二联", "肺功能谷值FEV1、年化发作率", "首个且唯一获批≥12岁闭合三联，显著降低发作风险26%并改善肺功能")
    ]

    for i, row in enumerate(data):
        row_idx = i + 1
        bg = COLOR_LIGHT_MINT if i % 2 == 1 else COLOR_WHITE
        style_table_cell(table.cell(row_idx, 0), row[0], font_size=9.5, bold=True, align=PP_ALIGN.CENTER, bg_color=bg)
        style_table_cell(table.cell(row_idx, 1), row[1], font_size=9, bg_color=bg)
        style_table_cell(table.cell(row_idx, 2), row[2], font_size=9, bg_color=bg)
        style_table_cell(table.cell(row_idx, 3), row[3], font_size=9, bg_color=bg)
        style_table_cell(table.cell(row_idx, 4), row[4], font_size=9, bg_color=bg)


def add_treatment_goals_table(slide, left: int, top: int, width: int, height: int):
    """Generates Guidelines Treatment Goals comparison table (GINA vs Chinese Guideline)."""
    rows = 5
    cols = 3
    shape = slide.shapes.add_table(rows, cols, left, top, width, height)
    table = shape.table

    table.columns[0].width = int(width * 0.22)
    table.columns[1].width = int(width * 0.39)
    table.columns[2].width = int(width * 0.39)

    headers = ["管理目标维度", "GINA 2026 国际指南界定", "中国儿童哮喘防治指南特色要求"]
    for j, h in enumerate(headers):
        style_table_cell(table.cell(0, j), h, font_size=11, is_header=True, align=PP_ALIGN.CENTER, bg_color=COLOR_TEAL)

    data = [
        ("当前控制目标 (Current Control)", "消除或减少日间/夜间症状；维持正常活动水平；无需或极少使用急救药物", "维持日夜无喘息咳嗽发作；维持正常体育运动能力，保障儿童同伴交往与学校融入"),
        ("未来风险降低 (Future Risk)", "预防急性发作；防止肺发育受损与固定气流受限；最小化药物不良反应", "避免不可逆气道重塑与成年期固定狭窄；杜绝全身激素滥用，降低住院与急诊风险"),
        ("儿童特有维度 (Pediatric Specific)", "评估吸入技巧与依从性；监测儿童身高增长；根据年龄推荐吸入装置", "保障患儿正常生长发育与终身高达成；维持学业连贯性；消除监护人家长焦虑"),
        ("全病程实施路径 (Action Pathway)", "基于控制水平的“评估—调整—监测”动态闭环；阶梯式升级与降级", "建立医患伙伴关系；推行 5R 合理用药原则；强化青春期向成人期顺利过渡")
    ]

    for i, row in enumerate(data):
        row_idx = i + 1
        bg = COLOR_LIGHT_MINT if i % 2 == 1 else COLOR_WHITE
        style_table_cell(table.cell(row_idx, 0), row[0], font_size=10, bold=True, align=PP_ALIGN.CENTER, bg_color=bg)
        style_table_cell(table.cell(row_idx, 1), row[1], font_size=9.5, bg_color=bg)
        style_table_cell(table.cell(row_idx, 2), row[2], font_size=9.5, bg_color=bg)
