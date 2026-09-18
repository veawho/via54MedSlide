"""
chart_engine.py - Native PowerPoint Chart Engine for Medical Presentations
Creates 100% native, editable PowerPoint charts matching the slide template palette.
"""

from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
from pptx.dml.color import RGBColor
from pptx.util import Pt

# Theme Colors matching template
COLOR_TEAL = RGBColor(52, 119, 133)       # #347785 Template Primary Teal
COLOR_GOLD = RGBColor(240, 179, 35)      # #F0B323 Template Accent Gold
COLOR_CYAN = RGBColor(79, 185, 203)      # #4FB9CB
COLOR_DARK = RGBColor(34, 34, 34)        # #222222
COLOR_MUTED = RGBColor(120, 128, 140)

FONT_NAME = "微软雅黑"


def set_chart_font(font_name: str):
    global FONT_NAME
    if font_name:
        FONT_NAME = font_name


def add_epidemiology_trend_chart(slide, left: int, top: int, width: int, height: int):
    """Adds a native clustered column chart showing asthma prevalence trends in China."""
    chart_data = CategoryChartData()
    chart_data.categories = ['1990年', '2000年', '2010年', '2019年*']
    chart_data.add_series('儿童哮喘累积患病率 (%)', (1.09, 1.97, 3.02, 14.6))

    chart_shape = slide.shapes.add_chart(
        XL_CHART_TYPE.COLUMN_CLUSTERED, left, top, width, height, chart_data
    )
    chart = chart_shape.chart
    chart.has_legend = False
    
    # Title
    chart.has_title = True
    chart.chart_title.text_frame.text = "中国 0-14 岁儿童哮喘累积患病率演变趋势 (%)"
    p = chart.chart_title.text_frame.paragraphs[0]
    p.font.name = FONT_NAME
    p.font.size = Pt(11)
    p.font.bold = True
    p.font.color.rgb = COLOR_TEAL

    # Value Axis
    val_axis = chart.value_axis
    val_axis.has_major_gridlines = True
    val_axis.tick_labels.font.name = FONT_NAME
    val_axis.tick_labels.font.size = Pt(9)
    val_axis.maximum_scale = 16.0
    val_axis.minimum_scale = 0.0

    # Category Axis
    cat_axis = chart.category_axis
    cat_axis.tick_labels.font.name = FONT_NAME
    cat_axis.tick_labels.font.size = Pt(10)
    cat_axis.tick_labels.font.bold = True

    # Series styling
    series = chart.series[0]
    series.format.fill.solid()
    series.format.fill.fore_color.rgb = COLOR_TEAL

    # Data labels
    plots = chart.plots[0]
    plots.has_data_labels = True
    data_labels = plots.data_labels
    data_labels.font.name = FONT_NAME
    data_labels.font.size = Pt(10)
    data_labels.font.bold = True
    data_labels.font.color.rgb = COLOR_TEAL

    return chart_shape


def add_control_status_donut_chart(slide, left: int, top: int, width: int, height: int):
    """Adds a native donut chart showing asthma control and compliance failure."""
    chart_data = CategoryChartData()
    chart_data.categories = ['未良好控制患儿 (19.9%)', '达到良好控制患儿 (80.1%)']
    chart_data.add_series('儿童哮喘控制比例', (19.9, 80.1))

    chart_shape = slide.shapes.add_chart(
        XL_CHART_TYPE.DOUGHNUT, left, top, width, height, chart_data
    )
    chart = chart_shape.chart
    chart.has_legend = True
    chart.legend.position = XL_LEGEND_POSITION.BOTTOM
    chart.legend.font.name = FONT_NAME
    chart.legend.font.size = Pt(9.5)

    chart.has_title = True
    chart.chart_title.text_frame.text = "我国儿童哮喘总体控制现状"
    p = chart.chart_title.text_frame.paragraphs[0]
    p.font.name = FONT_NAME
    p.font.size = Pt(11)
    p.font.bold = True
    p.font.color.rgb = COLOR_TEAL

    plots = chart.plots[0]
    plots.has_data_labels = True
    data_labels = plots.data_labels
    data_labels.font.name = FONT_NAME
    data_labels.font.size = Pt(10)
    data_labels.font.bold = True

    return chart_shape


def add_exacerbation_reduction_bar_chart(slide, left: int, top: int, width: int, height: int):
    """Adds a native column chart comparing exacerbation risk reduction across landmark trials."""
    chart_data = CategoryChartData()
    chart_data.categories = [
        'START 研究 (早期ICS vs 安慰剂)',
        'CARE 研究 (ICS/LABA vs SABA)',
        'KALOS/LOGOS 研究 (布地格福三联 vs 双联)'
    ]
    chart_data.add_series('严重急性发作风险降幅 (%)', (44.0, 45.0, 26.0))

    chart_shape = slide.shapes.add_chart(
        XL_CHART_TYPE.COLUMN_CLUSTERED, left, top, width, height, chart_data
    )
    chart = chart_shape.chart
    chart.has_legend = False

    chart.has_title = True
    chart.chart_title.text_frame.text = "关键临床试验证据：严重急性发作风险显著降低幅度 (%)"
    p = chart.chart_title.text_frame.paragraphs[0]
    p.font.name = FONT_NAME
    p.font.size = Pt(11)
    p.font.bold = True
    p.font.color.rgb = COLOR_TEAL

    series = chart.series[0]
    series.format.fill.solid()
    series.format.fill.fore_color.rgb = COLOR_TEAL

    plots = chart.plots[0]
    plots.has_data_labels = True
    data_labels = plots.data_labels
    data_labels.font.name = FONT_NAME
    data_labels.font.size = Pt(10)
    data_labels.font.bold = True
    data_labels.font.color.rgb = COLOR_GOLD

    cat_axis = chart.category_axis
    cat_axis.tick_labels.font.name = FONT_NAME
    cat_axis.tick_labels.font.size = Pt(9.5)

    return chart_shape
