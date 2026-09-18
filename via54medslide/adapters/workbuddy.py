"""
workbuddy.py - WorkBuddy / CodeBuddy IDE Extension Adapter
Integrates MedSlide with WorkBuddy / CodeBuddy configuration and workspace tasks.
"""

import os
import json
from typing import Any, Dict
from .base import BaseAgentAdapter


class WorkBuddyAdapter(BaseAgentAdapter):
    @property
    def agent_id(self) -> str:
        return "workbuddy"

    @property
    def display_name(self) -> str:
        return "WorkBuddy / CodeBuddy"

    def is_detected(self) -> bool:
        c1 = os.path.exists(os.path.expanduser("~/.workbuddy"))
        c2 = os.path.exists(os.path.expanduser("~/.codebuddy"))
        c3 = "WORKBUDDY" in os.environ or "CODEBUDDY" in os.environ
        return c1 or c2 or c3

    def auto_bind(self, project_root: str) -> Dict[str, Any]:
        vscode_dir = os.path.join(project_root, ".vscode")
        os.makedirs(vscode_dir, exist_ok=True)
        tasks_json = os.path.join(vscode_dir, "tasks.json")

        tasks_data = {
            "version": "2.0.0",
            "tasks": [
                {
                    "label": "via54MedSlide: 启动 Web GUI 交互工作台",
                    "type": "shell",
                    "command": "python3 -m via54medslide.cli gui --port 9050",
                    "problemMatcher": [],
                    "group": {"kind": "build", "isDefault": True}
                },
                {
                    "label": "via54MedSlide: 一键生成医学演示全案",
                    "type": "shell",
                    "command": "python3 -m via54medslide.cli generate",
                    "problemMatcher": []
                },
                {
                    "label": "via54MedSlide: 视网膜几何防遮挡质检",
                    "type": "shell",
                    "command": "python3 -m via54medslide.cli audit ~/Desktop/儿童及青少年哮喘全程管理_高阶图文版.pptx",
                    "problemMatcher": []
                }
            ]
        }
        with open(tasks_json, "w", encoding="utf-8") as f:
            json.dump(tasks_data, f, ensure_ascii=False, indent=2)

        return {
            "status": "success",
            "agent": self.agent_id,
            "tasks_file": tasks_json,
            "message": "已生成 .vscode/tasks.json，WorkBuddy / CodeBuddy 用户可直接在任务列表中一键执行 MedSlide 生产与质检"
        }

    def get_invocation_instructions(self) -> str:
        return "在 WorkBuddy / CodeBuddy 侧边栏任务或终端中运行 via54medslide 指令。"
