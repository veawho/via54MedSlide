"""
claude_code.py - Anthropic Claude-Code Adapter
Integrates MedSlide with Claude-Code CLI instructions and rules.
"""

import os
from typing import Any, Dict
from .base import BaseAgentAdapter


class ClaudeCodeAdapter(BaseAgentAdapter):
    @property
    def agent_id(self) -> str:
        return "claude_code"

    @property
    def display_name(self) -> str:
        return "Anthropic Claude Code"

    def is_detected(self) -> bool:
        c1 = os.path.exists(os.path.expanduser("~/.claude"))
        c2 = os.path.exists(os.path.expanduser("~/.claude.json"))
        c3 = "CLAUDE" in os.environ or "ANTHROPIC_API_KEY" in os.environ
        return c1 or c2 or c3

    def auto_bind(self, project_root: str) -> Dict[str, Any]:
        claude_md = os.path.join(project_root, "CLAUDE.md")
        content = """# Claude Code Project Guidelines for via54MedSlide

## Medical Presentation Engine Commands
- `python3 -m via54medslide.cli gui --port 9050`: Launch interactive Web GUI studio.
- `python3 -m via54medslide.cli generate`: Run full pipeline to compile medical deck with zero overlaps.
- `python3 -m via54medslide.cli audit <pptx_path>`: Verify 100% citation coverage and AABB visual health.
- `python3 -m via54medslide.cli wizard`: Step-by-step interactive terminal wizard.
"""
        with open(claude_md, "w", encoding="utf-8") as f:
            f.write(content)

        return {
            "status": "success",
            "agent": self.agent_id,
            "rules_file": claude_md,
            "message": "已在工程根目录生成 CLAUDE.md，Claude Code 将自动遵循并执行 MedSlide 生产指令"
        }

    def get_invocation_instructions(self) -> str:
        return "在 Claude Code 中直接提示：'使用 via54medslide 生成/审查医学幻灯片'。"
