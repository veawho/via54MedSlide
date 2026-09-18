"""
traework.ppt - Medical PPT Engine & Auditor
"""

from .citation_db import CitationDB
from .generator import HybridMedicalDeckGenerator
from .auditor import MedicalDeckAuditor, DeckAuditReport
from .pipeline import generate_deck, generate_deck_from_plan
from .plan import DeckPlan, build_default_plan
from .validator import PlanValidator, ValidationIssue
from .differ import PlanDiffer
from .synthesizer import MedSlideSynthesizer, LLMClient
from .locator import AssetLocator
from .presets import PresetProfile, PRESET_PROFILES, get_preset, list_presets

__all__ = [
    "CitationDB",
    "HybridMedicalDeckGenerator",
    "MedicalDeckAuditor",
    "DeckAuditReport",
    "generate_deck",
    "generate_deck_from_plan",
    "DeckPlan",
    "build_default_plan",
    "PlanValidator",
    "ValidationIssue",
    "PlanDiffer",
    "MedSlideSynthesizer",
    "LLMClient",
    "AssetLocator",
    "PresetProfile",
    "PRESET_PROFILES",
    "get_preset",
    "list_presets",
]
