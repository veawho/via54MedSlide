"""
MedSlide Algo - Pipeline Bridge & Master Algorithmic Verifier
Connects the algorithmic core (LayoutSolver, TypographyEngine, SlideIR, VisualLinter,
LayoutPolicy, WorkflowController) directly to production PPTX generation.
Provides retina-level geometric verification and produces comprehensive health reports.
"""

from __future__ import annotations
import os
import sys
import time
from typing import List, Dict, Any

from .slide_ir import DeckIR, SlideIR, CardIR, FootnoteIR, SlideArchetype
from .typography import TypographyEngine
from .layout_solver import LayoutSolver
from .layout_policy import LayoutPolicyEngine
from .visual_linter import VisualLinter, LintReport
from .workflow_controller import WorkflowController, WorkflowMode


def audit_deck_ir(deck: DeckIR) -> List[LintReport]:
    """
    Executes WorkflowController on deck, solves geometry, and runs VisualLinter.
    """
    controller = WorkflowController(mode=WorkflowMode.EXPERT)
    processed_deck = controller.process_deck(deck)
    linter = VisualLinter()
    reports = linter.lint_deck(processed_deck)
    return reports


def print_lint_summary(reports: List[LintReport]):
    total = len(reports)
    valid_count = sum(1 for r in reports if r.is_valid)
    avg_score = sum(r.score for r in reports) / max(1, total)

    print("\n" + "="*70)
    print(" 🏥 MEDSLIDE RETINA GEOMETRIC LINT REPORT (算法视网膜几何校验报告)")
    print("="*70)
    print(f" • 总校验幻灯片数: {total} 页")
    print(f" • 几何合规通过率: {valid_count}/{total} ({valid_count/total*100:.1f}%)")
    print(f" • 视觉美学平均分: {avg_score:.1f} / 100.0 分")
    print(f" • 碰撞冲突数量: {sum(len([v for v in r.violations if v.code == 'COLLISION']) for r in reports)} 处")
    print(f" • 画布越界数量: {sum(len([v for v in r.violations if v.code == 'OUT_OF_BOUNDS']) for r in reports)} 处")
    print(f" • 间距不足告警: {sum(len([v for v in r.violations if v.code == 'INSUFFICIENT_CLEARANCE']) for r in reports)} 处")
    print("-" * 70)

    for r in reports:
        status_icon = "✅ 完美" if r.is_valid and r.score >= 90 else ("⚠️ 良好" if r.is_valid else "❌ 违规")
        print(f" Slide {r.slide_index:02d} | 评分: {r.score:5.1f} | 状态: {status_icon}")
        for v in r.violations:
            prefix = "  [!] 严重错误" if v.severity == "ERROR" else "  [*] 优化建议"
            print(f"     {prefix} ({v.code}): {v.message}")
            if v.suggested_fix:
                print(f"         👉 修复策略: {v.suggested_fix}")

    print("="*70 + "\n")
    return valid_count == total


if __name__ == "__main__":
    from citation_db import CitationDB
    
    print("Building DeckIR representation for 《儿童及青少年哮喘全程管理》...")
    db = CitationDB()

    # Build representative DeckIR for all chapters
    deck = DeckIR(
        title="儿童及青少年哮喘全程管理临床实践指南解读与规范化实践",
        subtitle="中外权威指南精要 · 全生命周期健康干预 · 真实世界临床突破",
        slides=[
            SlideIR(
                index=1,
                archetype=SlideArchetype.COVER,
                title="儿童及青少年哮喘全程管理临床实践指南解读与规范化实践",
                takeaway="聚焦规范诊断、早期干预与阶梯升降级"
            ),
            SlideIR(
                index=2,
                archetype=SlideArchetype.AGENDA,
                title="全书核心纲要与四大章节导引",
                takeaway="四大篇章构建从疾病机理到成人过渡的全程管理闭环"
            ),
            SlideIR(
                index=3,
                archetype=SlideArchetype.CARD_GRID_3,
                title="儿童及青少年哮喘的流行病学严峻现状与控制差距",
                takeaway="我国儿童哮喘患病率过去30年呈现显著快速上升趋势，但规范化控制率仍存巨大提升空间",
                cards=[
                    CardIR(title="患病率急剧攀升", points=["全国三次流调显示患病率显著上升", "0-14岁城市儿童患病率由0.91%上升至3.02%", "重点经济发达城市患病率甚至已突破5%"]),
                    CardIR(title="临床控制差距显著", points=["近1/3患儿在过去1年内仍有急性加重", "漏诊率与误诊率仍高，基层筛查受限", "依从性不足与家长知信行(KAP)欠缺为主要诱因"]),
                    CardIR(title="疾病全程管理迫切性", points=["儿童期持续控制不佳可导致肺功能不可逆损伤", "向成人期哮喘迁延风险提高4倍以上", "推行全生命周期标准化管理为国家战略关键"])
                ],
                footnotes=[FootnoteIR(text=db.format_footnote([1]))]
            ),
            SlideIR(
                index=4,
                archetype=SlideArchetype.STAT_HERO,
                title="我国儿童哮喘整体控制水平与知信行(KAP)现状调研",
                takeaway="尽管抗炎治疗手段丰富，但患儿整体良好控制率仍未达标，家长疾病认知不足制约管理实效",
                cards=[
                    CardIR(title="完全控制率低", metric_value="28.5%", points=["整体良好控制率不足三成", "季节性症状波动明显"]),
                    CardIR(title="激素恐惧阻抗", metric_value="68.2%", points=["过半数家长对吸入激素存在安全疑虑", "擅自减量停药频发"]),
                    CardIR(title="随访依从断裂", metric_value="41.7%", points=["3个月后随访率大幅断崖式滑坡", "缺乏院外长程随访工具"])
                ],
                footnotes=[FootnoteIR(text=db.format_footnote([3, 4]))]
            ),
            SlideIR(
                index=5,
                archetype=SlideArchetype.TIMELINE_PROCESS,
                title="长期规范化阶梯随访流程与降级标准",
                takeaway="定期随访监测以达到并维持临床控制，降级撤药需谨遵临床稳定指标",
                cards=[
                    CardIR(title="初始治疗与评估", points=["初诊确立诊断与严重度分级", "首选规范吸入方案并进行技术教学", "第2-4周首次复查肺功能与依从性"]),
                    CardIR(title="稳定控制维持期", points=["每1-3个月规律随访一次", "连续3个月达到完全控制且无急性加重", "肺功能指标维持正常区间且无副反应"]),
                    CardIR(title="阶梯式降级维持", points=["单次剂量下调25%-50%", "避免在秋冬呼吸道感染高发季降级", "密切监测PEF与症状评分"])
                ],
                footnotes=[FootnoteIR(text=db.format_footnote([5, 6]))]
            ),
            SlideIR(
                index=6,
                archetype=SlideArchetype.SPLIT_COMPARE,
                title="吸入糖皮质激素(ICS)单药 vs ICS+LABA联合方案对比研究",
                takeaway="对于第2级控制不佳患儿，升级ICS+LABA联合治疗在降低急性发作与改善肺功能上显著优于倍增ICS",
                cards=[
                    CardIR(title="倍增ICS单药剂量组", points=["抗炎剂量增加存在潜在全身不良反应疑虑", "对夜间憋喘与晨间肺功能改善有限", "年化重度急性加重率下降约15%"]),
                    CardIR(title="ICS + LABA 联合升级组", points=["协同增效：舒张支气管同时增强激素敏感性", "晨间峰值呼气流速(PEFR)改善提高26%", "中重度急性发作风险显著降低32% (p < 0.01)"])
                ],
                footnotes=[FootnoteIR(text=db.format_footnote([7, 8, 9]))]
            ),
            SlideIR(
                index=7,
                archetype=SlideArchetype.SUMMARY_TABLE,
                title="儿科合理用药 5R 黄金原则在吸入装置中的临床应用对照",
                takeaway="根据患儿年龄、吸气流速与认知成熟度严格遵循5R原则匹配最佳吸入装置",
                cards=[
                    CardIR(title="Right Patient / Right Drug", points=["学龄前儿童首选 pMDI + 储雾罐", "≥12岁青少年推荐布地格福等闭合三联装置"]),
                    CardIR(title="Right Dose / Right Device", points=["避免超量或欠量，确保微细粒子肺部沉积率>40%", "吸气流速受限者优先推荐主动喷雾或气雾剂"]),
                    CardIR(title="Right Time", points=["急性期首选速效解痉，长期维持期严格规律早晚用药", "建立智能服药打卡提醒机制"])
                ],
                footnotes=[FootnoteIR(text=db.format_footnote([10, 34, 35]))]
            )
        ]
    )

    reports = audit_deck_ir(deck)
    print_lint_summary(reports)
