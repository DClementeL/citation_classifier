from __future__ import annotations

import argparse

from .app import run


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Classify OpenAlex citations as A, B, or self.")
    parser.add_argument("--articles", default="articles.txt")
    parser.add_argument("--me", default="Daniel Clemente-Lopez")
    parser.add_argument("--email", default=None)
    parser.add_argument("--xlsx", default="citation_details.xlsx")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    return run(
        articles_path=args.articles,
        me=args.me,
        email=args.email,
        xlsx_path=args.xlsx,
    )
