"""
antigravity.py - Google Antigravity Agent Platform Adapter
Integrates MedSlide as a first-class Antigravity Skill, Rule, and Tool command.
"""

import os
import json
from typing import Any, Dict
from .base import BaseAgentAdapter


class AntigravityAdapter(BaseAgentAdapter):
    @property
    def agent_id(self) -> str:
        return "antigravity"

    @property
    def display_name(self) -> str:
        return "Google Antigravity (AGY)"

    def is_detected(self) -> bool:
        # Check ~/.gemini or Antigravity environment variables
        env_hit = any("ANTIGRAVITY" in k or "GEMINI" in k for k in os.environ)
        dir_hit = os.path.exists(os.path.expanduser("~/.gemini/antigravity"))
        return env_hit or dir_hit

    def auto_bind(self, project_root: str) -> Dict[str, Any]:
        skill_content = f"""---
name: via54medslide
description: 生产级循证医学/学术幻灯片生成引擎 (via54MedSlide)。支持大纲自动重构、文献角标 100% 覆盖、Knuth-Plass 微折行避头尾、Flexbox 弹性盒排版与 AABB 视网膜几何防遮挡质检。
---

# via54MedSlide 智能体技能调用指南

当用户提出以下需求时，应自动激活此技能：
1. 制作、生成、修改医学、学术或科研幻灯片 (PPTX)；
2. 依据临床大纲、文献资料进行演示文稿全案排版；
3. 对生成的 PPTX 执行视网膜级几何重叠与物理越界质检 (algo-lint)；
4. 启动本地交互式 Web GUI 工作台进行逐页微调或参考图排版匹配。

## 常用指令
- 启动图形化工作台: `python3 -m via54medslide.cli gui --port 9050`
- 极速端到端生成演示文稿: `python3 -m via54medslide.cli generate`
- 视网膜几何质检与文献合规审查: `python3 -m via54medslide.cli audit <pptx_file>`
- 交互式分步生成向导: `python3 -m via54medslide.cli wizard`
"""
        # Try global skill first, then workspace local skill
        cands = [
            os.path.expanduser("~/.gemini/antigravity/skills/via54medslide"),
            os.path.join(project_root, ".gemini", "skills", "via54medslide"),
            os.path.join(project_root, "skills", "via54medslide"),
        ]
        bound_path = None
        for cand in cands:
            try:
                os.makedirs(cand, exist_ok=True)
                skill_md = os.path.join(cand, "SKILL.md")
                with open(skill_md, "w", encoding="utf-8") as f:
                    f.write(skill_content)
                bound_path = skill_md
                break
            except Exception:
                continue

        if bound_path:
            return {
                "status": "success",
                "agent": self.agent_id,
                "skill_path": bound_path,
                "message": f"已成功将 via54MedSlide 挂载为 Antigravity 技能 ({bound_path})"
            }
        else:
            return {
                "status": "partial",
                "agent": self.agent_id,
                "message": "已就绪，可在会话中直接以 Python CLI 方式调用 via54medslide"
            }

    def get_invocation_instructions(self) -> str:
        return "在 Antigravity 中，输入或调用技能 via54medslide，或直接运行 'via54medslide gui' 即可。"
