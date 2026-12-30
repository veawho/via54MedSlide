"""Pluggable SOTA document parser registry for evidence-based medical slides.

Supports optional MinerU (opendatalab/MinerU), Docling (docling-project/docling),
and PyMuPDF with graceful fallback so core slide audits run without heavy ML extras.
"""

from __future__ import annotations

import importlib.util
from typing import Any, Dict


def _has_module(name: str) -> bool:
    try:
        return importlib.util.find_spec(name) is not None
    except (ImportError, ValueError):
        return False


def list_doc_parsers() -> Dict[str, Dict[str, Any]]:
    """Return metadata and live availability for PDF/document parsing backends."""
    has_mineru = _has_module("mineru") or _has_module("magic_pdf")
    return {
        "mineru": {
            "package": "mineru / magic-pdf",
            "available": has_mineru,
            "priority": 1,
            "description": "High-accuracy formula/table layout extraction (MinerU 2.5+/4.x).",
        },
        "docling": {
            "package": "docling",
            "available": _has_module("docling"),
            "priority": 2,
            "description": "IBM Granite-Docling structured document parser (Apache-2.0).",
        },
        "pymupdf": {
            "package": "pymupdf",
            "available": _has_module("pymupdf") or _has_module("fitz"),
            "priority": 3,
            "description": "Fast bbox-level PDF text and rasterization backend.",
        },
        "builtin_stub": {
            "package": "stdlib",
            "available": True,
            "priority": 99,
            "description": "Minimal fallback when no PDF parser backend is installed.",
        },
    }


def select_doc_parser(preferred: str = "auto") -> Dict[str, Any]:
    """Resolve the active parser backend with explicit fallback metadata."""
    registry = list_doc_parsers()
    req = (preferred or "auto").strip().lower()

    if req != "auto":
        info = registry.get(req)
        if info and info["available"]:
            return {
                "requested": req,
                "active": req,
                "fallback_used": False,
                "reason": "",
            }
        # Fall back to best available
        order = sorted(registry.items(), key=lambda kv: kv[1]["priority"])
        for name, meta in order:
            if meta["available"]:
                return {
                    "requested": req,
                    "active": name,
                    "fallback_used": True,
                    "reason": f"parser '{req}' unavailable; falling back to '{name}'",
                }

    order = sorted(registry.items(), key=lambda kv: kv[1]["priority"])
    for name, meta in order:
        if meta["available"]:
            return {
                "requested": "auto",
                "active": name,
                "fallback_used": False,
                "reason": "",
            }
    return {
        "requested": req,
        "active": "builtin_stub",
        "fallback_used": True,
        "reason": "no optional parser installed",
    }
