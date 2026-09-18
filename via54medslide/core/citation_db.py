"""
citation_db.py - Medical Citation Database & Resolver
Extracts and indexes citations from the references archive.
"""

import re
import zipfile
from typing import Dict, List, Optional


class CitationDB:
    def __init__(self, zip_path: Optional[str] = None):
        self.citations: Dict[int, str] = {}
        if zip_path:
            self.load_from_zip(zip_path)

    def load_from_zip(self, zip_path: str):
        with zipfile.ZipFile(zip_path) as z:
            for info in z.infolist():
                raw_name = info.filename
                if not raw_name.endswith(".pdf") or "__MACOSX" in raw_name:
                    continue
                try:
                    fixed_name = raw_name.encode("cp437").decode("utf-8")
                except Exception:
                    fixed_name = raw_name
                base = fixed_name.split("/")[-1]
                m = re.match(r"^(\d+)\.\s*(.*)\.pdf$", base, re.IGNORECASE)
                if m:
                    num = int(m.group(1))
                    cite = m.group(2).strip().rstrip(".")
                    cite = cite.replace("：", ": ").replace("，", ", ")
                    if num == 16 or cite.startswith("iang L"):
                        cite = "Xiang L, et al. J Asthma. 2016 Sep;53(7): 699-706"
                    self.citations[num] = cite

    def get_citation(self, index: int) -> Optional[str]:
        return self.citations.get(index)

    def format_footnote(self, indices: List[int]) -> str:
        items = []
        for idx in sorted(set(indices)):
            c = self.citations.get(idx)
            if c:
                items.append(f"{idx}. {c}")
        return "  //  ".join(items)

    def match_by_text(self, text: str) -> List[int]:
        """Infer citation numbers based on study names and keywords."""
        found = set()
        for num_str in re.findall(r"(?:\[|\b|\D)(\d{1,2})(?:\]|\b|[,，])", text):
            try:
                num = int(num_str)
                if num in self.citations:
                    found.add(num)
            except ValueError:
                pass

        keyword_map = {
            "GAN": [1, 3],
            "全球哮喘网络": [1, 3],
            "中华儿科杂志": [2],
            "指南": [2],
            "START": [29, 30],
            "CAMP": [31],
            "CARE": [33],
            "McGeachie": [22, 25],
            "轨迹": [22, 25],
            "韩鹏": [15],
            "向成人过渡": [36],
            "青春期": [15, 36],
            "申昆玲": [34],
        }

        for kw, idxs in keyword_map.items():
            if kw in text:
                for idx in idxs:
                    if idx in self.citations:
                        found.add(idx)

        return sorted(found)
