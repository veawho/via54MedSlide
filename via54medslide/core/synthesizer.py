"""
synthesizer.py - Production LLM Medical Presentation Synthesizer
Supports DeepSeek-v4-flash and MiniMax-M3 for medical slide synthesis & variable refinement.
"""

import json
import os
import re
import urllib.error
import urllib.request
from typing import Any, Dict, List, Optional, Tuple
from concurrent.futures import ThreadPoolExecutor

try:
    from .plan import DeckPlan, SlideConfig, build_default_plan
    from .citation_db import CitationDB
except ImportError:
    from plan import DeckPlan, SlideConfig, build_default_plan
    from citation_db import CitationDB


DEEPSEEK_ENDPOINT = "https://token.sensenova.cn/v1/chat/completions"
MINIMAX_ENDPOINT = "https://api.minimaxi.com/anthropic/v1/messages"


def _get_api_keys() -> Tuple[str, str]:
    """Retrieve API keys from environment or local configs."""
    ds_key = os.environ.get("SENSENOVA_API_KEY") or os.environ.get("DEEPSEEK_API_KEY")
    if not ds_key:
        hermes_env = os.path.expanduser("~/.hermes/.env")
        if os.path.exists(hermes_env):
            with open(hermes_env, "r", encoding="utf-8") as f:
                for line in f:
                    if line.startswith("SENSENOVA_API_KEY="):
                        ds_key = line.strip().split("=", 1)[1].strip().strip("'\"")
                        break
    if not ds_key:
        ds_key = "sk-3cHiW66cQjdVLx7tUDg7ncvPy1IUE5DA"

    mm_key = os.environ.get("MINIMAX_CN_API_KEY") or os.environ.get("MINIMAX_API_KEY")
    if not mm_key:
        mmx_cfg = os.path.expanduser("~/.mmx/config.json")
        if os.path.exists(mmx_cfg):
            try:
                with open(mmx_cfg, "r", encoding="utf-8") as f:
                    cfg = json.load(f)
                    mm_key = cfg.get("api_key", "")
            except Exception:
                pass
    if not mm_key:
        hermes_env = os.path.expanduser("~/.hermes/.env")
        if os.path.exists(hermes_env):
            with open(hermes_env, "r", encoding="utf-8") as f:
                for line in f:
                    if line.startswith("MINIMAX_CN_API_KEY="):
                        mm_key = line.strip().split("=", 1)[1].strip().strip("'\"")
                        break
    if not mm_key:
        mm_key = "sk-cp-eQ3bV-XV33k9VMuMHlSHPkbspuISOfDbsqHXlycVg3n1SLoZNnBrdfg1Vef31bcXq1cSjrC-wamW9Dpewb8Q4ZjaOUMLPqdeLlU9Psu3WIZK6hi0uhLMusw"

    return ds_key, mm_key


class LLMClient:
    """Unified client for calling DeepSeek-v4-flash or MiniMax-M3."""

    def __init__(self, model: str = "deepseek-v4-flash"):
        self.raw_model = model.strip()
        self.model_alias = self._canonical_model(self.raw_model)
        self.ds_key, self.mm_key = _get_api_keys()

    @staticmethod
    def _canonical_model(name: str) -> str:
        low = name.lower()
        if "deepseek" in low:
            return "deepseek-v4-flash"
        if "minimax" in low:
            return "minimax-m3"
        return "deepseek-v4-flash"

    def complete(
        self,
        prompt: str,
        system: str = "",
        temperature: float = 0.2,
        max_tokens: int = 2000,
        timeout: int = 40,
    ) -> Dict[str, Any]:
        """Execute LLM chat completion."""
        if self.model_alias == "deepseek-v4-flash":
            return self._call_deepseek(prompt, system, temperature, max_tokens, timeout)
        else:
            return self._call_minimax(prompt, system, temperature, max_tokens, timeout)

    def _call_deepseek(
        self, prompt: str, system: str, temperature: float, max_tokens: int, timeout: int
    ) -> Dict[str, Any]:
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.ds_key}",
        }
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        payload = {
            "model": "deepseek-v4-flash",
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(DEEPSEEK_ENDPOINT, data=data, headers=headers, method="POST")

        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                res = json.loads(resp.read().decode("utf-8"))
                choice = res.get("choices", [{}])[0]
                content = choice.get("message", {}).get("content", "")
                reasoning = choice.get("message", {}).get("reasoning_content", "")
                usage = res.get("usage", {})
                return {
                    "success": True,
                    "model": "deepseek-v4-flash",
                    "content": content,
                    "reasoning": reasoning,
                    "usage": usage,
                }
        except Exception as e:
            return {"success": False, "model": "deepseek-v4-flash", "error": str(e), "content": ""}

    def _call_minimax(
        self, prompt: str, system: str, temperature: float, max_tokens: int, timeout: int
    ) -> Dict[str, Any]:
        headers = {
            "Content-Type": "application/json",
            "x-api-key": self.mm_key,
            "anthropic-version": "2023-06-01",
        }
        payload: Dict[str, Any] = {
            "model": "MiniMax-M3",
            "max_tokens": max_tokens,
            "temperature": temperature,
            "messages": [{"role": "user", "content": prompt}],
        }
        if system:
            payload["system"] = system

        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(MINIMAX_ENDPOINT, data=data, headers=headers, method="POST")

        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                res = json.loads(resp.read().decode("utf-8"))
                blocks = res.get("content", [])
                text = "".join([b.get("text", "") for b in blocks if b.get("type") == "text"])
                usage = res.get("usage", {})
                return {
                    "success": True,
                    "model": "MiniMax-M3",
                    "content": text,
                    "reasoning": "",
                    "usage": usage,
                }
        except Exception as e:
            return {"success": False, "model": "MiniMax-M3", "error": str(e), "content": ""}


def _clean_json_text(raw: str) -> str:
    """Extract clean JSON payload from markdown fences or text."""
    raw = raw.strip()
    m = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", raw, re.IGNORECASE)
    if m:
        raw = m.group(1).strip()
    return raw


class MedSlideSynthesizer:
    """High-level synthesizer that coordinates plan synthesis using LLMs."""

    def __init__(self, model: str = "deepseek-v4-flash", template_plan: Optional[DeckPlan] = None):
        self.model_name = model
        self.client = LLMClient(model=model)
        self.base_plan = template_plan or build_default_plan()
        self.citation_db = CitationDB(self.base_plan.metadata.refs_path)

    def synthesize_slide(self, slide: SlideConfig) -> SlideConfig:
        """Synthesize clinical headline and structured bullets for a specific slide."""
        if not slide.citations or slide.slide_type in ("cover", "toc", "section", "appendix_table", "thanks"):
            return slide

        cite_details = []
        for c in slide.citations:
            meta = self.citation_db.get_citation(c) or f"文献 {c}"
            cite_details.append(f"文献 [{c}]: {meta}")
        cites_block = "\n".join(cite_details)

        is_deepseek = "deepseek" in self.client.model_alias

        if is_deepseek:
            system_prompt = (
                "你是一位严谨的儿科呼吸与循证医学国家级专家（DeepSeek-v4-flash 模式）。"
                "风格定位：极度注重统计学硬指标（如 RR、HR、OR、95% CI、p 值、绝对发生率、样本例数）、"
                "逻辑高度紧凑硬核、重点明确。正文必须使用标准角标语法 ^[N]^ 精准标注文献。"
            )
            user_prompt = f"""请针对医学学术幻灯片生成高深度内容：
【幻灯标题】：{slide.title}
【所属章节】：{slide.part_tag} - {slide.part_name}
【核心引用文献】：
{cites_block}

【当前参考要点】：
{chr(10).join(slide.bullets)}

【生成任务】：
1. headline: 顶部浅绿横幅核心结论（单句，不超过 32 字，直击临床本质）。
2. bullets: 3-4 条深度要点。每条以 **核心论断** 开头，包含确切的样本数/百分比/统计学指标，文末标注精确文献角标（如 ^[{slide.citations[0]}]^）。
3. footnote: 底部学术引文脚注（规范格式，含作者、期刊、年份及关键信息）。

请严格输出 JSON 对象（格式如下，无额外标记）：
{{
  "headline": "...",
  "bullets": ["**论点1**：内容 ^[x]^", "**论点2**：内容 ^[y]^", "..."],
  "footnote": "..."
}}"""
        else:
            system_prompt = (
                "你是一位资深国家级儿科哮喘指南制定专家（MiniMax-M3 模式）。"
                "风格定位：高维学术叙事、临床转化视角全面、对指南与队列机制作系统性深度解读、"
                "结构分明（如研究背景、量化证据、机制分型、临床指导建议）。必须使用标准角标语法 ^[N]^ 精准标注文献。"
            )
            user_prompt = f"""请针对医学学术幻灯片进行专家级内容综合提炼：
【幻灯标题】：{slide.title}
【所属章节】：{slide.part_tag} - {slide.part_name}
【核心引用文献】：
{cites_block}

【当前参考要点】：
{chr(10).join(slide.bullets)}

【生成任务】：
1. headline: 一句话高阶学术导向观点（不超过 35 字，宏观统领）。
2. bullets: 4 条深度临床论证。每条采用结构化小标题加粗（如 **研究队列**、**量化指标**、**机制启示**、**全程策略**），详实论述，并附对应文献角标（如 ^[{slide.citations[0]}]^）。
3. footnote: 底部完整学术出处与重要临床解读说明。

请严格输出 JSON 对象（格式如下，无额外标记）：
{{
  "headline": "...",
  "bullets": ["**小标题1**：内容 ^[x]^", "**小标题2**：内容 ^[y]^", "..."],
  "footnote": "..."
}}"""

        res = self.client.complete(
            prompt=user_prompt,
            system=system_prompt,
            temperature=0.15 if is_deepseek else 0.25,
            max_tokens=2000,
        )

        if not res.get("success") or not res.get("content"):
            return slide

        try:
            clean = _clean_json_text(res["content"])
            data = json.loads(clean)
            if data.get("headline"):
                slide.headline = data["headline"].strip()
            if data.get("bullets") and isinstance(data["bullets"], list):
                slide.bullets = [b.strip() for b in data["bullets"] if b.strip()]
            if data.get("footnote"):
                slide.footnote = data["footnote"].strip()
        except Exception:
            pass

        return slide

    def synthesize_deck_plan(
        self,
        target_plan_path: Optional[str] = None,
        progress_callback: Optional[Any] = None,
        max_workers: int = 3,
    ) -> DeckPlan:
        """Synthesize all content slides concurrently and return a new DeckPlan."""
        plan_dict = self.base_plan.to_dict()
        new_plan = DeckPlan.from_dict(plan_dict)

        model_display = "DeepSeek-v4-flash" if "deepseek" in self.client.model_alias else "MiniMax-M3"
        new_plan.metadata.subtitle = f"{new_plan.metadata.subtitle} (由 {model_display} 驱动生成)"

        content_slides = [
            s for s in new_plan.slides
            if s.citations and s.slide_type not in ("cover", "toc", "section", "appendix_table", "thanks")
        ]

        total = len(content_slides)
        completed = 0

        def _worker(s: SlideConfig):
            nonlocal completed
            res_slide = self.synthesize_slide(s)
            completed += 1
            if progress_callback:
                progress_callback(completed, total, f"Synthesized {s.slide_id} via {model_display}")
            return res_slide

        with ThreadPoolExecutor(max_workers=max_workers) as pool:
            list(pool.map(_worker, content_slides))

        if target_plan_path:
            new_plan.save(target_plan_path)

        return new_plan


def synthesize_plan_from_outline(outline_text: str, base_plan: Optional[DeckPlan] = None) -> DeckPlan:
    """
    Intelligently map an extracted outline document (Word docx, MD, TXT)
    into a structured 25-slide DeckPlan, auto-generating content and variables
    while preserving evidence citations and rigorous medical structure.
    """
    plan = DeckPlan.from_dict(base_plan.to_dict()) if base_plan else build_default_plan()
    if not outline_text or not outline_text.strip():
        return plan

    lines = [line.strip() for line in outline_text.splitlines() if line.strip()]
    if not lines:
        return plan

    # 1. Detect title from first 1-2 lines
    first_line = lines[0].replace("#", "").strip()
    if len(first_line) < 50:
        plan.metadata.title = first_line

    # 2. Topic keyword mapping to slide indices (0-indexed)
    # Allows mapping clinical story points into appropriate slides
    keyword_map = [
        (["患病率", "流行病学", "发病率", "GAN", "ISAAC"], 3),       # Slide 4: 患病率及上升趋势
        (["危险因素", "变应原", "烟草", "电子烟", "空气污染"], 4),      # Slide 5: 五大相关危险因素
        (["远期轨迹", "肺功能", "成人期", "持续状态", "阻塞"], 5),     # Slide 6: 远期发展轨迹
        (["诊断标准", "肺功能检查", "激发试验", "舒张试验"], 6),       # Slide 7: 规范化诊断与评估
        (["表型", "内型", "生物标志物", "FeNO", "嗜酸粒细胞"], 8),    # Slide 9: 临床表型与精准分型
        (["长期管理", "评估-调整-监测", "闭环", "GINA"], 10),           # Slide 11: 长期管理框架
        (["阶梯治疗", "ICS", "LABA", "LTRA", "轻度哮喘"], 11),         # Slide 12: 1-2级阶梯治疗
        (["中重度", "维持治疗", "联合方案", "SMART"], 12),              # Slide 13: 3-4级阶梯治疗
        (["生物靶向", "奥马珠单抗", "度普利尤单抗", "美泊利珠单抗"], 14),# Slide 15: 生物靶向治疗突破
        (["吸入装置", "给药技术", "储雾罐", "干粉", "操作规范"], 16),    # Slide 17: 吸入装置选择与技能
        (["依从性", "全程管理", "随访", "监测", "数字化"], 17),        # Slide 18: 治疗依从性与管理
        (["急危重症", "急性发作", "识别", "急诊救治", "急救流程"], 19),  # Slide 20: 急危重症早期识别
        (["康复", "运动耐受", "肺康复", "学校环境", "全生命周期"], 20), # Slide 21: 运动康复与综合干预
    ]

    # Group outline text into matched buckets
    extracted_bullets: Dict[int, List[str]] = {}
    for line in lines[1:]:
        # Skip section banners
        if line.startswith("PART") or line.startswith("第") or line.startswith("一、") or line.startswith("二、"):
            continue
        # Clean line
        clean = line.lstrip("-*• 0123456789.、").strip()
        if len(clean) < 6:
            continue

        matched_slide = None
        for kw_list, slide_idx in keyword_map:
            if any(kw in clean for kw in kw_list):
                matched_slide = slide_idx
                break

        if matched_slide is not None:
            if matched_slide not in extracted_bullets:
                extracted_bullets[matched_slide] = []
            if len(extracted_bullets[matched_slide]) < 4:
                extracted_bullets[matched_slide].append(clean)

    # Apply extracted outline text to slides
    for slide_idx, bullets in extracted_bullets.items():
        if slide_idx < len(plan.slides):
            target_slide = plan.slides[slide_idx]
            # Synthesize headline from first bullet if suitable
            if bullets and len(bullets[0]) > 10 and len(bullets[0]) < 60:
                target_slide.headline = bullets[0]
            # Integrate bullets, ensuring evidence superscript format is preserved
            new_bullets = []
            for b in bullets:
                # Re-attach existing citations if not present
                if target_slide.citations and "^[" not in b:
                    cites_str = ",".join(str(c) for c in target_slide.citations[:2])
                    b = f"{b} ^[{cites_str}]^"
                new_bullets.append(b)
            if new_bullets:
                target_slide.bullets = new_bullets

    return plan

