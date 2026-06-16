from __future__ import annotations

import sys
import time

import requests

from .text import short_id


class OpenAlexClient:
    def __init__(self, email: str | None = None, delay: float = 0.1):
        self.base_url = "https://api.openalex.org"
        self.delay = delay
        self.session = requests.Session()
        user_agent = "citation-classifier"
        if email:
            user_agent += f" (mailto:{email})"
            self.session.params = {"mailto": email}
        self.session.headers.update({"User-Agent": user_agent})

    def resolve_work_id(self, work: str) -> str:
        work = work.strip()
        if work.startswith("W") and work[1:].isdigit():
            return work
        if "openalex.org/W" in work:
            return short_id(work)
        if self._looks_like_doi(work):
            return self._resolve_doi(work)
        return self._resolve_title(work)

    def get_work(self, work_id: str) -> dict:
        response = self.session.get(
            f"{self.base_url}/works/{work_id}",
            params={"select": "id,display_name,authorships"},
        )
        response.raise_for_status()
        return response.json()

    def iter_citing_works(self, work_id: str):
        cursor = "*"
        while cursor:
            response = self.session.get(
                f"{self.base_url}/works",
                params={
                    "filter": f"cites:{work_id}",
                    "per-page": 200,
                    "cursor": cursor,
                    "select": "id,display_name,publication_year,authorships",
                },
            )
            response.raise_for_status()
            data = response.json()
            yield from data["results"]
            cursor = data["meta"].get("next_cursor")
            time.sleep(self.delay)

    def _resolve_doi(self, work: str) -> str:
        doi = self._clean_doi(work)
        response = self.session.get(
            f"{self.base_url}/works",
            params={"filter": f"doi:{doi}", "per-page": 1, "select": "id,display_name"},
        )
        response.raise_for_status()
        results = response.json()["results"]
        if not results:
            raise ValueError(f"No OpenAlex work found for DOI {doi!r}.")
        print(f"Matched original work: {results[0]['display_name']}", file=sys.stderr)
        return short_id(results[0]["id"])

    def _resolve_title(self, work: str) -> str:
        response = self.session.get(
            f"{self.base_url}/works",
            params={"search": work, "per-page": 1, "select": "id,display_name"},
        )
        response.raise_for_status()
        results = response.json()["results"]
        if not results:
            raise ValueError(f"No work found for: {work!r}")
        print(f"Matched original work: {results[0]['display_name']}", file=sys.stderr)
        return short_id(results[0]["id"])

    @staticmethod
    def _looks_like_doi(work: str) -> bool:
        lowered = work.lower()
        return lowered.startswith("10.") or "doi.org" in lowered or lowered.startswith("doi:")

    @staticmethod
    def _clean_doi(work: str) -> str:
        doi = work.lower().strip()
        for prefix in ("https://doi.org/", "http://doi.org/", "doi.org/", "doi:"):
            if doi.startswith(prefix):
                return doi[len(prefix):]
        return doi
