from __future__ import annotations


def read_articles(path: str) -> list[str]:
    with open(path, encoding="utf-8") as file:
        return [
            line.strip()
            for line in file
            if line.strip() and not line.strip().startswith("#")
        ]
