from __future__ import annotations

from collections import Counter
from dataclasses import dataclass


@dataclass
class WorkResult:
    doi: str
    title: str
    tally: Counter
    rows: list[dict]
