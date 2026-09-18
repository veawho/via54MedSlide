"""
MedSlide Algo - Layout Policy Decision Engine
Evaluates content semantic features, entity types, item density, and contrast signals
to recommend the optimal SlideArchetype with confidence scores and explainable rationale.
"""

from __future__ import annotations
import re
from dataclasses import dataclass, field
from typing import List, Dict, Any, Tuple
from .slide_ir import SlideArchetype, SlideIR


@dataclass
class LayoutRecommendation:
    archetype: SlideArchetype
    confidence: float
    reasons: List[str]
    alternatives: List[Tuple[SlideArchetype, float]] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "archetype": self.archetype.value,
            "confidence": round(self.confidence, 3),
            "reasons": self.reasons,
            "alternatives": [(a.value, round(score, 3)) for a, score in self.alternatives]
        }


class LayoutPolicyEngine:
    # Pattern triggers for layout archetypes
    COMPARE_KEYWORDS = [
        "对比", "对照", "vs", "versus", "区别", "优劣", "优缺点", 
        "适应证", "禁忌证", "轻度", "重度", "急性", "慢性", "两组", "差异"
    ]
    
    PROCESS_KEYWORDS = [
        "流程", "路径", "阶梯", "步骤", "管理路径", "随访", "监测", 
        "阶段", "序贯", "评估", "规范化", "诊断流程", "治疗步骤"
    ]
    
    STAT_KEYWORDS = [
        "发生率", "死亡率", "患病率", "有效率", "风险比", "or值", "rr值",
        "百分比", "缓解率", "控制率", "依从性"
    ]

    NUMERIC_PATTERN = re.compile(r'(\d+(?:\.\d+)?%|[pP][\s<>=]+0?\.\d+|\bOR\b|\bHR\b|\bRR\b|\d+(?:\.\d+)?\s*(?:mg|ml|kg|μg|次/天))')

    @classmethod
    def recommend(cls, slide: SlideIR) -> LayoutRecommendation:
        """
        Calculates weighted archetype suitability scores based on text & semantic features.
        """
        title = slide.title or ""
        takeaway = slide.takeaway or ""
        combined_text = f"{title} {takeaway} "
        for c in slide.cards:
            combined_text += f"{c.title} {c.subtitle} {' '.join(c.points)} "

        scores: Dict[SlideArchetype, float] = {
            SlideArchetype.CARD_GRID_2: 0.1,
            SlideArchetype.CARD_GRID_3: 0.2,  # standard default baseline
            SlideArchetype.CARD_GRID_4: 0.1,
            SlideArchetype.SPLIT_COMPARE: 0.05,
            SlideArchetype.TIMELINE_PROCESS: 0.05,
            SlideArchetype.STAT_HERO: 0.05,
            SlideArchetype.SUMMARY_TABLE: 0.05,
        }
        reasons: List[str] = []

        card_count = len(slide.cards)
        has_tables = len(slide.tables) > 0
        has_charts = len(slide.charts) > 0

        # Rule 1: Table present
        if has_tables:
            scores[SlideArchetype.SUMMARY_TABLE] += 0.8
            reasons.append("检测到结构化表格数据，高优先级推荐表格版式")

        # Rule 2: Explicit comparison cues
        compare_hits = sum(1 for kw in cls.COMPARE_KEYWORDS if kw in combined_text.lower())
        if compare_hits > 0:
            boost = min(0.3 + 0.15 * compare_hits, 0.75)
            scores[SlideArchetype.SPLIT_COMPARE] += boost
            reasons.append(f"命中对比关键词({compare_hits}次)，显著提升两栏对比版式权重")

        # Rule 3: Explicit process / timeline cues
        process_hits = sum(1 for kw in cls.PROCESS_KEYWORDS if kw in combined_text.lower())
        if process_hits > 0:
            boost = min(0.3 + 0.15 * process_hits, 0.75)
            scores[SlideArchetype.TIMELINE_PROCESS] += boost
            reasons.append(f"命中诊疗路径/阶梯关键词({process_hits}次)，显著提升时间轴流程版式权重")

        # Rule 4: High density statistics / metric hero
        numeric_matches = cls.NUMERIC_PATTERN.findall(combined_text)
        has_card_metrics = any(c.metric_value for c in slide.cards)
        if len(numeric_matches) >= 3 or has_card_metrics:
            scores[SlideArchetype.STAT_HERO] += 0.5
            reasons.append(f"发现关键临床数值/指标({len(numeric_matches)}处)，提升数据突出版式权重")

        # Rule 5: Card Count matching
        if card_count == 2:
            scores[SlideArchetype.CARD_GRID_2] += 0.4
            scores[SlideArchetype.SPLIT_COMPARE] += 0.2
            reasons.append("卡片数量为2，适配双列或左右对比")
        elif card_count == 3:
            scores[SlideArchetype.CARD_GRID_3] += 0.45
            scores[SlideArchetype.TIMELINE_PROCESS] += 0.2
            reasons.append("卡片数量为3，完美契合标准3卡网格与三阶流程")
        elif card_count == 4:
            scores[SlideArchetype.CARD_GRID_4] += 0.45
            reasons.append("卡片数量为4，适配四象限/四列网格")
        elif card_count > 4:
            scores[SlideArchetype.SUMMARY_TABLE] += 0.3
            scores[SlideArchetype.CARD_GRID_4] += 0.2
            reasons.append(f"卡片数量过多({card_count})，推荐表格或四网格收敛展示")

        # Normalization and ranking
        sorted_scores = sorted(scores.items(), key=lambda item: item[1], reverse=True)
        top_arch, top_score = sorted_scores[0]
        sum_scores = sum(s for _, s in sorted_scores) or 1.0
        confidence = min(top_score / (top_score + sorted_scores[1][1]), 0.98)

        alternatives = [(arch, score / sum_scores) for arch, score in sorted_scores[1:4]]

        return LayoutRecommendation(
            archetype=top_arch,
            confidence=confidence,
            reasons=reasons,
            alternatives=alternatives
        )
