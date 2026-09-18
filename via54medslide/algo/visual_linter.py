"""
MedSlide Algo - Retina-Level Visual Linter & Geometric Collision Engine
Computes 2D Axis-Aligned Bounding Box (AABB) intersection matrices, detects boundary overflows,
evaluates layout clearance, and scores visual health in memory (< 2ms per slide).
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from .slide_ir import SlideIR, DeckIR


@dataclass
class BoundingBox:
    name: str
    x: float  # inches
    y: float  # inches
    w: float  # inches
    h: float  # inches

    @property
    def x_max(self) -> float:
        return self.x + self.w

    @property
    def y_max(self) -> float:
        return self.y + self.h

    def intersects(self, other: BoundingBox, clearance: float = 0.0) -> bool:
        """Checks if two boxes intersect with an optional required clearance buffer."""
        return not (
            self.x_max + clearance <= other.x or
            other.x_max + clearance <= self.x or
            self.y_max + clearance <= other.y or
            other.y_max + clearance <= self.y
        )

    def overlap_area(self, other: BoundingBox) -> float:
        dx = max(0.0, min(self.x_max, other.x_max) - max(self.x, other.x))
        dy = max(0.0, min(self.y_max, other.y_max) - max(self.y, other.y))
        return dx * dy

    def is_out_of_bounds(self, canvas_w: float = 13.333, canvas_h: float = 7.50, margin: float = 0.2) -> bool:
        return (
            self.x < margin or
            self.y < margin or
            self.x_max > (canvas_w - margin) or
            self.y_max > (canvas_h - margin)
        )


@dataclass
class LintViolation:
    severity: str  # "ERROR", "WARNING"
    code: str      # "COLLISION", "OUT_OF_BOUNDS", "INSUFFICIENT_CLEARANCE", "DENSITY_EXTREME"
    element_a: str
    element_b: Optional[str] = None
    message: str = ""
    suggested_fix: str = ""


@dataclass
class LintReport:
    slide_index: int
    is_valid: bool
    score: float  # 0 to 100
    violations: List[LintViolation] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "slide_index": self.slide_index,
            "is_valid": self.is_valid,
            "score": round(self.score, 1),
            "violations": [
                {
                    "severity": v.severity,
                    "code": v.code,
                    "element_a": v.element_a,
                    "element_b": v.element_b,
                    "message": v.message,
                    "suggested_fix": v.suggested_fix
                }
                for v in self.violations
            ]
        }


class VisualLinter:
    CANVAS_W = 13.333
    CANVAS_H = 7.50
    MIN_CARD_FOOTNOTE_CLEARANCE = 0.12  # inches

    def lint_slide(self, slide: SlideIR) -> LintReport:
        """
        Inspects all bounding boxes of a slide to ensure zero-collision and proper clearance.
        """
        boxes: List[BoundingBox] = []
        violations: List[LintViolation] = []

        # 1. Header Box
        header_box = BoundingBox(name="HeaderTitle", x=0.8, y=0.5, w=11.733, h=0.7)
        boxes.append(header_box)

        # 2. Takeaway Box
        takeaway_box = BoundingBox(name="TakeawayBox", x=0.8, y=1.25, w=11.733, h=0.45)
        boxes.append(takeaway_box)

        # 3. Card Boxes (Derived from LayoutSolver or slide metadata)
        metrics = slide.meta.get("layout_metrics", {})
        card_w = metrics.get("card_width", 3.65)
        card_h = metrics.get("card_height", 4.2)
        card_gap = metrics.get("card_gap", 0.35)
        start_x = 0.8
        top_y = 1.85

        for i, card in enumerate(slide.cards):
            c_box = BoundingBox(
                name=f"Card[{i+1}:{card.title[:8]}]",
                x=start_x + i * (card_w + card_gap),
                y=top_y,
                w=card_w,
                h=card_h
            )
            boxes.append(c_box)

        # 4. Footnote Box
        if slide.footnotes:
            footnote_y = metrics.get("footnote_y", 6.6)
            fn_box = BoundingBox(name="Footnote", x=0.8, y=footnote_y, w=11.733, h=0.4)
            boxes.append(fn_box)

        # Evaluate Out of Bounds
        for b in boxes:
            if b.is_out_of_bounds(self.CANVAS_W, self.CANVAS_H):
                violations.append(LintViolation(
                    severity="ERROR",
                    code="OUT_OF_BOUNDS",
                    element_a=b.name,
                    message=f"元素 {b.name} 超出幻灯片物理画布边界 (y_max={b.y_max:.2f}\" > 7.30\")",
                    suggested_fix="缩减卡片高度或调整排版字号"
                ))

        # Evaluate Collisions & Clearance
        n = len(boxes)
        for i in range(n):
            for j in range(i + 1, n):
                b1 = boxes[i]
                b2 = boxes[j]
                
                # Special clearance rule between Cards and Footnote
                if "Card" in b1.name and b2.name == "Footnote":
                    clearance = b2.y - b1.y_max
                    if clearance < self.MIN_CARD_FOOTNOTE_CLEARANCE:
                        violations.append(LintViolation(
                            severity="ERROR",
                            code="INSUFFICIENT_CLEARANCE",
                            element_a=b1.name,
                            element_b=b2.name,
                            message=f"{b1.name} 与 {b2.name} 垂直安全间距不足 ({clearance:.3f}\" < {self.MIN_CARD_FOOTNOTE_CLEARANCE}\")",
                            suggested_fix="启用 LayoutSolver 动态缩放压低卡片底缘"
                        ))
                elif b1.intersects(b2):
                    violations.append(LintViolation(
                        severity="ERROR",
                        code="COLLISION",
                        element_a=b1.name,
                        element_b=b2.name,
                        message=f"检测到元素重叠遮挡: {b1.name} 与 {b2.name} 发生碰撞 (面积: {b1.overlap_area(b2):.3f} sq in)",
                        suggested_fix="调整卡片列数或启用多列自适应网格"
                    ))

        # Calculate Score
        score = 100.0
        for v in violations:
            if v.severity == "ERROR":
                score -= 25.0
            elif v.severity == "WARNING":
                score -= 10.0
        score = max(0.0, score)

        fill_ratio = metrics.get("fill_ratio", 0.78)
        if fill_ratio < 0.60:
            violations.append(LintViolation(
                severity="WARNING",
                code="DENSITY_EXTREME",
                element_a="SlideCanvas",
                message=f"幻灯片填充率偏低 ({fill_ratio:.1%})，存在视觉空旷风险",
                suggested_fix="丰富要点论据或适当提升字号"
            ))
            score -= 5.0
        elif fill_ratio > 0.90:
            violations.append(LintViolation(
                severity="WARNING",
                code="DENSITY_EXTREME",
                element_a="SlideCanvas",
                message=f"幻灯片填充率过高 ({fill_ratio:.1%})，存在密集阅读疲劳风险",
                suggested_fix="精简要点或分拆幻灯片"
            ))
            score -= 5.0

        is_valid = not any(v.severity == "ERROR" for v in violations)
        return LintReport(slide_index=slide.index, is_valid=is_valid, score=max(0.0, score), violations=violations)

    def lint_deck(self, deck: DeckIR) -> List[LintReport]:
        return [self.lint_slide(s) for s in deck.slides]

    @classmethod
    def format_diagnostic(cls, report: LintReport) -> str:
        """
        Formats report violations into a modern compiler-grade (Rust/ESLint style) terminal diagnostic.
        """
        lines = []
        status = "PASSED" if report.is_valid else "FAILED"
        lines.append(f"┌─ Slide {report.slide_index:02d} Geometric Audit [{status}] (Score: {report.score:.1f}/100)")
        lines.append("│")

        if not report.violations:
            lines.append("│  ✔ Zero collisions, zero overflows, optimal clearance achieved.")
            lines.append("└" + "─" * 60)
            return "\n".join(lines)

        for v in report.violations:
            tag = "error" if v.severity == "ERROR" else "warning"
            lines.append(f"│  {tag}[{v.code}]: {v.message}")
            lines.append("│     ┌─ canvas:geometry")
            lines.append(f"│   1 │ [{v.element_a}]" + (f" vs [{v.element_b}]" if v.element_b else ""))
            lines.append("│     │ ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^")
            if v.suggested_fix:
                lines.append(f"│     = help: {v.suggested_fix}")
            lines.append("│")
        lines.append("└" + "─" * 60)
        return "\n".join(lines)
