"""
pipeline.py - Core Orchestration Pipeline for MedSlide Generation
"""

import os
import shutil
from typing import Optional, Any

try:
    from .citation_db import CitationDB
    from .generator import (
        HybridMedicalDeckGenerator,
        COLOR_TEAL,
        COLOR_DARK_TEXT,
        COLOR_LIGHT_MINT,
        COLOR_WHITE,
    )
except ImportError:
    from citation_db import CitationDB
    from generator import (
        HybridMedicalDeckGenerator,
        COLOR_TEAL,
        COLOR_DARK_TEXT,
        COLOR_LIGHT_MINT,
        COLOR_WHITE,
    )
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN

def add_reference_appendix_slide(gen, db, start_idx, end_idx, title):
    slide = gen._add_base_slide(title, headline="全套 36 篇中外权威指南与重磅文献严格 1:1 溯源对照映射", footnote="注：文献编号与正文角标索引完全一致；支持双向跨页交叉溯源")

    rows = (end_idx - start_idx + 1) + 1
    cols = 4
    table_x = Inches(0.37)
    table_y = Inches(1.95)
    table_w = Inches(12.59)
    table_h = Inches(4.75)

    shape = slide.shapes.add_table(rows, cols, table_x, table_y, table_w, table_h)
    table = shape.table

    table.columns[0].width = int(table_w * 0.08)
    table.columns[1].width = int(table_w * 0.32)
    table.columns[2].width = int(table_w * 0.38)
    table.columns[3].width = int(table_w * 0.22)

    headers = ["编号", "第一作者 / 出处", "完整学术文献引文 (Citation)", "对应幻灯片核心论题"]
    for j, h in enumerate(headers):
        cell = table.cell(0, j)
        cell.fill.solid()
        cell.fill.fore_color.rgb = COLOR_TEAL
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.font.name = "微软雅黑"
        p.font.size = Pt(10)
        p.font.bold = True
        p.font.color.rgb = COLOR_WHITE
        p.alignment = PP_ALIGN.CENTER

    topic_map = {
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
        36: "青少年哮喘管理及向成人过渡管理中国专家建议"
    }

    for i, num in enumerate(range(start_idx, end_idx + 1)):
        row_idx = i + 1
        cite = db.get_citation(num) or ""
        short_author = cite.split(".")[0] if "." in cite else f"Ref {num}"
        topic = topic_map.get(num, "临床循证依据")

        bg = COLOR_LIGHT_MINT if i % 2 == 1 else COLOR_WHITE

        row_data = [str(num), short_author, cite, topic]
        for col_idx, val in enumerate(row_data):
            c = table.cell(row_idx, col_idx)
            c.fill.solid()
            c.fill.fore_color.rgb = bg
            p = c.text_frame.paragraphs[0]
            p.text = val
            p.font.name = "微软雅黑"
            p.font.size = Pt(8.5) if col_idx == 2 else Pt(9)
            p.font.bold = (col_idx == 0 or col_idx == 3)
            p.font.color.rgb = COLOR_DARK_TEXT
            if col_idx == 0:
                p.alignment = PP_ALIGN.CENTER



def generate_deck(
    template_path: str,
    refs_path: str,
    output_path: str,
    figures_dir: Optional[str] = None,
    copy_desktop: bool = True
) -> str:
    """Generates the complete, high-fidelity 25-slide medical presentation."""
    if not figures_dir:
        figures_dir = "/Users/david/.gemini/antigravity/scratch/medslide_engine/extracted_figures"

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    db = CitationDB(refs_path)
    gen = HybridMedicalDeckGenerator(template_path, figures_dir)

    print("Step 1: Setting up Cover & Agenda slides...")
    # 1. Cover Slide (Slide 1)
    gen.setup_cover_slide(
        title="儿童及青少年哮喘全程管理",
        subtitle="从流行病学认知、远期轨迹至规范化综合干预",
        dept="儿科呼吸与变态反应循证医学研讨",
        date_str="2026 年 9 月"
    )

    # 2. Agenda Slide (Slide 2)
    chapters = [
        ("01", "审时度势 —— 儿童及青少年哮喘的疾病现状", "流行病学攀升趋势 | 五大核心危险因素 | 基层诊断瓶颈与未满足需求 | 疾病多维负担"),
        ("02", "把握先机 —— 儿童及青少年哮喘早期干预的价值", "儿童期肺功能发育轨迹 | 成年期持续不缓解风险 | START / CAMP / CARE 循证获益与安全性"),
        ("03", "因病制宜 —— 治疗路径升级与吸入装置合理选择", "GINA与中国指南目标 | 5R合理用药原则 | 阶梯治疗吸入装置匹配 | 闭合三联创新突破"),
        ("04", "循证附录 —— 36 篇中外权威指南与重磅文献全景索引", "全套 36 篇循证医学文献与幻灯片论题 1:1 溯源映射对照表")
    ]
    gen.setup_agenda_slide(chapters)

    print("Step 2: Building Part 1 (审时度势 - 疾病现状与危险因素)...")
    # Section 1 Transition (Slide 3)
    p1_bullets = [
        "流行病学现状：全球每 10 人即有 1 人喘息，中国患病率持续翻倍攀升至 14.6%",
        "五大核心危险因素：变应原致敏、电子烟流行、儿童肥胖、二手烟与空气污染",
        "未满足医疗需求：基层肺功能开展严重不足，学龄前与低龄段诊断鉴别瓶颈",
        "青春期特殊挑战：危险行为、心理情绪障碍频发与吸入治疗依从性断崖式下滑",
        "多维度疾病负担：急性发作资源消耗、就学缺课、生活质量下降与远期肺损害"
    ]
    gen.render_section_slide("PART 01", "审时度势", "儿童及青少年哮喘的疾病现状", p1_bullets)

    # Slide 4: Dashboard (Refs 1, 2, 3, 9)
    kpis = [
        {"title": "全球受试队列 (GAN I)^[1,3]", "metric": "11.98万", "desc": "覆盖 14 个国家 27 个中心，涵盖 13-14 岁青少年 7.4 万名与 6-7 岁儿童 4.5 万名"},
        {"title": "年喘息发生率^[1]", "metric": "1 / 10", "desc": "两个儿童年龄组中，平均约每 10 人即有 1 人在过去 12 个月内出现过喘息症状"},
        {"title": "全国城市患病率 (2010)^[2]", "metric": "3.02%", "desc": "0-14 岁城市儿童哮喘累积患病率从 1990 年的 1.09% 持续翻倍攀升至 3.02%"},
        {"title": "上海近期调查 (2019)^[2,9]", "metric": "14.6%", "desc": "ISAAC 问卷多中心调查显示学龄前儿童累积患病率显著上升，烹饪燃料暴露加剧疾病负担"}
    ]
    gen.render_dashboard_slide(
        title="儿童及青少年哮喘的患病率及其上升趋势",
        headline="全球与我国儿童青少年哮喘患病率均呈显著持续上升态势，位列5–14岁疾病负担前十位病因",
        kpi_list=kpis,
        footnote=db.format_footnote([1, 2, 3, 9]),
        cites=[1, 2, 3, 9]
    )

    # Slide 5: Risk Factors (Refs 4, 5, 6, 7, 8) -> UNIQUE FIGURE: fig_reyes_obesity_immune_mech.png
    risk_bullets = [
        "吸入变应原致敏：尘螨、花粉与真菌等吸入变应原是诱发儿童气道过敏性炎症的核心启动因子 (Li J, 2013)^[4]",
        "电子烟流行风险：Meta分析证实青少年使用电子烟与哮喘发病显著相关，尼古丁与气溶胶直接刺激呼吸道 (Li X, 2022)^[5]",
        "肥胖相关表型：肥胖儿童脂肪组织释放大量促炎因子（TNF-α、IL-6），诱发非嗜酸粒细胞性难治气道狭窄 (Reyes-Angel, 2022)^[6]",
        "久坐与环境烟草烟雾：室内二手烟、三手烟暴露与缺乏体育锻炼显著增加气道高反应性与发作风险 (Gashi V, 2025)^[7]",
        "室内外空气污染：交通源性PM2.5、二氧化氮及室内烹饪废气暴露，直接损伤气道上皮屏障加剧炎症 (Jerrett M, 2008)^[8]"
    ]
    gen.render_left_figure_right_cards_slide(
        title="儿童及青少年哮喘的五大相关危险因素",
        headline="变应原致敏、电子烟、肥胖、二手烟及空气污染构成了儿童气道高反应性与急性发作的多重诱因",
        figure_filename="fig_reyes_obesity_immune_mech.png",
        fig_caption="Lancet 子刊经典图谱：肥胖与代谢炎症在儿童青少年哮喘中的机制通路 (Reyes-Angel, 2022)",
        bullets=risk_bullets,
        footnote=db.format_footnote([4, 5, 6, 7, 8]),
        cites=[4, 5, 6, 7, 8]
    )

    # Slide 6: Unmet Needs in Diagnosis & Care (Refs 2, 10, 11, 12, 13, 14) -> UNIQUE FIGURE: fig_gaillard_diagnostic_algorithm.png
    unmet_bullets = [
        "识别与诊断环节薄弱：可变气流受限是客观依据；基层医疗机构肺功能检查开展不足是主要系统偏差 (Li F, 2013)^[10]",
        "低龄段特殊配合难点：年幼儿童难以配合常规用力肺功能，学龄前喘息与早期哮喘在单次就诊中极难鉴别 (Ayuk, 2017)^[11]",
        "国际共识规范随访不足：ERS指南与国际共识均强调规范动态随访，但临床长期连续监测仍是薄弱环节 (Gaillard 2021^[12], Papadopoulos 2024^[13])",
        "照顾者疾病认知匮乏：中国29城市多中心调查显示，仅 18.31% 的家长知信行 (KAP) 达标，认知不足导致依从性极差 (Zhao J, 2013)^[14]",
        "专科转诊率极低：6–17 岁控制不佳患儿中，实际转诊至专科医师规范干预者仅约 2%，错失早期干预良机^[2]"
    ]
    gen.render_left_figure_right_cards_slide(
        title="儿童及青少年哮喘未满足的医疗需求",
        headline="基层肺功能普及不足、低龄诊断困难与照顾者认知薄弱，阻碍了儿童哮喘的早期规范管理",
        figure_filename="fig_gaillard_diagnostic_algorithm.png",
        fig_caption="欧洲呼吸学会 (ERS) 临床实践指南：5-16岁儿童青少年哮喘阶梯诊断决策路径 (Gaillard, 2021)",
        bullets=unmet_bullets,
        footnote=db.format_footnote([2, 10, 11, 12, 13, 14]),
        cites=[2, 10, 11, 12, 13, 14]
    )

    # Slide 7: Adolescent Transition & Behavior (Refs 15, 36) -> UNIQUE FIGURE: template_s8_图片 33.png
    ado_bullets = [
        "高危行为与心理障碍频发：青春期人群独立意识增强但健康素养不足，更易出现吸烟、拒绝用药及焦虑抑郁情绪^[15]",
        "吸入装置错误使用率高：青春期患者随意更换吸入技巧或不按医嘱使用储雾罐，治疗依从性出现断崖式下滑^[15]",
        "建立多学科全程支持体系：需将心理疏导、同伴支持与数字化管理纳入日常随访，强化患儿自我管理赋能^[36]",
        "规范过渡至成人呼吸科：建立标准化的 12-17 岁转诊过渡路径，确保医疗档案、用药方案与监测记录无缝衔接^[36]"
    ]
    gen.render_left_figure_right_cards_slide(
        title="青春期哮喘的特殊挑战与向成人过渡管理",
        headline="青春期生理心理重塑期伴随显著的依从性下降与心理障碍，需建立标准化的儿科至成人科过渡路径",
        figure_filename="template_s8_图片 33.png",
        fig_caption="全周期健康管理与疾病负担防控示意",
        bullets=ado_bullets,
        footnote=db.format_footnote([15, 36]),
        cites=[15, 36]
    )

    # Slide 8: Control Status & Multidimensional Burden (Refs 16, 17, 18, 19, 20, 21)
    burden_bullets = [
        "总体控制现状严峻：我国儿童哮喘未控制比例达 19.9%，依从性差者未控制率高达 44.1% (Xiang L, 2016)^[16]",
        "医疗资源过度消耗：学龄期患儿急性发作频发，急诊与住院资源消耗随控制恶化呈指数级上升 (Lozier MJ, 2019)^[17]",
        "学业受损与同伴受限：控制不良患儿年缺课天数显著增多，学业成绩下滑，体育活动与同伴社交受阻 (Toyran M, 2020)^[19]",
        "健康相关生活质量 (HRQoL) 骤降：患儿自评与家长报告的生活质量显著下降，二者高度一致 (Ferrante 2018^[18], Silva 2015^[20])",
        "家庭间接经济负担沉重：家长因陪诊照料频繁误工，间接社会成本在儿童期显著高于成年人 (Ferrante G, 2018)^[21]"
    ]
    gen.render_left_cards_right_chart_slide(
        title="儿童及青少年哮喘的控制现状与多维度疾病负担",
        headline="两成以上患儿未获良好控制，不仅引发学业受阻与家庭经济负担，更为远期肺功能受损埋下隐患",
        bullets=burden_bullets,
        chart_type="donut",
        footnote=db.format_footnote([16, 17, 18, 19, 20, 21]),
        cites=[16, 17, 18, 19, 20, 21]
    )

    print("Step 3: Building Part 2 (把握先机 - 早期干预与长期肺功能获益)...")
    # Section 2 Transition (Slide 9)
    p2_bullets = [
        "肺功能轨迹格局：成年肺功能水平由儿童青少年期奠定，异常轨迹跨越至成年演变为固定气流受限",
        "成年期延续风险：儿童期起病哮喘高达 60% 延续至成年未获缓解，持续存在严重气道高反应性",
        "早期精准诊断前提：规范肺功能、支气管舒张试验与生物标志物，是实施早期规范干预的核心基石",
        "START 5年研究：轻度持续哮喘早期低剂量布地奈德干预，显著降低 44% 首次严重发作风险",
        "CAMP 与 CARE 突破：CAMP 确证生长发育安全性，CARE 试验确立抗炎缓解策略降低 45% 重度发作"
    ]
    gen.render_section_slide("PART 02", "把握先机", "儿童及青少年哮喘早期干预的价值", p2_bullets)

    # Slide 10: McGeachie Trajectories (Refs 22, 23, 24, 25) -> UNIQUE FIGURE: fig_mcgeachie_trajectories.png
    mcg_bullets = [
        "成年肺功能格局奠定于儿童期：儿童青少年期肺功能生长轨迹直接决定成年峰值水平及衰老后的生理储备 (Melén, Lancet 2024)^[23,24]",
        "异常的增长—下降病理轨迹：持续性儿童哮喘患儿常出现正常肺功能增长受限或提前异常下降的病理轨迹 (McGeachie, NEJM 2016)^[22]",
        "不可逆固定气流受限：该异常轨迹跨越至成年期，最终演变为不可逆的固定气流受限与早期慢阻肺病 (COPD) 风险^[25]",
        "早期抗炎干预黄金窗口：在儿童期肺结构尚未发生不可逆重塑前早期规范启动抗炎治疗，是重塑健康轨迹的唯一窗口"
    ]
    gen.render_left_text_right_figure_slide(
        title="肺功能轨迹：自儿童期即已奠定远期格局",
        headline="持续性儿童哮喘存在肺功能增长受限与提前衰退轨迹，早期抗炎干预是阻断成年期不可逆气流受限的关键",
        bullets=mcg_bullets,
        figure_filename="fig_mcgeachie_trajectories.png",
        fig_caption="NEJM 经典研究：持续性儿童哮喘患者4类长期肺功能轨迹模型 (McGeachie MJ, 2016)",
        footnote=db.format_footnote([22, 23, 24, 25]),
        cites=[22, 23, 24, 25]
    )

    # Slide 11: FEV1 Age Patterns & Early Diagnosis (Refs 26, 27, 28, 32) -> UNIQUE FIGURE: fig_mcgeachie_fev1_patterns.png
    mcg2_bullets = [
        "高达60%延续至成年未获缓解：Sears等长期队列随访证实，儿童期起病哮喘有近60%患者在成年期仍存在持续症状与气道炎症 (Sears, NEJM 2003)^[26]",
        "持续存在气道高反应性：成年期随访显示，未获缓解者气道高反应性持续存在，且起病年龄越小长期预后越差 (Almqvist 2024^[27], Tan 2021^[32])",
        "早期精准诊断是前置条件：ERS指南指出，肺功能(含舒张试验)结合FeNO与嗜酸粒细胞，是尽早启动规范干预的前提 (Gaillard, 2021)^[28]",
        "阻断不可逆气道重塑：早期规范抗炎治疗能够显著保护FEV1年均增长率，避免气道平滑肌增生与纤维化"
    ]
    gen.render_left_text_right_figure_slide(
        title="儿童期起病的哮喘多延续至成年期",
        headline="儿童期起病哮喘达六成未获缓解并延续至成年，必须坚持尽早识别与规范管理以扭转不良预后",
        bullets=mcg2_bullets,
        figure_filename="fig_mcgeachie_fev1_patterns.png",
        fig_caption="NEJM 经典研究：5至26岁患者平均 FEV1 轨迹与健康基线对照 (McGeachie MJ, 2016)",
        footnote=db.format_footnote([26, 27, 28, 32]),
        cites=[26, 27, 28, 32]
    )

    # Slide 12: START study (Refs 29, 30) -> UNIQUE FIGURE: fig_start_severe_events_km.png
    start_bullets = [
        "纳入 7,241 例新诊断轻度持续哮喘：包括 5 岁及以上新诊断患者，评估早期低剂量布地奈德治疗效果 (Pauwels, Lancet 2003)^[29]",
        "显著降低首次重度发作风险：早期布地奈德治疗组首次严重哮喘相关事件风险显著降低 44% (p < 0.0001)",
        "5年随访证实获益持久：5 年随访证实获益在长期规范管理中持续存在，且启动越早，肺功能获益越明显 (Busse, JACI 2008)^[30]",
        "减少急救药物依赖：显著减少因急性加重使用口服激素急救冲击治疗与额外支气管舒张剂的使用频率"
    ]
    gen.render_left_text_right_figure_slide(
        title="早期ICS干预的长期临床获益：START 研究",
        headline="START 试验证实新诊断轻度哮喘早期规范应用低剂量布地奈德可显著降低 44% 严重发作，且获益长达 5 年",
        bullets=start_bullets,
        figure_filename="fig_start_severe_events_km.png",
        fig_caption="Lancet 经典研究：早期布地奈德 vs 安慰剂首次严重发作事件无病生存曲线 (START Trial)",
        footnote=db.format_footnote([29, 30]),
        cites=[29, 30]
    )

    # Slide 13: CAMP study (Ref 31) -> UNIQUE FIGURE: fig_camp_fev1_time.png
    camp_bullets = [
        "持续干预 4–6 年随机对照：纳入 1,041 例 5–12 岁轻中度持续哮喘患儿，评估长期吸入布地奈德疗效与安全性 (NEJM 2000)^[31]",
        "持续控制改善肺功能：长期布地奈德显著改善支气管高反应性，使住院率降低 43%、急诊就诊率降低 45%",
        "停药获益逐渐递减：CAMP 随访证实停药后气道炎症与肺功能获益逐渐衰减，有力支持了长期持续管理的必要性",
        "生长发育安全性确证：长期使用儿童成年终身高仅比对照组低约 1.2 cm，差异全部集中在第 1 年且不再随疗程累积"
    ]
    gen.render_left_text_right_figure_slide(
        title="长期规范治疗：持续管理的必要性与生长安全性",
        headline="CAMP 研究确证长期持续抗炎管理的必要性，并打消了家长对低中剂量吸入激素长期生长安全性的顾虑",
        bullets=camp_bullets,
        figure_filename="fig_camp_fev1_time.png",
        fig_caption="NEJM 经典研究：布地奈德长期治疗 FEV1 与气道反应性变化及安全性评估 (CAMP Group)",
        footnote=db.format_footnote([31]),
        cites=[31]
    )

    # Slide 14: CARE trial (Ref 33) -> UNIQUE FIGURE: fig_care_exacerbations.png
    care_bullets = [
        "儿童青少年人群重磅循证 (Lancet 2025)：纳入 5–15 岁轻度哮喘患儿，随机接受布地奈德-福莫特罗缓解剂或沙丁胺醇 (Hatter, 2025)^[33]",
        "重度急性发作相对率显著降低 45%：布地奈德-福莫特罗组相对率 RR 为 0.55 (95%CI 0.35–0.86，p=0.012)",
        "抗炎缓解（AIR）策略确证获益：表明在有症状需要快速缓解支气管痉挛的同时联合抗炎，可有效阻断炎症级联反应",
        "全面减少全身激素冲击：抗炎缓解组显著降低了因严重急性加重而需要口服激素全身性冲击治疗的发生率"
    ]
    gen.render_left_text_right_figure_slide(
        title="早期ICS-LABA干预的获益：CARE 研究",
        headline="Lancet 2025 最新 CARE 研究证实抗炎缓解（AIR）策略在儿童青少年中同样显著降低 45% 严重急性发作",
        bullets=care_bullets,
        figure_filename="fig_care_exacerbations.png",
        fig_caption="Lancet 2025 原版图表：布地奈德-福莫特罗抗炎缓解对比沙丁胺醇急性发作累积发生率 (CARE Trial)",
        footnote=db.format_footnote([33]),
        cites=[33]
    )

    # Slide 15: Clinical Trials Big Comparison Table (Refs 29, 30, 31, 33)
    gen.render_table_slide(
        title="核心临床试验证据全景对照：从单药抗炎到抗炎缓解策略",
        headline="从 START、CAMP 到最新 CARE 研究，循证医学证据一致支持儿童及青少年哮喘早期、持续抗炎干预",
        table_type="comparison",
        footnote=db.format_footnote([29, 30, 31, 33]),
        cites=[29, 30, 31, 33]
    )

    print("Step 4: Building Part 3 (因病制宜 - 治疗路径升级与吸入装置选择)...")
    # Section 3 Transition (Slide 16)
    p3_bullets = [
        "治疗目标双重维度：当前控制（消除症状、正常活动）与未来风险（防急性加重、防不可逆肺损伤）",
        "合理用药 5R 原则：合适的患者、合适的药物、合适的剂量、合适的途径与合适的疗程构建管理闭环",
        "吸入装置合理匹配：克服儿童峰值吸气流速低难题，优选低流速依赖的共悬浮定量吸入技术",
        "闭合三联创新突破：布地格福填补≥12岁青少年三联空白，显著降低急性发作并持续改善晨间肺功能",
        "全程过渡平稳转诊：建立 12-17 岁青少年至成人呼吸科规范转诊机制，确保规范治疗长期连贯"
    ]
    gen.render_section_slide("PART 03", "因病制宜", "治疗路径升级与吸入装置的合理选择", p3_bullets)

    # Slide 17: Treatment Goals Table (Ref 2)
    gen.render_table_slide(
        title="儿童及青少年哮喘的治疗目标：症状控制与降低未来风险",
        headline="兼顾当前症状消除与未来风险防控，保障正常生长发育、体育就学参与与肺功能达成",
        table_type="goals",
        footnote=db.format_footnote([2]),
        cites=[2]
    )

    # Slide 18: 5R Principles Table (Refs 2, 34)
    gen.render_table_slide(
        title="儿童喘息相关疾病合理用药的一般原则（5R原则）",
        headline="遵循合适的患者、合适的药物、合适的剂量、合适的途径与合适的疗程，构建规范治疗闭环",
        table_type="5R",
        footnote=db.format_footnote([2, 34]),
        cites=[2, 34]
    )

    # Slide 19: Inhalation Device Selection (Refs 34, 35) -> UNIQUE FIGURE: fig_shen_stepwise_inhalation.png
    device_bullets = [
        "分级吸入治疗方案指引：指南明确针对≥6岁儿童制定5级阶梯方案，规范各阶梯吸入装置与药物搭配 (申昆玲, 2018)^[34]",
        "儿童峰值吸气流速（PIFR）较低：年幼及发作期患儿常难以产生足够流速触发干粉吸入器 (DPI) (Silva, 2021)^[35]",
        "共悬浮递送技术突破：磷脂多孔微球包被技术保证药物高度稳定悬浮，避免吸入器内微粒聚团沉降",
        "流速依赖性极低与储雾罐适配：实现气道深部均一沉积，并可配合储雾罐（Spacer）广泛覆盖各年龄段患儿"
    ]
    gen.render_left_figure_right_cards_slide(
        title="儿童及青少年的哮喘治疗需要选择合适的吸入装置",
        headline="依据指南阶梯选择适宜吸入技术，共悬浮技术低流速依赖与高肺沉积，是克服儿童吸入技巧障碍的理想方案",
        figure_filename="fig_shen_stepwise_inhalation.png",
        fig_caption="中华儿科指南经典路径：≥6岁儿童哮喘分级阶梯吸入治疗方案与装置匹配流程 (申昆玲, 2018)",
        bullets=device_bullets,
        footnote=db.format_footnote([34, 35]),
        cites=[34, 35]
    )

    # Slide 20: Breztri KALOS / LOGOS bar chart (Ref 2)
    tri_bullets = [
        "首个且唯一获批≥12岁闭合三联：布地格福（倍择瑞）填补了青少年重度/未控制哮喘闭合三联药物治疗空白^[2]",
        "KALOS & LOGOS 重磅临床验证：全球多中心试验纳入≥12岁哮喘控制不佳患者，与 ICS-LABA 双联标准治疗头对头评估",
        "显著降低重度发作风险：布地格福显著降低年化中重度急性发作率达 26% 以上，带来额外显著保护",
        "持续改善晨间肺功能：显著提升给药前 FEV1 与谷值 FEV1，全天候有效控制日间与夜间喘息呼吸道症状"
    ]
    gen.render_left_cards_right_chart_slide(
        title="布地格福：首个且唯一适用于≥12岁哮喘患者的闭合三联药物",
        headline="KALOS 与 LOGOS 研究证实，在 ICS-LABA 基础上升级布地格福闭合三联可进一步显著降低发作风险并改善肺功能",
        bullets=tri_bullets,
        chart_type="bar",
        footnote=db.format_footnote([2]),
        cites=[2]
    )

    # Slide 21: Transition to adult (Refs 15, 36) -> UNIQUE FIGURE: template_s6_图片 86.png
    trans_bullets = [
        "青春期生理与心理特殊性：面临认知重塑、独立意识增强但健康素养不足，心理阻抗常导致治疗中断与漏用 (韩鹏, 2022)^[15]",
        "建立多学科随访沟通桥梁：将疾病自我管理教育前移，采用数字化管理工具与同伴互助提高依从性",
        "平稳向成人呼吸科过渡转诊：建立 12-17 岁至成人期的标准化过渡通道，确保医疗记录与规范干预路径不中断 (专家建议, 2023)^[36]",
        "全周期健康管理使命：坚持早期诊断、规范抗炎、装置优化与全周期守护，助力每一位哮喘儿童青少年自由呼吸"
    ]
    gen.render_left_figure_right_cards_slide(
        title="向成人过渡：优化青春期哮喘全程管理的实施策略",
        headline="针对青春期心理与行为特点加强知信行教育，建立儿科向成人科规范过渡机制，保障全周期获益",
        figure_filename="template_s6_图片 86.png",
        fig_caption="气道舒张与全程规范管理闭环示意",
        bullets=trans_bullets,
        footnote=db.format_footnote([15, 36]),
        cites=[15, 36]
    )

    print("Step 5: Building Appendix: 36 Reference Master Cross-Reference Tables...")
    app_bullets = [
        "文献 01 - 10：全球及中国流行病学网络调研、国家指南、变应原致敏特征与环境危险因素",
        "文献 11 - 21：基层肺功能开展难点、ERS指南、知信行(KAP)调查、青春期特征与疾病控制负担",
        "文献 22 - 28：NEJM 经典肺功能发育轨迹、成年期持续不缓解预后与早期精准诊断前置条件",
        "文献 29 - 33：START 5年早期抗炎获益、CAMP 生长发育安全性与 Lancet 2025 CARE 抗炎缓解突破",
        "文献 34 - 36：儿科 5R 合理用药原则、吸入流速与共悬浮递送技术、向成人过渡管理专家建议"
    ]
    gen.render_section_slide("APPENDIX", "循证全景", "全套 36 篇中外权威指南与重磅文献全景索引", app_bullets)
    add_reference_appendix_slide(gen, db, 1, 18, "全套循证文献全景映射索引表 (文献 01 - 18)")
    add_reference_appendix_slide(gen, db, 19, 36, "全套循证文献全景映射索引表 (文献 19 - 36)")

    print("Step 6: Adding Closing Slide (THANKS)...")
    gen.render_thanks_slide(
        subtitle="携手规范全程管理 · 守护儿童青少年前行之路",
        dept="儿科呼吸与变态反应循证医学研讨"
    )

    print("Step 7: Saving presentation...")
    gen.save(output_path)
    print("Master pipeline finished successfully!")



    if copy_desktop:
        desktop_target = os.path.expanduser("~/Desktop/儿童及青少年哮喘全程管理_高阶图文版.pptx")
        try:
            shutil.copyfile(output_path, desktop_target)
            print(f"Delivered final deck to Desktop: {desktop_target}")
        except Exception as e:
            print(f"Warning: Could not copy to desktop: {e}")

    return output_path


def generate_deck_from_plan(
    plan: Any,
    output_path: Optional[str] = None,
    copy_desktop: bool = True
) -> str:
    """Renders the entire presentation dynamically from a fully controllable DeckPlan object."""
    meta = plan.metadata
    target_out = output_path or meta.figures_dir + "/../output/儿童及青少年哮喘全程管理_高阶图文版.pptx"
    os.makedirs(os.path.dirname(os.path.abspath(target_out)), exist_ok=True)

    db = CitationDB(meta.refs_path)
    gen = HybridMedicalDeckGenerator(
        template_path=meta.template_path,
        figures_dir=meta.figures_dir,
        design_tokens=plan.design_tokens
    )

    print(f"TraeWork Dynamic Plan Renderer: {len(plan.slides)} slides to render")

    for idx, slide in enumerate(plan.slides, 1):
        stype = slide.slide_type
        # Footnote resolution
        fn = slide.footnote
        if fn is None and slide.citations:
            fn = db.format_footnote(slide.citations)

        if stype == "cover":
            gen.setup_cover_slide(
                title=slide.title,
                subtitle=slide.headline,
                dept=meta.department,
                date_str=meta.date
            )
        elif stype == "agenda":
            chapters = [(c["num"], c["title"], c["desc"]) for c in plan.agenda_chapters]
            gen.setup_agenda_slide(chapters)
        elif stype == "section":
            gen.render_section_slide(
                part_label=slide.part_tag,
                subtitle=slide.part_name,
                theme_title=slide.title,
                bullets=slide.bullets
            )
        elif stype == "dashboard":
            gen.render_dashboard_slide(
                title=slide.title,
                headline=slide.headline,
                kpi_list=slide.kpis or [],
                footnote=fn,
                cites=slide.citations
            )
        elif stype == "left_figure_right_cards":
            fig = slide.figure or {}
            gen.render_left_figure_right_cards_slide(
                title=slide.title,
                headline=slide.headline,
                figure_filename=fig.get("filename", ""),
                fig_caption=fig.get("caption", ""),
                bullets=slide.bullets,
                footnote=fn,
                cites=slide.citations
            )
        elif stype == "left_text_right_figure":
            fig = slide.figure or {}
            gen.render_left_text_right_figure_slide(
                title=slide.title,
                headline=slide.headline,
                bullets=slide.bullets,
                figure_filename=fig.get("filename", ""),
                fig_caption=fig.get("caption", ""),
                footnote=fn,
                cites=slide.citations
            )
        elif stype == "left_cards_right_chart":
            ch = slide.chart or {}
            gen.render_left_cards_right_chart_slide(
                title=slide.title,
                headline=slide.headline,
                bullets=slide.bullets,
                chart_type=ch.get("type", "donut"),
                footnote=fn,
                cites=slide.citations
            )
        elif stype == "table":
            tb = slide.table or {}
            gen.render_table_slide(
                title=slide.title,
                headline=slide.headline,
                table_type=tb.get("type", "comparison"),
                footnote=fn,
                cites=slide.citations
            )
        elif stype == "appendix_table":
            tb = slide.table or {}
            rng = tb.get("range", [1, 18])
            add_reference_appendix_slide(gen, db, rng[0], rng[1], slide.title)
        elif stype == "thanks":
            gen.render_thanks_slide(
                subtitle=slide.headline or "携手规范全程管理 · 守护儿童青少年前行之路",
                dept=meta.department
            )

    gen.save(target_out)
    print(f"Presentation successfully built from plan: {target_out}")

    if copy_desktop:
        out_fname = os.path.basename(target_out)
        desktop_target = os.path.expanduser(f"~/Desktop/{out_fname}")
        try:
            shutil.copyfile(target_out, desktop_target)
            print(f"Delivered final deck to Desktop: {desktop_target}")
        except Exception as e:
            print(f"Warning: Could not copy to desktop: {e}")

    return target_out
