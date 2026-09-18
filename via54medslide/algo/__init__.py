"""
MedSlide Algo - Production Algorithmic Layout, Typography, IR, and Linter Suite
"""

from .layout_solver import LayoutSolver, LayoutMetrics
from .typography import TypographyEngine
from .flexbox_engine import (
    FlexNode, FlexDirection, JustifyContent, AlignItems, FlexboxSolver, Rect
)
from .knuth_plass import KnuthPlassTypesetter, TextItem
from .slide_ir import (
    DeckIR, SlideIR, CardIR, FigureIR, ChartIR, TableIR, FootnoteIR, DesignTokensIR,
    SlideArchetype
)
from .patch_engine import SlidePatchEngine
from .layout_policy import LayoutPolicyEngine, LayoutRecommendation
from .visual_linter import VisualLinter, LintReport, BoundingBox
from .workflow_controller import WorkflowController, WorkflowState

__all__ = [
    'LayoutSolver',
    'LayoutMetrics',
    'TypographyEngine',
    'FlexNode',
    'FlexDirection',
    'JustifyContent',
    'AlignItems',
    'FlexboxSolver',
    'Rect',
    'KnuthPlassTypesetter',
    'TextItem',
    'DeckIR',
    'SlideIR',
    'CardIR',
    'FigureIR',
    'ChartIR',
    'TableIR',
    'FootnoteIR',
    'DesignTokensIR',
    'SlideArchetype',
    'SlidePatchEngine',
    'LayoutPolicyEngine',
    'LayoutRecommendation',
    'VisualLinter',
    'LintReport',
    'BoundingBox',
    'WorkflowController',
    'WorkflowState',
]
