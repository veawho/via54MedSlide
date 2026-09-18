"""
MedSlide Algo - TeX-Grade Knuth-Plass Dynamic Programming Paragraph Typesetter
Implements the Knuth-Plass line breaking algorithm with W3C clreq Chinese text layout,
avoidance of orphan characters (杜绝孤字成行), and hanging punctuation support.
"""

from __future__ import annotations
import math
from dataclasses import dataclass
from typing import List, Tuple, Optional


@dataclass
class TextItem:
    kind: str       # "box", "glue", "penalty"
    text: str
    width: float    # in em or pt
    stretch: float = 0.0
    shrink: float = 0.0
    penalty: float = 0.0
    is_hanging: bool = False


class KnuthPlassTypesetter:
    """
    Computes globally optimal line breaks using dynamic programming,
    minimizing total badness & demerits across the entire paragraph.
    """

    NO_START_PUNCT = set("，。？！；：、’”）〕］｝》〉…—～%‰°" + ",.!?:;)]}%'")
    NO_END_PUNCT = set("“‘（〔［｛《〈" + "([{")
    HANGING_PUNCT = set("，。、；：")

    @classmethod
    def tokenize(cls, text: str, font_size_pt: float = 11.0) -> List[TextItem]:
        """
        Tokenizes text into Boxes, Glues, and Penalties based on CJK and Latin boundaries.
        Supports W3C clreq punctuation squeezing (标点挤压).
        """
        items: List[TextItem] = []
        em = font_size_pt

        i = 0
        n = len(text)
        while i < n:
            ch = text[i]

            if ch == ' ' or ch == '\u00A0':
                is_nbsp = (ch == '\u00A0')
                items.append(TextItem(
                    kind="glue",
                    text=ch,
                    width=em * 0.33,
                    stretch=0.0 if is_nbsp else em * 0.15,
                    shrink=0.0 if is_nbsp else em * 0.08,
                    penalty=float("inf") if is_nbsp else 0.0
                ))
                i += 1
            elif ord(ch) > 127:
                is_no_start = ch in cls.NO_START_PUNCT
                is_hanging = ch in cls.HANGING_PUNCT
                # CJK punctuation can be squeezed up to 0.4em (clreq)
                shrink = (em * 0.35) if (is_no_start or is_hanging) else (em * 0.05)
                stretch = em * 0.05

                items.append(TextItem(
                    kind="box",
                    text=ch,
                    width=em * 0.98,
                    stretch=stretch,
                    shrink=shrink,
                    is_hanging=is_hanging
                ))
                next_ch = text[i+1] if i + 1 < n else None
                if next_ch and next_ch in cls.NO_START_PUNCT:
                    pass
                elif ch in cls.NO_END_PUNCT:
                    pass
                else:
                    items.append(TextItem(kind="penalty", text="", width=0.0, penalty=0.0))
                i += 1
            else:
                word_chars = []
                while i < n and ord(text[i]) <= 127 and text[i] not in ' \t\n\u00A0':
                    word_chars.append(text[i])
                    i += 1
                word = "".join(word_chars)
                w_pt = sum(em * (0.60 if c.isupper() else 0.48) for c in word)
                items.append(TextItem(kind="box", text=word, width=w_pt, stretch=em*0.05, shrink=em*0.02))

        return items

    @classmethod
    def break_lines(cls, text: str, line_width_pt: float, font_size_pt: float = 11.0, tolerance: float = 2.0) -> List[str]:
        if not text:
            return [""]

        items = cls.tokenize(text, font_size_pt)
        if not items:
            return [text]

        N = len(items)
        prefix_w = [0.0] * (N + 1)
        prefix_stretch = [0.0] * (N + 1)
        prefix_shrink = [0.0] * (N + 1)

        for idx, it in enumerate(items):
            prefix_w[idx + 1] = prefix_w[idx] + it.width
            prefix_stretch[idx + 1] = prefix_stretch[idx] + it.stretch
            prefix_shrink[idx + 1] = prefix_shrink[idx] + it.shrink

        break_candidates = [0]
        for idx, it in enumerate(items):
            if it.kind == "penalty" and it.penalty < float("inf"):
                break_candidates.append(idx + 1)
            elif it.kind == "glue" and it.penalty < float("inf"):
                break_candidates.append(idx + 1)
        if break_candidates[-1] != N:
            break_candidates.append(N)

        dp = {0: (0.0, -1)}

        for cur_b in break_candidates:
            if cur_b == 0:
                continue

            best_demerits = float("inf")
            best_prev = -1

            for prev_b in break_candidates:
                if prev_b >= cur_b:
                    break
                if prev_b not in dp:
                    continue

                actual_w = prefix_w[cur_b] - prefix_w[prev_b]
                stretch_avail = prefix_stretch[cur_b] - prefix_stretch[prev_b]
                shrink_avail = prefix_shrink[cur_b] - prefix_shrink[prev_b]

                delta = line_width_pt - actual_w

                if items[cur_b - 1].is_hanging and delta < 0:
                    delta += font_size_pt * 0.45

                if delta >= 0:
                    r = delta / max(1.0, stretch_avail) if stretch_avail > 0 else (delta / 10.0)
                    badness = min(100.0, 100.0 * (r ** 3))
                else:
                    if abs(delta) <= shrink_avail * tolerance:
                        r = abs(delta) / max(1.0, shrink_avail)
                        badness = min(100.0, 100.0 * (r ** 3))
                    else:
                        badness = float("inf")

                if badness < float("inf"):
                    penalty = items[cur_b - 1].penalty if cur_b <= N and items[cur_b - 1].kind == "penalty" else 0.0
                    
                    if cur_b == N:
                        tail_chars = sum(len(it.text) for it in items[prev_b:cur_b] if it.kind == "box")
                        if tail_chars <= 2:
                            penalty += 50000.0

                    demerits = (badness + penalty) ** 2
                    total_demerits = dp[prev_b][0] + demerits

                    if total_demerits < best_demerits:
                        best_demerits = total_demerits
                        best_prev = prev_b

            if best_prev != -1:
                dp[cur_b] = (best_demerits, best_prev)

        if N not in dp:
            return cls._greedy_fallback(text, line_width_pt, font_size_pt)

        breaks = []
        curr = N
        while curr > 0:
            breaks.append(curr)
            curr = dp[curr][1]
        breaks.reverse()

        lines = []
        prev = 0
        for b in breaks:
            line_str = "".join(it.text for it in items[prev:b] if it.kind != "penalty").strip()
            if line_str:
                lines.append(line_str)
            prev = b

        return lines if lines else [text]

    @classmethod
    def _greedy_fallback(cls, text: str, line_width_pt: float, font_size_pt: float) -> List[str]:
        chars_per_line = max(10, int(line_width_pt / (font_size_pt * 0.95)))
        chunks = []
        curr = text
        while len(curr) > chars_per_line:
            chunks.append(curr[:chars_per_line])
            curr = curr[chars_per_line:]
        if curr:
            chunks.append(curr)
        return chunks
