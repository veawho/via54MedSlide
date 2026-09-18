"""
differ.py - Declarative Presentation Plan Diff Engine
Compares two plan files and highlights modified variables, design tokens, and slide content.
"""

from typing import List, Dict, Any
from .plan import DeckPlan


class PlanDiffer:
    @staticmethod
    def diff(plan_a: DeckPlan, plan_b: DeckPlan) -> List[str]:
        lines = []

        # 1. Metadata diff
        ma = plan_a.metadata.to_dict()
        mb = plan_b.metadata.to_dict()
        meta_diffs = []
        for k in ma:
            if ma[k] != mb.get(k):
                meta_diffs.append(f"  • {k}: '{ma[k]}' ➔ '{mb.get(k)}'")
        if meta_diffs:
            lines.append("📌 全局元数据变更 (Metadata Changes):")
            lines.extend(meta_diffs)

        # 2. Design tokens diff
        ta = plan_a.design_tokens.to_dict()
        tb = plan_b.design_tokens.to_dict()
        token_diffs = []
        for k in ta:
            if ta[k] != tb.get(k):
                token_diffs.append(f"  • {k}: {ta[k]} ➔ {tb.get(k)}")
        if token_diffs:
            lines.append("\n🎨 设计系统 Token 变更 (Design Tokens):")
            lines.extend(token_diffs)

        # 3. Slide diffs
        lines.append(f"\n📑 幻灯页面内容差异对比 (Slides Comparison: {len(plan_a.slides)} vs {len(plan_b.slides)}):")
        slides_a_map = {s.slide_id: s for s in plan_a.slides}
        slides_b_map = {s.slide_id: s for s in plan_b.slides}

        all_ids = list(dict.fromkeys([s.slide_id for s in plan_a.slides] + [s.slide_id for s in plan_b.slides]))

        for sid in all_ids:
            sa = slides_a_map.get(sid)
            sb = slides_b_map.get(sid)
            if sa and not sb:
                lines.append(f"  [-] 删除页面: [{sid}] {sa.title}")
            elif not sa and sb:
                lines.append(f"  [+] 新增页面: [{sid}] {sb.title}")
            else:
                # Compare fields
                diffs = []
                if sa.title != sb.title:
                    diffs.append(f"    - Title: '{sa.title}' ➔ '{sb.title}'")
                if sa.headline != sb.headline:
                    diffs.append(f"    - Headline: '{sa.headline}' ➔ '{sb.headline}'")
                if sa.citations != sb.citations:
                    diffs.append(f"    - Citations: {sa.citations} ➔ {sb.citations}")
                if sa.bullets != sb.bullets:
                    diffs.append(f"    - Bullets: {len(sa.bullets)} 条 ➔ {len(sb.bullets)} 条 (内容有变更)")
                if diffs:
                    lines.append(f"  [*] 修改页面: [{sid}] {sb.title}")
                    lines.extend(diffs)

        if len(lines) <= 1:
            lines.append("  (无任何变量差异，两份计划完全一致)")

        return lines
