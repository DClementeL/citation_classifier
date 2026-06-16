from __future__ import annotations

import unicodedata


def normalize_name(name: str) -> str:
    name = unicodedata.normalize("NFKD", name)
    name = "".join(c for c in name if not unicodedata.combining(c))
    return " ".join(name.lower().replace("-", " ").split())


def short_id(openalex_url: str) -> str:
    return openalex_url.rsplit("/", 1)[-1]


def name_key(display_name: str):
    tokens = normalize_name(display_name).split()
    if not tokens:
        return None
    return tokens[0][0], frozenset(tokens[1:])


def keys_match(k1, k2) -> bool:
    if not k1 or not k2 or k1[0] != k2[0]:
        return False
    left, right = k1[1], k2[1]
    return bool(left) and bool(right) and (left <= right or right <= left)
