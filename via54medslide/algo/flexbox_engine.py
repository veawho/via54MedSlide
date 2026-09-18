"""
MedSlide Algo - Pure-Python 2D Flexbox Layout Engine
Inspired by Facebook Yoga and W3C CSS Flexible Box Layout Module Level 1.
Computes deterministic, zero-collision coordinate bounding boxes for nested UI elements.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import List, Dict, Any, Optional, Tuple


class FlexDirection(str, Enum):
    ROW = "row"
    COLUMN = "column"


class JustifyContent(str, Enum):
    FLEX_START = "flex-start"
    CENTER = "center"
    FLEX_END = "flex-end"
    SPACE_BETWEEN = "space-between"
    SPACE_AROUND = "space-around"
    SPACE_EVENLY = "space-evenly"


class AlignItems(str, Enum):
    FLEX_START = "flex-start"
    CENTER = "center"
    FLEX_END = "flex-end"
    STRETCH = "stretch"


@dataclass
class Rect:
    x: float = 0.0
    y: float = 0.0
    w: float = 0.0
    h: float = 0.0

    @property
    def right(self) -> float:
        return self.x + self.w

    @property
    def bottom(self) -> float:
        return self.y + self.h

    def to_dict(self) -> Dict[str, float]:
        return {"x": round(self.x, 3), "y": round(self.y, 3), "w": round(self.w, 3), "h": round(self.h, 3)}


@dataclass
class FlexNode:
    name: str = "node"
    direction: FlexDirection = FlexDirection.ROW
    justify_content: JustifyContent = JustifyContent.FLEX_START
    align_items: AlignItems = AlignItems.STRETCH
    
    # Dimensions (None = auto / flex-derived, in inches)
    width: Optional[float] = None
    height: Optional[float] = None
    min_width: float = 0.0
    max_width: float = float("inf")
    min_height: float = 0.0
    max_height: float = float("inf")

    # Flex factors
    flex_grow: float = 0.0
    flex_shrink: float = 1.0

    # Spacing (in inches)
    gap: float = 0.0
    padding_left: float = 0.0
    padding_right: float = 0.0
    padding_top: float = 0.0
    padding_bottom: float = 0.0
    margin_left: float = 0.0
    margin_right: float = 0.0
    margin_top: float = 0.0
    margin_bottom: float = 0.0

    # Hierarchy
    children: List[FlexNode] = field(default_factory=list)
    computed_rect: Rect = field(default_factory=Rect)

    def add_child(self, child: FlexNode) -> FlexNode:
        self.children.append(child)
        return self


class FlexboxSolver:
    """Computes exact 2D coordinates for a FlexNode hierarchy."""

    @classmethod
    def layout(cls, root: FlexNode, container_x: float, container_y: float, container_w: float, container_h: float) -> None:
        root.computed_rect = Rect(
            x=container_x + root.margin_left,
            y=container_y + root.margin_top,
            w=root.width if root.width is not None else (container_w - root.margin_left - root.margin_right),
            h=root.height if root.height is not None else (container_h - root.margin_top - root.margin_bottom),
        )
        cls._layout_children(root)

    @classmethod
    def _layout_children(cls, parent: FlexNode) -> None:
        if not parent.children:
            return

        is_row = parent.direction == FlexDirection.ROW
        inner_x = parent.computed_rect.x + parent.padding_left
        inner_y = parent.computed_rect.y + parent.padding_top
        inner_w = max(0.0, parent.computed_rect.w - parent.padding_left - parent.padding_right)
        inner_h = max(0.0, parent.computed_rect.h - parent.padding_top - parent.padding_bottom)

        n = len(parent.children)
        total_gaps = max(0, n - 1) * parent.gap
        main_avail = max(0.0, (inner_w if is_row else inner_h) - total_gaps)
        cross_avail = inner_h if is_row else inner_w

        # Pass 1: Measure fixed sizes & accumulate flex_grow
        total_flex_grow = sum(c.flex_grow for c in parent.children)
        fixed_main_sum = 0.0

        for child in parent.children:
            m_size = (child.width if is_row else child.height)
            if m_size is not None and child.flex_grow == 0.0:
                fixed_main_sum += m_size

        # Pass 2: Allocate main axis sizes
        remaining_main = max(0.0, main_avail - fixed_main_sum)
        allocated_main_sizes = []

        for child in parent.children:
            if child.flex_grow > 0.0 and total_flex_grow > 0.0:
                size = remaining_main * (child.flex_grow / total_flex_grow)
            else:
                m_size = (child.width if is_row else child.height)
                size = m_size if m_size is not None else (remaining_main / max(1, n))

            # Clamp by min/max
            min_s = child.min_width if is_row else child.min_height
            max_s = child.max_width if is_row else child.max_height
            size = max(min_s, min(max_s, size))
            allocated_main_sizes.append(size)

        # Pass 3: Justify Content positioning on Main Axis
        total_used_main = sum(allocated_main_sizes) + total_gaps
        extra_space = max(0.0, (inner_w if is_row else inner_h) - total_used_main)

        start_offset = 0.0
        gap = parent.gap

        if parent.justify_content == JustifyContent.CENTER:
            start_offset = extra_space / 2.0
        elif parent.justify_content == JustifyContent.FLEX_END:
            start_offset = extra_space
        elif parent.justify_content == JustifyContent.SPACE_BETWEEN:
            if n > 1:
                gap += extra_space / (n - 1)
        elif parent.justify_content == JustifyContent.SPACE_AROUND:
            if n > 0:
                unit = extra_space / n
                start_offset = unit / 2.0
                gap += unit
        elif parent.justify_content == JustifyContent.SPACE_EVENLY:
            if n > 0:
                unit = extra_space / (n + 1)
                start_offset = unit
                gap += unit

        current_main = (inner_x if is_row else inner_y) + start_offset

        # Pass 4: Align Items & assign coordinates
        for i, child in enumerate(parent.children):
            m_size = allocated_main_sizes[i]

            # Cross axis size
            c_size_pref = (child.height if is_row else child.width)
            if c_size_pref is not None:
                c_size = c_size_pref
            elif parent.align_items == AlignItems.STRETCH:
                c_size = cross_avail
            else:
                c_size = min(cross_avail, 1.0)

            # Clamp cross size
            c_min = child.min_height if is_row else child.min_width
            c_max = child.max_height if is_row else child.max_width
            c_size = max(c_min, min(c_max, c_size))

            # Cross axis offset
            c_offset = 0.0
            if parent.align_items == AlignItems.CENTER:
                c_offset = (cross_avail - c_size) / 2.0
            elif parent.align_items == AlignItems.FLEX_END:
                c_offset = cross_avail - c_size

            current_cross = (inner_y if is_row else inner_x) + c_offset

            if is_row:
                child.computed_rect = Rect(
                    x=current_main + child.margin_left,
                    y=current_cross + child.margin_top,
                    w=m_size - child.margin_left - child.margin_right,
                    h=c_size - child.margin_top - child.margin_bottom
                )
            else:
                child.computed_rect = Rect(
                    x=current_cross + child.margin_left,
                    y=current_main + child.margin_top,
                    w=c_size - child.margin_left - child.margin_right,
                    h=m_size - child.margin_top - child.margin_bottom
                )

            current_main += m_size + gap
            cls._layout_children(child)
