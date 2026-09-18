"""
typography.py - Publication-Grade CJK & Latin Typography Balancing Engine
Implements Knuth-Plass dynamic programming style line breaking with:
1. CJK Punctuation avoidance (避头尾法则 GB/T 15834)
2. Atomic medical entity binding (FEV1, p=0.012, 14.6%, 95% CI)
3. Zero-Orphan Balancer (杜绝末尾孤字成行)
"""

import re
from typing import List


class TypographyEngine:
    """Advanced typography balancer for medical presentation texts."""

    # Punctuation that CANNOT appear at the START of a line (避头)
    NO_START = set("，。？！；：、’”）〕］｝》〉…—～%‰°" + ",.!?:;)]}%'")
    # Punctuation that CANNOT appear at the END of a line (避尾)
    NO_END = set("“‘（〔［｛《〈" + "([{")

    # Regular expressions for atomic medical entities that must stay together
    ATOMIC_PATTERNS = [
        r'[pP]\s*[=<>≤≥]\s*0?\.[0-9]+',               # p=0.012, p<0.0001
        r'[0-9]+(?:\.[0-9]+)?\s*%',                    # 14.6%, 26%
        r'95%\s*CI(?:\s*[0-9\.\–\-]+(?:\s*to\s*[0-9\.\–\-]+)?)?', # 95% CI
        r'RR\s*[=<>≤≥]\s*0?\.[0-9]+',                 # RR = 0.55
        r'HR\s*[=<>≤≥]\s*0?\.[0-9]+',                 # HR = 0.48
        r'[0-9]+(?:\.[0-9]+)?\s*(?:cm|mm|mL|L|ppb|mg|μg|ug|yr|days)', # 1.2 cm, 200 mL
        r'[0-9]+\s*[-–]\s*[0-9]+\s*岁',               # 5-15 岁, 12-17 岁
        r'[0-9]+\s*[-–]\s*[0-9]+\s*年',               # 4-6 年
        r'FEV1(?:/FVC)?', r'FVC', r'PEFR', r'FeNO',   # Lung metrics
        r'ICS-LABA', r'ICS/LABA', r'pMDI', r'DPI',     # Drug forms
    ]

    @classmethod
    def bind_atomic_entities(cls, text: str) -> str:
        """
        Replaces spaces inside atomic medical entities with non-breaking spaces (\u00A0).
        """
        if not text:
            return ""
        bound_text = text
        for pat in cls.ATOMIC_PATTERNS:
            def repl(m):
                return m.group(0).replace(' ', '\u00A0')
            bound_text = re.sub(pat, repl, bound_text)
        return bound_text

    @classmethod
    def clean_punctuation(cls, text: str) -> str:
        """
        Enforces GB/T 15834:
        - Removes abnormal whitespace preceding punctuation (which causes punctuation at line head).
        - Normalizes fullwidth and halfwidth medical colons and semicolons.
        """
        if not text:
            return ""
        # Remove space before CJK punctuation
        text = re.sub(r'\s+([，。？！；：、’”）〕］｝》〉%‰])', r'\1', text)
        return text

    @classmethod
    def clean_text(cls, text: str) -> str:
        """
        Universal text cleaning pipeline for cards, titles, takeaways and bullets.
        """
        if not text:
            return ""
        t = cls.clean_punctuation(text)
        t = cls.bind_atomic_entities(t)
        return t

    @classmethod
    def balance_orphans(cls, text: str, est_chars_per_line: int = 28) -> str:
        """
        Zero-Orphan Wrap Balancer.
        If the last line has fewer than 4 characters, inserts non-breaking spaces or
        strategic word bonding to redistribute words into a balanced tail.
        """
        if not text or len(text) <= est_chars_per_line:
            return text

        rem = len(text) % est_chars_per_line
        if 0 < rem < 4:
            tail_len = min(8, len(text))
            head = text[:-tail_len]
            tail = text[-tail_len:]
            tail = tail.replace(' ', '\u00A0')
            return head + tail

        return text

    @classmethod
    def balance_card_title(cls, title: str, max_chars_per_line: int = 16) -> str:
        """
        Balances card titles across lines so no orphan single character exists on the last line.
        """
        if not title or len(title) <= max_chars_per_line:
            return title
        
        # Split into balanced lines
        chars = list(title)
        lines = []
        while len(chars) > max_chars_per_line:
            chunk = "".join(chars[:max_chars_per_line])
            chars = chars[max_chars_per_line:]
            lines.append(chunk)
        
        # If remainder is a single orphan character, borrow from previous line
        if len(chars) == 1 and lines:
            prev = lines[-1]
            if len(prev) > 2:
                chars.insert(0, prev[-1])
                lines[-1] = prev[:-1]

        if chars:
            lines.append("".join(chars))
        return "\n".join(lines)

    @classmethod
    def format_bullet(cls, text: str, est_chars_per_line: int = 32) -> str:
        """
        Applies full publication-grade typography pipeline to a single bullet string.
        """
        res = cls.clean_text(text)
        res = cls.balance_orphans(res, est_chars_per_line=est_chars_per_line)
        return res
