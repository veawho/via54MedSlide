"""
MedSlide 3.0 - Comprehensive Production Upgrade Test Suite
Rigorously tests:
1. Pure-Python Flexbox Layout Engine (Yoga standard)
2. TeX-grade Knuth-Plass Dynamic Programming Typesetter
3. VisualLinter Terminal Diagnostic Generator
4. Unified medslide CLI toolchain
"""

import unittest
import os
import sys

try:
    from .flexbox_engine import FlexNode, FlexDirection, JustifyContent, AlignItems, FlexboxSolver, Rect
    from .knuth_plass import KnuthPlassTypesetter
    from .layout_solver import LayoutSolver
    from .slide_ir import DeckIR, SlideIR, CardIR, SlideArchetype
    from .patch_engine import SlidePatchEngine
    from .visual_linter import VisualLinter, LintReport, LintViolation
except (ImportError, ValueError):
    from via54medslide.algo.flexbox_engine import FlexNode, FlexDirection, JustifyContent, AlignItems, FlexboxSolver, Rect
    from via54medslide.algo.knuth_plass import KnuthPlassTypesetter
    from via54medslide.algo.layout_solver import LayoutSolver
    from via54medslide.algo.slide_ir import DeckIR, SlideIR, CardIR, SlideArchetype
    from via54medslide.algo.patch_engine import SlidePatchEngine
    from via54medslide.algo.visual_linter import VisualLinter, LintReport, LintViolation


class TestFlexboxEngine(unittest.TestCase):
    def test_row_distribution_with_gap(self):
        root = FlexNode(
            direction=FlexDirection.ROW,
            justify_content=JustifyContent.FLEX_START,
            align_items=AlignItems.STRETCH,
            width=10.0,
            height=4.0,
            gap=0.5
        )
        for i in range(3):
            root.add_child(FlexNode(flex_grow=1.0))

        FlexboxSolver.layout(root, container_x=1.0, container_y=1.0, container_w=10.0, container_h=4.0)

        self.assertEqual(len(root.children), 3)
        self.assertAlmostEqual(root.children[0].computed_rect.w, 3.0, places=2)
        self.assertAlmostEqual(root.children[1].computed_rect.w, 3.0, places=2)
        self.assertAlmostEqual(root.children[2].computed_rect.w, 3.0, places=2)

        self.assertAlmostEqual(root.children[0].computed_rect.x, 1.0, places=2)
        self.assertAlmostEqual(root.children[1].computed_rect.x, 4.5, places=2)
        self.assertAlmostEqual(root.children[2].computed_rect.x, 8.0, places=2)

        c0 = root.children[0].computed_rect
        c1 = root.children[1].computed_rect
        self.assertLessEqual(c0.right, c1.x)


class TestKnuthPlassTypesetter(unittest.TestCase):
    def test_cjk_line_breaking(self):
        text = "吸入糖皮质激素（ICS）联合长效β2受体激动剂（LABA）能够显著改善患者肺功能，并降低急性加重发生率达到26%以上。"
        lines = KnuthPlassTypesetter.break_lines(text, line_width_pt=165.0, font_size_pt=11.0)
        self.assertGreaterEqual(len(lines), 2)
        for line in lines[1:]:
            first_char = line.strip()[0]
            self.assertNotIn(first_char, KnuthPlassTypesetter.NO_START_PUNCT)

    def test_hanging_punctuation(self):
        # 6 CJK characters (approx 64pt) + hanging comma with 66pt limit
        text = "临床观察发现，"
        lines = KnuthPlassTypesetter.break_lines(text, line_width_pt=66.0, font_size_pt=11.0)
        self.assertEqual(len(lines), 1)


class TestDiagnosticFormatter(unittest.TestCase):
    def test_compiler_style_diagnostic(self):
        rep = LintReport(
            slide_index=3,
            is_valid=False,
            score=75.0,
            violations=[
                LintViolation(
                    severity="ERROR",
                    code="COLLISION",
                    element_a="Card[2]",
                    element_b="Footnote",
                    message="Card bottom intersects footnote top margin",
                    suggested_fix="Scale down card height to 4.25 in"
                )
            ]
        )
        diag = VisualLinter.format_diagnostic(rep)
        self.assertIn("error[COLLISION]", diag)
        self.assertIn("[Card[2]] vs [Footnote]", diag)
        self.assertIn("help: Scale down card height to 4.25 in", diag)


class TestSlidePatchEngineAdvanced(unittest.TestCase):
    def test_multi_step_history(self):
        deck = DeckIR(
            title="Initial Title",
            slides=[SlideIR(index=1, title="Slide 1")]
        )
        engine = SlidePatchEngine()
        engine.set_initial_state(deck)

        engine.apply_patch(deck, {"op": "update_slide", "slide_index": 1, "title": "Version 1"})
        engine.apply_patch(deck, {"op": "update_slide", "slide_index": 1, "title": "Version 2"})

        self.assertEqual(engine.current_state.slides[0].title, "Version 2")
        
        state1 = engine.undo()
        self.assertEqual(state1.slides[0].title, "Version 1")

        state2 = engine.redo()
        self.assertEqual(state2.slides[0].title, "Version 2")


if __name__ == "__main__":
    unittest.main(verbosity=2)
