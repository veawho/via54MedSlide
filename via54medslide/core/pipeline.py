"""
pipeline.py - Bilingual Core Orchestration Pipeline for MedSlide v2.0
Supports lang="zh" and lang="en" directly from the single Executive Layout Engine.
"""

import io
import os
import re
import shutil
import zipfile
from typing import Optional, Any

try:
    from .citation_db import CitationDB
    from .generator import (
        HybridMedicalDeckGenerator,
        COLOR_TEAL,
        COLOR_DEEP_TEAL,
        COLOR_DARK_TEXT,
        COLOR_WHITE,
    )
    from . import table_engine
except ImportError:
    from citation_db import CitationDB
    from generator import (
        HybridMedicalDeckGenerator,
        COLOR_TEAL,
        COLOR_DEEP_TEAL,
        COLOR_DARK_TEXT,
        COLOR_WHITE,
    )
    import table_engine

from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor

COLOR_ZEBRA = RGBColor(244, 250, 250)

TOPIC_MAP_ZH = {
    1: "全球哮喘患病率网络调查 (GAN I 期)",
    2: "中国儿童支气管哮喘防治指南 (2025版)",
    3: "全球哮喘网络 (GAN) 调研标准与流行病学",
    4: "中国儿童吸入变应原致敏流行病学特征",
    5: "青少年电子烟暴露与哮喘关联 Meta 分析",
    6: "儿童青少年肥胖相关哮喘发病机制与表型",
    7: "久坐生活方式与环境烟草烟雾暴露危险因素",
    8: "室内外环境交通空气污染与儿童哮喘发作",
    9: "家庭烹饪燃料与儿童呼吸道症状相关性",
    10: "基层医疗机构儿童肺功能开展与诊断偏差",
    11: "年幼儿童喘息发作鉴别与肺功能检测难点",
    12: "欧洲呼吸学会 (ERS) 儿童哮喘诊断指南",
    13: "国际儿童哮喘长期规范监测与随访共识",
    14: "中国29城市家长知信行 (KAP) 现状调查",
    15: "青春期支气管哮喘的临床管理与心理特征",
    16: "中国儿童哮喘控制现状与依从性调查",
    17: "学龄期哮喘控制不良与医疗资源消耗",
    18: "儿童哮喘健康相关生活质量 (HRQoL) 评估",
    19: "控制状态对患儿学校缺课与学业成绩影响",
    20: "患儿自评与监护人报告生活质量一致性",
    21: "儿童哮喘监护人误工等间接社会经济负担",
    22: "持续性儿童哮喘肺功能增长与衰退轨迹 (NEJM)",
    23: "Lancet 综述：儿童期肺功能决定成年水平",
    24: "异常轨迹向成年固定气流受限进展机制",
    25: "儿童哮喘异常轨迹与成年期 COPD 发生风险 (NEJM)",
    26: "儿童期起病哮喘延续至成年期长期队列 (NEJM)",
    27: "儿童哮喘患者成年期持续气道高反应性预后",
    28: "早期且准确诊断是实施早期规范干预的前提",
    29: "START 研究：轻度持续哮喘早期低剂量布地奈德 (Lancet)",
    30: "START 研究 5 年随访：早期抗炎持久肺功能获益",
    31: "CAMP 研究：4-6年长期维持治疗与生长发育安全性 (NEJM)",
    32: "吸入糖皮质激素对长期肺功能获益系统评价",
    33: "CARE 试验：儿童轻度哮喘抗炎缓解降低45%发作 (Lancet 2025)",
    34: "儿童喘息性疾病合理用药指南 (5R 原则)",
    35: "儿童吸入装置选择、吸气流速与共悬浮递送",
    36: "青少年哮喘管理及向成人过渡管理中国专家建议",
}

TOPIC_MAP_EN = {
    1: "GAN Phase I global prevalence survey",
    2: "Chinese pediatric asthma guideline (2025 ed.)",
    3: "GAN survey protocol and global epidemiology",
    4: "Aeroallergen sensitization in Chinese children",
    5: "E-cigarette use and teen asthma meta-analysis",
    6: "Obesity-related asthma mechanisms & phenotypes",
    7: "Sedentary behavior & tobacco smoke risks",
    8: "Traffic & indoor air pollution in asthma flares",
    9: "Household cooking fuels & respiratory symptoms",
    10: "Primary-care spirometry & diagnostic gaps",
    11: "Preschool wheeze & spirometry barriers",
    12: "ERS diagnostic guideline for pediatric asthma",
    13: "Global consensus on pediatric asthma monitoring",
    14: "Parent KAP survey across 29 Chinese cities",
    15: "Adolescent asthma care & psychology",
    16: "Asthma control & adherence in China",
    17: "Poor control & healthcare utilization",
    18: "Pediatric asthma HRQoL assessment",
    19: "Control status, absenteeism & school impact",
    20: "Child vs caregiver HRQoL agreement",
    21: "Caregiver work loss & indirect costs",
    22: "Lung growth & decline trajectories (NEJM)",
    23: "Lancet review: childhood roots of adult lungs",
    24: "Pathways to adult fixed airflow obstruction",
    25: "Abnormal trajectories & adult COPD risk (NEJM)",
    26: "Childhood asthma persistence cohort (NEJM)",
    27: "Persistent adult AHR prognosis",
    28: "Early accurate diagnosis enables intervention",
    29: "START: early low-dose budesonide (Lancet)",
    30: "START 5-yr follow-up: durable lung gains",
    31: "CAMP: 4–6 yr maintenance & height safety (NEJM)",
    32: "Systematic review: ICS & long-term FEV1",
    33: "CARE: AIR cuts flares 45% (Lancet 2025)",
    34: "5R rational prescribing in pediatric wheeze",
    35: "Device selection, PIFR & co-suspension",
    36: "Chinese expert consensus on adult transition",
}

ZH_CITE_EN_OVERRIDE = {
    2: ("Respiratory Group, Chin Pediatr Soc", "Respiratory Group, Chin Pediatr Soc. Chin J Pediatr. 2025;63(4):324-337"),
    15: ("Han P, et al.", "Han P, et al. Management of adolescent asthma. Chin J Appl Clin Pediatr. 2022;37(15):1190-1193"),
    34: ("Shen KL", "Shen KL. Chin J Appl Clin Pediatr. 2018;33(19):1460-1472"),
    36: ("Pediatric Comm., CMEA", "Pediatric Committee, China Med Educ Assoc. Adolescent asthma transition consensus. Chin J Appl Clin Pediatr. 2023;38(2):93-103"),
}


def _resolve_default_figures_dir(lang: str = "zh") -> str:
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    candidate = os.path.join(root, "templates_and_assets", f"figures_{lang}")
    if os.path.isdir(candidate):
        return candidate
    return os.path.join(root, "templates_and_assets", "figures_zh")


def _format_fn(db: CitationDB, indices: list, lang: str = "zh") -> str:
    if lang == "zh":
        return db.format_footnote(indices)
    parts = []
    for idx in sorted(set(indices)):
        if idx in ZH_CITE_EN_OVERRIDE:
            c = ZH_CITE_EN_OVERRIDE[idx][1]
        else:
            c = db.get_citation(idx) or ""
        if c:
            parts.append(f"{idx}. {c}")
    return "  //  ".join(parts)


def add_reference_appendix_slide(gen, db, start_idx, end_idx, title, lang: str = "zh"):
    """R5: Compact header + evenly distributed 18-row citation index table with MSO_ANCHOR.MIDDLE."""
    is_en = lang == "en"
    font = "Arial" if is_en else "微软雅黑"
    hl = (
        "Strict 1:1 traceability mapping across all 36 guidelines and clinical studies"
        if is_en
        else "全套 36 篇中外权威指南与重磅文献严格 1:1 溯源对照映射"
    )
    fn = (
        "Note: Reference IDs match in-slide superscripts 1:1 for cross-slide traceability"
        if is_en
        else "注：文献编号与正文角标索引完全一致；支持双向跨页交叉溯源"
    )
    slide = gen._add_base_slide(title, headline=hl, footnote=fn)

    rows = (end_idx - start_idx + 1) + 1
    cols = 4
    table_x, table_y, table_w, table_h = Inches(0.37), Inches(1.92), Inches(12.59), Inches(4.78)

    shape = slide.shapes.add_table(rows, cols, table_x, table_y, table_w, table_h)
    table = shape.table
    table.columns[0].width = int(table_w * 0.05)
    table.columns[1].width = int(table_w * 0.21)
    table.columns[2].width = int(table_w * 0.45)
    table.columns[3].width = int(table_w * 0.29)
    table_engine._distribute_row_heights(table, table_h, int(Inches(0.33)))

    headers = (
        ["ID", "Lead Author / Source", "Full Academic Citation", "Mapped Slide Topic"]
        if is_en
        else ["编号", "第一作者 / 出处", "完整学术文献引文 (Citation)", "对应幻灯片核心论题"]
    )
    for j, h in enumerate(headers):
        table_engine.style_table_cell(
            table.cell(0, j), h, font_size=8.0, is_header=True, align=PP_ALIGN.CENTER,
            bg_color=COLOR_TEAL, font_name=font, pad_lr=4.5, pad_tb=1.5
        )

    tmap = TOPIC_MAP_EN if is_en else TOPIC_MAP_ZH
    for i, num in enumerate(range(start_idx, end_idx + 1)):
        row_idx = i + 1
        if is_en and num in ZH_CITE_EN_OVERRIDE:
            short_author, cite = ZH_CITE_EN_OVERRIDE[num]
        else:
            cite = db.get_citation(num) or ""
            short_author = cite.split(".")[0] if "." in cite else f"Ref {num}"
        topic = tmap.get(num, "Clinical Evidence" if is_en else "临床循证依据")
        bg = COLOR_ZEBRA if i % 2 == 1 else COLOR_WHITE

        table_engine.style_table_cell(table.cell(row_idx, 0), str(num), font_size=6.8, bold=True, align=PP_ALIGN.CENTER, bg_color=bg, text_color=COLOR_DEEP_TEAL, font_name=font, pad_lr=2.5, pad_tb=1.0)
        table_engine.style_table_cell(table.cell(row_idx, 1), short_author, font_size=6.5, bg_color=bg, text_color=COLOR_DARK_TEXT, font_name=font, pad_lr=4.5, pad_tb=1.0)
        table_engine.style_table_cell(table.cell(row_idx, 2), cite, font_size=6.1, bg_color=bg, text_color=COLOR_DARK_TEXT, font_name=font, pad_lr=4.5, pad_tb=1.0)
        table_engine.style_table_cell(table.cell(row_idx, 3), topic, font_size=6.5, bold=True, bg_color=bg, text_color=COLOR_DEEP_TEAL, font_name=font, pad_lr=4.5, pad_tb=1.0)


def _scrub_english_metadata_cjk(pptx_path: str) -> None:
    """Replaces leftover template master/layout/theme/docProps CJK inside EN PPTX."""
    cjk_re = re.compile(r"[\u4e00-\u9fff]")
    reps = [
        ("单击此处编辑母版标题样式", "Click to edit Master title style"),
        ("单击此处编辑母版副标题样式", "Click to edit Master subtitle style"),
        ("单击此处编辑母版文本样式", "Click to edit Master text styles"),
        ("内容占位符", "Content Placeholder"),
        ("文本占位符", "Text Placeholder"),
        ("标题占位符", "Title Placeholder"),
        ("日期占位符", "Date Placeholder"),
        ("页脚占位符", "Footer Placeholder"),
        ("页眉占位符", "Header Placeholder"),
        ("灯片编号占位符", "Slide Number Placeholder"),
        ("幻灯片编号", "Slide Number"),
        ("标题文本", "Title Text"),
        ("正文级别", "Body Level"),
        ("二级", "Second level"),
        ("三级", "Third level"),
        ("四级", "Fourth level"),
        ("五级", "Fifth level"),
        ("幻灯片", "Slide"),
        ("客户指定幻灯模版", "Custom Template"),
        ("微软雅黑", "Arial"),
        ("宋体", "Arial"),
        ("微軟正黑體", "Arial"),
        ("华文楷体", "Arial"),
        ("新細明體", "Arial"),
        ("等线", "Arial"),
        ("游", "Arial"),
        ("默认节", "Default Section"),
        ("自定义", "Custom"),
        ("主题", "Theme"),
        ("中度样式", "Medium Style"),
        ("强调", "Accent"),
        ("无样式", "No Style"),
        ("网格型", "Table Grid"),
        ("宽屏", "Widescreen"),
        ("演示文稿", "Presentation"),
        ("已用的字体", "Used Fonts"),
        ("嵌入", "Embedded"),
        ("丸", "M"),
        ("潘潘", "Editor"),
        ("潘", "E"),
        ("我国约有", "approx."),
        ("表现为不同的表型和内型", "diverse phenotypes"),
        ("万成年人罹患哮喘", "adults live with asthma"),
        ("且患病率持续攀升", "rising prevalence"),
        ("中国哮喘经济负担位列全球前三", "high asthma burden"),
        ("全球哮喘经济负担沉重", "heavy global asthma burden"),
        ("全球哮喘负担形势严峻", "global asthma burden"),
        ("哮喘具有高度异质性", "asthma is heterogeneous"),
        ("哮喘是一种需要长期规范管理的慢性气道炎症性疾病", "chronic inflammatory airway disease"),
        ("再顺一下", "reviewed"),
        ("尽量通篇读下来是通畅的", "smooth reading"),
        ("已经通篇修改", "revised"),
        ("通篇", "full"),
        ("服务器", "server"),
        ("标题", "Title"),
        ("组合", "Group"),
        ("图片", "Figure"),
    ]
    def clean(s: str) -> str:
        for old, new in reps:
            if old in s:
                s = s.replace(old, new)
        return s

    tmp = pptx_path + ".en_clean.tmp"
    with zipfile.ZipFile(pptx_path, "r") as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for info in zin.infolist():
            data = zin.read(info.filename)
            if info.filename.endswith(".xlsx"):
                bio_in, bio_out = io.BytesIO(data), io.BytesIO()
                with zipfile.ZipFile(bio_in, "r") as xzin, zipfile.ZipFile(bio_out, "w", zipfile.ZIP_DEFLATED) as xzout:
                    for xi in xzin.infolist():
                        xd = xzin.read(xi.filename)
                        if xi.filename.endswith(".xml"):
                            xt = xd.decode("utf-8", "ignore")
                            if cjk_re.search(xt):
                                xd = clean(xt).encode("utf-8")
                        xzout.writestr(xi, xd)
                data = bio_out.getvalue()
            elif info.filename.endswith(".xml"):
                txt = data.decode("utf-8", "ignore")
                if cjk_re.search(txt):
                    data = clean(txt).encode("utf-8")
            zout.writestr(info, data)
    os.replace(tmp, pptx_path)


def generate_deck(
    template_path: str,
    refs_path: str,
    output_path: str,
    figures_dir: Optional[str] = None,
    copy_desktop: bool = False,
    lang: str = "zh",
) -> str:
    """Generates the complete, v2.0 25-slide bilingual medical presentation."""
    is_en = lang == "en"
    if not figures_dir:
        figures_dir = _resolve_default_figures_dir("en" if is_en else "zh")

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    db = CitationDB(refs_path)
    gen = HybridMedicalDeckGenerator(template_path, figures_dir, lang="en" if is_en else "zh", total_slides=25)

    # Slide 1: Cover
    if is_en:
        gen.setup_cover_slide(
            title="Comprehensive Pediatric & Adolescent Asthma Care",
            subtitle="From Epidemiology and Lung Trajectories to Standardized Care",
            dept="Evidence-Based Pediatric Pulmonology & Allergy Symposium",
            date_str="September 2026",
        )
        chapters = [
            ("01", "Landscape — Pediatric & Adolescent Asthma Burden", "Rising Prevalence | Five Key Risk Factors | Diagnostic Gaps | Disease Burden"),
            ("02", "Early Action — Why Early Intervention Matters", "Lung Function Trajectories | Adult Persistence | START, CAMP & CARE Evidence"),
            ("03", "Care Pathways — Stepwise Therapy & Device Selection", "GINA & Chinese Goals | 5R Principles | Device Matching | Closed Triple Therapy"),
            ("04", "Appendix — 36 Guidelines & Landmark Clinical Citations", "1:1 traceability index linking all 36 references to slide topics"),
        ]
    else:
        gen.setup_cover_slide(
            title="儿童及青少年哮喘全程管理",
            subtitle="从流行病学认知、远期轨迹至规范化综合干预",
            dept="儿科呼吸与变态反应循证医学研讨",
            date_str="2026 年 9 月",
        )
        chapters = [
            ("01", "审时度势 —— 儿童及青少年哮喘的疾病现状", "流行病学攀升趋势 | 五大核心危险因素 | 基层诊断瓶颈与未满足需求 | 疾病多维负担"),
            ("02", "把握先机 —— 儿童及青少年哮喘早期干预的价值", "儿童期肺功能发育轨迹 | 成年期持续不缓解风险 | START / CAMP / CARE 循证获益"),
            ("03", "因病制宜 —— 治疗路径升级与吸入装置合理选择", "GINA与中国指南目标 | 5R合理用药原则 | 阶梯治疗装置匹配 | 闭合三联创新突破"),
            ("04", "循证附录 —— 36 篇中外权威指南与重磅文献全景索引", "全套 36 篇循证医学文献与幻灯片论题 1:1 溯源映射对照表"),
        ]
    gen.setup_agenda_slide(chapters)

    # Part 1 — Slide 3
    if is_en:
        gen.render_section_slide("PART 01", "Landscape", "Current Landscape of Pediatric Asthma", [
            "Epidemiology: 1 in 10 children wheeze globally; China prevalence climbed to 14.6%",
            "Five Key Risks: Allergens, e-cigarettes, obesity, secondhand smoke, and air pollution",
            "Unmet Needs: Limited primary-care spirometry and preschool diagnostic hurdles",
            "Adolescent Challenges: Risk behaviors, mood disorders, and sharp drops in adherence",
            "Multidimensional Burden: ED visits, missed school, lower QoL, and future lung decline",
        ])
    else:
        gen.render_section_slide("PART 01", "审时度势", "儿童及青少年哮喘的疾病现状", [
            "流行病学现状：全球每 10 人即有 1 人喘息，中国患病率持续攀升至 14.6%",
            "五大核心危险因素：变应原致敏、电子烟流行、儿童肥胖、二手烟与空气污染",
            "未满足医疗需求：基层肺功能开展严重不足，学龄前与低龄段诊断鉴别瓶颈",
            "青春期特殊挑战：危险行为、心理情绪障碍频发与吸入治疗依从性断崖式下滑",
            "多维度疾病负担：急性发作资源消耗、就学缺课、生活质量下降与远期肺损害",
        ])

    # Slide 4: Dashboard (Refs 1, 2, 3, 9)
    if is_en:
        kpis = [
            {"title": "Global Cohort (GAN I)^[1,3]", "metric": "119.8K", "desc": "27 centers in 14 countries: 74K teens (13–14 yr) and 45K children (6–7 yr)"},
            {"title": "Annual Wheeze Rate^[1]", "metric": "1 / 10", "desc": "About 1 in 10 children in both age groups had wheezing in the past 12 months"},
            {"title": "Urban China (2010)^[2]", "metric": "3.02%", "desc": "Cumulative prevalence (0–14 yr) rose from 1.09% (1990) to 3.02% (2010)"},
            {"title": "Shanghai Survey (2019)^[2,9]", "metric": "14.6%", "desc": "Multicenter ISAAC survey shows sharp preschool rise; cooking fuels add burden"},
        ]
        gen.render_dashboard_slide(
            "Rising Prevalence of Pediatric & Adolescent Asthma",
            "Pediatric asthma prevalence continues rising globally and in China, ranking top 10 in burden (ages 5–14)",
            kpis, _format_fn(db, [1, 2, 3, 9], "en"), cites=[1, 2, 3, 9]
        )
    else:
        kpis = [
            {"title": "全球受试队列 (GAN I)^[1,3]", "metric": "11.98万", "desc": "覆盖 14 个国家 27 个中心，涵盖 13–14 岁青少年 7.4 万名与 6–7 岁儿童 4.5 万名"},
            {"title": "年喘息发生率^[1]", "metric": "1 / 10", "desc": "两个儿童年龄组中，平均约每 10 人即有 1 人在过去 12 个月内出现喘息症状"},
            {"title": "全国城市患病率 (2010)^[2]", "metric": "3.02%", "desc": "0–14 岁城市儿童哮喘累积患病率从 1990 年 1.09% 持续翻倍攀升至 3.02%"},
            {"title": "上海近期调查 (2019)^[2,9]", "metric": "14.6%", "desc": "ISAAC 多中心调查显示学龄前儿童累积患病率显著上升，烹饪燃料暴露加剧负担"},
        ]
        gen.render_dashboard_slide(
            "儿童及青少年哮喘的患病率及其上升趋势",
            "全球与我国儿童青少年哮喘患病率持续上升，位列 5–14 岁疾病负担前十位病因",
            kpis, _format_fn(db, [1, 2, 3, 9], "zh"), cites=[1, 2, 3, 9]
        )

    # Slide 5: Risk Factors
    if is_en:
        gen.render_left_figure_right_cards_slide(
            "Five Key Risk Factors for Pediatric Asthma",
            "Allergens, e-cigarettes, obesity, secondhand smoke, and pollution jointly drive AHR and flares",
            "fig_reyes_obesity_immune_mech.png",
            "Obesity & metabolic inflammation pathways in pediatric asthma (Reyes-Angel, 2022)",
            [
                "Aeroallergen sensitization: Dust mites, pollen, and fungi trigger allergic airway inflammation (Li J, 2013)^[4]",
                "E-cigarette use: Meta-analysis links teen vaping to asthma; nicotine aerosols irritate airways (Li X, 2022)^[5]",
                "Obesity phenotype: Adipose cytokines (TNF-α, IL-6) drive non-eosinophilic, harder-to-treat narrowing (Reyes-Angel, 2022)^[6]",
                "Sedentary habits & ETS: Secondhand/thirdhand smoke and low activity raise AHR and flare risk (Gashi V, 2025)^[7]",
                "Air pollution: Traffic PM2.5, NO2, and cooking fumes injure airway epithelium and worsen inflammation (Jerrett M, 2008)^[8]",
            ],
            _format_fn(db, [4, 5, 6, 7, 8], "en"), cites=[4, 5, 6, 7, 8]
        )
    else:
        gen.render_left_figure_right_cards_slide(
            "儿童及青少年哮喘的五大相关危险因素",
            "变应原致敏、电子烟、肥胖、二手烟及空气污染构成了儿童气道高反应性与急性发作的多重诱因",
            "fig_reyes_obesity_immune_mech.png",
            "Lancet 子刊图谱示意：肥胖与代谢炎症通路 (Reyes-Angel, 2022)",
            [
                "吸入变应原致敏：尘螨、花粉与真菌等是诱发儿童气道过敏性炎症的核心启动因子 (Li J, 2013)^[4]",
                "电子烟流行风险：Meta 分析证实青少年电子烟暴露与哮喘发病显著相关 (Li X, 2022)^[5]",
                "肥胖相关表型：脂肪组织释放 TNF-α、IL-6 等促炎因子，诱发难治性非嗜酸气道狭窄 (Reyes-Angel, 2022)^[6]",
                "久坐与环境烟草烟雾：室内二手烟暴露与缺乏锻炼显著增加气道高反应性与发作风险 (Gashi V, 2025)^[7]",
                "室内外空气污染：交通源性 PM2.5、NO2 及烹饪废气直接损伤气道上皮屏障加剧炎症 (Jerrett M, 2008)^[8]",
            ],
            _format_fn(db, [4, 5, 6, 7, 8], "zh"), cites=[4, 5, 6, 7, 8]
        )

    # Slide 6: Unmet Needs
    if is_en:
        gen.render_left_figure_right_cards_slide(
            "Unmet Medical Needs in Pediatric Asthma",
            "Limited spirometry access, preschool diagnostic hurdles, and low caregiver KAP delay standard care",
            "fig_gaillard_diagnostic_algorithm.png",
            "ERS stepwise diagnostic algorithm for ages 5–16 (Gaillard, 2021)",
            [
                "Diagnostic gaps: Variable airflow limitation is objective proof; scarce primary-care spirometry drives bias (Li F, 2013)^[10]",
                "Preschool testing barriers: Young children struggle with forced spirometry, blurring wheeze vs early asthma (Ayuk, 2017)^[11]",
                "Follow-up gaps: ERS and global consensus urge longitudinal tracking, yet continuous monitoring lags (Gaillard 2021^[12], Papadopoulos 2024^[13])",
                "Low caregiver literacy: Only 18.31% of parents across 29 Chinese cities meet KAP targets, hurting adherence (Zhao J, 2013)^[14]",
                "Low specialist referral: Only ~2% of uncontrolled patients aged 6–17 reach specialist care, missing early windows^[2]",
            ],
            _format_fn(db, [2, 10, 11, 12, 13, 14], "en"), cites=[2, 10, 11, 12, 13, 14]
        )
    else:
        gen.render_left_figure_right_cards_slide(
            "儿童及青少年哮喘未满足的医疗需求",
            "基层肺功能普及不足、低龄诊断困难与照顾者认知薄弱，阻碍了儿童哮喘的早期规范管理",
            "fig_gaillard_diagnostic_algorithm.png",
            "欧洲呼吸学会 (ERS) 5–16 岁儿童哮喘阶梯诊断决策路径 (Gaillard, 2021)",
            [
                "识别与诊断环节薄弱：可变气流受限是客观依据，基层肺功能检查开展不足是主要偏差 (Li F, 2013)^[10]",
                "低龄段特殊配合难点：年幼儿童难以配合用力肺功能，学龄前喘息与早期哮喘难鉴别 (Ayuk, 2017)^[11]",
                "国际共识规范随访不足：ERS 指南强调动态随访，但长期连续监测仍是临床薄弱环节 (Gaillard 2021^[12], Papadopoulos 2024^[13])",
                "照顾者疾病认知匮乏：29 城市调查显示仅 18.31% 家长知信行 (KAP) 达标，影响依从性 (Zhao J, 2013)^[14]",
                "专科转诊率极低：6–17 岁控制不佳患儿中，实际转诊至专科医师者仅约 2%^[2]",
            ],
            _format_fn(db, [2, 10, 11, 12, 13, 14], "zh"), cites=[2, 10, 11, 12, 13, 14]
        )

    # Slide 7: Adolescent Transition & Behavior
    if is_en:
        gen.render_left_figure_right_cards_slide(
            "Adolescent Asthma Challenges & Transition Care",
            "Adolescence brings falling adherence and mood hurdles, requiring structured pediatric-to-adult transition",
            "template_s8_图片 33.png",
            "Adherence drop-off trajectory & four key adolescent drivers",
            [
                "Risk behaviors & mood issues: Rising autonomy without literacy increases smoking, missed doses, anxiety, and depression^[15]",
                "Inhaler misuse: Skipping spacers or altering technique drives steep adherence drop-offs in teens^[15]",
                "Multidisciplinary support: Pair counseling, peer groups, and digital tracking to build teen self-management^[36]",
                "Adult-care transition: Standardize ages 12–17 handoff pathways to keep records, therapy, and follow-up seamless^[36]",
            ],
            _format_fn(db, [15, 36], "en"), cites=[15, 36]
        )
    else:
        gen.render_left_figure_right_cards_slide(
            "青春期哮喘的特殊挑战与向成人过渡管理",
            "青春期生理心理重塑伴随显著的依从性下滑与情绪障碍，需建立标准化的儿科至成人过渡路径",
            "template_s8_图片 33.png",
            "儿童向青春期过渡依从性落差与四大核心驱动因素示意",
            [
                "高危行为与心理障碍频发：独立意识增强但健康素养不足，更易出现吸烟、拒药及焦虑抑郁情绪^[15]",
                "吸入装置错误使用率高：随意更换吸入技巧或不按医嘱使用储雾罐，依从性断崖式下滑^[15]",
                "建立多学科全程支持体系：将心理疏导、同伴支持与数字化随访纳入日常管理，强化自我照顾能力^[36]",
                "规范过渡至成人呼吸科：建立 12–17 岁标准化转诊路径，确保档案、用药与监测无缝衔接^[36]",
            ],
            _format_fn(db, [15, 36], "zh"), cites=[15, 36]
        )

    # Slide 8: Control Status & Multidimensional Burden
    if is_en:
        gen.render_left_cards_right_chart_slide(
            "Asthma Control Status & Multidimensional Burden",
            "Over 1 in 5 children remain uncontrolled, straining schooling, families, and long-term lung function",
            [
                "Uncontrolled share: 19.9% of children remain uncontrolled overall, reaching 44.1% with poor adherence (Xiang L, 2016)^[16]",
                "Healthcare utilization: Frequent flares push ED visits and hospitalizations steeply higher (Lozier MJ, 2019)^[17]",
                "School & social impact: Poor control raises absenteeism and limits sports, grades, and peer activity (Toyran M, 2020)^[19]",
                "HRQoL decline: Child self-reports and parent scores both drop sharply and closely agree (Ferrante 2018^[18], Silva 2015^[20])",
                "Indirect family costs: Caregiver work loss makes pediatric indirect costs higher than adult asthma (Ferrante G, 2018)^[21]",
            ],
            "donut", _format_fn(db, [16, 17, 18, 19, 20, 21], "en"), cites=[16, 17, 18, 19, 20, 21]
        )
    else:
        gen.render_left_cards_right_chart_slide(
            "儿童及青少年哮喘的控制现状与多维度疾病负担",
            "两成患儿未获良好控制，不仅引发学业受阻与家庭经济负担，更为远期肺功能受损埋下隐患",
            [
                "总体控制现状严峻：我国儿童哮喘未控制比例达 19.9%，依从性差者高达 44.1% (Xiang L, 2016)^[16]",
                "医疗资源过度消耗：急性发作频发，急诊与住院资源消耗随控制恶化显著攀升 (Lozier MJ, 2019)^[17]",
                "学业受损与同伴受限：控制不良患儿年缺课显著增多，体育活动与同伴社交受阻 (Toyran M, 2020)^[19]",
                "生活质量 (HRQoL) 骤降：患儿自评与家长报告高度一致地显著下滑 (Ferrante 2018^[18], Silva 2015^[20])",
                "家庭间接经济负担沉重：家长陪诊照料频繁误工，间接社会成本高于成人哮喘 (Ferrante G, 2018)^[21]",
            ],
            "donut", _format_fn(db, [16, 17, 18, 19, 20, 21], "zh"), cites=[16, 17, 18, 19, 20, 21]
        )

    # Part 2 — Slide 9
    if is_en:
        gen.render_section_slide("PART 02", "Early Action", "Value of Early Intervention", [
            "Lung trajectories: Adult capacity is set in childhood; abnormal paths lead to fixed airflow obstruction",
            "Adult persistence: Up to 60% of childhood-onset asthma persists into adulthood with ongoing AHR",
            "Accurate diagnosis: Spirometry, bronchodilator testing, and biomarkers enable timely intervention",
            "START (5-yr): Early low-dose budesonide cuts first severe asthma events by 44%",
            "CAMP & CARE: CAMP confirms growth safety; CARE cuts severe flares by 45% with AIR",
        ])
    else:
        gen.render_section_slide("PART 02", "把握先机", "儿童及青少年哮喘早期干预的价值", [
            "肺功能轨迹格局：成年肺功能由儿童期奠定，异常轨迹跨越至成年演变为固定气流受限",
            "成年期延续风险：儿童期起病哮喘高达 60% 延续至成年未获缓解，持续存在气道高反应性",
            "早期精准诊断前提：规范肺功能、舒张试验与生物标志物是早期规范干预的核心基石",
            "START 5年研究：轻度持续哮喘早期低剂量布地奈德降低 44% 首次严重发作风险",
            "CAMP 与 CARE 突破：CAMP 确证生长安全性，CARE 抗炎缓解策略降低 45% 重度发作",
        ])

    # Slide 10: McGeachie Trajectories
    if is_en:
        gen.render_left_text_right_figure_slide(
            "Lung Function Trajectories: Set Early in Childhood",
            "Impaired growth and early decline start in childhood; early anti-inflammatory care protects adult lungs",
            [
                "Lifelong foundation: Childhood growth trajectories determine adult peak lung function and reserve (Melén, Lancet 2024)^[23,24]",
                "Abnormal patterns: Persistent pediatric asthma drives impaired growth or premature FEV1 decline (McGeachie, NEJM 2016)^[22]",
                "Fixed obstruction: Abnormal trajectories persist into adulthood, elevating fixed obstruction and early COPD risk^[25]",
                "Golden window: Early anti-inflammatory therapy before airway remodeling is key to preserving healthy growth",
            ],
            "fig_mcgeachie_trajectories.png",
            "Four long-term lung function trajectories in persistent asthma (McGeachie MJ, NEJM 2016)",
            _format_fn(db, [22, 23, 24, 25], "en"), cites=[22, 23, 24, 25]
        )
    else:
        gen.render_left_text_right_figure_slide(
            "肺功能轨迹：自儿童期即已奠定远期格局",
            "持续性儿童哮喘存在肺功能增长受限与提前衰退轨迹，早期抗炎干预是阻断成年期气流受限的关键",
            [
                "成年肺功能奠定于儿童期：生长轨迹决定成年峰值水平及衰老后生理储备 (Melén, Lancet 2024)^[23,24]",
                "异常增长—下降病理轨迹：持续哮喘患儿常出现增长受限或提前衰退 (McGeachie, NEJM 2016)^[22]",
                "不可逆固定气流受限：异常轨迹延续至成年，显著推高早期慢阻肺病 (COPD) 风险^[25]",
                "早期抗炎干预黄金窗口：在肺结构不可逆重塑前规范抗炎，是重塑健康轨迹的唯一窗口",
            ],
            "fig_mcgeachie_trajectories.png",
            "NEJM 研究模型：持续性儿童哮喘 4 类长期肺功能轨迹 (McGeachie MJ, 2016)",
            _format_fn(db, [22, 23, 24, 25], "zh"), cites=[22, 23, 24, 25]
        )

    # Slide 11: Persistence & FEV1
    if is_en:
        gen.render_left_text_right_figure_slide(
            "Childhood-Onset Asthma Frequently Persists into Adulthood",
            "Nearly 60% of childhood asthma persists without remission, underscoring early recognition and care",
            [
                "~60% persistence: Long-term follow-up shows nearly 60% retain symptoms and inflammation into adulthood (Sears, NEJM 2003)^[26]",
                "Ongoing AHR: Non-remitting patients keep airway hyperresponsiveness; earlier onset worsens outcomes (Almqvist 2024^[27], Tan 2021^[32])",
                "Diagnostic prerequisite: ERS recommends spirometry (plus BDR), FeNO, and eosinophils before therapy (Gaillard, 2021)^[28]",
                "Preventing remodeling: Early controller therapy protects annual FEV1 growth and limits smooth-muscle thickening",
            ],
            "fig_mcgeachie_fev1_patterns.png",
            "Persistence split & mean FEV1 trajectory ages 5–26 (Sears 2003 / McGeachie 2016)",
            _format_fn(db, [26, 27, 28, 32], "en"), cites=[26, 27, 28, 32]
        )
    else:
        gen.render_left_text_right_figure_slide(
            "儿童期起病的哮喘多延续至成年期",
            "儿童期起病哮喘达六成未获缓解并延续至成年，必须坚持尽早识别与规范管理以扭转不良预后",
            [
                "高达 60% 延续至成年：长期队列证实近六成患者成年后仍存症状与气道炎症 (Sears, NEJM 2003)^[26]",
                "持续存在气道高反应性：未缓解者高反应性持续存在，起病越早预后越差 (Almqvist 2024^[27], Tan 2021^[32])",
                "早期精准诊断是前置条件：肺功能(含舒张试验)联合 FeNO 与嗜酸粒细胞是规范干预前提 (Gaillard, 2021)^[28]",
                "阻断不可逆气道重塑：早期规范抗炎治疗显著保护 FEV1 年均增长率，抑制平滑肌增厚",
            ],
            "fig_mcgeachie_fev1_patterns.png",
            "成年结局构成与 5–26 岁平均 FEV1 轨迹对照 (Sears 2003 / McGeachie 2016)",
            _format_fn(db, [26, 27, 28, 32], "zh"), cites=[26, 27, 28, 32]
        )

    # Slide 12: START
    if is_en:
        gen.render_left_text_right_figure_slide(
            "Long-Term Benefits of Early ICS: START Trial",
            "Early low-dose budesonide cuts first severe asthma events by 44% with benefits sustained over 5 years",
            [
                "Cohort (n=7,241): Newly diagnosed mild persistent asthma (ages ≥5) given early low-dose budesonide (Pauwels, Lancet 2003)^[29]",
                "44% lower severe events: First severe asthma-related event risk fell 44% vs placebo (p < 0.0001)",
                "5-year durability: Benefits persisted over 5 years; earlier initiation yielded stronger lung gains (Busse, JACI 2008)^[30]",
                "Less rescue use: Markedly reduced oral corticosteroid bursts and extra bronchodilator demand",
            ],
            "fig_start_severe_events_km.png",
            "START Trial: cumulative first severe asthma event (Pauwels, Lancet 2003)",
            _format_fn(db, [29, 30], "en"), cites=[29, 30]
        )
    else:
        gen.render_left_text_right_figure_slide(
            "早期 ICS 干预的长期临床获益：START 研究",
            "START 试验证实新诊断轻度哮喘早期低剂量布地奈德可降低 44% 严重发作，且获益长达 5 年",
            [
                "纳入 7,241 例新诊断患儿：覆盖 5 岁及以上轻度持续哮喘，评估早期低剂量布地奈德疗效 (Pauwels, Lancet 2003)^[29]",
                "显著降低首次重度发作：早期布地奈德组首次严重哮喘相关事件风险降低 44% (p < 0.0001)",
                "5 年随访证实获益持久：长期规范管理中持续获益，且启动越早肺功能改善越显著 (Busse, JACI 2008)^[30]",
                "减少急救药物依赖：大幅降低急性加重所致口服激素冲击治疗及额外支气管舒张剂需求",
            ],
            "fig_start_severe_events_km.png",
            "START 研究：早期布地奈德 vs 安慰剂首次严重事件累积曲线 (Lancet 2003)",
            _format_fn(db, [29, 30], "zh"), cites=[29, 30]
        )

    # Slide 13: CAMP
    if is_en:
        gen.render_left_text_right_figure_slide(
            "Long-Term Therapy: Durability & Growth Safety (CAMP)",
            "CAMP confirms the need for sustained anti-inflammatory care and reassures on final adult height",
            [
                "4–6 year RCT: 1,041 children (5–12 yr) with mild-to-moderate asthma on long-term budesonide (NEJM 2000)^[31]",
                "Control gains: Improved AHR, cutting hospitalizations by 43% and ED visits by 45%",
                "After stopping: Benefits in AHR and lung function faded off-therapy, supporting ongoing maintenance",
                "Height safety: Final adult height was ~1.2 cm lower, confined to year 1 without cumulative loss",
            ],
            "fig_camp_fev1_time.png",
            "CAMP Trial: healthcare utilization & cumulative height safety (NEJM 2000)",
            _format_fn(db, [31], "en"), cites=[31]
        )
    else:
        gen.render_left_text_right_figure_slide(
            "长期规范治疗：持续管理的必要性与生长安全性",
            "CAMP 研究确证长期持续抗炎管理的必要性，并打消家长对低中剂量吸入激素生长安全性的顾虑",
            [
                "持续干预 4–6 年随机对照：纳入 1,041 例 5–12 岁轻中度持续哮喘患儿 (NEJM 2000)^[31]",
                "持续控制改善肺功能：长期布地奈德改善支气管高反应性，住院率降 43%、急诊率降 45%",
                "停药获益逐渐递减：停药后气道炎症与肺功能获益衰减，支持长期持续规范管理",
                "生长发育安全性确证：成年终身高仅低约 1.2 cm，差异集中在第 1 年且不随疗程累积",
            ],
            "fig_camp_fev1_time.png",
            "CAMP 研究：医疗资源下降与成年终身高安全性双面板 (NEJM 2000)",
            _format_fn(db, [31], "zh"), cites=[31]
        )

    # Slide 14: CARE
    if is_en:
        gen.render_left_text_right_figure_slide(
            "Early ICS-LABA Benefits: CARE Trial (Lancet 2025)",
            "CARE (Lancet 2025) proves anti-inflammatory reliever (AIR) therapy cuts severe flares by 45%",
            [
                "Landmark pediatric RCT: Ages 5–15 with mild asthma randomized to budesonide-formoterol or salbutamol (Hatter, 2025)^[33]",
                "45% fewer severe flares: Rate ratio RR 0.55 (95% CI 0.35–0.86; p = 0.012) vs salbutamol",
                "AIR mechanism: Delivering anti-inflammatory therapy during symptom relief interrupts the flare cascade",
                "Steroid sparing: Markedly reduced severe exacerbations requiring systemic oral corticosteroid bursts",
            ],
            "fig_care_exacerbations.png",
            "CARE Trial: cumulative severe flares, AIR vs salbutamol (Lancet 2025)",
            _format_fn(db, [33], "en"), cites=[33]
        )
    else:
        gen.render_left_text_right_figure_slide(
            "早期 ICS-LABA 干预的获益：CARE 研究",
            "Lancet 2025 CARE 研究证实抗炎缓解 (AIR) 策略在儿童青少年中同样显著降低 45% 严重发作",
            [
                "儿童青少年重磅循证 (Lancet 2025)：5–15 岁轻度哮喘随机接受布地奈德-福莫特罗或沙丁胺醇 (Hatter, 2025)^[33]",
                "重度发作显著降低 45%：相对率 RR 为 0.55 (95% CI 0.35–0.86，p = 0.012)",
                "抗炎缓解 (AIR) 策略获益：在快速缓解痉挛同时联合抗炎，有效阻断炎症级联反应",
                "减少全身激素冲击：显著降低因严重急性加重需口服全身性糖皮质激素的发生率",
            ],
            "fig_care_exacerbations.png",
            "CARE 研究：布地奈德-福莫特罗抗炎缓解 vs 沙丁胺醇 (Lancet 2025)",
            _format_fn(db, [33], "zh"), cites=[33]
        )

    # Slide 15: Comparison Table
    gen.render_table_slide(
        "Landmark Trial Comparison: Early ICS to AIR & Triple Therapy" if is_en else "核心临床试验证据全景对照：从单药抗炎到抗炎缓解策略",
        "START, CAMP, CARE, and BGF trials consistently support early, sustained anti-inflammatory care" if is_en else "从 START、CAMP 到 CARE 研究，循证医学证据一致支持儿童哮喘早期、持续抗炎干预",
        "comparison", _format_fn(db, [29, 30, 31, 33], lang), cites=[29, 30, 31, 33]
    )

    # Part 3 — Slide 16
    if is_en:
        gen.render_section_slide("PART 03", "Care Pathways", "Stepwise Therapy & Inhalation Devices", [
            "Dual goals: Current control (symptoms, activity) and future risk (flares, lung damage)",
            "5R principles: Right patient, drug, dose, route, and duration in one care loop",
            "Device matching: Co-suspension pMDI overcomes low pediatric inspiratory flow",
            "Closed triple: BGF fills the ≥12 yr gap, cutting flares and boosting morning FEV1",
            "Smooth transition: Structured ages 12–17 handoff keeps care uninterrupted",
        ])
    else:
        gen.render_section_slide("PART 03", "因病制宜", "治疗路径升级与吸入装置的合理选择", [
            "治疗目标双重维度：当前控制（消除症状、正常活动）与未来风险（防急性加重、防不可逆损害）",
            "合理用药 5R 原则：合适的患者、药物、剂量、途径与疗程构建规范闭环",
            "吸入装置合理匹配：克服儿童峰值吸气流速低难题，优选低流速依赖共悬浮定量技术",
            "闭合三联创新突破：布地格福填补 ≥12 岁三联空白，降低发作并改善晨间肺功能",
            "全程过渡平稳转诊：建立 12–17 岁青少年至成人呼吸科规范转诊机制",
        ])

    # Slide 17: Goals Table
    gen.render_table_slide(
        "Treatment Goals: Symptom Control & Future Risk Reduction" if is_en else "儿童及青少年哮喘的治疗目标：症状控制与降低未来风险",
        "Balance current symptom relief with future risk prevention to protect growth, school, and lung health" if is_en else "兼顾当前症状消除与未来风险防控，保障正常生长发育、体育就学参与与肺功能达成",
        "goals", _format_fn(db, [2], lang), cites=[2]
    )

    # Slide 18: 5R Table
    gen.render_table_slide(
        "5R Rational Use Principles in Pediatric Wheezing" if is_en else "儿童喘息相关疾病合理用药的一般原则（5R 原则）",
        "Right patient, drug, dose, route, and duration form a closed-loop pediatric care standard" if is_en else "遵循合适的患者、药物、剂量、途径与疗程，构建规范化治疗闭环",
        "5R", _format_fn(db, [2, 34], lang), cites=[2, 34]
    )

    # Slide 19: Inhalation Device Selection
    if is_en:
        gen.render_left_figure_right_cards_slide(
            "Choosing the Right Inhalation Device in Children",
            "Co-suspension delivery offers low flow dependence and high deposition to overcome technique barriers",
            "fig_shen_stepwise_inhalation.png",
            "5-step inhalation ladder & inspiratory flow stability (Shen KL 2018 / Silva 2021)",
            [
                "Stepwise guide: Defines 5-step inhalation regimens and device pairings for children aged ≥6 (Shen KL, 2018)^[34]",
                "Low pediatric PIFR: Young or flaring children often lack the flow needed to trigger DPIs (Silva, 2021)^[35]",
                "Co-suspension technology: Porous phospholipid particles keep drug doses uniformly suspended",
                "Spacer compatibility: Ensures even deep-lung deposition across ages when paired with a spacer",
            ],
            _format_fn(db, [34, 35], "en"), cites=[34, 35]
        )
    else:
        gen.render_left_figure_right_cards_slide(
            "儿童及青少年的哮喘治疗需要选择合适的吸入装置",
            "依据指南阶梯选择适宜吸入技术，共悬浮低流速依赖与高肺沉积是克服技巧障碍的理想方案",
            "fig_shen_stepwise_inhalation.png",
            "≥6 岁儿童分级阶梯吸入方案与流速依赖对比 (申昆玲 2018 / Silva 2021)",
            [
                "分级吸入方案指引：针对 ≥6 岁儿童制定 5 级阶梯方案，规范各阶梯装置与药物搭配 (申昆玲, 2018)^[34]",
                "儿童峰值流速 (PIFR) 较低：年幼及发作期患儿难以产生足够流速触发干粉吸入器 (Silva, 2021)^[35]",
                "共悬浮递送技术突破：磷脂多孔微球保证药物稳定悬浮，避免吸入器内微粒聚团沉降",
                "低流速依赖与储雾罐适配：实现气道深部均一沉积，配合储雾罐覆盖各年龄段患儿",
            ],
            _format_fn(db, [34, 35], "zh"), cites=[34, 35]
        )

    # Slide 20: BGF Triple Bar Chart
    if is_en:
        gen.render_left_cards_right_chart_slide(
            "BGF: First & Only Closed Triple Therapy for Asthma ≥12 Yr",
            "KALOS & LOGOS confirm adding BGF over ICS-LABA further cuts flares and boosts lung function",
            [
                "First closed triple (≥12 yr): Budesonide/glycopyrrolate/formoterol (BGF) fills the teen uncontrolled-asthma gap^[2]",
                "KALOS & LOGOS trials: Global multicenter RCTs compared BGF head-to-head vs ICS-LABA dual therapy",
                "Lower flare risk: Cut annualized moderate-to-severe exacerbations by over 26% vs dual therapy",
                "Morning lung function: Improved pre-dose and trough FEV1, controlling day and night symptoms",
            ],
            "bar", _format_fn(db, [2], "en"), cites=[2]
        )
    else:
        gen.render_left_cards_right_chart_slide(
            "布地格福：首个且唯一适用于 ≥12 岁哮喘的闭合三联药物",
            "KALOS 与 LOGOS 研究证实，在 ICS-LABA 基础上升级布地格福闭合三联可进一步降低发作风险",
            [
                "首个且唯一获批 ≥12 岁闭合三联：布地格福（倍择瑞）填补青少年未控制哮喘三联空白^[2]",
                "KALOS & LOGOS 多中心验证：与 ICS-LABA 双联标准治疗进行全球头对头评估",
                "显著降低重度发作风险：年化中重度急性发作率降低 26% 以上，带来额外保护",
                "持续改善晨间肺功能：提升给药前及谷值 FEV1，全天候控制日间与夜间症状",
            ],
            "bar", _format_fn(db, [2], "zh"), cites=[2]
        )

    # Slide 21: Adult Transition Roadmap
    if is_en:
        gen.render_left_figure_right_cards_slide(
            "Transition to Adult Care: Optimizing Adolescent Asthma",
            "Pair teen-focused KAP education with standardized pediatric-to-adult handoffs for lifelong benefit",
            "template_s6_图片 86.png",
            "Standardized ages 12–17 pediatric-to-adult transition roadmap",
            [
                "Adolescent psychology: Growing autonomy outpaces health literacy, driving resistance and missed doses (Han P, 2022)^[15]",
                "Multidisciplinary bridge: Front-load self-care coaching with digital tools and peer support",
                "Structured handoff: Standardize ages 12–17 transfer so records and therapy stay continuous (Consensus, 2023)^[36]",
                "Full-cycle mission: Early diagnosis, anti-inflammatory care, and optimal devices help every child breathe freely",
            ],
            _format_fn(db, [15, 36], "en"), cites=[15, 36]
        )
    else:
        gen.render_left_figure_right_cards_slide(
            "向成人过渡：优化青春期哮喘全程管理的实施策略",
            "针对青春期心理与行为特点加强知信行教育，建立儿科向成人科规范过渡机制以保障全周期获益",
            "template_s6_图片 86.png",
            "12–17 岁青春期向成人呼吸科规范过渡 4 阶段路线图",
            [
                "青春期生理与心理特殊性：独立意识增强但健康素养不足，阻抗易致中断与漏用 (韩鹏, 2022)^[15]",
                "建立多学科随访沟通桥梁：前移自我管理教育，借助数字随访与同伴互助提升依从性",
                "平稳向成人呼吸科过渡：构建 12–17 岁标准化转诊通道，确保档案与方案不中断 (专家建议, 2023)^[36]",
                "全周期健康管理使命：坚持早期诊断、规范抗炎与装置优化，助力每位儿童自由呼吸",
            ],
            _format_fn(db, [15, 36], "zh"), cites=[15, 36]
        )

    # Appendix — Slide 22, 23, 24
    if is_en:
        gen.render_section_slide("APPENDIX", "Evidence Index", "Index of 36 Guidelines & Landmark Studies", [
            "Refs 01–10: Global and China epidemiology, national guidelines, allergens, and environmental risks",
            "Refs 11–21: Spirometry gaps, ERS guidelines, KAP surveys, adolescent traits, and disease burden",
            "Refs 22–28: NEJM lung trajectories, adult persistence cohorts, and early diagnostic prerequisites",
            "Refs 29–33: START 5-yr benefits, CAMP growth safety, and Lancet 2025 CARE AIR breakthrough",
            "Refs 34–36: Pediatric 5R principles, co-suspension delivery, and adult-care transition consensus",
        ])
        add_reference_appendix_slide(gen, db, 1, 18, "Complete Evidence Traceability Index (Refs 01–18)", lang="en")
        add_reference_appendix_slide(gen, db, 19, 36, "Complete Evidence Traceability Index (Refs 19–36)", lang="en")
        gen.render_thanks_slide(
            subtitle="Standardized Care for Every Child to Breathe Freely",
            dept="Evidence-Based Pediatric Pulmonology & Allergy Symposium",
        )
    else:
        gen.render_section_slide("APPENDIX", "循证全景", "全套 36 篇中外权威指南与重磅文献全景索引", [
            "文献 01–10：全球及中国流行病学网络调研、国家指南、变应原致敏与环境危险因素",
            "文献 11–21：基层肺功能开展难点、ERS 指南、知信行 (KAP) 调查、青春期特征与疾病负担",
            "文献 22–28：NEJM 肺功能发育轨迹、成年期持续不缓解预后与早期精准诊断前置条件",
            "文献 29–33：START 5 年早期抗炎获益、CAMP 生长安全性与 Lancet 2025 CARE 突破",
            "文献 34–36：儿科 5R 合理用药原则、吸入流速与共悬浮递送、向成人过渡专家建议",
        ])
        add_reference_appendix_slide(gen, db, 1, 18, "全套循证文献全景映射索引表 (文献 01–18)", lang="zh")
        add_reference_appendix_slide(gen, db, 19, 36, "全套循证文献全景映射索引表 (文献 19–36)", lang="zh")
        gen.render_thanks_slide(
            subtitle="携手规范全程管理 · 守护儿童青少年前行之路",
            dept="儿科呼吸与变态反应循证医学研讨",
        )

    saved = gen.save(output_path)
    if is_en:
        _scrub_english_metadata_cjk(saved)

    if copy_desktop:
        desktop_target = os.path.expanduser(f"~/Desktop/{os.path.basename(saved)}")
        try:
            shutil.copyfile(saved, desktop_target)
        except Exception:
            pass
    return saved


def generate_deck_from_plan(plan: Any, output_path: Optional[str] = None, copy_desktop: bool = False) -> str:
    """Renders a presentation dynamically from a DeckPlan object using the v2.0 Layout Engine."""
    meta = plan.metadata
    target_out = output_path or os.path.join(meta.figures_dir, "..", "output", "medslide_output.pptx")
    os.makedirs(os.path.dirname(os.path.abspath(target_out)), exist_ok=True)
    db = CitationDB(meta.refs_path)
    gen = HybridMedicalDeckGenerator(
        template_path=meta.template_path,
        figures_dir=meta.figures_dir,
        design_tokens=plan.design_tokens,
        total_slides=len(plan.slides),
    )

    for slide in plan.slides:
        stype = slide.slide_type
        fn = slide.footnote
        if fn is None and slide.citations:
            fn = db.format_footnote(slide.citations)
        if stype == "cover":
            gen.setup_cover_slide(title=slide.title, subtitle=slide.headline, dept=meta.department, date_str=meta.date)
        elif stype == "agenda":
            gen.setup_agenda_slide([(c["num"], c["title"], c["desc"]) for c in plan.agenda_chapters])
        elif stype == "section":
            gen.render_section_slide(slide.part_tag, slide.part_name, slide.title, slide.bullets)
        elif stype == "dashboard":
            gen.render_dashboard_slide(slide.title, slide.headline, slide.kpis or [], fn, cites=slide.citations)
        elif stype == "left_figure_right_cards":
            fig = slide.figure or {}
            gen.render_left_figure_right_cards_slide(slide.title, slide.headline, fig.get("filename", ""), fig.get("caption", ""), slide.bullets, fn, cites=slide.citations)
        elif stype == "left_text_right_figure":
            fig = slide.figure or {}
            gen.render_left_text_right_figure_slide(slide.title, slide.headline, slide.bullets, fig.get("filename", ""), fig.get("caption", ""), fn, cites=slide.citations)
        elif stype == "left_cards_right_chart":
            ch = slide.chart or {}
            gen.render_left_cards_right_chart_slide(slide.title, slide.headline, slide.bullets, ch.get("type", "donut"), fn, cites=slide.citations)
        elif stype == "table":
            tb = slide.table or {}
            gen.render_table_slide(slide.title, slide.headline, tb.get("type", "comparison"), fn, cites=slide.citations)
        elif stype == "appendix_table":
            tb = slide.table or {}
            rng = tb.get("range", [1, 18])
            add_reference_appendix_slide(gen, db, rng[0], rng[1], slide.title)
        elif stype == "thanks":
            gen.render_thanks_slide(slide.headline or "携手规范全程管理 · 守护儿童青少年前行之路", meta.department)

    saved = gen.save(target_out)
    if copy_desktop:
        try:
            shutil.copyfile(saved, os.path.expanduser(f"~/Desktop/{os.path.basename(saved)}"))
        except Exception:
            pass
    return saved
