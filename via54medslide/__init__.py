"""
via54MedSlide - Production-Grade Universal Medical Presentation & Layout Engine
Multi-Agent Compatible · Zero-Collision Guarantee · 100% Citation Coverage
"""

__version__ = "3.0.0"
__author__ = "veawho"

from .adapters import detect_active_agents, auto_bind_all

try:
    from .core.plan import DeckPlan, build_default_plan
    from .core.pipeline import generate_deck, generate_deck_from_plan
    from .core.auditor import MedicalDeckAuditor
    from .core.doctor import run_diagnostics
except ImportError:
    DeckPlan = None
    build_default_plan = None
    generate_deck = None
    generate_deck_from_plan = None
    MedicalDeckAuditor = None
    run_diagnostics = None

__all__ = [
    "DeckPlan",
    "build_default_plan",
    "generate_deck",
    "generate_deck_from_plan",
    "MedicalDeckAuditor",
    "run_diagnostics",
    "detect_active_agents",
    "auto_bind_all",
]
