"""Skill extraction and normalization.

Resumes and job descriptions write the same skill many ways
("NodeJS" vs "Node.js", "sklearn" vs "scikit-learn"). This module
maps every known alias in data/taxonomy.json to one canonical skill
name, using safe token lookarounds so punctuation skills (C++, C#,
.NET, Node.js) match cleanly while short names never match inside
longer words ("Go" must not match "Google", "R" must not match
"React").
"""

from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

# src/matcher/taxonomy/normalizer.py -> repo root is three levels up.
TAXONOMY_PATH = Path(__file__).resolve().parents[3] / "data" / "taxonomy.json"

# A skill match may not be glued to letters, digits, or the punctuation
# that forms part of skill names (+, #) on either side, and a dot only
# blocks the match when it joins two name parts ("Node.js", "ASP.NET") —
# a sentence-ending period after "Docker." must still match.
_LEFT = r"(?<![A-Za-z0-9_+#])(?<![A-Za-z0-9]\.)"
_RIGHT = r"(?![A-Za-z0-9_+#])(?!\.[A-Za-z0-9])"


@lru_cache(maxsize=1)
def _compiled_aliases() -> list[tuple[str, re.Pattern[str]]]:
    """Load the taxonomy once and compile one pattern per alias.

    Patterns are sorted longest-alias-first so that, when matches
    overlap (e.g. "asp.net" vs ".net"), the longest match wins.
    """
    taxonomy: dict[str, list[str]] = json.loads(
        TAXONOMY_PATH.read_text(encoding="utf-8")
    )
    pairs: list[tuple[str, str]] = []
    for canonical, aliases in taxonomy.items():
        for alias in aliases:
            pairs.append((canonical, alias))
    pairs.sort(key=lambda pair: len(pair[1]), reverse=True)
    return [
        (canonical, re.compile(_LEFT + re.escape(alias) + _RIGHT, re.IGNORECASE))
        for canonical, alias in pairs
    ]


def extract_skills(text: str) -> dict:
    """Extract canonical skills mentioned in free text.

    Returns a dict with:
      - "canonical_skills": unique canonical skill names, sorted.
      - "matched_aliases": the raw alias text as it appeared in the
        input, unique and sorted (case-insensitive).
    """
    if not text or not text.strip():
        return {"canonical_skills": [], "matched_aliases": []}

    # Collect every match, then drop overlaps keeping the longest span
    # (patterns are already ordered longest-alias-first).
    accepted_spans: list[tuple[int, int]] = []
    canonical_found: set[str] = set()
    raw_found: dict[str, str] = {}  # lowercase -> first raw form seen

    for canonical, pattern in _compiled_aliases():
        for match in pattern.finditer(text):
            start, end = match.span()
            if any(start < a_end and end > a_start for a_start, a_end in accepted_spans):
                continue  # overlaps a longer match already accepted
            accepted_spans.append((start, end))
            canonical_found.add(canonical)
            raw_found.setdefault(match.group(0).lower(), match.group(0))

    return {
        "canonical_skills": sorted(canonical_found),
        "matched_aliases": sorted(raw_found.values(), key=str.lower),
    }
