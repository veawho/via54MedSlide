"""
codex.py - OpenAI Codex / GitHub Copilot CLI Adapter
Integrates MedSlide with Codex automation directives and AGENTS.md.
"""

import os
from typing import Any, Dict
from .base import BaseAgentAdapter


class CodexAdapter(BaseAgentAdapter):
    @property
    def agent_id(self) -> str:
        return "codex"

    @property
    def display_name(self) -> str:
        return "OpenAI Codex / Copilot CLI"

    def is_detected(self) -> bool:
        c1 = os.path.exists(os.path.expanduser("~/.codex"))
        c2 = "CODEX" in os.environ or "OPENAI_API_KEY" in os.environ
        return c1 or c2

    def auto_bind(self, project_root: str) -> Dict[str, Any]:
        agents_md = os.path.join(project_root, "AGENTS.md")
        content = """# Agent Directives: via54MedSlide
When asked to build or audit clinical slide presentations:
1. Run `python3 -m via54medslide.cli generate` to generate the presentation.
2. Run `python3 -m via54medslide.cli audit ~/Desktop/儿童及青少年哮喘全程管理_高阶图文版.pptx` to ensure zero collision.
3. Use Web GUI on port 9050: `python3 -m via54medslide.cli gui --port 9050 --no-browser`.
"""
        with open(agents_md, "w", encoding="utf-8") as f:
            f.write(content)

        return {
            "status": "success",
            "agent": self.agent_id,
            "rules_file": agents_md,
            "message": "已生成 AGENTS.md，Codex 代理已完成生产指令绑定"
        }

    def get_invocation_instructions(self) -> str:
        return "在 Codex 中提示执行 AGENTS.md 中的任务或运行 via54medslide 命令。"
