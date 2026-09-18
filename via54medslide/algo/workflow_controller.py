"""
MedSlide Algo - Dual-Mode Workflow Controller
Orchestrates the entire slide production pipeline across states, supporting both
'Guided Mode' (interactive step confirmation & suggestions) and 'Expert Mode' (headless fast-path).
"""

from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
import time
from typing import Callable, Dict, Any, List, Optional
from .slide_ir import DeckIR, SlideIR
from .layout_policy import LayoutPolicyEngine, LayoutRecommendation
from .layout_solver import LayoutSolver
from .typography import TypographyEngine


class WorkflowMode(str, Enum):
    GUIDED = "GUIDED"   # Interactive, provides advice & confirmation gates
    EXPERT = "EXPERT"   # Batch, zero-prompt fast pipeline


class WorkflowStage(str, Enum):
    IDLE = "IDLE"
    OUTLINE_INGESTION = "OUTLINE_INGESTION"
    POLICY_DECISION = "POLICY_DECISION"
    TYPOGRAPHY_OPTIMIZATION = "TYPOGRAPHY_OPTIMIZATION"
    LAYOUT_SOLVING = "LAYOUT_SOLVING"
    GEOMETRY_LINTING = "GEOMETRY_LINTING"
    RENDERING = "RENDERING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


@dataclass
class WorkflowState:
    stage: WorkflowStage = WorkflowStage.IDLE
    mode: WorkflowMode = WorkflowMode.EXPERT
    deck: Optional[DeckIR] = None
    recommendations: Dict[int, LayoutRecommendation] = field(default_factory=dict)
    timings: Dict[str, float] = field(default_factory=dict)
    warnings: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)
    checkpoint_callback: Optional[Callable[[str, Any], bool]] = None

    def to_summary(self) -> Dict[str, Any]:
        return {
            "stage": self.stage.value,
            "mode": self.mode.value,
            "total_slides": len(self.deck.slides) if self.deck else 0,
            "timings_ms": {k: round(v * 1000, 2) for k, v in self.timings.items()},
            "warnings_count": len(self.warnings),
            "errors_count": len(self.errors)
        }


class WorkflowController:
    def __init__(self, mode: WorkflowMode = WorkflowMode.EXPERT):
        self.mode = mode
        self.state = WorkflowState(mode=mode)
        self.layout_solver = LayoutSolver()
        self.typography = TypographyEngine()

    def set_checkpoint_callback(self, callback: Callable[[str, Any], bool]) -> None:
        """For guided mode: callback(stage, payload) -> True to proceed, False to abort/pause"""
        self.state.checkpoint_callback = callback

    def process_deck(self, deck: DeckIR) -> DeckIR:
        """
        Executes the full algorithmic pipeline on a DeckIR.
        """
        self.state.deck = deck
        self.state.stage = WorkflowStage.OUTLINE_INGESTION
        start_total = time.perf_counter()

        # Step 1: Policy Decision
        self.state.stage = WorkflowStage.POLICY_DECISION
        t0 = time.perf_counter()
        for slide in deck.slides:
            rec = LayoutPolicyEngine.recommend(slide)
            self.state.recommendations[slide.index] = rec
            # If archetype is CUSTOM or not specified, adopt recommended
            if slide.archetype.value == "CUSTOM":
                slide.archetype = rec.archetype
        self.state.timings["policy_decision"] = time.perf_counter() - t0

        if self.mode == WorkflowMode.GUIDED and self.state.checkpoint_callback:
            approved = self.state.checkpoint_callback("policy_decision", self.state.recommendations)
            if not approved:
                self.state.stage = WorkflowStage.IDLE
                return deck

        # Step 2: Typography Optimization (Atomic binding & punctuation balance)
        self.state.stage = WorkflowStage.TYPOGRAPHY_OPTIMIZATION
        t0 = time.perf_counter()
        for slide in deck.slides:
            slide.title = self.typography.clean_text(slide.title)
            slide.takeaway = self.typography.clean_text(slide.takeaway)
            for card in slide.cards:
                card.title = self.typography.clean_text(card.title)
                card.subtitle = self.typography.clean_text(card.subtitle)
                card.points = [self.typography.clean_text(p) for p in card.points]
                if card.metric_value:
                    card.metric_value = self.typography.clean_text(card.metric_value)
        self.state.timings["typography"] = time.perf_counter() - t0

        # Step 3: Layout Solving (Constrained geometry calculation)
        self.state.stage = WorkflowStage.LAYOUT_SOLVING
        t0 = time.perf_counter()
        for slide in deck.slides:
            # Feed slide content into LayoutSolver to compute card bounds
            card_count = max(len(slide.cards), 1)
            points_per_card = [len(c.points) for c in slide.cards]
            metrics = self.layout_solver.solve_cards(
                num_cards=card_count,
                points_per_card=points_per_card,
                has_footnote=len(slide.footnotes) > 0
            )
            # Store calculated metrics into slide metadata
            slide.meta["layout_metrics"] = {
                "font_size_pt": metrics.font_size_pt,
                "line_spacing": metrics.line_spacing,
                "card_height": metrics.card_height,
                "card_width": metrics.card_width,
                "card_gap": metrics.card_gap,
                "fill_ratio": metrics.fill_ratio,
                "footnote_y": metrics.footnote_y
            }
        self.state.timings["layout_solving"] = time.perf_counter() - t0

        self.state.stage = WorkflowStage.COMPLETED
        self.state.timings["total"] = time.perf_counter() - start_total
        return self.state.deck
