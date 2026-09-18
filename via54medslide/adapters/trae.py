"""
trae.py - Trae & TraeWork IDE Adapter
Provides full backwards-compatibility with TraeWork CLI, Trae SOLO CN profile, and GUI.
"""

import os
import shutil
from typing import Any, Dict
from .base import BaseAgentAdapter


class TraeAdapter(BaseAgentAdapter):
    @property
    def agent_id(self) -> str:
        return "trae"

    @property
    def display_name(self) -> str:
        return "Trae / TraeWork IDE"

    def is_detected(self) -> bool:
        c1 = os.path.exists("/Applications/TRAE SOLO CN.app")
        c2 = os.path.exists(os.path.expanduser("~/.trae-cn"))
        c3 = "TRAE" in os.environ
        return c1 or c2 or c3

    def auto_bind(self, project_root: str) -> Dict[str, Any]:
        return {
            "status": "success",
            "agent": self.agent_id,
            "message": "TraeWork 原生模式已激活，支持以 traework 和 via54medslide 双重入口直接运行"
        }

    def get_invocation_instructions(self) -> str:
        return "在 Trae IDE 中，打开终端直接运行 'traework' 或 'via54medslide' 即可启动向导或图形化工作台。"
