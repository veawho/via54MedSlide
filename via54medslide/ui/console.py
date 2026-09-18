"""
console.py - Zero-Dependency Production-Grade Terminal Visualizer
Provides rich ANSI styling, dynamic progress bars, status badges, and Unicode tables.
Inspired by modern developer tools (Vite, Slidev, Cargo, Docker).
"""

import sys
import time
from typing import List, Tuple, Optional


class AnsiColor:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    ITALIC = "\033[3m"
    UNDERLINE = "\033[4m"

    # Foreground
    BLACK = "\033[30m"
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN = "\033[36m"
    WHITE = "\033[37m"

    # Bright Foreground
    BRIGHT_RED = "\033[91m"
    BRIGHT_GREEN = "\033[92m"
    BRIGHT_YELLOW = "\033[93m"
    BRIGHT_BLUE = "\033[94m"
    BRIGHT_MAGENTA = "\033[95m"
    BRIGHT_CYAN = "\033[96m"
    BRIGHT_WHITE = "\033[97m"

    # Background
    BG_TEAL = "\033[48;5;30m"
    BG_DARK = "\033[48;5;236m"
    BG_GREEN = "\033[42m"
    BG_RED = "\033[41m"


class Console:
    @staticmethod
    def banner(title: str = "TraeWork MedSlide Pro", version: str = "v1.3.0"):
        print(f"\n{AnsiColor.BOLD}{AnsiColor.BRIGHT_CYAN}┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓{AnsiColor.RESET}")
        print(f"{AnsiColor.BOLD}{AnsiColor.BRIGHT_CYAN}┃{AnsiColor.RESET}  🔬 {AnsiColor.BOLD}{AnsiColor.BRIGHT_WHITE}{title:<45}{AnsiColor.RESET}{AnsiColor.CYAN}{version:>13} {AnsiColor.BOLD}{AnsiColor.BRIGHT_CYAN}┃{AnsiColor.RESET}")
        print(f"{AnsiColor.BOLD}{AnsiColor.BRIGHT_CYAN}┃{AnsiColor.RESET}  {AnsiColor.DIM}Clinical Evidence-Based Medicine (EBM) Presentation Engine{AnsiColor.RESET}       {AnsiColor.BOLD}{AnsiColor.BRIGHT_CYAN}┃{AnsiColor.RESET}")
        print(f"{AnsiColor.BOLD}{AnsiColor.BRIGHT_CYAN}┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛{AnsiColor.RESET}\n")

    @staticmethod
    def stage(num: int, total: int, name: str, details: str = ""):
        pct = f"[{num}/{total}]"
        badge = f"{AnsiColor.BOLD}{AnsiColor.BRIGHT_BLUE}{pct}{AnsiColor.RESET}"
        name_str = f"{AnsiColor.BOLD}{AnsiColor.WHITE}{name}{AnsiColor.RESET}"
        det_str = f"{AnsiColor.DIM}({details}){AnsiColor.RESET}" if details else ""
        print(f"{badge} 🚀 {name_str} {det_str}")

    @staticmethod
    def progress(current: int, total: int, label: str = "", bar_length: int = 28):
        frac = min(max(current / total, 0.0), 1.0)
        filled = int(bar_length * frac)
        bar = "█" * filled + "░" * (bar_length - filled)
        pct_str = f"{int(frac * 100):>3}%"
        status = f"{current}/{total}"
        line = f"   {AnsiColor.CYAN}{bar}{AnsiColor.RESET} {AnsiColor.BOLD}{pct_str}{AnsiColor.RESET} {AnsiColor.DIM}[{status}]{AnsiColor.RESET} {label}"
        sys.stdout.write(f"\r{line:<85}")
        sys.stdout.flush()
        if current >= total:
            sys.stdout.write("\n")
            sys.stdout.flush()

    @staticmethod
    def success(msg: str):
        print(f"   {AnsiColor.BOLD}{AnsiColor.BRIGHT_GREEN}✔{AnsiColor.RESET} {msg}")

    @staticmethod
    def warn(msg: str):
        print(f"   {AnsiColor.BOLD}{AnsiColor.BRIGHT_YELLOW}▲{AnsiColor.RESET} {AnsiColor.YELLOW}{msg}{AnsiColor.RESET}")

    @staticmethod
    def error(msg: str):
        print(f"   {AnsiColor.BOLD}{AnsiColor.BRIGHT_RED}✖{AnsiColor.RESET} {AnsiColor.BRIGHT_RED}{msg}{AnsiColor.RESET}")

    @staticmethod
    def info(msg: str):
        print(f"   {AnsiColor.CYAN}ℹ{AnsiColor.RESET} {msg}")

    @staticmethod
    def table(headers: List[str], rows: List[List[str]], col_align: Optional[List[str]] = None):
        """Renders a clean Unicode box-drawing table."""
        # Calculate widths
        widths = [len(h) for h in headers]
        for row in rows:
            for i, val in enumerate(row):
                if i < len(widths):
                    # Handle Chinese character display width (roughly 2 ascii)
                    w = sum(2 if ord(c) > 127 else 1 for c in str(val))
                    if w > widths[i]:
                        widths[i] = w

        widths = [max(w, 4) for w in widths]

        # Top border
        top = "┌─" + "─┬─".join("─" * w for w in widths) + "─┐"
        mid = "├─" + "─┼─".join("─" * w for w in widths) + "─┤"
        bot = "└─" + "─┴─".join("─" * w for w in widths) + "─┘"

        print(f"{AnsiColor.DIM}{top}{AnsiColor.RESET}")

        # Header row
        header_cells = []
        for i, h in enumerate(headers):
            pad = widths[i] - sum(2 if ord(c) > 127 else 1 for c in h)
            header_cells.append(f"{AnsiColor.BOLD}{AnsiColor.WHITE}{h}{' ' * pad}{AnsiColor.RESET}")
        print("│ " + " │ ".join(header_cells) + " │")
        print(f"{AnsiColor.DIM}{mid}{AnsiColor.RESET}")

        # Data rows
        for row in rows:
            row_cells = []
            for i, val in enumerate(row):
                s = str(val)
                pad = widths[i] - sum(2 if ord(c) > 127 else 1 for c in s)
                if col_align and i < len(col_align) and col_align[i] == "center":
                    lp = pad // 2
                    rp = pad - lp
                    row_cells.append(f"{' ' * lp}{s}{' ' * rp}")
                else:
                    row_cells.append(f"{s}{' ' * pad}")
            print("│ " + " │ ".join(row_cells) + " │")

        print(f"{AnsiColor.DIM}{bot}{AnsiColor.RESET}")

    @staticmethod
    def panel(content: List[str], title: str = "", border_color: str = AnsiColor.BRIGHT_GREEN):
        width = 66
        top_title = f" {title} " if title else ""
        bar_len = width - len(top_title) - 2
        print(f"{border_color}┌─{AnsiColor.BOLD}{top_title}{AnsiColor.RESET}{border_color}{'─' * max(bar_len, 2)}┐{AnsiColor.RESET}")
        for line in content:
            pad = width - sum(2 if ord(c) > 127 else 1 for c in line)
            print(f"{border_color}│{AnsiColor.RESET} {line}{' ' * max(pad - 1, 0)}{border_color}│{AnsiColor.RESET}")
        print(f"{border_color}└{'─' * width}┘{AnsiColor.RESET}")
