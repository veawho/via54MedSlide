"""
MedSlide Algo - Declarative Slide Patch Engine & State Machine
Supports atomic incremental patching, diff generation, and bounded Undo/Redo history.
"""

from __future__ import annotations
import copy
from typing import List, Dict, Any, Optional, Tuple
from .slide_ir import DeckIR, SlideIR, CardIR, DesignTokensIR, SlideArchetype


class PatchOperationError(Exception):
    pass


class SlidePatchEngine:
    def __init__(self, max_history: int = 50):
        self.max_history = max_history
        self.undo_stack: List[DeckIR] = []
        self.redo_stack: List[DeckIR] = []

    def set_initial_state(self, deck: DeckIR) -> None:
        self.undo_stack = [copy.deepcopy(deck)]
        self.redo_stack.clear()

    @property
    def current_state(self) -> Optional[DeckIR]:
        if not self.undo_stack:
            return None
        return self.undo_stack[-1]

    def record_state(self, deck: DeckIR) -> None:
        # Avoid recording duplicate consecutive states
        if self.undo_stack and self.undo_stack[-1].compute_hash() == deck.compute_hash():
            return
        self.undo_stack.append(copy.deepcopy(deck))
        if len(self.undo_stack) > self.max_history:
            self.undo_stack.pop(0)
        self.redo_stack.clear()

    def can_undo(self) -> bool:
        return len(self.undo_stack) > 1

    def can_redo(self) -> bool:
        return len(self.redo_stack) > 0

    def undo(self) -> Optional[DeckIR]:
        if not self.can_undo():
            return None
        current = self.undo_stack.pop()
        self.redo_stack.append(current)
        return copy.deepcopy(self.undo_stack[-1])

    def redo(self) -> Optional[DeckIR]:
        if not self.can_redo():
            return None
        state = self.redo_stack.pop()
        self.undo_stack.append(state)
        return copy.deepcopy(state)

    def apply_patch(self, deck: DeckIR, patch: Dict[str, Any]) -> DeckIR:
        """
        Applies a structured patch to a deck and returns a new updated DeckIR instance.
        Patch structure:
        {
          "op": "update_slide" | "add_card" | "update_card" | "remove_card" |
                "set_archetype" | "update_tokens" | "reorder_slides",
          "slide_index": int (1-based),
          ... other params
        }
        """
        new_deck = copy.deepcopy(deck)
        op = patch.get("op")

        if op == "update_slide":
            slide_idx = patch.get("slide_index")
            slide = new_deck.get_slide(slide_idx)
            if not slide:
                raise PatchOperationError(f"Slide index {slide_idx} not found.")
            if "title" in patch:
                slide.title = patch["title"]
            if "takeaway" in patch:
                slide.takeaway = patch["takeaway"]
            if "category" in patch:
                slide.category = patch["category"]
            if "archetype" in patch:
                slide.archetype = SlideArchetype(patch["archetype"])

        elif op == "set_archetype":
            slide_idx = patch.get("slide_index")
            slide = new_deck.get_slide(slide_idx)
            if not slide:
                raise PatchOperationError(f"Slide index {slide_idx} not found.")
            slide.archetype = SlideArchetype(patch["archetype"])

        elif op == "update_card":
            slide_idx = patch.get("slide_index")
            card_id_or_idx = patch.get("card")  # can be int (0-based) or card id
            slide = new_deck.get_slide(slide_idx)
            if not slide:
                raise PatchOperationError(f"Slide index {slide_idx} not found.")
            
            card = self._find_card(slide, card_id_or_idx)
            if not card:
                raise PatchOperationError(f"Card {card_id_or_idx} not found in slide {slide_idx}.")
            
            if "title" in patch:
                card.title = patch["title"]
            if "badge" in patch:
                card.badge = patch["badge"]
            if "subtitle" in patch:
                card.subtitle = patch["subtitle"]
            if "points" in patch:
                card.points = list(patch["points"])
            if "metric_value" in patch:
                card.metric_value = patch["metric_value"]
            if "metric_label" in patch:
                card.metric_label = patch["metric_label"]
            if "status" in patch:
                card.status = patch["status"]

        elif op == "add_card":
            slide_idx = patch.get("slide_index")
            slide = new_deck.get_slide(slide_idx)
            if not slide:
                raise PatchOperationError(f"Slide index {slide_idx} not found.")
            card_data = patch.get("card_data", {})
            card = CardIR.from_dict(card_data)
            insert_pos = patch.get("position", len(slide.cards))
            slide.cards.insert(insert_pos, card)

        elif op == "remove_card":
            slide_idx = patch.get("slide_index")
            card_id_or_idx = patch.get("card")
            slide = new_deck.get_slide(slide_idx)
            if not slide:
                raise PatchOperationError(f"Slide index {slide_idx} not found.")
            card = self._find_card(slide, card_id_or_idx)
            if not card:
                raise PatchOperationError(f"Card {card_id_or_idx} not found in slide {slide_idx}.")
            slide.cards.remove(card)

        elif op == "update_tokens":
            tokens_dict = patch.get("tokens", {})
            for k, v in tokens_dict.items():
                if hasattr(new_deck.design_tokens, k):
                    setattr(new_deck.design_tokens, k, v)

        elif op == "reorder_slides":
            new_order = patch.get("order", [])  # list of slide indices
            slide_map = {s.index: s for s in new_deck.slides}
            reordered: List[SlideIR] = []
            for target_idx in new_order:
                if target_idx in slide_map:
                    reordered.append(slide_map[target_idx])
            # Renumber indices to 1..N
            for i, s in enumerate(reordered, start=1):
                s.index = i
            new_deck.slides = reordered

        else:
            raise PatchOperationError(f"Unsupported patch operation: {op}")

        self.record_state(new_deck)
        return new_deck

    def _find_card(self, slide: SlideIR, identifier: Any) -> Optional[CardIR]:
        if isinstance(identifier, int):
            if 0 <= identifier < len(slide.cards):
                return slide.cards[identifier]
            return None
        # String identifier matching id or title
        for c in slide.cards:
            if c.id == identifier or c.title == identifier:
                return c
        return None

    @staticmethod
    def diff_decks(old_deck: DeckIR, new_deck: DeckIR) -> List[Dict[str, Any]]:
        """
        Generates delta patches between old_deck and new_deck.
        """
        patches = []
        old_map = {s.index: s for s in old_deck.slides}
        new_map = {s.index: s for s in new_deck.slides}

        # Check slide changes
        for idx, new_s in new_map.items():
            if idx not in old_map:
                patches.append({"op": "add_slide", "slide": new_s.to_dict()})
                continue
            old_s = old_map[idx]
            if new_s.compute_hash() != old_s.compute_hash():
                # Detect specific changes
                if new_s.title != old_s.title:
                    patches.append({"op": "update_slide", "slide_index": idx, "title": new_s.title})
                if new_s.takeaway != old_s.takeaway:
                    patches.append({"op": "update_slide", "slide_index": idx, "takeaway": new_s.takeaway})
                if new_s.archetype != old_s.archetype:
                    patches.append({"op": "set_archetype", "slide_index": idx, "archetype": new_s.archetype.value})
                if len(new_s.cards) != len(old_s.cards):
                    patches.append({"op": "cards_count_changed", "slide_index": idx, "new_count": len(new_s.cards)})
        return patches
