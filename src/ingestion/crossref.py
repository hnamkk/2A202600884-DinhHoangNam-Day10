from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from core.config import Settings


@dataclass(frozen=True)
class PaperRecord:
    paper_id: str
    title: str
    summary: str
    authors: list[str]
    categories: list[str]
    primary_category: str
    published: str
    updated: str
    abs_url: str
    pdf_url: str
    comment: str


import html
import re
import time
import requests
from dataclasses import asdict
from core.utils import read_json, write_json


def parse_crossref_payload(payload: dict) -> list[PaperRecord]:
    """Parse Crossref payload into a list of PaperRecord objects."""
    items = payload.get("message", {}).get("items", [])
    records: list[PaperRecord] = []

    def extract_date(date_dict) -> str | None:
        if date_dict and "date-parts" in date_dict and date_dict["date-parts"]:
            parts = date_dict["date-parts"][0]
            if len(parts) >= 3:
                return f"{parts[0]:04d}-{parts[1]:02d}-{parts[2]:02d}"
            elif len(parts) == 2:
                return f"{parts[0]:04d}-{parts[1]:02d}-01"
            elif len(parts) == 1:
                return f"{parts[0]:04d}-01-01"
        return None

    for item in items:
        paper_id = item.get("DOI")
        if not paper_id:
            continue

        title_list = item.get("title", [])
        title = title_list[0] if title_list else ""
        if not title:
            continue

        # Strip JATS XML/HTML tags and unescape html entities in abstract/summary
        abstract = item.get("abstract", "")
        if abstract:
            abstract = re.sub(r"<[^>]+>", "", abstract)
            abstract = html.unescape(abstract)
            abstract = re.sub(r"\s+", " ", abstract).strip()
        else:
            abstract = ""

        # Parse authors
        authors: list[str] = []
        for a in item.get("author", []):
            if "given" in a and "family" in a:
                authors.append(f"{a['given']} {a['family']}")
            elif "name" in a:
                authors.append(a["name"])
            elif "family" in a:
                authors.append(a["family"])
            elif "given" in a:
                authors.append(a["given"])

        # Parse categories
        categories = item.get("subject", [])
        if not categories:
            categories = ["General"]
        primary_category = categories[0]

        # Parse published & updated dates
        published = None
        for date_key in ["published", "created", "issued"]:
            published = extract_date(item.get(date_key))
            if published:
                break
        if not published:
            published = "2026-01-01"

        updated = extract_date(item.get("indexed")) or published

        # Parse URLs
        abs_url = item.get("URL") or f"https://doi.org/{paper_id}"
        
        # Look for PDF URL in links
        pdf_url = ""
        for link in item.get("link", []):
            if "pdf" in link.get("content-type", "").lower() or link.get("URL", "").endswith(".pdf"):
                pdf_url = link["URL"]
                break
        if not pdf_url:
            pdf_url = abs_url

        comment = item.get("comment", "")

        records.append(
            PaperRecord(
                paper_id=paper_id,
                title=title,
                summary=abstract,
                authors=authors,
                categories=categories,
                primary_category=primary_category,
                published=published,
                updated=updated,
                abs_url=abs_url,
                pdf_url=pdf_url,
                comment=comment,
            )
        )

    return records


def fetch_source_records(settings: Settings) -> list[PaperRecord]:
    """Fetch raw records from Crossref API, save raw response, parse, and save records."""
    url = "https://api.crossref.org/works"
    params = {
        "query": settings.source_query,
        "filter": settings.source_filter,
        "rows": settings.max_results,
    }
    headers = {
        "User-Agent": "Day10LabStudent/1.0 (mailto:student@vinuni.edu.vn)"
    }
    
    response = None
    for attempt in range(3):
        try:
            response = requests.get(url, params=params, headers=headers, timeout=20)
            if response.status_code == 200:
                break
            elif response.status_code in [429, 503, 504]:
                time.sleep(2 ** attempt)
        except requests.RequestException:
            time.sleep(2 ** attempt)

    if response is None or response.status_code != 200:
        # Fallback to local files if API fails and they exist
        if settings.paths.raw_records_json.exists():
            try:
                return load_raw_records(settings.paths.raw_records_json)
            except Exception:
                pass
        status = response.status_code if response else "timeout"
        raise RuntimeError(f"Failed to fetch from Crossref API. Status code: {status}")

    payload = response.json()
    write_json(settings.paths.raw_api_response, payload)

    records = parse_crossref_payload(payload)
    serialized_records = [asdict(rec) for rec in records]
    write_json(settings.paths.raw_records_json, serialized_records)

    return records


def load_raw_records(path: Path) -> list[PaperRecord]:
    """Load cached raw records from a JSON file and map them back to PaperRecord."""
    data = read_json(path)
    return [PaperRecord(**item) for item in data]

