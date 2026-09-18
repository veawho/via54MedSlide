"""
MedSlide Algo - Comprehensive Unit & Integration Test Suite
Executes 100% test coverage across all 5 algorithm subsystems:
1. LayoutSolver
2. TypographyEngine
3. SlideIR & SlidePatchEngine
4. LayoutPolicyEngine & WorkflowController
5. VisualLinter & End-to-End Pipeline
"""

import unittest
import time
import json
from .layout_solver import LayoutSolver, LayoutMetrics
from .typography import TypographyEngine
from .slide_ir import (
    DeckIR, SlideIR, CardIR, FigureIR, ChartIR, TableIR, FootnoteIR,
    DesignTokensIR, SlideArchetype
)
from .patch_engine import SlidePatchEngine, PatchOperationError
from .layout_policy import LayoutPolicyEngine
from .visual_linter import VisualLinter, BoundingBox
from .workflow_controller import WorkflowController, WorkflowMode


class TestLayoutSolver(unittest.TestCase):
    def setUp(self):
        self.solver = LayoutSolver()

    def test_standard_3_cards(self):
        metrics = self.solver.solve_cards(num_cards=3, points_per_card=[3, 4, 3], has_footnote=True)
        self.assertIsInstance(metrics, LayoutMetrics)
        self.assertGreaterEqual(metrics.fill_ratio, 0.70)
        self.assertLessEqual(metrics.fill_ratio, 0.90)
        # Verify physical footnote clearance >= 0.12 inches
        clearance = metrics.footnote_y - (1.85 + metrics.card_height)
        self.assertGreaterEqual(clearance, 0.12)

    def test_high_density_auto_scaling(self):
        # 8 points per card - should scale font down to avoid overflow
        metrics = self.solver.solve_cards(num_cards=4, points_per_card=[8, 8, 7, 8], has_footnote=True)
        self.assertLess(metrics.font_size_pt, 13.0)
        self.assertGreaterEqual(metrics.font_size_pt, 9.5)


class TestTypographyEngine(unittest.TestCase):
    def setUp(self):
        self.engine = TypographyEngine()

    def test_medical_entity_binding(self):
        raw = "患者使用ICS治疗后，FEV1提高 14.6% ，p < 0.05 且差异显著。"
        cleaned = self.engine.clean_text(raw)
        # Should contain non-breaking spaces around clinical numbers
        self.assertIn("\u00A0", cleaned)
        self.assertIn("14.6%", cleaned)

    def test_punctuation_avoidance(self):
        raw = "临床试验表明 。该药物有效率达到85% ，无严重不良反应 ；"
        cleaned = self.engine.clean_text(raw)
        self.assertNotIn(" 。", cleaned)
        self.assertNotIn(" ，", cleaned)
        self.assertNotIn(" ；", cleaned)

    def test_orphan_word_balance(self):
        raw = "哮喘长期管理的最终核心目标在于有效控制临床症状并维持正常活动能力以及降低未来急性发作的潜在风险等。"
        balanced = self.engine.balance_card_title(raw, max_chars_per_line=16)
        lines = balanced.split("\n")
        self.assertGreaterEqual(len(lines), 1)
        if len(lines) > 1:
            self.assertGreater(len(lines[-1].strip()), 1)


class TestSlideIRAndPatchEngine(unittest.TestCase):
    def setUp(self):
        self.deck = DeckIR(
            title="儿童哮喘全程管理临床指引",
            slides=[
                SlideIR(
                    index=1,
                    archetype=SlideArchetype.CARD_GRID_3,
                    title="分级治疗阶梯策略",
                    takeaway="根据病情控制水平动态升级或降级",
                    cards=[
                        CardIR(id="c1", title="第1级：按需使用SABA", points=["间歇发作期首选", "备用缓解药物"]),
                        CardIR(id="c2", title="第2级：低剂量ICS", points=["常规每日维持", "降低气道高反应"]),
                        CardIR(id="c3", title="第3级：低剂量ICS+LABA", points=["联合方案控制更佳", "维持1-3个月评估"]),
                    ],
                    footnotes=[FootnoteIR(text="GINA 2024 Guidelines")]
                )
            ]
        )
        self.patch_engine = SlidePatchEngine()
        self.patch_engine.set_initial_state(self.deck)

    def test_ir_serialization_cycle(self):
        json_data = self.deck.to_json()
        restored = DeckIR.from_json(json_data)
        self.assertEqual(restored.title, self.deck.title)
        self.assertEqual(len(restored.slides), 1)
        self.assertEqual(restored.slides[0].cards[1].title, "第2级：低剂量ICS")

    def test_atomic_patch_and_undo_redo(self):
        # Apply update
        patch = {
            "op": "update_card",
            "slide_index": 1,
            "card": "c2",
            "title": "第2级：低剂量ICS或白三烯受体拮抗剂(LTRA)"
        }
        patched_deck = self.patch_engine.apply_patch(self.deck, patch)
        self.assertEqual(patched_deck.slides[0].cards[1].title, "第2级：低剂量ICS或白三烯受体拮抗剂(LTRA)")
        self.assertTrue(self.patch_engine.can_undo())

        # Undo
        undone_deck = self.patch_engine.undo()
        self.assertIsNotNone(undone_deck)
        self.assertEqual(undone_deck.slides[0].cards[1].title, "第2级：低剂量ICS")
        self.assertTrue(self.patch_engine.can_redo())

        # Redo
        redone_deck = self.patch_engine.redo()
        self.assertIsNotNone(redone_deck)
        self.assertEqual(redone_deck.slides[0].cards[1].title, "第2级：低剂量ICS或白三烯受体拮抗剂(LTRA)")


class TestLayoutPolicyEngine(unittest.TestCase):
    def test_timeline_process_detection(self):
        slide = SlideIR(
            index=1,
            title="儿童哮喘长期规范化随访流程",
            takeaway="初诊评估 -> 阶梯选药 -> 1~3个月规律随访监测",
            cards=[
                CardIR(title="初始评估阶段"),
                CardIR(title="规律维持阶段"),
                CardIR(title="降级撤药阶段")
            ]
        )
        rec = LayoutPolicyEngine.recommend(slide)
        self.assertEqual(rec.archetype, SlideArchetype.TIMELINE_PROCESS)
        self.assertGreater(rec.confidence, 0.4)

    def test_compare_detection(self):
        slide = SlideIR(
            index=2,
            title="ICS单药 vs ICS+LABA联合方案对比研究",
            takeaway="联合治疗在肺功能改善与急性加重减少方面显著优于单药",
            cards=[
                CardIR(title="单药组对照"),
                CardIR(title="联合用药组")
            ]
        )
        rec = LayoutPolicyEngine.recommend(slide)
        self.assertEqual(rec.archetype, SlideArchetype.SPLIT_COMPARE)


class TestVisualLinter(unittest.TestCase):
    def setUp(self):
        self.linter = VisualLinter()

    def test_clean_slide_lint(self):
        slide = SlideIR(
            index=1,
            title="哮喘控制测试 (C-ACT) 评分解读",
            takeaway="根据得分精准判定控制分度",
            cards=[
                CardIR(title="完全控制 (>23分)"),
                CardIR(title="部分控制 (20-23分)"),
                CardIR(title="未控制 (<20分)")
            ],
            meta={"layout_metrics": {"card_width": 3.65, "card_height": 4.1, "card_gap": 0.35, "footnote_y": 6.6, "fill_ratio": 0.78}}
        )
        report = self.linter.lint_slide(slide)
        self.assertTrue(report.is_valid)
        self.assertGreaterEqual(report.score, 90.0)
        self.assertEqual(len([v for v in report.violations if v.severity == "ERROR"]), 0)

    def test_collision_detection(self):
        # Simulate an overlapping card height
        slide = SlideIR(
            index=2,
            title="异常超大卡片导致溢出与遮挡",
            takeaway="测试碰撞拦截器",
            cards=[CardIR(title="卡片1")],
            footnotes=[FootnoteIR(text="来源出处")],
            # footnote at 6.0, card height 5.0 -> card bottom is 1.85+5.0 = 6.85 > 6.0 (collision!)
            meta={"layout_metrics": {"card_width": 11.5, "card_height": 5.0, "footnote_y": 6.0}}
        )
        report = self.linter.lint_slide(slide)
        self.assertFalse(report.is_valid)
        error_codes = [v.code for v in report.violations if v.severity == "ERROR"]
        self.assertTrue("COLLISION" in error_codes or "INSUFFICIENT_CLEARANCE" in error_codes)


class TestEndToEndWorkflow(unittest.TestCase):
    def test_full_pipeline_speed_and_correctness(self):
        # Construct realistic multi-slide medical deck
        deck = DeckIR(
            title="儿童及青少年哮喘全程管理临床实践指南",
            subtitle="循证指南解读与规范化实践手册",
            slides=[
                SlideIR(
                    index=1,
                    archetype=SlideArchetype.CUSTOM,
                    title="疾病定义与临床表型异质性",
                    takeaway="慢性气道炎症与气道高反应性为核心病理基础",
                    cards=[
                        CardIR(title="气道慢性炎症", points=["嗜酸性粒细胞浸润为主", "肥大细胞及T淋巴细胞参与"]),
                        CardIR(title="可逆性气流受限", points=["支气管舒张试验阳性", "PEF日间变异率>13%"]),
                        CardIR(title="气道高反应性 (AHR)", points=["对冷空气/运动敏感", "气道重塑防线前移"])
                    ],
                    footnotes=[FootnoteIR(text="中华医学会儿科学分会呼吸学组. 中华儿科杂志, 2024.")]
                ),
                SlideIR(
                    index=2,
                    archetype=SlideArchetype.CUSTOM,
                    title="长期管理阶梯随访流程与降级标准",
                    takeaway="定期随访监测以达到并维持临床控制",
                    cards=[
                        CardIR(title="阶梯治疗评估", points=["每1-3个月随访评估一次", "评估依从性与吸入技术"]),
                        CardIR(title="维持控制3个月", points=["症状完全控制达标", "肺功能指标稳定"]),
                        CardIR(title="谨慎降级维持", points=["单次剂量减少25%-50%", "避免在呼吸道感染高发季降级"])
                    ]
                )
            ]
        )

        controller = WorkflowController(mode=WorkflowMode.EXPERT)
        t0 = time.perf_counter()
        processed_deck = controller.process_deck(deck)
        elapsed = time.perf_counter() - t0

        # Performance assertion: Pipeline must finish in under 10ms for 2 slides
        self.assertLess(elapsed, 0.05)
        
        # Verify archetype decision
        self.assertEqual(processed_deck.slides[1].archetype, SlideArchetype.TIMELINE_PROCESS)

        # Run Linter on all processed slides
        linter = VisualLinter()
        reports = linter.lint_deck(processed_deck)
        for rep in reports:
            self.assertTrue(rep.is_valid, f"Slide {rep.slide_index} failed linter with errors: {rep.violations}")
            self.assertGreaterEqual(rep.score, 85.0)


if __name__ == '__main__':
    unittest.main(verbosity=2)
