"""Frozen regression tests for deterministic PPTEval 3-axis critic."""

from via54medslide.algo.ppteval_critic import evaluate_deck


def test_perfect_deck_scores_100():
    slides = [
        {"title": "Background", "body": "Heart failure burden.", "citations": ["PMID:1"], "overlaps": 0},
        {"title": "Trial Results", "body": "HR 0.75 (p<0.001).", "citations": ["PMID:2"], "overlaps": 0},
    ]
    report = evaluate_deck(slides, outline_titles=["Background", "Trial Results"])
    assert report.content == 100.0
    assert report.design == 100.0
    assert report.coherence == 100.0
    assert report.overall == 100.0
    assert report.findings == []


def test_missing_citation_and_overlap_penalized():
    slides = [
        {"title": "Intro", "body": "Overview.", "citations": [], "overlaps": 1, "overflows": 1},
        {"title": "Data", "body": "Metric.", "citations": ["DOI:1"], "margin_violations": 1},
    ]
    report = evaluate_deck(slides, outline_titles=["Intro", "Data", "Conclusion"])
    assert report.content == 50.0
    assert report.design == 60.0
    assert report.coherence == 80.0
    assert abs(report.overall - (0.40 * 50 + 0.35 * 60 + 0.25 * 80)) < 0.01
    assert len(report.findings) == 5


def test_empty_deck():
    report = evaluate_deck([])
    assert report.overall == 0.0
    assert "deck is empty" in report.findings
