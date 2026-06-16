from __future__ import annotations

from collections import Counter

from .models import WorkResult


def print_work_summary(result: WorkResult) -> None:
    tally = result.tally
    total = sum(tally.values())
    print(f"\n{result.title}")
    print(f"  Total citing works          : {total}")
    print(f"  Type A (external)           : {tally['A']}")
    print(f"  Type B (co-author self-cite): {tally['B']}")
    print(f"  self  (you are an author)   : {tally['self']}")


def print_grand_summary(results: list[WorkResult], grand: Counter) -> None:
    print(f"\nTOTAL across {len(results)} work(s): {sum(grand.values())} citing works")
    print(f"  Type A (external)           : {grand['A']}")
    print(f"  Type B (co-author self-cite): {grand['B']}")
    print(f"  self  (you are an author)   : {grand['self']}")
