"""
chart_engine.py - Editorial Native PowerPoint Chart Engine (Layout Rules v2.0)
Creates 100% native, editable PowerPoint charts with clean gridlines, spotlight
colors, generous breathing room, donut center KPI badge, and ZH/EN support.
"""

from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt
from pptx.oxml import parse_xml

# Unified Executive Medical Palette
COLOR_TEAL = RGBColor(52, 119, 133)       # #347785 Primary Teal
COLOR_DEEP_TEAL = RGBColor(15, 76, 92)    # #0F4C5C Deep Petrol
COLOR_GOLD = RGBColor(229, 160, 29)       # #E5A01D Spotlight Gold
COLOR_CORAL = RGBColor(217, 83, 79)       # #D9534F Clinical Alert Coral
COLOR_DARK = RGBColor(30, 41, 59)         # #1E293B Slate 900
COLOR_MUTED = RGBColor(100, 116, 139)     # #64748B Slate 500
COLOR_GRID = RGBColor(226, 232, 240)      # #E2E8F0 Subtle Gridline
COLOR_WHITE = RGBColor(255, 255, 255)

FONT_NAME = "微软雅黑"


def set_chart_font(font_name: str):
    global FONT_NAME
    if font_name:
        FONT_NAME = font_name


def _active_font(lang: str = "zh") -> str:
    return "Arial" if lang == "en" else FONT_NAME


def _set_font_ea_latin(font_obj, typeface: str):
    font_obj.name = typeface
    try:
        rPr = font_obj._element
        a_ns = "http://schemas.openxmlformats.org/drawingml/2006/main"
        for tag in ("latin", "ea", "cs"):
            el = rPr.find(f"{{{a_ns}}}{tag}")
            if el is None:
                el = parse_xml(f'<a:{tag} xmlns:a="{a_ns}" typeface="{typeface}"/>')
                rPr.append(el)
            else:
                el.set("typeface", typeface)
    except Exception:
        pass


def _style_chart_card(slide, left: int, top: int, width: int, height: int):
    """Adds a clean white rounded card backing behind every native chart."""
    from pptx.enum.shapes import MSO_SHAPE
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    card.fill.solid()
    card.fill.fore_color.rgb = COLOR_WHITE
    card.line.color.rgb = RGBColor(220, 229, 236)
    card.line.width = Pt(1.0)
    try:
        w_in = card.width / 914400.0
        h_in = card.height / 914400.0
        adj = min(0.5, 0.08 / min(w_in, h_in))
        card.adjustments[0] = adj
    except Exception:
        pass
    return card


def _style_axis_grid(val_axis, font_name: str, max_scale: float, major_unit: float = None):
    val_axis.has_major_gridlines = True
    val_axis.major_gridlines.format.line.color.rgb = COLOR_GRID
    val_axis.major_gridlines.format.line.width = Pt(0.75)
    val_axis.format.line.fill.background()
    val_axis.tick_labels.font.name = font_name
    val_axis.tick_labels.font.size = Pt(8.5)
    val_axis.tick_labels.font.color.rgb = COLOR_MUTED
    val_axis.minimum_scale = 0.0
    val_axis.maximum_scale = max_scale
    if major_unit is not None:
        val_axis.major_unit = major_unit


def _set_point_color(point, color: RGBColor):
    point.format.fill.solid()
    point.format.fill.fore_color.rgb = color
    point.format.line.fill.background()


def _set_doughnut_hole_size(chart, hole_pct: int = 62):
    try:
        ns = "http://schemas.openxmlformats.org/drawingml/2006/chart"
        plot_area = chart._chartSpace.find(f".//{{{ns}}}doughnutChart")
        if plot_area is not None:
            hs = plot_area.find(f"{{{ns}}}holeSize")
            if hs is None:
                hs = parse_xml(f'<c:holeSize xmlns:c="{ns}" val="{hole_pct}"/>')
                plot_area.append(hs)
            else:
                hs.set("val", str(hole_pct))
    except Exception:
        pass


def add_epidemiology_trend_chart(slide, left: int, top: int, width: int, height: int, lang: str = "zh"):
    """R6: Native column chart with spotlight bar on 2019* (14.6%) and editorial gridlines."""
    font = _active_font(lang)
    _style_chart_card(slide, left, top, width, height)

    pad_x = Inches(0.22)
    pad_y = Inches(0.20)
    chart_data = CategoryChartData()
    if lang == "en":
        chart_data.categories = ["1990", "2000", "2010", "2019*"]
        chart_data.add_series("Cumulative Prevalence (%)", (1.09, 1.97, 3.02, 14.6))
        title_txt = "Cumulative Pediatric Asthma Prevalence in China (0–14 yr, %)"
    else:
        chart_data.categories = ["1990年", "2000年", "2010年", "2019年*"]
        chart_data.add_series("儿童哮喘累积患病率 (%)", (1.09, 1.97, 3.02, 14.6))
        title_txt = "中国 0–14 岁儿童哮喘累积患病率演变趋势 (%)"

    chart_shape = slide.shapes.add_chart(
        XL_CHART_TYPE.COLUMN_CLUSTERED,
        left + pad_x, top + pad_y, width - pad_x * 2, height - pad_y * 2,
        chart_data
    )
    chart = chart_shape.chart
    chart.has_legend = False

    chart.has_title = True
    chart.chart_title.text_frame.text = title_txt
    p = chart.chart_title.text_frame.paragraphs[0]
    p.font.name = font
    p.font.size = Pt(10.5)
    p.font.bold = True
    p.font.color.rgb = COLOR_DEEP_TEAL

    _style_axis_grid(chart.value_axis, font, max_scale=18.0, major_unit=3.0)

    cat_axis = chart.category_axis
    cat_axis.format.line.color.rgb = RGBColor(203, 213, 225)
    cat_axis.tick_labels.font.name = font
    cat_axis.tick_labels.font.size = Pt(9.5)
    cat_axis.tick_labels.font.bold = True
    cat_axis.tick_labels.font.color.rgb = COLOR_DARK

    plot = chart.plots[0]
    plot.gap_width = 75
    plot.has_data_labels = True
    dl = plot.data_labels
    dl.position = XL_LABEL_POSITION.OUTSIDE_END
    dl.number_format = '0.00"%"'
    dl.font.name = font
    dl.font.size = Pt(9.5)
    dl.font.bold = True
    dl.font.color.rgb = COLOR_DEEP_TEAL

    # Progressive palette with gold spotlight on 2019*
    bar_colors = [
        RGBColor(156, 197, 204),
        RGBColor(107, 165, 176),
        COLOR_TEAL,
        COLOR_GOLD,
    ]
    series = chart.series[0]
    for i, col in enumerate(bar_colors):
        if i < len(series.points):
            _set_point_color(series.points[i], col)

    return chart_shape


def add_control_status_donut_chart(slide, left: int, top: int, width: int, height: int, lang: str = "zh"):
    """R6: Native donut chart with clinical coral alert slice, 62% hole, and center KPI callout."""
    font = _active_font(lang)
    _style_chart_card(slide, left, top, width, height)

    pad_x = Inches(0.22)
    pad_y = Inches(0.20)
    chart_data = CategoryChartData()
    if lang == "en":
        chart_data.categories = ["Uncontrolled (19.9%)", "Well Controlled (80.1%)"]
        chart_data.add_series("Asthma Control Share", (19.9, 80.1))
        title_txt = "Pediatric Asthma Control Status in China"
        kpi_sub = "Uncontrolled"
    else:
        chart_data.categories = ["未良好控制患儿 (19.9%)", "达到良好控制患儿 (80.1%)"]
        chart_data.add_series("儿童哮喘控制比例", (19.9, 80.1))
        title_txt = "我国儿童哮喘总体控制现状"
        kpi_sub = "未良好控制"

    chart_shape = slide.shapes.add_chart(
        XL_CHART_TYPE.DOUGHNUT,
        left + pad_x, top + pad_y, width - pad_x * 2, height - pad_y * 2,
        chart_data
    )
    chart = chart_shape.chart
    chart.has_legend = True
    chart.legend.position = XL_LEGEND_POSITION.BOTTOM
    chart.legend.include_in_layout = False
    chart.legend.font.name = font
    chart.legend.font.size = Pt(9.5)
    chart.legend.font.color.rgb = COLOR_DARK

    chart.has_title = True
    chart.chart_title.text_frame.text = title_txt
    p = chart.chart_title.text_frame.paragraphs[0]
    p.font.name = font
    p.font.size = Pt(10.5)
    p.font.bold = True
    p.font.color.rgb = COLOR_DEEP_TEAL

    plot = chart.plots[0]
    plot.has_data_labels = False  # Clean center KPI badge + legend instead of noisy slice labels
    _set_doughnut_hole_size(chart, hole_pct=62)

    series = chart.series[0]
    if len(series.points) >= 2:
        _set_point_color(series.points[0], COLOR_CORAL)
        _set_point_color(series.points[1], COLOR_TEAL)

    # Centered KPI overlay inside donut hole
    center_w = Inches(1.85)
    center_h = Inches(1.05)
    cx = left + (width - center_w) // 2
    cy = top + int(height * 0.38)
    tb = slide.shapes.add_textbox(cx, cy, center_w, center_h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p1 = tf.paragraphs[0]
    p1.alignment = PP_ALIGN.CENTER
    r1 = p1.add_run()
    r1.text = "19.9%"
    r1.font.name = "Arial"
    r1.font.size = Pt(24)
    r1.font.bold = True
    r1.font.color.rgb = COLOR_CORAL
    p2 = tf.add_paragraph()
    p2.alignment = PP_ALIGN.CENTER
    r2 = p2.add_run()
    r2.text = kpi_sub
    r2.font.name = font
    r2.font.size = Pt(9.5)
    r2.font.bold = True
    r2.font.color.rgb = COLOR_MUTED

    return chart_shape


def add_exacerbation_reduction_bar_chart(slide, left: int, top: int, width: int, height: int, lang: str = "zh"):
    """R6: Native column chart comparing severe exacerbation risk reduction with spotlight colors."""
    font = _active_font(lang)
    _style_chart_card(slide, left, top, width, height)

    pad_x = Inches(0.22)
    pad_y = Inches(0.20)
    chart_data = CategoryChartData()
    if lang == "en":
        chart_data.categories = [
            "START\n(Early ICS vs Placebo)",
            "CARE\n(ICS/LABA vs SABA)",
            "KALOS / LOGOS\n(BGF Triple vs Dual)",
        ]
        chart_data.add_series("Risk Reduction (%)", (44.0, 45.0, 26.0))
        title_txt = "Severe Exacerbation Risk Reduction in Landmark Trials (%)"
    else:
        chart_data.categories = [
            "START 研究\n(早期ICS vs 安慰剂)",
            "CARE 研究\n(ICS/LABA vs SABA)",
            "KALOS/LOGOS\n(布地格福三联 vs 双联)",
        ]
        chart_data.add_series("严重急性发作风险降幅 (%)", (44.0, 45.0, 26.0))
        title_txt = "关键临床试验证据：严重急性发作风险降幅 (%)"

    chart_shape = slide.shapes.add_chart(
        XL_CHART_TYPE.COLUMN_CLUSTERED,
        left + pad_x, top + pad_y, width - pad_x * 2, height - pad_y * 2,
        chart_data
    )
    chart = chart_shape.chart
    chart.has_legend = False

    chart.has_title = True
    chart.chart_title.text_frame.text = title_txt
    p = chart.chart_title.text_frame.paragraphs[0]
    p.font.name = font
    p.font.size = Pt(10.5)
    p.font.bold = True
    p.font.color.rgb = COLOR_DEEP_TEAL

    _style_axis_grid(chart.value_axis, font, max_scale=55.0, major_unit=10.0)

    cat_axis = chart.category_axis
    cat_axis.format.line.color.rgb = RGBColor(203, 213, 225)
    cat_axis.tick_labels.font.name = font
    cat_axis.tick_labels.font.size = Pt(8.8)
    cat_axis.tick_labels.font.bold = True
    cat_axis.tick_labels.font.color.rgb = COLOR_DARK

    plot = chart.plots[0]
    plot.gap_width = 75
    plot.has_data_labels = True
    dl = plot.data_labels
    dl.position = XL_LABEL_POSITION.OUTSIDE_END
    dl.number_format = '"−"0"%"'
    dl.font.name = "Arial"
    dl.font.size = Pt(10.5)
    dl.font.bold = True
    dl.font.color.rgb = COLOR_DEEP_TEAL

    bar_colors = [COLOR_TEAL, COLOR_DEEP_TEAL, COLOR_GOLD]
    series = chart.series[0]
    for i, col in enumerate(bar_colors):
        if i < len(series.points):
            _set_point_color(series.points[i], col)

    return chart_shape
