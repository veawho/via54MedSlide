"""
MedSlide Algo - Declarative Slide Intermediate Representation (SlideIR)
Strongly-typed declarative AST for presentation decks, supporting full serialization,
reversible diffing, and hashing.
"""

from __future__ import annotations
from dataclasses import dataclass, field, asdict
from enum import Enum
import hashlib
import json
from typing import List, Dict, Any, Optional
try:
    import yaml
except ImportError:
    yaml = None


class SlideArchetype(str, Enum):
    COVER = "COVER"
    AGENDA = "AGENDA"
    SECTION_HEADER = "SECTION_HEADER"
    CARD_GRID_2 = "CARD_GRID_2"
    CARD_GRID_3 = "CARD_GRID_3"
    CARD_GRID_4 = "CARD_GRID_4"
    STAT_HERO = "STAT_HERO"
    SPLIT_COMPARE = "SPLIT_COMPARE"
    TIMELINE_PROCESS = "TIMELINE_PROCESS"
    SUMMARY_TABLE = "SUMMARY_TABLE"
    CUSTOM = "CUSTOM"


@dataclass
class DesignTokensIR:
    primary_color: str = "#1A365D"       # Navy Blue
    secondary_color: str = "#2B6CB0"     # Slate Blue
    accent_color: str = "#DD6B20"        # Medical Amber/Orange
    bg_color: str = "#F7FAFC"            # Off-white / Clean Light
    card_bg: str = "#FFFFFF"             # Crisp White
    text_primary: str = "#2D3748"        # Deep Charcoal
    text_muted: str = "#718096"          # Cool Slate
    card_border: str = "#E2E8F0"
    font_title: str = "Arial"
    font_body: str = "Calibri"

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> DesignTokensIR:
        if not data:
            return cls()
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})


@dataclass
class FootnoteIR:
    text: str = ""
    source: str = ""
    level: str = "info"  # "evidence_class_1a", "guideline", "info"

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> FootnoteIR:
        if not data:
            return cls()
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})


@dataclass
class FigureIR:
    id: str = ""
    image_path: str = ""
    caption: str = ""
    alt_text: str = ""
    aspect_ratio: float = 1.333
    is_cutout: bool = False
    bbox: Optional[Dict[str, float]] = None  # {x, y, w, h} in inches

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> FigureIR:
        if not data:
            return cls()
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})


@dataclass
class ChartIR:
    id: str = ""
    chart_type: str = "bar"  # bar, line, doughnut, radar
    title: str = ""
    categories: List[str] = field(default_factory=list)
    series: List[Dict[str, Any]] = field(default_factory=list)
    bbox: Optional[Dict[str, float]] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> ChartIR:
        if not data:
            return cls()
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})


@dataclass
class TableIR:
    id: str = ""
    headers: List[str] = field(default_factory=list)
    rows: List[List[str]] = field(default_factory=list)
    column_widths: Optional[List[float]] = None
    bbox: Optional[Dict[str, float]] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> TableIR:
        if not data:
            return cls()
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})


@dataclass
class CardIR:
    id: str = ""
    badge: str = ""
    title: str = ""
    subtitle: str = ""
    points: List[str] = field(default_factory=list)
    metric_value: str = ""
    metric_label: str = ""
    status: str = ""  # e.g., 'recommended', 'caution', 'warning'
    custom_attrs: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> CardIR:
        if not data:
            return cls()
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})


@dataclass
class SlideIR:
    index: int = 1
    archetype: SlideArchetype = SlideArchetype.CARD_GRID_3
    category: str = "CLINICAL PRACTICE"
    title: str = ""
    takeaway: str = ""
    cards: List[CardIR] = field(default_factory=list)
    figures: List[FigureIR] = field(default_factory=list)
    charts: List[ChartIR] = field(default_factory=list)
    tables: List[TableIR] = field(default_factory=list)
    footnotes: List[FootnoteIR] = field(default_factory=list)
    meta: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "index": self.index,
            "archetype": self.archetype.value if isinstance(self.archetype, SlideArchetype) else str(self.archetype),
            "category": self.category,
            "title": self.title,
            "takeaway": self.takeaway,
            "cards": [c.to_dict() for c in self.cards],
            "figures": [f.to_dict() for f in self.figures],
            "charts": [ch.to_dict() for ch in self.charts],
            "tables": [t.to_dict() for t in self.tables],
            "footnotes": [fn.to_dict() for fn in self.footnotes],
            "meta": self.meta
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> SlideIR:
        arch_raw = data.get("archetype", SlideArchetype.CARD_GRID_3.value)
        try:
            archetype = SlideArchetype(arch_raw)
        except ValueError:
            archetype = SlideArchetype.CUSTOM

        cards = [CardIR.from_dict(c) for c in data.get("cards", [])]
        figures = [FigureIR.from_dict(f) for f in data.get("figures", [])]
        charts = [ChartIR.from_dict(ch) for ch in data.get("charts", [])]
        tables = [TableIR.from_dict(t) for t in data.get("tables", [])]
        footnotes = [FootnoteIR.from_dict(fn) for fn in data.get("footnotes", [])]

        return cls(
            index=data.get("index", 1),
            archetype=archetype,
            category=data.get("category", ""),
            title=data.get("title", ""),
            takeaway=data.get("takeaway", ""),
            cards=cards,
            figures=figures,
            charts=charts,
            tables=tables,
            footnotes=footnotes,
            meta=data.get("meta", {})
        )

    def compute_hash(self) -> str:
        serialized = json.dumps(self.to_dict(), sort_keys=True, ensure_ascii=True)
        return hashlib.sha256(serialized.encode("utf-8")).hexdigest()[:16]


@dataclass
class DeckIR:
    title: str = "Medical Deck"
    subtitle: str = ""
    design_tokens: DesignTokensIR = field(default_factory=DesignTokensIR)
    slides: List[SlideIR] = field(default_factory=list)
    version: str = "2.0.0"
    meta: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "title": self.title,
            "subtitle": self.subtitle,
            "version": self.version,
            "design_tokens": self.design_tokens.to_dict(),
            "slides": [s.to_dict() for s in self.slides],
            "meta": self.meta
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> DeckIR:
        tokens = DesignTokensIR.from_dict(data.get("design_tokens", {}))
        slides = [SlideIR.from_dict(s) for s in data.get("slides", [])]
        return cls(
            title=data.get("title", "Medical Deck"),
            subtitle=data.get("subtitle", ""),
            version=data.get("version", "2.0.0"),
            design_tokens=tokens,
            slides=slides,
            meta=data.get("meta", {})
        )

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, ensure_ascii=False)

    @classmethod
    def from_json(cls, json_str: str) -> DeckIR:
        data = json.loads(json_str)
        return cls.from_dict(data)

    def to_yaml(self) -> str:
        if yaml is None:
            raise ImportError("PyYAML is required for YAML export.")
        return yaml.dump(self.to_dict(), allow_unicode=True, sort_keys=False)

    @classmethod
    def from_yaml(cls, yaml_str: str) -> DeckIR:
        if yaml is None:
            raise ImportError("PyYAML is required for YAML import.")
        data = yaml.safe_load(yaml_str)
        return cls.from_dict(data)

    def compute_hash(self) -> str:
        serialized = json.dumps(self.to_dict(), sort_keys=True, ensure_ascii=True)
        return hashlib.sha256(serialized.encode("utf-8")).hexdigest()[:16]

    def get_slide(self, index: int) -> Optional[SlideIR]:
        for s in self.slides:
            if s.index == index:
                return s
        return None
