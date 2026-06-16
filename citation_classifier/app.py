from __future__ import annotations

import sys
from collections import Counter

from .classifier import process_work
from .console import print_grand_summary, print_work_summary
from .excel import write_workbook
from .files import read_articles
from .models import WorkResult
from .openalex import OpenAlexClient


def run(articles_path: str, me: str, email: str | None, xlsx_path: str | None) -> int:
    articles = read_articles(articles_path)
    if not articles:
        print(f"No works found in {articles_path!r}.", file=sys.stderr)
        return 1

    client = OpenAlexClient(email=email)
    results: list[WorkResult] = []
    grand: Counter = Counter()

    print(f"Loaded {len(articles)} work(s) from {articles_path}", file=sys.stderr)

    for work in articles:
        try:
            result = process_work(client, work, me)
        except Exception as error:
            print(f"Skipped {work}: {error}", file=sys.stderr)
            continue

        results.append(result)
        grand.update(result.tally)
        print_work_summary(result)

    print_grand_summary(results, grand)

    if xlsx_path and results:
        write_workbook(results, grand, xlsx_path)
        print(f"\nWrote {len(results)} detail sheet(s) plus summary to {xlsx_path}")

    return 0 if results else 1
