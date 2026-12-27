#!/usr/bin/env python3
"""Download canonical_refs.zip on demand from GitHub Release instead of bloating Git history."""
from __future__ import annotations

import sys
import urllib.request
from pathlib import Path

URL = "https://github.com/veawho/via54MedSlide/releases/download/v2.0.0-universal/canonical_refs.zip"
DEST = Path(__file__).resolve().parent.parent / "templates_and_assets" / "canonical_refs.zip"


def main() -> None:
    if DEST.exists() and DEST.stat().st_size > 1_000_000:
        print(f"[OK] Already cached: {DEST} ({DEST.stat().st_size / (1024*1024):.2f} MB)")
        return
    DEST.parent.mkdir(parents=True, exist_ok=True)
    print(f"[FETCH] Downloading {URL} -> {DEST} ...")
    urllib.request.urlretrieve(URL, DEST)
    print(f"[DONE] Saved {DEST} ({DEST.stat().st_size / (1024*1024):.2f} MB)")


if __name__ == "__main__":
    main()
