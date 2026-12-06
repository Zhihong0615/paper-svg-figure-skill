#!/usr/bin/env python3
"""Search the 101 paper SVG figure exemplars by keyword or visual archetype.

Usage:
  python3 scripts/search_exemplars.py --query "prefill decode attention pipeline" --top 5
  python3 scripts/search_exemplars.py --archetype "Hardware Microarchitecture" --top 10
  python3 scripts/search_exemplars.py --list-archetypes
"""

from __future__ import annotations

import argparse
import json
import os
import re
from collections import Counter


SKILL_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX_PATH = os.path.join(SKILL_ROOT, "references", "index.json")


def tokenize(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9_+\-]{2,}", text.lower()))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--query", "-q", default="", help="Free-text paper prose or keywords")
    parser.add_argument("--archetype", "-a", default="", help="Substring filter on visual archetype")
    parser.add_argument("--venue", "-v", default="", help="Filter by venue (fpga26 / fccm26 / fpl26)")
    parser.add_argument("--top", "-n", type=int, default=5, help="Max results to display")
    parser.add_argument("--list-archetypes", action="store_true", help="List available archetypes and counts")
    args = parser.parse_args()

    entries = json.load(open(INDEX_PATH, encoding="utf-8"))

    if args.list_archetypes:
        counts = Counter(e["archetype"] for e in entries)
        for arch, cnt in sorted(counts.items()):
            print(f"{cnt:3d}  {arch}")
        return

    filtered = entries
    if args.archetype:
        sub = args.archetype.lower()
        filtered = [e for e in filtered if sub in e["archetype"].lower()]
    if args.venue:
        v = args.venue.lower()
        filtered = [e for e in filtered if e["venue"].lower() == v]

    q_tokens = tokenize(args.query)
    scored = []
    for e in filtered:
        if not q_tokens:
            score = e.get("ink_iou") or 0.0
        else:
            blob = f"{e['archetype']} {e['paper_title']} {e['caption']} {e['paper_id']}"
            # Also include design_case.md text if present for rich semantic recall
            dc_path = os.path.join(SKILL_ROOT, e["rel_dir"], "design_case.md")
            if os.path.exists(dc_path):
                blob += " " + open(dc_path, encoding="utf-8", errors="ignore").read()[:1500]
            b_tokens = tokenize(blob)
            overlap = len(q_tokens & b_tokens)
            # Substring bonus for exact phrases / technical terms
            sub_bonus = sum(1.5 for t in q_tokens if t in blob.lower())
            score = overlap * 2.0 + sub_bonus + (e.get("ink_iou") or 0.0) * 0.5
        scored.append((score, e))

    scored.sort(key=lambda x: x[0], reverse=True)
    for rank, (sc, e) in enumerate(scored[: args.top], 1):
        abs_dir = os.path.join(SKILL_ROOT, e["rel_dir"])
        print(f"[{rank}] {e['id']}  ({e['archetype']})  iou={e['ink_iou']} mae={e['mae']}  score={sc:.2f}")
        print(f"    Paper:   {e['paper_title']} ({e['venue']})")
        print(f"    Caption: {e['caption'][:160]}")
        print(f"    Files:   {abs_dir}/draw.py")
        print(f"             {abs_dir}/design_case.md")
        print(f"             {abs_dir}/replica.png")


if __name__ == "__main__":
    main()
