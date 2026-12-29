"""
validator.py - Production-Grade Declarative Plan Schema & Constraint Validator
Checks colors, citations, file assets, and text limits before compilation.
"""

import os
import re
from typing import List, Dict, Any, Tuple
from .plan import DeckPlan


class ValidationIssue:
    def __init__(self, level: str, target: str, message: str):
        self.level = level # "ERROR" | "WARNING"
        self.target = target
        self.message = message


class PlanValidator:
    def __init__(self):
        pass

    @staticmethod
    def validate_hex_color(hex_str: str) -> bool:
        return bool(re.match(r"^#(?:[0-9a-fA-F]{3}){1,2}$", hex_str))

    def validate(self, plan: DeckPlan) -> Tuple[bool, List[ValidationIssue]]:
        issues: List[ValidationIssue] = []

        # 1. Metadata checks
        if not plan.metadata.title:
            issues.append(ValidationIssue("ERROR", "metadata.title", "主标题不能为空"))

        if not plan.metadata.template_path:
            issues.append(ValidationIssue(
                "ERROR",
                "metadata.template_path",
                "未指定模板文件：请用 --template 指定，或设置环境变量 VIA54_MEDSLIDE_TEMPLATE",
            ))
        elif not os.path.exists(plan.metadata.template_path):
            issues.append(ValidationIssue("ERROR", "metadata.template_path", f"模板文件不存在: {plan.metadata.template_path}"))

        if not plan.metadata.refs_path:
            issues.append(ValidationIssue(
                "ERROR",
                "metadata.refs_path",
                "未指定参考文献包：请用 --refs 指定，或设置环境变量 VIA54_MEDSLIDE_REFS",
            ))
        elif not os.path.exists(plan.metadata.refs_path):
            issues.append(ValidationIssue("ERROR", "metadata.refs_path", f"文献包不存在: {plan.metadata.refs_path}"))

        # 2. Design token checks
        tokens = plan.design_tokens
        for color_field in ["primary_color", "accent_color", "mint_banner_color", "dark_title_color", "dark_text_color"]:
            val = getattr(tokens, color_field, "")
            if val and not self.validate_hex_color(val):
                issues.append(ValidationIssue("ERROR", f"design_tokens.{color_field}", f"无效的十六进制颜色代码: {val}"))

        # 3. Slide checks
        valid_types = {
            "cover", "agenda", "section", "dashboard",
            "left_figure_right_cards", "left_text_right_figure",
            "left_cards_right_chart", "table", "appendix_table", "thanks"
        }

        all_citations = set()
        for idx, s in enumerate(plan.slides, 1):
            sid = s.slide_id or f"Slide #{idx}"
            if s.slide_type not in valid_types:
                issues.append(ValidationIssue("ERROR", f"{sid}.type", f"未知的页面版式类型: {s.slide_type}"))

            if not s.title:
                issues.append(ValidationIssue("ERROR", f"{sid}.title", "页面标题不能为空"))

            # Bounding box safety: check for excessively long headlines
            if s.headline and len(s.headline) > 120:
                issues.append(ValidationIssue("WARNING", f"{sid}.headline", f"核心洞察字符数较长 ({len(s.headline)} 字)，可能在投影小屏上引发排版换行"))

            # Check bullet count
            if s.bullets and len(s.bullets) > 6:
                issues.append(ValidationIssue("WARNING", f"{sid}.bullets", f"单页要点多达 {len(s.bullets)} 条，容易引发卡片纵向高度拥挤，建议拆分"))

            # Check citations
            for c in s.citations:
                if not (1 <= c <= 36):
                    issues.append(ValidationIssue("WARNING", f"{sid}.citations", f"文献序号 {c} 超出标准 1-36 编号范围"))
                all_citations.add(c)

            # Check figure file exists
            if s.figure and s.figure.get("filename"):
                fn = s.figure["filename"]
                full_fig_path = os.path.join(plan.metadata.figures_dir, fn)
                if not os.path.exists(full_fig_path):
                    issues.append(ValidationIssue("WARNING", f"{sid}.figure", f"指定插图文件未在 figures_dir 找到: {fn} (渲染时将自动采用安全占位图)"))

        # 4. Global citation coverage check
        expected_coverage = set(range(1, plan.quality_gate.expected_refs + 1))
        missing_cites = expected_coverage - all_citations
        if missing_cites:
            issues.append(ValidationIssue(
                "WARNING", "global.citations",
                f"有 {len(missing_cites)} 篇文献未在正文上标中覆盖: {sorted(missing_cites)}"
            ))

        has_errors = any(i.level == "ERROR" for i in issues)
        return (not has_errors), issues
