"""
locator.py - Smart Asset Auto-Discovery & Health Diagnostic
Finds templates, literature archives, and figures across common project directories
so that newcomers never have to remember or specify absolute filesystem paths.
"""

import os
from typing import Dict, Optional, Tuple


class AssetLocator:
    """Intelligently locates presentation templates, reference ZIPs, and figure assets."""

    DEFAULT_SEARCH_PATHS = [
        os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "templates_and_assets"),
        os.getcwd(),
        os.path.expanduser("~/.gemini/antigravity/scratch/hh_ai_eval"),
        os.path.expanduser("~/.gemini/antigravity/scratch"),
        os.path.expanduser("~/Desktop"),
        os.path.expanduser("~/Downloads"),
    ]

    @classmethod
    def find_template(cls, user_path: Optional[str] = None) -> Optional[str]:
        """Locate 幻灯模板.pptx."""
        if user_path and os.path.exists(user_path):
            return os.path.abspath(user_path)

        filenames = ["幻灯模板.pptx", "template.pptx", "med_template.pptx"]
        for base in cls.DEFAULT_SEARCH_PATHS:
            if not os.path.exists(base):
                continue
            for fname in filenames:
                cand = os.path.join(base, fname)
                if os.path.exists(cand) and os.path.getsize(cand) > 1000:
                    return os.path.abspath(cand)

            # Look one level deep
            try:
                for entry in os.scandir(base):
                    if entry.is_dir() and not entry.name.startswith("."):
                        for fname in filenames:
                            cand = os.path.join(entry.path, fname)
                            if os.path.exists(cand) and os.path.getsize(cand) > 1000:
                                return os.path.abspath(cand)
            except Exception:
                pass
        return None

    @classmethod
    def find_references_zip(cls, user_path: Optional[str] = None) -> Optional[str]:
        """Locate 参考文献.zip."""
        if user_path and os.path.exists(user_path):
            return os.path.abspath(user_path)

        filenames = ["参考文献.zip", "references.zip", "refs.zip", "36篇文献.zip"]
        for base in cls.DEFAULT_SEARCH_PATHS:
            if not os.path.exists(base):
                continue
            for fname in filenames:
                cand = os.path.join(base, fname)
                if os.path.exists(cand) and os.path.getsize(cand) > 1000:
                    return os.path.abspath(cand)

            try:
                for entry in os.scandir(base):
                    if entry.is_dir() and not entry.name.startswith("."):
                        for fname in filenames:
                            cand = os.path.join(entry.path, fname)
                            if os.path.exists(cand) and os.path.getsize(cand) > 1000:
                                return os.path.abspath(cand)
            except Exception:
                pass
        return None

    @classmethod
    def find_outline(cls, user_path: Optional[str] = None) -> Optional[str]:
        """Locate story/outline document (.docx, .md, .txt, .json)."""
        if user_path and os.path.exists(user_path):
            return os.path.abspath(user_path)

        filenames = [
            "9.9_故事线_儿童及青少年哮喘全程管理.docx",
            "大纲.md",
            "大纲.docx",
            "大纲.txt",
            "outline.md",
            "outline.docx",
            "outline.txt",
            "故事线.docx",
            "故事线.md",
        ]
        for base in cls.DEFAULT_SEARCH_PATHS:
            if not os.path.exists(base):
                continue
            for fname in filenames:
                cand = os.path.join(base, fname)
                if os.path.exists(cand) and os.path.getsize(cand) > 50:
                    return os.path.abspath(cand)

            try:
                for entry in os.scandir(base):
                    if entry.is_dir() and not entry.name.startswith("."):
                        for fname in filenames:
                            cand = os.path.join(entry.path, fname)
                            if os.path.exists(cand) and os.path.getsize(cand) > 50:
                                return os.path.abspath(cand)
            except Exception:
                pass
        return None

    @classmethod
    def find_figures_dir(cls, user_path: Optional[str] = None) -> Optional[str]:
        """Locate extracted figures directory."""
        if user_path and os.path.exists(user_path):
            return os.path.abspath(user_path)

        cands = [
            os.path.expanduser("~/.gemini/antigravity/scratch/medslide_engine/extracted_figures"),
            os.path.expanduser("~/.gemini/antigravity/scratch/hh_ai_eval/extracted_figures"),
            os.path.join(os.getcwd(), "extracted_figures"),
        ]
        for c in cands:
            if os.path.exists(c) and os.path.isdir(c):
                return os.path.abspath(c)
        return None

    @classmethod
    def discover_all(
        cls,
        custom_template: Optional[str] = None,
        custom_refs: Optional[str] = None,
        custom_figures: Optional[str] = None,
        custom_outline: Optional[str] = None,
    ) -> Dict[str, Optional[str]]:
        """Run complete auto-discovery of all required assets."""
        return {
            "template": cls.find_template(custom_template),
            "refs": cls.find_references_zip(custom_refs),
            "figures": cls.find_figures_dir(custom_figures),
            "outline": cls.find_outline(custom_outline),
        }
