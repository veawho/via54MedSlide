"""
hybrid_generator.py - Advanced Medical Slide Deck Generator (Version 3.0)
Features:
- Deep Alignment with 幻灯模板.pptx (Layout 11111111111 for Content, Section Slide 1 for Cover/Agenda/Transitions/Thanks)
- Complete Cover (封面) and Table of Contents (目录) with real data and elegant typography
- 100% Unique Figures (Zero duplicate images across the deck)
- Native PowerPoint superscripts (baseline="30000") for all academic citations in titles & bullets
- Native editable PowerPoint charts & structured clinical tables in template palette
"""

import os
import re
from typing import List, Optional, Any
import pptx
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml import parse_xml

try:
    from . import chart_engine
    from . import table_engine
    from ..algo.typography import TypographyEngine
    from ..algo.layout_solver import LayoutSolver
    from ..algo.flexbox_engine import FlexNode, FlexboxSolver
except (ImportError, ValueError):
    try:
        from via54medslide.core import chart_engine
        from via54medslide.core import table_engine
        from via54medslide.algo.typography import TypographyEngine
        from via54medslide.algo.layout_solver import LayoutSolver
        from via54medslide.algo.flexbox_engine import FlexNode, FlexboxSolver
    except ImportError:
        try:
            from traework.ppt import chart_engine
            from traework.ppt import table_engine
            from traework.algo.typography import TypographyEngine
            from traework.algo.layout_solver import LayoutSolver
            from traework.algo.flexbox_engine import FlexNode, FlexboxSolver
        except ImportError:
            import chart_engine
            import table_engine
            TypographyEngine = None
            LayoutSolver = None
            FlexNode = None
            FlexboxSolver = None


# Theme Palette strictly aligned with 幻灯模板.pptx
COLOR_TEAL = RGBColor(52, 119, 133)         # #347785 Template Primary Teal
COLOR_GOLD = RGBColor(240, 179, 35)        # #F0B323 Template Accent Gold
COLOR_DARK_TITLE = RGBColor(34, 34, 34)    # #222222 Template Title Dark
COLOR_DARK_TEXT = RGBColor(55, 58, 54)     # #373A36 Template Subtitle/Body Dark
COLOR_LIGHT_MINT = RGBColor(234, 248, 246) # #EAF8F6 Template Mint Accent
COLOR_CARD_BG = RGBColor(246, 248, 251)    # #F6F8FB Light Card BG
COLOR_CARD_BORDER = RGBColor(218, 226, 235)# #DAE2EB Subtle Card Border
COLOR_WHITE = RGBColor(255, 255, 255)
COLOR_FOOTNOTE = RGBColor(120, 128, 140)   # #78808C Footnote Muted

FONT_MAIN = "微软雅黑"
FONT_NUM = "Arial"


def apply_font_to_run(run, font_name: Optional[str] = None):
    """Sets Latin and East Asian font properties for cross-platform PowerPoint fidelity."""
    f = font_name or FONT_MAIN
    run.font.name = f
    try:
        rPr = run._r.get_or_add_rPr()
        ea = rPr.find("{http://schemas.openxmlformats.org/drawingml/2006/main}ea")
        if ea is None:
            ea = parse_xml(f'<a:ea xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" typeface="{f}"/>')
            rPr.append(ea)
        else:
            ea.set("typeface", f)
    except Exception:
        pass


def apply_font_to_paragraph(p, font_name: Optional[str] = None):
    """Sets paragraph default font and updates all existing runs."""
    f = font_name or FONT_MAIN
    p.font.name = f
    for r in p.runs:
        apply_font_to_run(r, f)


def add_text_with_superscript(paragraph, text: str, base_size: float = 11.5, base_color: RGBColor = COLOR_DARK_TEXT, bold: bool = False, sup_color: RGBColor = COLOR_TEAL):
    """Parses text containing ^[...] markers and renders baseline='30000' superscripts with auto-shrink stability guard."""
    if TypographyEngine:
        text = TypographyEngine.clean_text(text)

    if len(text) > 85:
        base_size = max(base_size - 1.5, 9.0)
    elif len(text) > 65:
        base_size = max(base_size - 0.75, 10.0)

    parts = re.split(r'\^\[(.*?)\]', text)
    for i, part in enumerate(parts):
        if not part:
            continue
        r = paragraph.add_run()
        r.text = part
        apply_font_to_run(r, FONT_MAIN)
        if i % 2 == 1:
            r._r.get_or_add_rPr().set('baseline', '30000')
            r.font.size = Pt(base_size * 0.75)
            r.font.bold = True
            r.font.color.rgb = sup_color
        else:
            r.font.size = Pt(base_size)
            r.font.bold = bold
            r.font.color.rgb = base_color


def format_citation_range(cites: List[int]) -> str:
    """Formats [1, 2, 3, 9] into '1-3,9'."""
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
    def __init__(self, template_path: str, figures_dir: str, design_tokens: Any = None):
        self.template_path = template_path
        self.figures_dir = figures_dir
        self.prs = pptx.Presentation(template_path)
        self.used_images = set()
        if design_tokens:
            self.apply_design_tokens(design_tokens)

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
        if hasattr(tokens, "font_family") and tokens.font_family:
            FONT_MAIN = tokens.font_family
            try:
                table_engine.set_table_font(tokens.font_family)
                chart_engine.set_chart_font(tokens.font_family)
            except Exception:
                pass

        # Layouts
        self.layout_section = self.prs.slide_masters[0].slide_layouts[0] # Section Slide 1 (Cover/Agenda/Transition/Thanks)
        self.layout_content = self.prs.slide_masters[2].slide_layouts[0] # 11111111111 (Content slides with teal underline)

        # Retain Slide 0 (Cover) and Slide 1 (Agenda), drop the rest of sample slides
        while len(self.prs.slides) > 2:
            rId = self.prs.slides._sldIdLst[2].rId
            self.prs.part.drop_rel(rId)
            del self.prs.slides._sldIdLst[2]

    def setup_cover_slide(self, title: str, subtitle: str, dept: str = "儿科呼吸与变态反应循证医学研讨", date_str: str = "2026 年 9 月"):
        """Populates Slide 0 (Cover) with real titles and department info."""
        s0 = self.prs.slides[0]
        # Update group 8
        for shp in s0.shapes:
            if shp.shape_type == pptx.enum.shapes.MSO_SHAPE_TYPE.GROUP:
                subs = list(shp.shapes)
                if len(subs) >= 2:
                    # Title
                    tf0 = subs[0].text_frame
                    tf0.text = title
                    p0 = tf0.paragraphs[0]
                    p0.font.name = FONT_MAIN
                    p0.font.size = Pt(46)
                    p0.font.bold = True
                    p0.font.color.rgb = COLOR_TEAL
                    
                    # Subtitle
                    tf1 = subs[1].text_frame
                    tf1.text = subtitle
                    p1 = tf1.paragraphs[0]
                    p1.font.name = FONT_MAIN
                    p1.font.size = Pt(22)
                    p1.font.bold = True
                    p1.font.color.rgb = COLOR_DARK_TEXT

        # Add presentation metadata at bottom left
        tb = s0.shapes.add_textbox(Inches(0.26), Inches(3.6), Inches(8.0), Inches(0.8))
        tf = tb.text_frame
        p_dept = tf.paragraphs[0]
        p_dept.text = dept
        p_dept.font.name = FONT_MAIN
        p_dept.font.size = Pt(13)
        p_dept.font.bold = True
        p_dept.font.color.rgb = COLOR_TEAL

        p_date = tf.add_paragraph()
        p_date.text = date_str
        p_date.font.name = FONT_MAIN
        p_date.font.size = Pt(11)
        p_date.font.color.rgb = COLOR_FOOTNOTE

    def setup_agenda_slide(self, chapters: list):
        """Populates Slide 1 (CONTENT / 目录) with the 4 chapters."""
        s1 = self.prs.slides[1]
        for shp in list(s1.shapes):
            if '文本占位符' in shp.name or (shp.shape_type == pptx.enum.shapes.MSO_SHAPE_TYPE.TEXT_BOX and "CONTENT" not in shp.text):
                sp = shp._element
                sp.getparent().remove(sp)

        top_base = 2.4
        for idx, (num, title, sub) in enumerate(chapters):
            y = top_base + idx * 1.15
            # Number box
            nb = s1.shapes.add_textbox(Inches(4.7), Inches(y), Inches(1.2), Inches(0.8))
            np = nb.text_frame.paragraphs[0]
            np.text = num
            np.font.name = FONT_NUM
            np.font.size = Pt(32)
            np.font.bold = True
            np.font.color.rgb = COLOR_TEAL

            # Title & Sub box
            tb = s1.shapes.add_textbox(Inches(5.9), Inches(y + 0.05), Inches(6.9), Inches(0.9))
            p_t = tb.text_frame.paragraphs[0]
            p_t.text = title
            p_t.font.name = FONT_MAIN
            p_t.font.size = Pt(17.5)
            p_t.font.bold = True
            p_t.font.color.rgb = COLOR_DARK_TITLE

            p_s = tb.text_frame.add_paragraph()
            p_s.text = sub
            p_s.font.name = FONT_MAIN
            p_s.font.size = Pt(10.5)
            p_s.font.color.rgb = COLOR_FOOTNOTE

    def render_section_slide(self, part_label: str, subtitle: str, theme_title: str, bullets: list):
        """Renders Section Transition slide matching the template (Section Slide 1 layout)."""
        slide = self.prs.slides.add_slide(self.layout_section)
        for shp in list(slide.shapes):
            if shp.is_placeholder:
                sp = shp._element
                sp.getparent().remove(sp)

        # Left Part & Subtitle
        tb_left = slide.shapes.add_textbox(Inches(0.65), Inches(1.35), Inches(4.5), Inches(1.2))
        p1 = tb_left.text_frame.paragraphs[0]
        p1.text = part_label
        p1.font.name = FONT_NUM
        p1.font.size = Pt(48)
        p1.font.bold = True
        p1.font.color.rgb = COLOR_TEAL

        tb_sub = slide.shapes.add_textbox(Inches(0.65), Inches(2.7), Inches(4.5), Inches(1.0))
        p2 = tb_sub.text_frame.paragraphs[0]
        p2.text = subtitle
        p2.font.name = FONT_MAIN
        p2.font.size = Pt(24)
        p2.font.bold = True
        p2.font.color.rgb = COLOR_DARK_TEXT

        # Right Main Topic Card
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(5.6), Inches(1.8), Inches(7.0), Inches(4.5))
        card.fill.solid()
        card.fill.fore_color.rgb = COLOR_WHITE
        card.line.color.rgb = COLOR_CARD_BORDER
        card.line.width = Pt(1.5)

        tb_right = slide.shapes.add_textbox(Inches(5.9), Inches(2.05), Inches(6.4), Inches(4.0))
        tf = tb_right.text_frame
        tf.word_wrap = True
        p_title = tf.paragraphs[0]
        p_title.text = theme_title
        p_title.font.name = FONT_MAIN
        p_title.font.size = Pt(21)
        p_title.font.bold = True
        p_title.font.color.rgb = COLOR_TEAL
        p_title.space_after = Pt(14)

        for b in bullets:
            p = tf.add_paragraph()
            p.text = '•  '
            apply_font_to_run(p.runs[0], FONT_MAIN)
            p.runs[0].font.size = Pt(11.5)
            p.runs[0].font.color.rgb = COLOR_TEAL
            p.line_spacing = 1.3
            p.space_after = Pt(8)
            add_text_with_superscript(p, b, base_size=11.5, base_color=COLOR_DARK_TEXT, sup_color=COLOR_TEAL)

    def _add_base_slide(self, title: str, headline: str = "", footnote: str = "", cites: List[int] = None):
        """Creates a content slide on 11111111111 with native teal line and superscripts."""
        slide = self.prs.slides.add_slide(self.layout_content)
        for shape in list(slide.shapes):
            if shape.is_placeholder and shape != slide.shapes.title:
                sp = shape._element
                sp.getparent().remove(sp)

        # 1. Slide Title with Superscript Citation
        title_shp = slide.shapes.title
        title_shp.left = Inches(0.37)
        title_shp.top = Inches(0.23)
        title_shp.width = Inches(12.59)
        title_shp.height = Inches(0.86)

        tf = title_shp.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        p = tf.paragraphs[0]

        title_text = title
        if cites:
            sup_str = format_citation_range(cites)
            title_text = f"{title}^[{sup_str}]"

        add_text_with_superscript(p, title_text, base_size=22, base_color=COLOR_DARK_TITLE, bold=True, sup_color=COLOR_TEAL)

        # 2. Key Insight Banner
        if headline:
            banner = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.37), Inches(1.35), Inches(12.59), Inches(0.46))
            banner.fill.solid()
            banner.fill.fore_color.rgb = COLOR_LIGHT_MINT
            banner.line.color.rgb = RGBColor(208, 227, 224)
            banner.line.width = Pt(1)

            accent = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.37), Inches(1.35), Inches(0.08), Inches(0.46))
            accent.fill.solid()
            accent.fill.fore_color.rgb = COLOR_TEAL
            accent.line.fill.background()

            bp = banner.text_frame.paragraphs[0]
            bp.text = f"   核心洞察：{headline}"
            bp.font.name = FONT_MAIN
            bp.font.size = Pt(11)
            bp.font.bold = True
            bp.font.color.rgb = COLOR_DARK_TITLE

        # 3. Footnote
        if footnote:
            tb_foot = slide.shapes.add_textbox(Inches(0.37), Inches(6.85), Inches(12.59), Inches(0.45))
            tf_foot = tb_foot.text_frame
            tf_foot.word_wrap = True
            p_f = tf_foot.paragraphs[0]
            p_f.text = footnote
            p_f.font.name = FONT_MAIN
            p_f.font.size = Pt(8.5)
            p_f.font.color.rgb = COLOR_FOOTNOTE

        return slide

    def _add_unique_picture(self, slide, fig_filename: str, left, top, width, height):
        """Guarantees that each image is unique across the entire deck with missing-asset resilience."""
        if fig_filename in self.used_images:
            raise ValueError(f"CRITICAL ERROR: Duplicate image detected across deck! {fig_filename} has already been used.")
        self.used_images.add(fig_filename)

        fig_path = os.path.join(self.figures_dir, fig_filename)
        if os.path.exists(fig_path):
            try:
                slide.shapes.add_picture(fig_path, left, top, width, height)
                return
            except Exception as e:
                print(f"Warning: Corrupted image file {fig_path}: {e}")

        # Resilient fallback: render elegant placeholder card
        ph = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        ph.fill.solid()
        ph.fill.fore_color.rgb = COLOR_LIGHT_MINT
        ph.line.color.rgb = COLOR_TEAL
        ph.line.width = Pt(1)
        pt = ph.text_frame.paragraphs[0]
        pt.text = f"📊 [原刊循证图谱]\n{fig_filename}"
        pt.font.name = FONT_MAIN
        pt.font.size = Pt(11)
        pt.font.bold = True
        pt.font.color.rgb = COLOR_TEAL
        pt.alignment = PP_ALIGN.CENTER

    def render_left_figure_right_cards_slide(self, title: str, headline: str, figure_filename: str, fig_caption: str, bullets: list, footnote: str, cites: List[int] = None):
        slide = self._add_base_slide(title, headline, footnote, cites=cites)

        left_x = Inches(0.37)
        top_y = Inches(1.95)
        left_w = Inches(5.3)
        card_h = Inches(4.75)

        # Left figure card
        f_card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left_x, top_y, left_w, card_h)
        f_card.fill.solid()
        f_card.fill.fore_color.rgb = COLOR_WHITE
        f_card.line.color.rgb = COLOR_CARD_BORDER
        f_card.line.width = Pt(1)

        self._add_unique_picture(slide, figure_filename, left_x + Inches(0.15), top_y + Inches(0.15), left_w - Inches(0.3), card_h - Inches(0.85))

        cap = slide.shapes.add_textbox(left_x + Inches(0.1), top_y + card_h - Inches(0.65), left_w - Inches(0.2), Inches(0.55))
        cp = cap.text_frame.paragraphs[0]
        cp.text = fig_caption
        cp.font.name = FONT_MAIN
        cp.font.size = Pt(9.5)
        cp.font.bold = True
        cp.font.color.rgb = COLOR_TEAL
        cp.alignment = PP_ALIGN.CENTER

        # Right bullets card
        right_x = Inches(5.85)
        right_w = Inches(7.11)

        r_card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, right_x, top_y, right_w, card_h)
        r_card.fill.solid()
        r_card.fill.fore_color.rgb = COLOR_CARD_BG
        r_card.line.color.rgb = COLOR_CARD_BORDER
        r_card.line.width = Pt(1)

        tb = slide.shapes.add_textbox(right_x + Inches(0.3), top_y + Inches(0.25), right_w - Inches(0.6), card_h - Inches(0.5))
        tf = tb.text_frame
        tf.word_wrap = True

        for i, b in enumerate(bullets):
            p_b = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p_b.text = '•  '
            p_b.font.name = FONT_MAIN
            p_b.font.size = Pt(11.5)
            p_b.font.color.rgb = COLOR_TEAL
            p_b.line_spacing = 1.35
            p_b.space_after = Pt(10)
            add_text_with_superscript(p_b, b, base_size=11.5, base_color=COLOR_DARK_TEXT, sup_color=COLOR_TEAL)

    def render_left_text_right_figure_slide(self, title: str, headline: str, bullets: list, figure_filename: str, fig_caption: str, footnote: str, cites: List[int] = None):
        slide = self._add_base_slide(title, headline, footnote, cites=cites)

        left_x = Inches(0.37)
        top_y = Inches(1.95)
        left_w = Inches(5.8)
        card_h = Inches(4.75)

        # Left bullets card
        l_card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left_x, top_y, left_w, card_h)
        l_card.fill.solid()
        l_card.fill.fore_color.rgb = COLOR_CARD_BG
        l_card.line.color.rgb = COLOR_CARD_BORDER
        l_card.line.width = Pt(1)

        tag = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left_x + Inches(0.25), top_y + Inches(0.25), Inches(2.6), Inches(0.4))
        tag.fill.solid()
        tag.fill.fore_color.rgb = COLOR_TEAL
        tag.line.fill.background()
        tp = tag.text_frame.paragraphs[0]
        tp.text = "核心循证结论"
        tp.font.name = FONT_MAIN
        tp.font.size = Pt(12)
        tp.font.bold = True
        tp.font.color.rgb = COLOR_WHITE
        tp.alignment = PP_ALIGN.CENTER

        tb = slide.shapes.add_textbox(left_x + Inches(0.25), top_y + Inches(0.8), left_w - Inches(0.5), card_h - Inches(0.95))
        tf = tb.text_frame
        tf.word_wrap = True

        for i, b in enumerate(bullets):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.text = '•  '
            p.font.name = FONT_MAIN
            p.font.size = Pt(11.5)
            p.font.color.rgb = COLOR_TEAL
            p.line_spacing = 1.35
            p.space_after = Pt(10)
            add_text_with_superscript(p, b, base_size=11.5, base_color=COLOR_DARK_TEXT, sup_color=COLOR_TEAL)

        # Right figure card
        right_x = Inches(6.35)
        right_w = Inches(6.61)

        fig_frame = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, right_x, top_y, right_w, card_h)
        fig_frame.fill.solid()
        fig_frame.fill.fore_color.rgb = COLOR_WHITE
        fig_frame.line.color.rgb = COLOR_CARD_BORDER
        fig_frame.line.width = Pt(1)

        self._add_unique_picture(slide, figure_filename, right_x + Inches(0.15), top_y + Inches(0.15), right_w - Inches(0.3), card_h - Inches(0.85))

        cap_box = slide.shapes.add_textbox(right_x + Inches(0.1), top_y + card_h - Inches(0.65), right_w - Inches(0.2), Inches(0.55))
        cp = cap_box.text_frame.paragraphs[0]
        cp.text = f"▲ 原文图表索引：{fig_caption}"
        cp.font.name = FONT_MAIN
        cp.font.size = Pt(9.5)
        cp.font.bold = True
        cp.font.color.rgb = COLOR_TEAL
        cp.alignment = PP_ALIGN.CENTER

    def render_dashboard_slide(self, title: str, headline: str, kpi_list: list, footnote: str, cites: List[int] = None):
        slide = self._add_base_slide(title, headline, footnote, cites=cites)

        left_x = Inches(0.37)
        top_y = Inches(1.95)
        left_w = Inches(5.8)
        total_h = Inches(4.75)

        card_w = Inches(2.75)
        card_h = Inches(2.25)

        for idx, kpi in enumerate(kpi_list[:4]):
            col = idx % 2
            row = idx // 2
            cx = left_x + col * Inches(2.95)
            cy = top_y + row * Inches(2.45)

            c_shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx, cy, card_w, card_h)
            c_shape.fill.solid()
            c_shape.fill.fore_color.rgb = COLOR_CARD_BG
            c_shape.line.color.rgb = COLOR_CARD_BORDER
            c_shape.line.width = Pt(1)

            ttb = slide.shapes.add_textbox(cx + Inches(0.15), cy + Inches(0.12), card_w - Inches(0.3), Inches(0.3))
            tp = ttb.text_frame.paragraphs[0]
            add_text_with_superscript(tp, kpi["title"], base_size=11, base_color=COLOR_TEAL, bold=True)

            mtb = slide.shapes.add_textbox(cx + Inches(0.15), cy + Inches(0.42), card_w - Inches(0.3), Inches(0.8))
            mp = mtb.text_frame.paragraphs[0]
            mp.text = kpi["metric"]
            mp.font.name = FONT_NUM
            mp.font.size = Pt(28)
            mp.font.bold = True
            mp.font.color.rgb = COLOR_GOLD if idx == 3 else COLOR_TEAL

            dtb = slide.shapes.add_textbox(cx + Inches(0.15), cy + Inches(1.25), card_w - Inches(0.3), Inches(0.85))
            dtf = dtb.text_frame
            dtf.word_wrap = True
            dp = dtf.paragraphs[0]
            dp.text = kpi["desc"]
            dp.font.name = FONT_MAIN
            dp.font.size = Pt(9.5)
            dp.font.color.rgb = COLOR_FOOTNOTE

        right_x = Inches(6.35)
        right_w = Inches(6.61)
        chart_engine.add_epidemiology_trend_chart(slide, right_x, top_y, right_w, total_h)

    def render_left_cards_right_chart_slide(self, title: str, headline: str, bullets: list, chart_type: str, footnote: str, cites: List[int] = None):
        slide = self._add_base_slide(title, headline, footnote, cites=cites)

        left_x = Inches(0.37)
        top_y = Inches(1.95)
        left_w = Inches(5.8)
        total_h = Inches(4.75)

        container = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left_x, top_y, left_w, total_h)
        container.fill.solid()
        container.fill.fore_color.rgb = COLOR_CARD_BG
        container.line.color.rgb = COLOR_CARD_BORDER
        container.line.width = Pt(1)

        tb = slide.shapes.add_textbox(left_x + Inches(0.25), top_y + Inches(0.25), left_w - Inches(0.5), total_h - Inches(0.5))
        tf = tb.text_frame
        tf.word_wrap = True

        for i, b in enumerate(bullets):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.text = '•  '
            p.font.name = FONT_MAIN
            p.font.size = Pt(11.5)
            p.font.color.rgb = COLOR_TEAL
            p.line_spacing = 1.35
            p.space_after = Pt(12)
            add_text_with_superscript(p, b, base_size=11.5, base_color=COLOR_DARK_TEXT, sup_color=COLOR_TEAL)

        right_x = Inches(6.35)
        right_w = Inches(6.61)
        if chart_type == "donut":
            chart_engine.add_control_status_donut_chart(slide, right_x, top_y, right_w, total_h)
        else:
            chart_engine.add_exacerbation_reduction_bar_chart(slide, right_x, top_y, right_w, total_h)

    def render_table_slide(self, title: str, headline: str, table_type: str, footnote: str, cites: List[int] = None):
        slide = self._add_base_slide(title, headline, footnote, cites=cites)

        table_x = Inches(0.37)
        table_y = Inches(1.95)
        table_w = Inches(12.59)
        table_h = Inches(4.75)

        if table_type == "5R":
            table_engine.add_five_r_principles_table(slide, table_x, table_y, table_w, table_h)
        elif table_type == "comparison":
            table_engine.add_clinical_trials_comparison_table(slide, table_x, table_y, table_w, table_h)
        elif table_type == "goals":
            table_engine.add_treatment_goals_table(slide, table_x, table_y, table_w, table_h)

    def render_thanks_slide(self, subtitle: str = "携手规范全程管理 · 守护儿童青少年前行之路", dept: str = "儿科呼吸与变态反应循证医学研讨"):
        """Adds a dedicated THANKS closing slide matching Section Slide 1 layout."""
        thanks = self.prs.slides.add_slide(self.layout_section)
        for shape in list(thanks.shapes):
            if shape.is_placeholder:
                sp = shape._element
                sp.getparent().remove(sp)

        tb = thanks.shapes.add_textbox(Inches(0.65), Inches(1.39), Inches(4.6), Inches(1.25))
        p = tb.text_frame.paragraphs[0]
        p.text = "THANKS"
        p.font.name = FONT_NUM
        p.font.size = Pt(56)
        p.font.bold = True
        p.font.color.rgb = COLOR_TEAL

        tb2 = thanks.shapes.add_textbox(Inches(0.65), Inches(2.7), Inches(9.0), Inches(1.0))
        p2 = tb2.text_frame.paragraphs[0]
        p2.text = subtitle
        p2.font.name = FONT_MAIN
        p2.font.size = Pt(22)
        p2.font.bold = True
        p2.font.color.rgb = COLOR_DARK_TEXT

        tb3 = thanks.shapes.add_textbox(Inches(0.65), Inches(3.6), Inches(8.0), Inches(0.8))
        p3 = tb3.text_frame.paragraphs[0]
        p3.text = dept
        p3.font.name = FONT_MAIN
        p3.font.size = Pt(13)
        p3.font.color.rgb = COLOR_FOOTNOTE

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
            print(f"⚠️ 警告: 目标文件被外部程序锁定，已安全转存至备用路径: {fallback_path}")
            return fallback_path
        except Exception:
            self.prs.save(output_path)
            return output_path
        print(f"Successfully generated hybrid presentation with {len(self.prs.slides)} slides to {output_path}")
        print(f"Total distinct unique figures verified: {len(self.used_images)}")
