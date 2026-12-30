"""Tests for optional MinerU / Docling / PyMuPDF document parser adapter."""

from __future__ import annotations

from via54medslide.parsers import list_doc_parsers, select_doc_parser


def test_list_doc_parsers_contains_expected_backends():
    reg = list_doc_parsers()
    for name in ("mineru", "docling", "pymupdf", "builtin_stub"):
        assert name in reg
        assert "available" in reg[name]
    assert reg["builtin_stub"]["available"] is True


def test_select_doc_parser_auto_returns_available_backend():
    reg = list_doc_parsers()
    chosen = select_doc_parser("auto")
    assert chosen["active"] in reg
    assert reg[chosen["active"]]["available"] is True


def test_select_doc_parser_unavailable_falls_back_gracefully():
    chosen = select_doc_parser("nonexistent_parser")
    assert chosen["fallback_used"] is True
    assert chosen["requested"] == "nonexistent_parser"
    assert chosen["active"] in list_doc_parsers()
