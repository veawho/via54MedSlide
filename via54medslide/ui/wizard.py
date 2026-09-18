"""
wizard.py - Zero-Dependency Interactive CLI Wizard Engine
Provides foolproof step-by-step guidance, smart defaults, selection menus,
and graceful non-interactive fallbacks.
Inspired by create-vue, Vite, and GitHub CLI (gh).
"""

import sys
from typing import Any, Dict, List, Optional, Callable
from .console import AnsiColor


class Wizard:
    @staticmethod
    def is_interactive() -> bool:
        """Check if running in an interactive terminal."""
        return sys.stdin.isatty() and sys.stdout.isatty()

    @staticmethod
    def prompt(
        message: str,
        default: Optional[str] = None,
        validator: Optional[Callable[[str], bool]] = None,
        error_msg: str = "输入不符合要求，请重新输入"
    ) -> str:
        """Prompt user for a text input with an optional smart default."""
        if not Wizard.is_interactive():
            return default or ""

        default_hint = f" {AnsiColor.DIM}[默认: {default}]{AnsiColor.RESET}" if default is not None else ""
        prompt_str = f"{AnsiColor.BOLD}{AnsiColor.BRIGHT_CYAN}?{AnsiColor.RESET} {AnsiColor.BOLD}{message}{AnsiColor.RESET}{default_hint}: "

        while True:
            try:
                raw = input(prompt_str).strip()
                if not raw and default is not None:
                    return default
                if not raw and default is None:
                    continue
                if validator and not validator(raw):
                    print(f"  {AnsiColor.BRIGHT_RED}✖ {error_msg}{AnsiColor.RESET}")
                    continue
                return raw
            except (KeyboardInterrupt, EOFError):
                print(f"\n{AnsiColor.DIM}操作已取消。{AnsiColor.RESET}")
                sys.exit(0)

    @staticmethod
    def select(
        message: str,
        options: List[Dict[str, Any]],
        default_index: int = 0
    ) -> Dict[str, Any]:
        """
        Render a clean, numbered single-selection menu.
        Each option dict: {"name": "...", "desc": "...", "value": ...}
        """
        if not options:
            raise ValueError("Options list cannot be empty.")

        if not Wizard.is_interactive():
            return options[default_index]

        print(f"\n{AnsiColor.BOLD}{AnsiColor.BRIGHT_CYAN}?{AnsiColor.RESET} {AnsiColor.BOLD}{message}{AnsiColor.RESET}")
        for i, opt in enumerate(options):
            idx_str = f"{i + 1})"
            is_default = (i == default_index)
            prefix = f"{AnsiColor.BRIGHT_CYAN}❯{AnsiColor.RESET}" if is_default else " "
            name_style = f"{AnsiColor.BOLD}{AnsiColor.BRIGHT_WHITE}" if is_default else f"{AnsiColor.WHITE}"
            default_tag = f" {AnsiColor.DIM}(推荐){AnsiColor.RESET}" if is_default else ""
            desc = f" - {AnsiColor.DIM}{opt.get('desc', '')}{AnsiColor.RESET}" if opt.get("desc") else ""

            print(f" {prefix} {AnsiColor.CYAN}{idx_str:<3}{AnsiColor.RESET} {name_style}{opt['name']}{AnsiColor.RESET}{default_tag}{desc}")

        prompt_hint = f"请输入选项编号 [1-{len(options)}, 默认: {default_index + 1}]: "
        while True:
            try:
                choice = input(f"   {AnsiColor.BOLD}{prompt_hint}{AnsiColor.RESET}").strip()
                if not choice:
                    return options[default_index]
                if choice.isdigit():
                    val = int(choice)
                    if 1 <= val <= len(options):
                        return options[val - 1]
                print(f"   {AnsiColor.BRIGHT_RED}✖ 请输入 1 到 {len(options)} 之间的有效编号。{AnsiColor.RESET}")
            except (KeyboardInterrupt, EOFError):
                print(f"\n{AnsiColor.DIM}操作已取消。{AnsiColor.RESET}")
                sys.exit(0)

    @staticmethod
    def confirm(message: str, default: bool = True) -> bool:
        """Prompt user for a yes/no confirmation with smart default."""
        if not Wizard.is_interactive():
            return default

        hint = f"{AnsiColor.DIM}(Y/n){AnsiColor.RESET}" if default else f"{AnsiColor.DIM}(y/N){AnsiColor.RESET}"
        prompt_str = f"{AnsiColor.BOLD}{AnsiColor.BRIGHT_CYAN}?{AnsiColor.RESET} {AnsiColor.BOLD}{message}{AnsiColor.RESET} {hint}: "

        while True:
            try:
                ans = input(prompt_str).strip().lower()
                if not ans:
                    return default
                if ans in ("y", "yes", "是"):
                    return True
                if ans in ("n", "no", "否"):
                    return False
                print(f"  {AnsiColor.BRIGHT_RED}✖ 请输入 y 或 n。{AnsiColor.RESET}")
            except (KeyboardInterrupt, EOFError):
                print(f"\n{AnsiColor.DIM}操作已取消。{AnsiColor.RESET}")
                sys.exit(0)
