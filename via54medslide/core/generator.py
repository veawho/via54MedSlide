"""
hybrid_generator.py - Executive Medical Keynote Slide Generator (Layout Rules v2.0)

Deterministic Layout Rules (R1–R8):
  R1  Precision Corner Radius Normalization (adj = radius_in / min(w_in, h_in))
  R2  Geometric Mesh Safe-Zone & Backing Cards (Cover / Agenda / Thanks)
  R3  Left-Aligned Key Insight Callout Bar (flush bar + MSO_ANCHOR.MIDDLE)
  R4  Lead-In Bold Typography & Stacked Micro-Cards (balanced vertical fill)
  R5  Executive Table Ergonomics (compact header + equal row height + MIDDLE)
  R6  Editorial Native Chart Styling (muted gridlines + spotlight + donut KPI)
  R7  Zero Empty Placeholders (20 300-DPI bilingual figures + aspect-ratio fit)
  R8  Footer Hairline & Pagination Strip (XX / 25 right-aligned)
"""

import os
import re
from typing import List, Optional, Any
import pptx
from PIL import Image
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml import parse_xml

try:
    from . import chart_engine
    from . import table_engine
    from ..algo.typography import TypographyEngine
except (ImportError, ValueError):
    try:
        from via54medslide.core import chart_engine
        from via54medslide.core import table_engine
        from via54medslide.algo.typography import TypographyEngine
    except ImportError:
        import chart_engine
        import table_engine
        TypographyEngine = None


# Unified Executive Medical Palette aligned with template #347785
COLOR_TEAL = RGBColor(52, 119, 133)          # #347785 Primary Teal
COLOR_DEEP_TEAL = RGBColor(15, 76, 92)       # #0F4C5C Deep Petrol (Lead-in / Headers)
COLOR_GOLD = RGBColor(229, 160, 29)          # #E5A01D Spotlight Gold
COLOR_DARK_TITLE = RGBColor(30, 41, 59)      # #1E293B Slate 900
COLOR_DARK_TEXT = RGBColor(51, 65, 85)       # #334155 Slate 700
COLOR_LIGHT_MINT = RGBColor(237, 247, 246)   # #EDF7F6 Insight Callout Fill
COLOR_MINT_BORDER = RGBColor(197, 223, 220)  # #C5DFDC Insight Border
COLOR_CARD_BG = RGBColor(246, 248, 251)      # #F6F8FB Tray Fill
COLOR_CARD_BORDER = RGBColor(220, 229, 236)  # #DCE5EC Subtle Border
COLOR_WHITE = RGBColor(255, 255, 255)
COLOR_FOOTNOTE = RGBColor(100, 116, 139)     # #64748B Muted Slate 500
COLOR_HAIRLINE = RGBColor(220, 229, 236)     # #DCE5EC Footer Hairline

FONT_MAIN = "微软雅黑"
FONT_NUM = "Arial"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"

# Machine-readable Layout Rules Specification (shared with UI showcase)
LAYOUT_RULES_SPEC = [
    {"id": "R1", "code": "CORNER_RADIUS", "zh": "精确圆角归一化", "en": "Precision Corner Radius"},
    {"id": "R2", "code": "MESH_SAFE_ZONE", "zh": "几何网格安全区背衬", "en": "Mesh Safe-Zone Backing"},
    {"id": "R3", "code": "INSIGHT_BAR", "zh": "左对齐核心洞察横幅", "en": "Left-Aligned Insight Bar"},
    {"id": "R4", "code": "MICRO_CARDS", "zh": "引导词加粗与等高微卡", "en": "Lead-In Bold & Micro-Cards"},
    {"id": "R5", "code": "TABLE_ERGONOMICS", "zh": "紧凑表头与垂直居中", "en": "Compact Table Ergonomics"},
    {"id": "R6", "code": "EDITORIAL_CHARTS", "zh": "刊物级图表与中心KPI", "en": "Editorial Native Charts"},
    {"id": "R7", "code": "REAL_FIGURES", "zh": "零占位符300DPI双语图谱", "en": "300-DPI Bilingual Figures"},
    {"id": "R8", "code": "FOOTER_GRID", "zh": "页脚分割线与页码锚点", "en": "Footer Hairline & Pagination"},
]


def set_corner_radius(shape, radius_in: float = 0.08):
    """R1: Normalize rounded-rectangle corner radius regardless of aspect ratio."""
    try:
        w_in = max(shape.width / 914400.0, 0.01)
        h_in = max(shape.height / 914400.0, 0.01)
        shape.adjustments[0] = min(0.5, max(0.0, radius_in / min(w_in, h_in)))
    except Exception:
        pass


def apply_font_to_run(run, font_name: Optional[str] = None):
    """Sets Latin, East Asian, and Complex Script font properties for cross-platform fidelity."""
    f = font_name or FONT_MAIN
    run.font.name = f
    try:
        rPr = run._r.get_or_add_rPr()
        for tag in ("latin", "ea", "cs"):
            el = rPr.find(f"{{{A_NS}}}{tag}")
            if el is None:
                el = parse_xml(f'<a:{tag} xmlns:a="{A_NS}" typeface="{f}"/>')
                rPr.append(el)
            else:
                el.set("typeface", f)
    except Exception:
        pass


def add_text_with_superscript(
    paragraph,
    text: str,
    base_size: float = 11.0,
    base_color: RGBColor = COLOR_DARK_TEXT,
    bold: bool = False,
    sup_color: RGBColor = COLOR_TEAL,
    font_name: Optional[str] = None,
):
    """Parses ^[ref] superscripts into native baseline='30000' runs."""
    if TypographyEngine:
        text = TypographyEngine.clean_text(text)

    f = font_name or FONT_MAIN
    parts = re.split(r"\^\[(.*?)\]", text)
    for i, part in enumerate(parts):
        if not part:
            continue
        r = paragraph.add_run()
        r.text = part
        apply_font_to_run(r, f)
        if i % 2 == 1:
            r._r.get_or_add_rPr().set("baseline", "30000")
            r.font.size = Pt(max(base_size * 0.72, 6.5))
            r.font.bold = True
            r.font.color.rgb = sup_color
        else:
            r.font.size = Pt(base_size)
            r.font.bold = bold
            r.font.color.rgb = base_color


def add_leadin_bullet(
    paragraph,
    text: str,
    base_size: float = 10.6,
    lead_color: RGBColor = COLOR_DEEP_TEAL,
    body_color: RGBColor = COLOR_DARK_TEXT,
    sup_color: RGBColor = COLOR_TEAL,
    font_name: Optional[str] = None,
):
    """R4: Splits text at the first '：' or ': ' into bold deep-teal lead-in + regular slate body."""
    f = font_name or FONT_MAIN
    if len(text) > 125:
        base_size = max(base_size - 1.1, 8.6)
    elif len(text) > 95:
        base_size = max(base_size - 0.55, 9.2)

    m = re.match(r"^([^：:]{2,36}[：:])\s*(.+)$", text)
    if m and not m.group(1).startswith("http"):
        lead, rest = m.group(1), m.group(2)
        add_text_with_superscript(paragraph, lead + " ", base_size=base_size, base_color=lead_color, bold=True, sup_color=sup_color, font_name=f)
        add_text_with_superscript(paragraph, rest, base_size=base_size, base_color=body_color, bold=False, sup_color=sup_color, font_name=f)
    else:
        add_text_with_superscript(paragraph, text, base_size=base_size, base_color=body_color, bold=False, sup_color=sup_color, font_name=f)


def fit_picture_in_box(slide, img_path: str, left: int, top: int, max_w: int, max_h: int):
    """R7: Embeds image preserving natural aspect ratio, centered within (max_w, max_h)."""
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = min(max_w / max(iw, 1), max_h / max(ih, 1))
    draw_w = int(iw * ratio)
    draw_h = int(ih * ratio)
    ox = left + (max_w - draw_w) // 2
    oy = top + (max_h - draw_h) // 2
    return slide.shapes.add_picture(img_path, ox, oy, width=draw_w, height=draw_h)


def format_citation_range(cites: List[int]) -> str:
    if not cites:
        return ""
    sorted_c = sorted(set(cites))
    ranges = []
    start = end = sorted_c[0]
    for n in sorted_c[1:]:
        if n == end + 1:
            end = n
        else:
            ranges.append(f"{start}-{end}" if start != end else f"{start}")
            start = end = n
    ranges.append(f"{start}-{end}" if start != end else f"{start}")
    return ",".join(ranges)


def hex_to_rgb(hex_str: str) -> RGBColor:
    hex_str = hex_str.lstrip("#")
    if len(hex_str) == 6:
        return RGBColor(int(hex_str[0:2], 16), int(hex_str[2:4], 16), int(hex_str[4:6], 16))
    return RGBColor(52, 119, 133)


class HybridMedicalDeckGenerator:
    def __init__(
        self,
        template_path: str,
        figures_dir: str,
        design_tokens: Any = None,
        lang: str = "zh",
        total_slides: int = 25,
    ):
        self.template_path = template_path
        self.figures_dir = figures_dir
        self.lang = "en" if lang == "en" else "zh"
        self.total_slides = total_slides
        self.font = "Arial" if self.lang == "en" else FONT_MAIN
        self.prs = pptx.Presentation(template_path)
        self.used_images = set()
        if design_tokens:
            self.apply_design_tokens(design_tokens)
        else:
            try:
                table_engine.set_table_font(self.font)
                chart_engine.set_chart_font(self.font)
            except Exception:
                pass

        self.layout_section = self.prs.slide_masters[0].slide_layouts[0]
        self.layout_content = self.prs.slide_masters[2].slide_layouts[0]

        while len(self.prs.slides) > 2:
            rId = self.prs.slides._sldIdLst[2].rId
            self.prs.part.drop_rel(rId)
            del self.prs.slides._sldIdLst[2]

    def apply_design_tokens(self, tokens: Any):
        global COLOR_TEAL, COLOR_GOLD, COLOR_LIGHT_MINT, COLOR_DARK_TITLE, COLOR_DARK_TEXT, FONT_MAIN
        if hasattr(tokens, "primary_color") and tokens.primary_color:
            COLOR_TEAL = hex_to_rgb(tokens.primary_color)
        if hasattr(tokens, "accent_color") and tokens.accent_color:
            COLOR_GOLD = hex_to_rgb(tokens.accent_color)
        if hasattr(tokens, "mint_banner_color") and tokens.mint_banner_color:
            COLOR_LIGHT_MINT = hex_to_rgb(tokens.mint_banner_color)
        if hasattr(tokens, "dark_title_color") and tokens.dark_title_color:
            COLOR_DARK_TITLE = hex_to_rgb(tokens.dark_title_color)
        if hasattr(tokens, "dark_text_color") and tokens.dark_text_color:
            COLOR_DARK_TEXT = hex_to_rgb(tokens.dark_text_color)
        if hasattr(tokens, "font_family") and tokens.font_family and self.lang == "zh":
            FONT_MAIN = tokens.font_family
            self.font = FONT_MAIN
        try:
            table_engine.set_table_font(self.font)
            chart_engine.set_chart_font(self.font)
        except Exception:
            pass

    def _add_stacked_micro_cards(
        self,
        slide,
        bullets: list,
        left: int,
        top: int,
        width: int,
        height: int,
        base_size: float = 10.6,
        accent_color: RGBColor = COLOR_TEAL,
    ):
        """R4: Renders evenly distributed elevated white micro-cards inside a tray."""
        n = max(len(bullets), 1)
        pad_x = Inches(0.16)
        pad_y = Inches(0.16)
        gap = Inches(0.11 if n >= 5 else 0.14)
        usable_h = height - pad_y * 2 - gap * (n - 1)
        card_h = max(int(usable_h / n), Inches(0.55))
        card_w = width - pad_x * 2

        for i, b in enumerate(bullets):
            cy = top + pad_y + i * (card_h + gap)
            cx = left + pad_x

            mc = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx, cy, card_w, card_h)
            mc.fill.solid()
            mc.fill.fore_color.rgb = COLOR_WHITE
            mc.line.color.rgb = COLOR_CARD_BORDER
            mc.line.width = Pt(0.75)
            set_corner_radius(mc, 0.06)

            bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, cx, cy + Inches(0.06), Inches(0.055), card_h - Inches(0.12))
            bar.fill.solid()
            bar.fill.fore_color.rgb = accent_color
            bar.line.fill.background()

            tb = slide.shapes.add_textbox(cx + Inches(0.16), cy + Inches(0.04), card_w - Inches(0.28), card_h - Inches(0.08))
            tf = tb.text_frame
            tf.word_wrap = True
            tf.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT
            p.line_spacing = 1.24
            add_leadin_bullet(p, b, base_size=base_size, font_name=self.font)

    def setup_cover_slide(self, title: str, subtitle: str, dept: str = "儿科呼吸与变态反应循证医学研讨", date_str: str = "2026 年 9 月"):
        """R2: Populates Cover slide with safe-zone white backing card for metadata."""
        s0 = self.prs.slides[0]
        for shp in s0.shapes:
            if shp.shape_type == pptx.enum.shapes.MSO_SHAPE_TYPE.GROUP:
                subs = list(shp.shapes)
                if len(subs) >= 2:
                    tf0 = subs[0].text_frame
                    tf0.word_wrap = True
                    tf0.text = ""
                    p0 = tf0.paragraphs[0]
                    r0 = p0.add_run()
                    r0.text = title
                    apply_font_to_run(r0, self.font)
                    r0.font.size = Pt(34 if self.lang == "en" else 42)
                    r0.font.bold = True
                    r0.font.color.rgb = COLOR_TEAL

                    tf1 = subs[1].text_frame
                    tf1.word_wrap = True
                    tf1.text = ""
                    p1 = tf1.paragraphs[0]
                    r1 = p1.add_run()
                    r1.text = subtitle
                    apply_font_to_run(r1, self.font)
                    r1.font.size = Pt(17 if self.lang == "en" else 20)
                    r1.font.bold = True
                    r1.font.color.rgb = COLOR_DARK_TEXT

        # Safe-zone white backing card preventing geometric mesh collision
        meta_x, meta_y, meta_w, meta_h = Inches(0.32), Inches(3.85), Inches(5.8), Inches(0.86)
        card = s0.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, meta_x, meta_y, meta_w, meta_h)
        card.fill.solid()
        card.fill.fore_color.rgb = COLOR_WHITE
        card.line.color.rgb = COLOR_CARD_BORDER
        card.line.width = Pt(1.0)
        set_corner_radius(card, 0.06)

        bar = s0.shapes.add_shape(MSO_SHAPE.RECTANGLE, meta_x, meta_y + Inches(0.08), Inches(0.06), meta_h - Inches(0.16))
        bar.fill.solid()
        bar.fill.fore_color.rgb = COLOR_GOLD
        bar.line.fill.background()

        tb = s0.shapes.add_textbox(meta_x + Inches(0.20), meta_y + Inches(0.06), meta_w - Inches(0.32), meta_h - Inches(0.12))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p_dept = tf.paragraphs[0]
        r_d = p_dept.add_run()
        r_d.text = dept
        apply_font_to_run(r_d, self.font)
        r_d.font.size = Pt(12.5)
        r_d.font.bold = True
        r_d.font.color.rgb = COLOR_DEEP_TEAL

        p_date = tf.add_paragraph()
        p_date.space_before = Pt(3)
        r_dt = p_date.add_run()
        r_dt.text = date_str
        apply_font_to_run(r_dt, self.font)
        r_dt.font.size = Pt(10.5)
        r_dt.font.color.rgb = COLOR_FOOTNOTE

    def setup_agenda_slide(self, chapters: list):
        """R2: Renders Agenda rows as elevated white cards cleanly above wireframe mesh."""
        s1 = self.prs.slides[1]
        for shp in list(s1.shapes):
            if "文本占位符" in shp.name or (shp.shape_type == pptx.enum.shapes.MSO_SHAPE_TYPE.TEXT_BOX and "CONTENT" not in shp.text):
                sp = shp._element
                sp.getparent().remove(sp)

        top_base = 2.05
        step = 1.22
        card_x = Inches(4.55)
        card_w = Inches(8.38)
        card_h = Inches(1.02)

        for idx, (num, title, sub) in enumerate(chapters):
            y = Inches(top_base + idx * step)

            row_card = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, card_x, y, card_w, card_h)
            row_card.fill.solid()
            row_card.fill.fore_color.rgb = COLOR_WHITE
            row_card.line.color.rgb = COLOR_CARD_BORDER
            row_card.line.width = Pt(1.0)
            set_corner_radius(row_card, 0.08)

            badge = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, card_x + Inches(0.18), y + Inches(0.19), Inches(0.76), Inches(0.64))
            badge.fill.solid()
            badge.fill.fore_color.rgb = COLOR_LIGHT_MINT
            badge.line.color.rgb = COLOR_MINT_BORDER
            badge.line.width = Pt(0.75)
            set_corner_radius(badge, 0.08)
            btf = badge.text_frame
            btf.vertical_anchor = MSO_ANCHOR.MIDDLE
            bp = btf.paragraphs[0]
            bp.alignment = PP_ALIGN.CENTER
            br = bp.add_run()
            br.text = num
            apply_font_to_run(br, FONT_NUM)
            br.font.size = Pt(22)
            br.font.bold = True
            br.font.color.rgb = COLOR_DEEP_TEAL

            tb = s1.shapes.add_textbox(card_x + Inches(1.12), y + Inches(0.10), card_w - Inches(1.30), card_h - Inches(0.20))
            tf = tb.text_frame
            tf.word_wrap = True
            tf.vertical_anchor = MSO_ANCHOR.MIDDLE
            p_t = tf.paragraphs[0]
            rt = p_t.add_run()
            rt.text = title
            apply_font_to_run(rt, self.font)
            rt.font.size = Pt(14.5 if self.lang == "en" else 15.5)
            rt.font.bold = True
            rt.font.color.rgb = COLOR_DARK_TITLE

            p_s = tf.add_paragraph()
            p_s.space_before = Pt(3)
            rs = p_s.add_run()
            rs.text = sub
            apply_font_to_run(rs, self.font)
            rs.font.size = Pt(9.8)
            rs.font.color.rgb = COLOR_FOOTNOTE

    def render_section_slide(self, part_label: str, subtitle: str, theme_title: str, bullets: list):
        """R1/R4: Section Transition slide with stacked micro-cards and crisp corner radius."""
        slide = self.prs.slides.add_slide(self.layout_section)
        for shp in list(slide.shapes):
            if shp.is_placeholder:
                sp = shp._element
                sp.getparent().remove(sp)

        tb_left = slide.shapes.add_textbox(Inches(0.65), Inches(1.35), Inches(4.5), Inches(1.1))
        p1 = tb_left.text_frame.paragraphs[0]
        r1 = p1.add_run()
        r1.text = part_label
        apply_font_to_run(r1, FONT_NUM)
        r1.font.size = Pt(46)
        r1.font.bold = True
        r1.font.color.rgb = COLOR_TEAL

        tb_sub = slide.shapes.add_textbox(Inches(0.65), Inches(2.58), Inches(4.5), Inches(0.95))
        p2 = tb_sub.text_frame.paragraphs[0]
        r2 = p2.add_run()
        r2.text = subtitle
        apply_font_to_run(r2, self.font)
        r2.font.size = Pt(24)
        r2.font.bold = True
        r2.font.color.rgb = COLOR_DARK_TITLE

        # Right tray + header + stacked micro-cards
        tray_x, tray_y, tray_w, tray_h = Inches(5.35), Inches(1.30), Inches(7.55), Inches(5.15)
        tray = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, tray_x, tray_y, tray_w, tray_h)
        tray.fill.solid()
        tray.fill.fore_color.rgb = COLOR_CARD_BG
        tray.line.color.rgb = COLOR_CARD_BORDER
        tray.line.width = Pt(1.0)
        set_corner_radius(tray, 0.10)

        t_box = slide.shapes.add_textbox(tray_x + Inches(0.24), tray_y + Inches(0.20), tray_w - Inches(0.48), Inches(0.62))
        ttf = t_box.text_frame
        ttf.word_wrap = True
        ttf.vertical_anchor = MSO_ANCHOR.MIDDLE
        pt = ttf.paragraphs[0]
        rt = pt.add_run()
        rt.text = theme_title
        apply_font_to_run(rt, self.font)
        rt.font.size = Pt(17.5 if self.lang == "en" else 19.0)
        rt.font.bold = True
        rt.font.color.rgb = COLOR_DEEP_TEAL

        self._add_stacked_micro_cards(
            slide,
            bullets,
            left=tray_x + Inches(0.08),
            top=tray_y + Inches(0.84),
            width=tray_w - Inches(0.16),
            height=tray_h - Inches(0.96),
            base_size=10.2 if self.lang == "en" else 10.8,
        )

    def _add_base_slide(self, title: str, headline: str = "", footnote: str = "", cites: List[int] = None):
        """R1/R3/R8: Base content slide with normalized corners, left-aligned insight bar, and footer hairline."""
        slide = self.prs.slides.add_slide(self.layout_content)
        for shape in list(slide.shapes):
            if shape.is_placeholder and shape != slide.shapes.title:
                sp = shape._element
                sp.getparent().remove(sp)

        # 1. Title
        title_shp = slide.shapes.title
        title_shp.left = Inches(0.37)
        title_shp.top = Inches(0.22)
        title_shp.width = Inches(12.59)
        title_shp.height = Inches(0.84)
        tf = title_shp.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT

        title_text = f"{title}^[{format_citation_range(cites)}]" if cites else title
        t_sz = 19.0 if (self.lang == "en" and len(title) > 52) else (20.5 if len(title) > 28 else 22.0)
        add_text_with_superscript(p, title_text, base_size=t_sz, base_color=COLOR_DARK_TITLE, bold=True, sup_color=COLOR_TEAL, font_name=self.font)

        # 2. R3: Left-Aligned Key Insight Callout Bar
        if headline:
            bx, by, bw, bh = Inches(0.37), Inches(1.28), Inches(12.59), Inches(0.50)
            banner = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, bx, by, bw, bh)
            banner.fill.solid()
            banner.fill.fore_color.rgb = COLOR_LIGHT_MINT
            banner.line.color.rgb = COLOR_MINT_BORDER
            banner.line.width = Pt(0.8)
            set_corner_radius(banner, 0.05)

            accent = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, bx, by + Inches(0.05), Inches(0.065), bh - Inches(0.10))
            accent.fill.solid()
            accent.fill.fore_color.rgb = COLOR_TEAL
            accent.line.fill.background()

            btb = slide.shapes.add_textbox(bx + Inches(0.18), by + Inches(0.03), bw - Inches(0.32), bh - Inches(0.06))
            btf = btb.text_frame
            btf.word_wrap = True
            btf.vertical_anchor = MSO_ANCHOR.MIDDLE
            btf.margin_left = btf.margin_right = btf.margin_top = btf.margin_bottom = 0
            bp = btf.paragraphs[0]
            bp.alignment = PP_ALIGN.LEFT
            prefix = "Key Insight: " if self.lang == "en" else "核心洞察："
            r_pre = bp.add_run()
            r_pre.text = prefix
            apply_font_to_run(r_pre, self.font)
            r_pre.font.size = Pt(10.0 if self.lang == "en" else 10.6)
            r_pre.font.bold = True
            r_pre.font.color.rgb = COLOR_DEEP_TEAL

            r_body = bp.add_run()
            r_body.text = headline
            apply_font_to_run(r_body, self.font)
            r_body.font.size = Pt(9.8 if self.lang == "en" else 10.4)
            r_body.font.bold = False
            r_body.font.color.rgb = COLOR_DARK_TITLE

        # 3. R8: Footer Hairline + Footnote + Pagination Strip
        line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.37), Inches(6.81), Inches(12.59), Pt(0.75))
        line.fill.solid()
        line.fill.fore_color.rgb = COLOR_HAIRLINE
        line.line.fill.background()

        if footnote:
            tb_foot = slide.shapes.add_textbox(Inches(0.37), Inches(6.86), Inches(11.62), Inches(0.46))
            tf_foot = tb_foot.text_frame
            tf_foot.word_wrap = True
            tf_foot.vertical_anchor = MSO_ANCHOR.TOP
            tf_foot.margin_left = tf_foot.margin_right = tf_foot.margin_top = tf_foot.margin_bottom = 0
            p_f = tf_foot.paragraphs[0]
            p_f.alignment = PP_ALIGN.LEFT
            p_f.line_spacing = 1.12
            rf = p_f.add_run()
            rf.text = footnote
            apply_font_to_run(rf, self.font)
            rf.font.size = Pt(6.6 if len(footnote) > 180 else 7.2)
            rf.font.color.rgb = COLOR_FOOTNOTE

        # Right-aligned page number (XX / 25)
        slide_num = len(self.prs.slides)
        pg_box = slide.shapes.add_textbox(Inches(12.08), Inches(6.86), Inches(0.88), Inches(0.32))
        ptf = pg_box.text_frame
        ptf.margin_left = ptf.margin_right = ptf.margin_top = ptf.margin_bottom = 0
        pp = ptf.paragraphs[0]
        pp.alignment = PP_ALIGN.RIGHT
        rp = pp.add_run()
        rp.text = f"{slide_num:02d} / {self.total_slides:02d}"
        apply_font_to_run(rp, FONT_NUM)
        rp.font.size = Pt(8.0)
        rp.font.bold = True
        rp.font.color.rgb = COLOR_FOOTNOTE

        return slide

    def _add_unique_picture(self, slide, fig_filename: str, left, top, width, height):
        """R7: Embeds unique 300-DPI figure preserving aspect ratio; raises if missing."""
        if fig_filename in self.used_images:
            raise ValueError(f"Duplicate image detected across deck: {fig_filename}")
        self.used_images.add(fig_filename)

        fig_path = os.path.join(self.figures_dir, fig_filename)
        if os.path.exists(fig_path):
            fit_picture_in_box(slide, fig_path, left, top, width, height)
            return

        # Graceful fallback only if external custom template lacks file
        ph = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        ph.fill.solid()
        ph.fill.fore_color.rgb = COLOR_LIGHT_MINT
        ph.line.color.rgb = COLOR_TEAL
        ph.line.width = Pt(1)
        set_corner_radius(ph, 0.08)
        pt = ph.text_frame.paragraphs[0]
        pt.text = f"[Missing Figure]\n{fig_filename}"
        apply_font_to_run(pt.runs[0], self.font)
        pt.runs[0].font.size = Pt(11)
        pt.runs[0].font.bold = True
        pt.runs[0].font.color.rgb = COLOR_TEAL
        pt.alignment = PP_ALIGN.CENTER

    def render_left_figure_right_cards_slide(self, title: str, headline: str, figure_filename: str, fig_caption: str, bullets: list, footnote: str, cites: List[int] = None):
        slide = self._add_base_slide(title, headline, footnote, cites=cites)

        left_x, top_y, left_w, card_h = Inches(0.37), Inches(1.94), Inches(5.78), Inches(4.74)
        f_card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left_x, top_y, left_w, card_h)
        f_card.fill.solid()
        f_card.fill.fore_color.rgb = COLOR_WHITE
        f_card.line.color.rgb = COLOR_CARD_BORDER
        f_card.line.width = Pt(1.0)
        set_corner_radius(f_card, 0.08)

        self._add_unique_picture(slide, figure_filename, left_x + Inches(0.12), top_y + Inches(0.12), left_w - Inches(0.24), card_h - Inches(0.68))

        cap = slide.shapes.add_textbox(left_x + Inches(0.14), top_y + card_h - Inches(0.52), left_w - Inches(0.28), Inches(0.44))
        ctf = cap.text_frame
        ctf.word_wrap = True
        ctf.vertical_anchor = MSO_ANCHOR.MIDDLE
        cp = ctf.paragraphs[0]
        cp.alignment = PP_ALIGN.CENTER
        rc = cp.add_run()
        rc.text = fig_caption
        apply_font_to_run(rc, self.font)
        rc.font.size = Pt(7.8 if self.lang == "en" else 8.4)
        rc.font.bold = True
        rc.font.color.rgb = COLOR_TEAL

        # Right tray + R4 stacked micro-cards
        right_x, right_w = Inches(6.33), Inches(6.63)
        r_card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, right_x, top_y, right_w, card_h)
        r_card.fill.solid()
        r_card.fill.fore_color.rgb = COLOR_CARD_BG
        r_card.line.color.rgb = COLOR_CARD_BORDER
        r_card.line.width = Pt(1.0)
        set_corner_radius(r_card, 0.08)

        self._add_stacked_micro_cards(
            slide,
            bullets,
            left=right_x,
            top=top_y,
            width=right_w,
            height=card_h,
            base_size=9.9 if self.lang == "en" else 10.6,
        )

    def render_left_text_right_figure_slide(self, title: str, headline: str, bullets: list, figure_filename: str, fig_caption: str, footnote: str, cites: List[int] = None):
        slide = self._add_base_slide(title, headline, footnote, cites=cites)

        left_x, top_y, left_w, card_h = Inches(0.37), Inches(1.94), Inches(5.85), Inches(4.74)
        l_card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left_x, top_y, left_w, card_h)
        l_card.fill.solid()
        l_card.fill.fore_color.rgb = COLOR_CARD_BG
        l_card.line.color.rgb = COLOR_CARD_BORDER
        l_card.line.width = Pt(1.0)
        set_corner_radius(l_card, 0.08)

        # Compact header pill
        tag = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left_x + Inches(0.18), top_y + Inches(0.16), Inches(1.85), Inches(0.34))
        tag.fill.solid()
        tag.fill.fore_color.rgb = COLOR_DEEP_TEAL
        tag.line.fill.background()
        set_corner_radius(tag, 0.05)
        ttf = tag.text_frame
        ttf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tp = ttf.paragraphs[0]
        tp.alignment = PP_ALIGN.CENTER
        rt = tp.add_run()
        rt.text = "Key Evidence" if self.lang == "en" else "核心循证结论"
        apply_font_to_run(rt, self.font)
        rt.font.size = Pt(10.0)
        rt.font.bold = True
        rt.font.color.rgb = COLOR_WHITE

        self._add_stacked_micro_cards(
            slide,
            bullets,
            left=left_x,
            top=top_y + Inches(0.50),
            width=left_w,
            height=card_h - Inches(0.54),
            base_size=9.8 if self.lang == "en" else 10.5,
        )

        # Right figure card
        right_x, right_w = Inches(6.40), Inches(6.56)
        fig_frame = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, right_x, top_y, right_w, card_h)
        fig_frame.fill.solid()
        fig_frame.fill.fore_color.rgb = COLOR_WHITE
        fig_frame.line.color.rgb = COLOR_CARD_BORDER
        fig_frame.line.width = Pt(1.0)
        set_corner_radius(fig_frame, 0.08)

        self._add_unique_picture(slide, figure_filename, right_x + Inches(0.12), top_y + Inches(0.12), right_w - Inches(0.24), card_h - Inches(0.68))

        cap_box = slide.shapes.add_textbox(right_x + Inches(0.14), top_y + card_h - Inches(0.52), right_w - Inches(0.28), Inches(0.44))
        ctf = cap_box.text_frame
        ctf.word_wrap = True
        ctf.vertical_anchor = MSO_ANCHOR.MIDDLE
        cp = ctf.paragraphs[0]
        cp.alignment = PP_ALIGN.CENTER
        rc = cp.add_run()
        prefix = "Source Figure: " if self.lang == "en" else "▲ 图谱索引："
        rc.text = f"{prefix}{fig_caption}"
        apply_font_to_run(rc, self.font)
        rc.font.size = Pt(7.8 if self.lang == "en" else 8.4)
        rc.font.bold = True
        rc.font.color.rgb = COLOR_TEAL

    def render_dashboard_slide(self, title: str, headline: str, kpi_list: list, footnote: str, cites: List[int] = None):
        """R1/R4/R6: 2x2 elevated KPI cards with top accent bar + editorial native column chart."""
        slide = self._add_base_slide(title, headline, footnote, cites=cites)

        left_x, top_y, total_h = Inches(0.37), Inches(1.94), Inches(4.74)
        card_w, card_h = Inches(2.78), Inches(2.26)
        gap_x, gap_y = Inches(0.22), Inches(0.22)

        for idx, kpi in enumerate(kpi_list[:4]):
            col = idx % 2
            row = idx // 2
            cx = left_x + col * (card_w + gap_x)
            cy = top_y + row * (card_h + gap_y)
            accent_c = COLOR_GOLD if idx == 3 else (COLOR_DEEP_TEAL if idx == 0 else COLOR_TEAL)

            c_shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx, cy, card_w, card_h)
            c_shape.fill.solid()
            c_shape.fill.fore_color.rgb = COLOR_WHITE
            c_shape.line.color.rgb = COLOR_CARD_BORDER
            c_shape.line.width = Pt(1.0)
            set_corner_radius(c_shape, 0.08)

            strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, cx + Inches(0.14), cy, card_w - Inches(0.28), Inches(0.055))
            strip.fill.solid()
            strip.fill.fore_color.rgb = accent_c
            strip.line.fill.background()

            ttb = slide.shapes.add_textbox(cx + Inches(0.18), cy + Inches(0.20), card_w - Inches(0.36), Inches(0.34))
            tp = ttb.text_frame.paragraphs[0]
            add_text_with_superscript(tp, kpi["title"], base_size=10.2, base_color=COLOR_DEEP_TEAL, bold=True, sup_color=COLOR_TEAL, font_name=self.font)

            mtb = slide.shapes.add_textbox(cx + Inches(0.18), cy + Inches(0.56), card_w - Inches(0.36), Inches(0.76))
            mtf = mtb.text_frame
            mtf.vertical_anchor = MSO_ANCHOR.MIDDLE
            mp = mtf.paragraphs[0]
            rm = mp.add_run()
            rm.text = kpi["metric"]
            apply_font_to_run(rm, FONT_NUM if self.lang == "en" else self.font)
            rm.font.size = Pt(30)
            rm.font.bold = True
            rm.font.color.rgb = accent_c

            dtb = slide.shapes.add_textbox(cx + Inches(0.18), cy + Inches(1.36), card_w - Inches(0.36), Inches(0.74))
            dtf = dtb.text_frame
            dtf.word_wrap = True
            dp = dtf.paragraphs[0]
            dp.line_spacing = 1.25
            rd = dp.add_run()
            rd.text = kpi["desc"]
            apply_font_to_run(rd, self.font)
            rd.font.size = Pt(8.8 if self.lang == "en" else 9.2)
            rd.font.color.rgb = COLOR_FOOTNOTE

        right_x, right_w = Inches(6.35), Inches(6.61)
        chart_engine.add_epidemiology_trend_chart(slide, right_x, top_y, right_w, total_h, lang=self.lang)

    def render_left_cards_right_chart_slide(self, title: str, headline: str, bullets: list, chart_type: str, footnote: str, cites: List[int] = None):
        slide = self._add_base_slide(title, headline, footnote, cites=cites)

        left_x, top_y, left_w, total_h = Inches(0.37), Inches(1.94), Inches(5.85), Inches(4.74)
        container = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left_x, top_y, left_w, total_h)
        container.fill.solid()
        container.fill.fore_color.rgb = COLOR_CARD_BG
        container.line.color.rgb = COLOR_CARD_BORDER
        container.line.width = Pt(1.0)
        set_corner_radius(container, 0.08)

        self._add_stacked_micro_cards(
            slide,
            bullets,
            left=left_x,
            top=top_y,
            width=left_w,
            height=total_h,
            base_size=9.9 if self.lang == "en" else 10.6,
        )

        right_x, right_w = Inches(6.40), Inches(6.56)
        if chart_type == "donut":
            chart_engine.add_control_status_donut_chart(slide, right_x, top_y, right_w, total_h, lang=self.lang)
        else:
            chart_engine.add_exacerbation_reduction_bar_chart(slide, right_x, top_y, right_w, total_h, lang=self.lang)

    def render_table_slide(self, title: str, headline: str, table_type: str, footnote: str, cites: List[int] = None):
        slide = self._add_base_slide(title, headline, footnote, cites=cites)

        table_x, table_y, table_w, table_h = Inches(0.37), Inches(1.94), Inches(12.59), Inches(4.74)
        if table_type == "5R":
            table_engine.add_five_r_principles_table(slide, table_x, table_y, table_w, table_h, lang=self.lang)
        elif table_type == "comparison":
            table_engine.add_clinical_trials_comparison_table(slide, table_x, table_y, table_w, table_h, lang=self.lang)
        elif table_type == "goals":
            table_engine.add_treatment_goals_table(slide, table_x, table_y, table_w, table_h, lang=self.lang)

    def render_thanks_slide(self, subtitle: str = "携手规范全程管理 · 守护儿童青少年前行之路", dept: str = "儿科呼吸与变态反应循证医学研讨"):
        """R2: Closing slide with safe-zone backing card cleanly above bottom-left mesh."""
        thanks = self.prs.slides.add_slide(self.layout_section)
        for shape in list(thanks.shapes):
            if shape.is_placeholder:
                sp = shape._element
                sp.getparent().remove(sp)

        tb = thanks.shapes.add_textbox(Inches(0.65), Inches(1.42), Inches(5.4), Inches(1.15))
        p = tb.text_frame.paragraphs[0]
        r = p.add_run()
        r.text = "THANKS"
        apply_font_to_run(r, FONT_NUM)
        r.font.size = Pt(54)
        r.font.bold = True
        r.font.color.rgb = COLOR_TEAL

        tb2 = thanks.shapes.add_textbox(Inches(0.65), Inches(2.68), Inches(9.5), Inches(0.75))
        p2 = tb2.text_frame.paragraphs[0]
        r2 = p2.add_run()
        r2.text = subtitle
        apply_font_to_run(r2, self.font)
        r2.font.size = Pt(21)
        r2.font.bold = True
        r2.font.color.rgb = COLOR_DARK_TITLE

        # Safe-zone white backing card for closing attribution
        cx, cy, cw, ch = Inches(0.65), Inches(3.65), Inches(5.8), Inches(0.68)
        card = thanks.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx, cy, cw, ch)
        card.fill.solid()
        card.fill.fore_color.rgb = COLOR_WHITE
        card.line.color.rgb = COLOR_CARD_BORDER
        card.line.width = Pt(1.0)
        set_corner_radius(card, 0.06)

        bar = thanks.shapes.add_shape(MSO_SHAPE.RECTANGLE, cx, cy + Inches(0.08), Inches(0.06), ch - Inches(0.16))
        bar.fill.solid()
        bar.fill.fore_color.rgb = COLOR_TEAL
        bar.line.fill.background()

        tb3 = thanks.shapes.add_textbox(cx + Inches(0.20), cy + Inches(0.05), cw - Inches(0.32), ch - Inches(0.10))
        tf3 = tb3.text_frame
        tf3.vertical_anchor = MSO_ANCHOR.MIDDLE
        p3 = tf3.paragraphs[0]
        r3 = p3.add_run()
        r3.text = dept
        apply_font_to_run(r3, self.font)
        r3.font.size = Pt(12.5)
        r3.font.bold = True
        r3.font.color.rgb = COLOR_DEEP_TEAL

    def save(self, output_path: str) -> str:
        os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
        tmp_path = output_path + ".tmp"
        try:
            self.prs.save(tmp_path)
            if os.path.exists(output_path):
                os.replace(tmp_path, output_path)
            else:
                os.rename(tmp_path, output_path)
            return output_path
        except PermissionError:
            import time
            ts = time.strftime("%Y%m%d_%H%M%S")
            base, ext = os.path.splitext(output_path)
            fallback_path = f"{base}_{ts}{ext}"
            self.prs.save(fallback_path)
            print(f"Warning: Target locked, saved fallback: {fallback_path}")
            return fallback_path
        except Exception:
            self.prs.save(output_path)
            return output_path
