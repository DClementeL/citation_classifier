from __future__ import annotations

import sys
from collections import Counter

from .authors import author_ids, author_key_by_id, coauthor_keys, id_to_name, resolve_me
from .models import WorkResult
from .openalex import OpenAlexClient
from .text import keys_match, name_key, short_id


def classify_citing(
    authorships: list[dict],
    my_id: str,
    my_key,
    original_coauthor_ids: set[str],
    original_coauthor_keys: list,
) -> tuple[str, list[str]]:
    citing_ids = author_ids(authorships)
    citing_keys = [name_key(a.get("author", {}).get("display_name", "")) for a in authorships]

    if my_id in citing_ids or any(keys_match(my_key, key) for key in citing_keys):
        return "self", []

    matched = set()
    for authorship in authorships:
        author = authorship.get("author", {})
        author_id = short_id(author["id"]) if author.get("id") else None
        key = name_key(author.get("display_name", ""))
        if (author_id and author_id in original_coauthor_ids) or any(
            keys_match(coauthor_key, key) for coauthor_key in original_coauthor_keys
        ):
            matched.add(author.get("display_name", ""))

    if matched:
        return "B", sorted(matched)
    return "A", []


def process_work(client: OpenAlexClient, work: str, me: str) -> WorkResult:
    work_id = client.resolve_work_id(work)
    original = client.get_work(work_id)
    original_title = original["display_name"]
    original_authorships = original["authorships"]

    original_ids = author_ids(original_authorships)
    original_names = id_to_name(original_authorships)
    my_id = resolve_me(original_authorships, me)
    my_key = author_key_by_id(original_authorships, my_id)
    original_coauthor_ids = original_ids - {my_id}
    original_coauthor_keys = coauthor_keys(original_authorships, my_id)

    print(f"\nProcessing: {work}", file=sys.stderr)
    print(f"Original work: {original_title}", file=sys.stderr)
    print(f"Author match: {original_names.get(my_id, my_id)} ({my_id})", file=sys.stderr)
    print(f"Coauthors detected: {len(original_coauthor_keys)}", file=sys.stderr)
    print("Fetching citing works...", file=sys.stderr)

    rows: list[dict] = []
    tally: Counter = Counter()

    for citing_work in client.iter_citing_works(work_id):
        kind, shared_authors = classify_citing(
            citing_work["authorships"],
            my_id,
            my_key,
            original_coauthor_ids,
            original_coauthor_keys,
        )
        tally[kind] += 1
        rows.append(
            {
                "original_doi": work,
                "original_work": original_title,
                "type": kind,
                "year": citing_work.get("publication_year"),
                "title": citing_work["display_name"],
                "openalex_id": short_id(citing_work["id"]),
                "shared_authors": "; ".join(shared_authors),
                "all_authors": "; ".join(
                    a.get("author", {}).get("display_name", "")
                    for a in citing_work["authorships"]
                ),
            }
        )

    return WorkResult(doi=work, title=original_title, tally=tally, rows=rows)
