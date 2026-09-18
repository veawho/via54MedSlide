"""
adapters/__init__.py - Unified Agent Adapter Hub & Auto-Detector
"""

from typing import List, Dict, Any, Optional
from .base import BaseAgentAdapter
from .antigravity import AntigravityAdapter
from .claude_code import ClaudeCodeAdapter
from .codex import CodexAdapter
from .workbuddy import WorkBuddyAdapter
from .hermes_openclaw import HermesOpenClawAdapter
from .trae import TraeAdapter

ALL_ADAPTERS: List[BaseAgentAdapter] = [
    AntigravityAdapter(),
    ClaudeCodeAdapter(),
    CodexAdapter(),
    WorkBuddyAdapter(),
    HermesOpenClawAdapter(),
    TraeAdapter(),
]


def detect_active_agents() -> List[BaseAgentAdapter]:
    """Return all agent environments detected on the current system."""
    detected = []
    for adapter in ALL_ADAPTERS:
        if adapter.is_detected():
            detected.append(adapter)
    return detected


def auto_bind_all(project_root: str, target_agent: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Auto-bind MedSlide capabilities to either:
    1. A specified agent (if target_agent is given)
    2. All detected active agents on the current host
    3. Fallback to all adapters if running in clean multi-agent distribution
    """
    results = []
    if target_agent:
        matched = [a for a in ALL_ADAPTERS if a.agent_id.lower() == target_agent.lower()]
        if matched:
            results.append(matched[0].auto_bind(project_root))
            return results

    detected = detect_active_agents()
    target_list = detected if detected else ALL_ADAPTERS

    for adapter in target_list:
        try:
            res = adapter.auto_bind(project_root)
            results.append(res)
        except Exception as e:
            results.append({
                "status": "error",
                "agent": adapter.agent_id,
                "error": str(e)
            })
    return results
