"""
presets.py - Standard Clinical Preset Profiles for TraeWork
Translates high-dimensional technical variables into intuitive, scenario-driven presets.
"""

from typing import Any, Dict, List, Optional
from .plan import DeckPlan, build_default_plan


class PresetProfile:
    def __init__(
        self,
        profile_id: str,
        name: str,
        description: str,
        model: Optional[str],
        primary_color: str,
        accent_color: str,
        default_department: str,
        subtitle_tag: str,
    ):
        self.profile_id = profile_id
        self.name = name
        self.description = description
        self.model = model
        self.primary_color = primary_color
        self.accent_color = accent_color
        self.default_department = default_department
        self.subtitle_tag = subtitle_tag

    def apply_to_plan(self, plan: DeckPlan) -> DeckPlan:
        """Apply preset design tokens, metadata tags, and styling to a DeckPlan."""
        plan.design_tokens.primary_color = self.primary_color
        plan.design_tokens.accent_color = self.accent_color
        if not plan.metadata.department:
            plan.metadata.department = self.default_department
        if self.subtitle_tag and self.subtitle_tag not in plan.metadata.subtitle:
            plan.metadata.subtitle = f"{plan.metadata.subtitle} ({self.subtitle_tag})"
        return plan


PRESET_PROFILES: Dict[str, PresetProfile] = {
    "academic-defense": PresetProfile(
        profile_id="academic-defense",
        name="🎓 国家级学术答辩 / 专家评审版 (DeepSeek-v4-flash)",
        description="硬核统计学指标 (RR/HR/CI/p值)、密集循证链条、严谨青绿视觉",
        model="deepseek-v4-flash",
        primary_color="#347785",
        accent_color="#F0B323",
        default_department="儿科呼吸与变态反应循证医学研讨",
        subtitle_tag="学术答辩循证版"
    ),
    "clinical-training": PresetProfile(
        profile_id="clinical-training",
        name="🏥 临床指南宣讲 / 科室进修培训版 (MiniMax-M3)",
        description="四段式结构化论述 (队列/指标/机制/策略)、权威深海蓝风格、全周期闭环",
        model="minimax-m3",
        primary_color="#1E4E79",
        accent_color="#E67E22",
        default_department="儿科呼吸与变态反应科继续医学教育",
        subtitle_tag="临床指南培训版"
    ),
    "rapid-overview": PresetProfile(
        profile_id="rapid-overview",
        name="⚡ 科内晨会 / 极速出片提纲版 (秒级直出)",
        description="免模型等待、3秒直出标准文稿、清晰翠绿风格、适合快速汇报与交流",
        model=None,
        primary_color="#2E7D32",
        accent_color="#D4AC0D",
        default_department="儿科呼吸科临床交流研讨",
        subtitle_tag="极速精要版"
    ),
}


def get_preset(preset_id: str) -> Optional[PresetProfile]:
    """Retrieve preset by key or loose name."""
    low = preset_id.lower().replace("_", "-")
    if low in PRESET_PROFILES:
        return PRESET_PROFILES[low]
    for k, p in PRESET_PROFILES.items():
        if low in k or low in p.name.lower():
            return p
    return None


def list_presets() -> List[Dict[str, Any]]:
    """List available presets for interactive selection."""
    return [
        {
            "name": p.name,
            "desc": p.description,
            "value": p.profile_id,
            "model": p.model,
        }
        for p in PRESET_PROFILES.values()
    ]
