"""
table_engine.py - Executive Clinical Table Engine (Layout Rules v2.0)
Compact header rows, evenly distributed vertical row heights, MSO_ANCHOR.MIDDLE,
crisp subtle borders, zebra tinting, bold col-0 labels, and full ZH/EN support.
"""

from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml import parse_xml

COLOR_TEAL = RGBColor(52, 119, 133)        # #347785 Primary Teal
COLOR_DEEP_TEAL = RGBColor(15, 76, 92)     # #0F4C5C Deep Petrol
COLOR_MINT_ZEBRA = RGBColor(244, 250, 250) # #F4FAFA Soft Zebra Tint
COLOR_WHITE = RGBColor(255, 255, 255)
COLOR_TEXT_MAIN = RGBColor(30, 41, 59)     # #1E293B Slate 900
COLOR_TEXT_BODY = RGBColor(51, 65, 85)     # #334155 Slate 700
BORDER_HEX = "DCE5EC"

FONT_NAME = "微软雅黑"


def set_table_font(font_name: str):
    global FONT_NAME
    if font_name:
        FONT_NAME = font_name


def _active_font(lang: str = "zh") -> str:
    return "Arial" if lang == "en" else FONT_NAME


def _apply_cell_borders(cell, color_hex: str = BORDER_HEX, width_emu: int = 6350):
    """Applies clean thin horizontal/vertical borders directly on XML tcPr."""
    tcPr = cell._tc.get_or_add_tcPr()
    a_ns = "http://schemas.openxmlformats.org/drawingml/2006/main"
    for side in ("lnL", "lnR", "lnT", "lnB"):
        old = tcPr.find(f"{{{a_ns}}}{side}")
        if old is not None:
            tcPr.remove(old)
        w = width_emu
        if side in ("lnL", "lnR"):
            # Lighter vertical dividers for executive cleanliness
            ln = parse_xml(
                f'<a:{side} xmlns:a="{a_ns}" w="{int(w * 0.7)}" cap="flat" cmpd="sng" algn="ctr">'
                f'<a:solidFill><a:srgbClr val="E8EEF3"/></a:solidFill></a:{side}>'
            )
        else:
            ln = parse_xml(
                f'<a:{side} xmlns:a="{a_ns}" w="{w}" cap="flat" cmpd="sng" algn="ctr">'
                f'<a:solidFill><a:srgbClr val="{color_hex}"/></a:solidFill></a:{side}>'
            )
        tcPr.append(ln)


def _distribute_row_heights(table, total_height: int, header_h: int):
    """R5: Compact explicit header height + equal body rows across total height."""
    n_rows = len(table.rows)
    if n_rows <= 1:
        return
    table.rows[0].height = int(header_h)
    body_h = int((total_height - header_h) / (n_rows - 1))
    for r in range(1, n_rows):
        table.rows[r].height = body_h


def style_table_cell(
    cell,
    text: str,
    font_size: float = 9.5,
    is_header: bool = False,
    bold: bool = False,
    align=PP_ALIGN.LEFT,
    bg_color: RGBColor = None,
    text_color: RGBColor = None,
    font_name: str = None,
    pad_lr: float = 7.0,
    pad_tb: float = 3.0,
):
    font = font_name or FONT_NAME
    if bg_color is not None:
        cell.fill.solid()
        cell.fill.fore_color.rgb = bg_color
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    cell.margin_left = Pt(pad_lr)
    cell.margin_right = Pt(pad_lr)
    cell.margin_top = Pt(pad_tb)
    cell.margin_bottom = Pt(pad_tb)
    _apply_cell_borders(cell, color_hex="347785" if is_header else BORDER_HEX)

    tf = cell.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.alignment = align
    p.line_spacing = 1.18
    p.space_before = Pt(0)
    p.space_after = Pt(0)
    p.font.name = font
    p.font.size = Pt(font_size)
    p.font.bold = bold or is_header
    p.font.color.rgb = text_color or (COLOR_WHITE if is_header else COLOR_TEXT_BODY)

    a_ns = "http://schemas.openxmlformats.org/drawingml/2006/main"
    for r in p.runs:
        r.font.name = font
        r.font.size = Pt(font_size)
        r.font.bold = bold or is_header
        r.font.color.rgb = text_color or (COLOR_WHITE if is_header else COLOR_TEXT_BODY)
        try:
            rPr = r._r.get_or_add_rPr()
            for tag in ("latin", "ea", "cs"):
                el = rPr.find(f"{{{a_ns}}}{tag}")
                if el is None:
                    el = parse_xml(f'<a:{tag} xmlns:a="{a_ns}" typeface="{font}"/>')
                    rPr.append(el)
                else:
                    el.set("typeface", font)
        except Exception:
            pass


def add_five_r_principles_table(slide, left: int, top: int, width: int, height: int, lang: str = "zh"):
    """R5: 5R Rational Use Principles Table (compact header, even rows, ZH/EN)."""
    font = _active_font(lang)
    rows, cols = 6, 3
    shape = slide.shapes.add_table(rows, cols, left, top, width, height)
    table = shape.table
    table.columns[0].width = int(width * 0.23)
    table.columns[1].width = int(width * 0.38)
    table.columns[2].width = int(width * 0.39)
    _distribute_row_heights(table, height, int(Inches(0.46)))

    if lang == "en":
        headers = ["5R Dimension", "Core Clinical Requirement", "China Guideline Highlights"]
        data = [
            ("Right Patient", "Confirm asthma diagnosis; assess phenotype, comorbidities, and adherence risk", "Distinguish preschool wheeze vs classic asthma; address teen behavior"),
            ("Right Drug", "Start anti-inflammatory care early; step ICS, dual, or triple by severity", "Prefer AIR in mild-moderate disease; consider closed triple if uncontrolled"),
            ("Right Dose", "Titrate to the lowest effective dose balancing efficacy and safety", "CAMP confirms low-to-medium ICS causes no cumulative height loss"),
            ("Right Route", "Inhalation is first-line; match device to inspiratory flow and skill", "Co-suspension pMDI has low flow dependence and works with spacers"),
            ("Right Duration", "Maintain full-course care with dynamic reviews every 1–3 months", "Avoid premature stopping after brief relief to protect lung growth"),
        ]
    else:
        headers = ["合理用药维度 (5R)", "临床核心评估要求", "中国指南推荐要点"]
        data = [
            ("合适的患者 (Right Patient)", "准确诊断哮喘，评估表型、共病及依从性风险", "区分学龄前喘息与典型哮喘；关注青春期心理与行为特点"),
            ("合适的药物 (Right Drug)", "早期规范抗炎，依病情阶梯选择 ICS、二联或三联", "轻中度优先推荐抗炎缓解策略；重度控制不佳考虑闭合三联"),
            ("合适的剂量 (Right Dose)", "控制水平驱动，维持最低有效剂量，平衡疗效与安全", "CAMP 证实长期规范使用低中剂量 ICS 不累积影响成年最终身高"),
            ("合适的给药途径 (Right Route)", "吸入疗法为首选，依据患儿吸气流速与配合度选择装置", "共悬浮 pMDI 对吸气流速依赖低，全肺沉积均一，适配储雾罐"),
            ("合适的疗程 (Right Duration)", "坚持规范全程管理，定期评估（1–3 个月动态调整）", "避免因症状暂时好转过早减停药，维持肺功能正常增长轨迹"),
        ]

    for j, h in enumerate(headers):
        style_table_cell(table.cell(0, j), h, font_size=10.5, is_header=True, align=PP_ALIGN.CENTER, bg_color=COLOR_TEAL, font_name=font)

    for i, row in enumerate(data):
        row_idx = i + 1
        bg = COLOR_MINT_ZEBRA if i % 2 == 1 else COLOR_WHITE
        style_table_cell(table.cell(row_idx, 0), row[0], font_size=9.5, bold=True, align=PP_ALIGN.CENTER, bg_color=bg, text_color=COLOR_DEEP_TEAL, font_name=font)
        style_table_cell(table.cell(row_idx, 1), row[1], font_size=9.3, bg_color=bg, text_color=COLOR_TEXT_BODY, font_name=font)
        style_table_cell(table.cell(row_idx, 2), row[2], font_size=9.3, bg_color=bg, text_color=COLOR_TEXT_BODY, font_name=font)


def add_clinical_trials_comparison_table(slide, left: int, top: int, width: int, height: int, lang: str = "zh"):
    """R5: Landmark Clinical Trials Head-to-Head Comparison Table (ZH/EN)."""
    font = _active_font(lang)
    rows, cols = 5, 5
    shape = slide.shapes.add_table(rows, cols, left, top, width, height)
    table = shape.table
    table.columns[0].width = int(width * 0.17)
    table.columns[1].width = int(width * 0.21)
    table.columns[2].width = int(width * 0.20)
    table.columns[3].width = int(width * 0.19)
    table.columns[4].width = int(width * 0.23)
    _distribute_row_heights(table, height, int(Inches(0.46)))

    if lang == "en":
        headers = ["Trial", "Population & Design", "Regimen", "Primary Endpoints", "Key Finding"]
        data = [
            ("START\n(Lancet 2003)", "Mild persistent, ≥5 yr\n(n=7,241; 3–5 yr)", "Low-dose budesonide\nvs placebo", "Time to first severe\nevent, FEV1", "44% lower severe events; better long-term lung function"),
            ("CAMP\n(NEJM 2000)", "Mild–moderate, 5–12 yr\n(n=1,041; 4–6 yr)", "Budesonide vs nedocromil\nvs placebo", "AHR (PC20), lung\nfunction & height", "Better PC20 & ED rates; final height −1.2 cm, non-cumulative"),
            ("CARE\n(Lancet 2025)", "Mild asthma, 5–15 yr\n(n=358; 52 wk)", "Budesonide-formoterol\n(AIR) vs salbutamol", "Annualized severe\nexacerbation rate", "AIR cuts severe pediatric flares by 45% (RR = 0.55)"),
            ("KALOS / LOGOS\n(2024 RCTs)", "Moderate–severe, ≥12 yr\n(closed triple RCTs)", "BGF triple vs\nICS/LABA dual", "Trough FEV1 &\nannualized flare rate", "First ≥12 yr closed triple; −26% flares & improved FEV1"),
        ]
    else:
        headers = ["研究名称", "研究人群与设计", "干预方案", "主要临床终点", "核心循证结论"]
        data = [
            ("START 研究\n(Lancet 2003)", "≥5 岁轻度持续哮喘\n(n=7,241，随访 3–5 年)", "低剂量布地奈德\nvs 安慰剂", "首次严重发作时间、\nFEV1 变化", "早期抗炎使急性发作风险下降 44%，长期肺功能维持更优"),
            ("CAMP 研究\n(NEJM 2000)", "5–12 岁轻中度哮喘\n(n=1,041，随访 4–6 年)", "布地奈德 vs 奈多罗米\nvs 安慰剂", "气道高反应性 (PC20)、\n肺功能与身高", "持续抗炎改善 PC20 与急诊率；成年身高差仅 1.2 cm 且不累积"),
            ("CARE 研究\n(Lancet 2025)", "5–15 岁轻度哮喘\n(n=358，随访 52 周)", "布地奈德-福莫特罗\n(AIR) vs 沙丁胺醇", "重度哮喘发作\n年化发生率", "抗炎缓解 (AIR) 策略使严重发作风险降低 45% (RR=0.55)"),
            ("KALOS / LOGOS\n(2024 RCTs)", "≥12 岁中重度哮喘\n(闭合三联 RCT)", "布地格福 (BGF)\nvs ICS/LABA 二联", "肺功能谷值 FEV1、\n年化发作率", "首个且唯一获批 ≥12 岁闭合三联，降低发作风险 26%"),
        ]

    for j, h in enumerate(headers):
        style_table_cell(table.cell(0, j), h, font_size=10.2, is_header=True, align=PP_ALIGN.CENTER, bg_color=COLOR_TEAL, font_name=font)

    for i, row in enumerate(data):
        row_idx = i + 1
        bg = COLOR_MINT_ZEBRA if i % 2 == 1 else COLOR_WHITE
        style_table_cell(table.cell(row_idx, 0), row[0], font_size=9.2, bold=True, align=PP_ALIGN.CENTER, bg_color=bg, text_color=COLOR_DEEP_TEAL, font_name=font)
        for c_idx in (1, 2, 3):
            style_table_cell(table.cell(row_idx, c_idx), row[c_idx], font_size=8.9, bg_color=bg, text_color=COLOR_TEXT_BODY, font_name=font)
        style_table_cell(table.cell(row_idx, 4), row[4], font_size=8.9, bold=True, bg_color=bg, text_color=COLOR_TEXT_MAIN, font_name=font)


def add_treatment_goals_table(slide, left: int, top: int, width: int, height: int, lang: str = "zh"):
    """R5: Guidelines Treatment Goals Comparison Table (ZH/EN)."""
    font = _active_font(lang)
    rows, cols = 5, 3
    shape = slide.shapes.add_table(rows, cols, left, top, width, height)
    table = shape.table
    table.columns[0].width = int(width * 0.23)
    table.columns[1].width = int(width * 0.385)
    table.columns[2].width = int(width * 0.385)
    _distribute_row_heights(table, height, int(Inches(0.46)))

    if lang == "en":
        headers = ["Goal Domain", "GINA 2026 Definition", "China Pediatric Guideline Focus"]
        data = [
            ("Current Control", "Minimize day/night symptoms; sustain normal activity; little or no reliever use", "Symptom-free days/nights; normal sports, peer play, and full school attendance"),
            ("Future Risk Reduction", "Prevent flares, impaired lung growth, fixed obstruction, and drug side effects", "Avoid remodeling and adult obstruction; curb systemic steroid overuse & ED visits"),
            ("Pediatric Priorities", "Check inhaler technique and adherence; track height; match device to age", "Support normal growth and final height; protect schooling; ease caregiver anxiety"),
            ("Care Cycle", "Assess–adjust–review cycle driven by control level; stepwise step-up/down", "Build family partnerships; apply 5R prescribing; guide teen-to-adult transition"),
        ]
    else:
        headers = ["管理目标维度", "GINA 2026 国际指南界定", "中国儿童哮喘防治指南特色要求"]
        data = [
            ("当前控制目标 (Current Control)", "消除或减少日间/夜间症状；维持正常活动水平；无需或极少使用急救药物", "维持日夜无喘息咳嗽发作；维持正常体育运动能力，保障同伴交往与学校融入"),
            ("未来风险降低 (Future Risk)", "预防急性发作；防止肺发育受损与固定气流受限；最小化药物不良反应", "避免不可逆气道重塑与成年期固定狭窄；杜绝全身激素滥用，降低住院急诊风险"),
            ("儿童特有维度 (Pediatric Specific)", "评估吸入技巧与依从性；监测儿童身高增长；根据年龄推荐吸入装置", "保障患儿正常生长发育与终身高达成；维持学业连贯性；消除监护人焦虑"),
            ("全病程实施路径 (Action Pathway)", "基于控制水平的“评估—调整—监测”动态闭环；阶梯式升级与降级", "建立医患伙伴关系；推行 5R 合理用药原则；强化青春期向成人期顺利过渡"),
        ]

    for j, h in enumerate(headers):
        style_table_cell(table.cell(0, j), h, font_size=10.5, is_header=True, align=PP_ALIGN.CENTER, bg_color=COLOR_TEAL, font_name=font)

    for i, row in enumerate(data):
        row_idx = i + 1
        bg = COLOR_MINT_ZEBRA if i % 2 == 1 else COLOR_WHITE
        style_table_cell(table.cell(row_idx, 0), row[0], font_size=9.5, bold=True, align=PP_ALIGN.CENTER, bg_color=bg, text_color=COLOR_DEEP_TEAL, font_name=font)
        style_table_cell(table.cell(row_idx, 1), row[1], font_size=9.3, bg_color=bg, text_color=COLOR_TEXT_BODY, font_name=font)
        style_table_cell(table.cell(row_idx, 2), row[2], font_size=9.3, bg_color=bg, text_color=COLOR_TEXT_BODY, font_name=font)
