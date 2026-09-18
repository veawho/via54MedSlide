"""
hermes_openclaw.py - Hermes-Agent & OpenClaw Tool Server Adapter
Exposes MedSlide commands as OpenAPI / JSON-RPC tool schemas for autonomous agent frameworks.
"""

import os
import json
from typing import Any, Dict
from .base import BaseAgentAdapter


class HermesOpenClawAdapter(BaseAgentAdapter):
    @property
    def agent_id(self) -> str:
        return "hermes_openclaw"

    @property
    def display_name(self) -> str:
        return "Hermes-Agent / OpenClaw Tool Server"

    def is_detected(self) -> bool:
        c1 = os.path.exists(os.path.expanduser("~/.openclaw"))
        c2 = os.path.exists(os.path.expanduser("~/.hermes"))
        c3 = "OPENCLAW" in os.environ or "HERMES" in os.environ
        return c1 or c2 or c3

    def auto_bind(self, project_root: str) -> Dict[str, Any]:
        tools_schema_path = os.path.join(project_root, "via54medslide_tools.json")
        tools = [
            {
                "name": "generate_presentation",
                "description": "Generate high-standard evidence-based medical PowerPoint presentation with zero overlaps and 100% citation coverage.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "preset": {"type": "string", "enum": ["academic-defense", "clinical-training", "rapid-overview"]},
                        "model": {"type": "string", "description": "LLM model to synthesize content (e.g. deepseek-v4-flash, minimax-m3)"},
                        "output_path": {"type": "string"}
                    }
                }
            },
            {
                "name": "audit_presentation",
                "description": "Perform AABB geometric collision detection and 36-reference coverage audit on a PPTX file.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "pptx_path": {"type": "string", "description": "Absolute path to presentation"}
                    },
                    "required": ["pptx_path"]
                }
            }
        ]
        with open(tools_schema_path, "w", encoding="utf-8") as f:
            json.dump(tools, f, ensure_ascii=False, indent=2)

        return {
            "status": "success",
            "agent": self.agent_id,
            "tools_file": tools_schema_path,
            "message": "已生成标准工具元数据 via54medslide_tools.json，支持 OpenClaw / Hermes 即刻接入"
        }

    def get_invocation_instructions(self) -> str:
        return "Hermes / OpenClaw 可通过 via54medslide_tools.json 直接挂载 generate_presentation 与 audit_presentation 函数。"
