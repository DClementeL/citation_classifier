from __future__ import annotations

from collections.abc import Iterable

from .text import name_key, normalize_name, short_id


def author_ids(authorships: Iterable[dict]) -> set[str]:
    ids: set[str] = set()
    for authorship in authorships:
        author = authorship.get("author", {})
        if author.get("id"):
            ids.add(short_id(author["id"]))
    return ids


def id_to_name(authorships: Iterable[dict]) -> dict[str, str]:
    names: dict[str, str] = {}
    for authorship in authorships:
        author = authorship.get("author", {})
        if author.get("id"):
            names[short_id(author["id"])] = author.get("display_name", "")
    return names


def resolve_me(authorships: list[dict], me: str) -> str:
    me = me.strip()
    if me.startswith("A") and me[1:].isdigit():
        return me
    if "openalex.org/A" in me:
        return short_id(me)

    query_tokens = set(normalize_name(me).split())
    for authorship in authorships:
        author = authorship.get("author", {})
        display_name = author.get("display_name", "")
        name_tokens = normalize_name(display_name).split()
        if name_tokens and name_tokens[-1] in query_tokens and set(name_tokens) & query_tokens:
            return short_id(author["id"])

    listing = "\n  ".join(
        f'{a["author"].get("display_name", "")}  ({short_id(a["author"]["id"])})'
        for a in authorships
        if a.get("author", {}).get("id")
    )
    raise ValueError(f"Could not match {me!r} to an author of the original work.\nAuthors:\n  {listing}")


def author_key_by_id(authorships: list[dict], author_id: str):
    for authorship in authorships:
        author = authorship.get("author", {})
        if author.get("id") and short_id(author["id"]) == author_id:
            return name_key(author.get("display_name", ""))
    return None


def coauthor_keys(authorships: list[dict], my_id: str) -> list:
    keys = []
    for authorship in authorships:
        author = authorship.get("author", {})
        if author.get("id") and short_id(author["id"]) == my_id:
            continue
        keys.append(name_key(author.get("display_name", "")))
    return keys
