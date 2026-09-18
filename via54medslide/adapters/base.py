"""
base.py - Base Agent Adapter Abstract Interface
Defines the standard contract for any agent environment integration
(Antigravity, Claude-Code, Codex, WorkBuddy, Hermes, OpenClaw, Trae, etc.)
"""

import abc
from typing import Any, Dict, List, Optional


class BaseAgentAdapter(abc.ABC):
    """
    Abstract Base Class for Agent Adapters.
    Every agent host (Antigravity, Claude Code, Codex, WorkBuddy, etc.)
    implements this adapter to provide seamless auto-discovery, auto-binding,
    tool registration, and environment self-healing.
    """

    @property
    @abc.abstractmethod
    def agent_id(self) -> str:
        """Unique identifier for this agent host (e.g. 'antigravity', 'claude_code')."""
        pass

    @property
    @abc.abstractmethod
    def display_name(self) -> str:
        """Human-readable name of the agent platform."""
        pass

    @abc.abstractmethod
    def is_detected(self) -> bool:
        """
        Probe host filesystem, environment variables, or process trees
        to check if this agent environment is currently present/active.
        """
        pass

    @abc.abstractmethod
    def auto_bind(self, project_root: str) -> Dict[str, Any]:
        """
        Auto-bind MedSlide skills, CLI shortcuts, rules, or MCP endpoints
        into the host agent configuration so the agent can immediately use it.
        Returns diagnostic info dictionary with status and bound resources.
        """
        pass

    @abc.abstractmethod
    def get_invocation_instructions(self) -> str:
        """
        Provide clear, tailored prompt instructions for users/agents on how to
        interact with MedSlide inside this specific platform.
        """
        pass

    def get_status(self) -> Dict[str, Any]:
        """Return operational diagnostic status."""
        return {
            "agent_id": self.agent_id,
            "display_name": self.display_name,
            "detected": self.is_detected(),
        }
