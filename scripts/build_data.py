#!/usr/bin/env python3
"""Build paper data for the anonymous credential CCF dashboard."""

from __future__ import annotations

import json
import os
import re
import time
from collections import defaultdict
from datetime import date
from pathlib import Path
from typing import Any

import requests


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "data" / "papers.json"
OPENALEX = "https://api.openalex.org/works"
CROSSREF = "https://api.crossref.org/works"
DBLP = "https://dblp.org/search/publ/api"
FROM_DATE = "2024-01-01"
TO_DATE = "2026-07-16"

KEYWORDS = [
    "anonymous credential",
    "anonymous credentials",
    "attribute-based credential",
    "attribute based credential",
    "privacy-preserving credential",
    "privacy preserving credential",
    "selective disclosure credential",
    "selective disclosure credentials",
    "zero-knowledge credential",
    "zero knowledge credential",
    "revocable anonymous credential",
    "anonymous authentication",
    "verifiable credential privacy",
    "verifiable credentials privacy",
    "verifiable credential selective disclosure",
    "decentralized credential privacy",
    "unlinkable credential",
    "traceable anonymous credential",
    "issuer hiding anonymous credential",
    "anonymous authorization credential",
    "credential revocation privacy",
    "BBS signature credential",
]

VENUES = [
    {
        "id": "tdsc",
        "name": "IEEE Transactions on Dependable and Secure Computing",
        "short": "TDSC",
        "type": "journal",
        "ccfLevel": "A+",
        "aliases": ["ieee transactions on dependable and secure computing"],
        "aliases": ["ieee transactions on dependable and secure computing", "ieee trans. dependable secur. comput.", "ieee trans dependable secur comput"],
    },
    {
        "id": "tifs",
        "name": "IEEE Transactions on Information Forensics and Security",
        "short": "TIFS",
        "type": "journal",
        "ccfLevel": "A+",
        "aliases": ["ieee transactions on information forensics and security", "ieee trans. inf. forensics secur.", "ieee trans inf forensics secur"],
    },
    {
        "id": "joc",
        "name": "Journal of Cryptology",
        "short": "J. Cryptology",
        "type": "journal",
        "ccfLevel": "A+",
        "aliases": ["journal of cryptology", "j. cryptol.", "j cryptol"],
    },
    {
        "id": "ccs",
        "name": "ACM Conference on Computer and Communications Security",
        "short": "CCS",
        "type": "conference",
        "ccfLevel": "A+",
        "aliases": ["acm conference on computer and communications security", "computer and communications security"],
    },
    {
        "id": "eurocrypt",
        "name": "International Conference on the Theory and Applications of Cryptographic Techniques",
        "short": "EUROCRYPT",
        "type": "conference",
        "ccfLevel": "A+",
        "aliases": ["eurocrypt", "theory and applications of cryptographic techniques"],
    },
    {
        "id": "sp",
        "name": "IEEE Symposium on Security and Privacy",
        "short": "S&P",
        "type": "conference",
        "ccfLevel": "A+",
        "aliases": ["ieee symposium on security and privacy"],
    },
    {
        "id": "crypto",
        "name": "International Cryptology Conference",
        "short": "CRYPTO",
        "type": "conference",
        "ccfLevel": "A+",
        "aliases": ["international cryptology conference", "advances in cryptology crypto"],
    },
    {
        "id": "usenix",
        "name": "USENIX Security Symposium",
        "short": "USENIX Security",
        "type": "conference",
        "ccfLevel": "A+",
        "aliases": ["usenix security symposium", "usenix security"],
    },
    {
        "id": "ndss",
        "name": "Network and Distributed System Security Symposium",
        "short": "NDSS",
        "type": "conference",
        "ccfLevel": "A+",
        "aliases": ["network and distributed system security symposium", "ndss"],
    },
    {
        "id": "asiacrypt",
        "name": "Annual International Conference on the Theory and Application of Cryptology and Information Security",
        "short": "ASIACRYPT",
        "type": "conference",
        "ccfLevel": "A+",
        "aliases": ["asiacrypt", "advances in cryptology asiacrypt", "theory and application of cryptology and information security"],
    },
    {
        "id": "tops",
        "name": "ACM Transactions on Privacy and Security",
        "short": "TOPS",
        "type": "journal",
        "ccfLevel": "A",
        "aliases": ["acm transactions on privacy and security", "acm trans. priv. secur.", "acm trans priv secur", "tops"],
    },
    {
        "id": "cose",
        "name": "Computers & Security",
        "short": "Computers & Security",
        "type": "journal",
        "ccfLevel": "A",
        "aliases": ["computers & security", "computers and security", "comput. secur.", "comput secur"],
    },
    {
        "id": "dcc",
        "name": "Designs, Codes and Cryptography",
        "short": "DCC",
        "type": "journal",
        "ccfLevel": "A",
        "aliases": ["designs, codes and cryptography", "designs codes and cryptography", "des. codes cryptogr.", "des codes cryptogr"],
    },
    {
        "id": "jcs",
        "name": "Journal of Computer Security",
        "short": "JCS",
        "type": "journal",
        "ccfLevel": "A",
        "aliases": ["journal of computer security", "j. comput. secur.", "j comput secur"],
    },
    {
        "id": "acsac",
        "name": "Annual Computer Security Applications Conference",
        "short": "ACSAC",
        "type": "conference",
        "ccfLevel": "C/CCF B conf",
        "aliases": ["annual computer security applications conference", "acsac"],
    },
    {
        "id": "esorics",
        "name": "European Symposium on Research in Computer Security",
        "short": "ESORICS",
        "type": "conference",
        "ccfLevel": "C/CCF B conf",
        "aliases": ["european symposium on research in computer security", "esorics"],
    },
    {
        "id": "fse",
        "name": "Fast Software Encryption",
        "short": "FSE",
        "type": "conference",
        "ccfLevel": "C/CCF B conf",
        "aliases": ["fast software encryption"],
    },
    {
        "id": "csf",
        "name": "IEEE Computer Security Foundations Workshop",
        "short": "CSF",
        "type": "conference",
        "ccfLevel": "C/CCF B conf",
        "aliases": ["computer security foundations", "ieee computer security foundations"],
    },
    {
        "id": "ches",
        "name": "International Conference on Cryptographic Hardware and Embedded Systems",
        "short": "CHES",
        "type": "conference",
        "ccfLevel": "C/CCF B conf",
        "aliases": ["cryptographic hardware and embedded systems", "ches"],
    },
    {
        "id": "pkc",
        "name": "International Workshop on Practice and Theory in Public Key Cryptography",
        "short": "PKC",
        "type": "conference",
        "ccfLevel": "C/CCF B conf",
        "aliases": ["practice and theory in public key cryptography", "public key cryptography"],
    },
    {
        "id": "tcc",
        "name": "Theory of Cryptography Conference",
        "short": "TCC",
        "type": "conference",
        "ccfLevel": "C/CCF B conf",
        "aliases": ["theory of cryptography conference"],
    },
]

CANDIDATE_VENUE = {
    "id": "iacr-cic-candidate",
    "name": "IACR Communications in Cryptology / CCF Cryptology Candidate",
    "short": "IACR CiC",
    "type": "conference",
    "ccfLevel": "候选待确认",
    "aliases": ["iacr communications in cryptology"],
}


def norm(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", value.lower()).strip()


def inverted_to_text(index: dict[str, list[int]] | None) -> str:
    if not index:
        return ""
    words = sorted(((pos, word) for word, positions in index.items() for pos in positions))
    return " ".join(word for _, word in words)


def concepts_to_keywords(work: dict[str, Any], text: str) -> list[str]:
    found = []
    haystack = norm(text)
    for keyword in KEYWORDS:
        if norm(keyword) in haystack:
            found.append(keyword)
    for concept in work.get("concepts", [])[:8]:
        name = concept.get("display_name")
        if name and name.lower() not in {"computer science", "mathematics"}:
            found.append(name)
    deduped = []
    for item in found:
        if item not in deduped:
            deduped.append(item)
    return deduped[:8]


def venue_for(work: dict[str, Any]) -> dict[str, Any] | None:
    candidates = []
    primary = work.get("primary_location") or {}
    source = primary.get("source") or {}
    if source.get("display_name"):
        candidates.append(source["display_name"])
    host = work.get("host_venue") or {}
    if host.get("display_name"):
        candidates.append(host["display_name"])
    for location in work.get("locations") or []:
        src = (location or {}).get("source") or {}
        if src.get("display_name"):
            candidates.append(src["display_name"])
    joined = " | ".join(norm(item) for item in candidates)
    for venue in [*VENUES, CANDIDATE_VENUE]:
        if any(norm(alias) in joined for alias in venue["aliases"]):
            return venue
    return None


def is_related(work: dict[str, Any]) -> bool:
    title = work.get("title") or ""
    abstract = inverted_to_text(work.get("abstract_inverted_index"))
    text = f"{title} {abstract}"
    normalized = norm(text)
    terms = [
        "anonymous credential",
        "anonymous credentials",
        "attribute based credential",
        "privacy preserving credential",
        "selective disclosure credential",
        "zero knowledge credential",
        "revocable anonymous credential",
        "anonymous authentication",
        "credential",
    ]
    if any(term in normalized for term in terms[:-1]):
        return True
    return "credential" in normalized and any(
        marker in normalized
        for marker in ["anonymous", "privacy preserving", "selective disclosure", "zero knowledge", "unlinkable", "revocation"]
    )


def fetch_openalex() -> list[dict[str, Any]]:
    session = requests.Session()
    works: dict[str, dict[str, Any]] = {}
    for keyword in KEYWORDS:
        cursor = "*"
        for _ in range(12):
            params = {
                "search": keyword,
                "filter": f"from_publication_date:{FROM_DATE},to_publication_date:{TO_DATE}",
                "per-page": 200,
                "cursor": cursor,
                "mailto": "anonymous-credential-dashboard@example.com",
            }
            response = session.get(OPENALEX, params=params, timeout=30)
            response.raise_for_status()
            payload = response.json()
            for work in payload.get("results", []):
                if is_related(work) and venue_for(work):
                    works[work["id"]] = work
            cursor = payload.get("meta", {}).get("next_cursor")
            if not cursor:
                break
            time.sleep(0.2)
    return list(works.values())


def item_date(item: dict[str, Any]) -> str:
    parts = (item.get("published") or item.get("published-print") or item.get("published-online") or item.get("issued") or {}).get("date-parts") or []
    values = parts[0] if parts else []
    if not values:
        return ""
    if len(values) == 1:
        return f"{values[0]}-01-01"
    if len(values) == 2:
        return f"{values[0]}-{values[1]:02d}-01"
    return f"{values[0]}-{values[1]:02d}-{values[2]:02d}"


def crossref_venue_for(item: dict[str, Any]) -> dict[str, Any] | None:
    candidates = []
    candidates.extend(item.get("container-title") or [])
    event = item.get("event") or {}
    if event.get("name"):
        candidates.append(event["name"])
    joined = " | ".join(norm(item) for item in candidates)
    for venue in [*VENUES, CANDIDATE_VENUE]:
        if any(norm(alias) in joined for alias in venue["aliases"]):
            return venue
    if any(norm(alias) in joined for alias in CANDIDATE_VENUE["aliases"]) and crossref_related(item):
        return CANDIDATE_VENUE
    return None


def crossref_related(item: dict[str, Any]) -> bool:
    title = " ".join(item.get("title") or [])
    abstract = re.sub(r"<[^>]+>", " ", item.get("abstract") or "")
    normalized = norm(f"{title} {abstract}")
    if any(norm(keyword) in normalized for keyword in KEYWORDS):
        return True
    credential_terms = ["credential", "credentials", "certificate", "certificates"]
    privacy_terms = [
        "anonymous",
        "privacy preserving",
        "privacy",
        "selective disclosure",
        "zero knowledge",
        "unlinkable",
        "revocation",
        "revocable",
        "traceable",
        "issuer hiding",
        "attribute based",
        "verifiable",
        "decentralized identity",
        "bbs",
    ]
    return any(term in normalized for term in credential_terms) and any(
        marker in normalized
        for marker in privacy_terms
    )


def fetch_crossref() -> list[dict[str, Any]]:
    session = requests.Session()
    items: dict[str, dict[str, Any]] = {}
    filters = [
        f"from-pub-date:{FROM_DATE},until-pub-date:{TO_DATE},type:journal-article",
        f"from-pub-date:{FROM_DATE},until-pub-date:{TO_DATE},type:proceedings-article",
    ]
    for keyword in KEYWORDS:
        for filter_value in filters:
            params = {
                "query.bibliographic": keyword,
                "filter": filter_value,
                "rows": 100,
                "mailto": "anonymous-credential-dashboard@example.com",
            }
            response = None
            for attempt in range(3):
                try:
                    response = session.get(CROSSREF, params=params, timeout=30)
                    if response.status_code in {429, 500, 502, 503, 504}:
                        time.sleep(3 + attempt * 5)
                        continue
                    break
                except requests.RequestException:
                    time.sleep(3 + attempt * 5)
            if response is None:
                continue
            try:
                response.raise_for_status()
            except requests.RequestException:
                continue
            for item in response.json().get("message", {}).get("items", []):
                if crossref_related(item) and crossref_venue_for(item):
                    key = item.get("DOI") or item.get("URL") or " ".join(item.get("title") or [])
                    items[key] = item
            time.sleep(0.2)
    return list(items.values())


def dblp_authors(authors: Any) -> list[str]:
    if not authors:
        return []
    author = authors.get("author") if isinstance(authors, dict) else authors
    if isinstance(author, str):
        return [author]
    if isinstance(author, dict):
        return [author.get("text", "")]
    if isinstance(author, list):
        return [item.get("text", item) if isinstance(item, dict) else item for item in author]
    return []


def dblp_venue_for(info: dict[str, Any]) -> dict[str, Any] | None:
    joined = norm(" ".join(str(info.get(key, "")) for key in ["venue", "venueShort", "publisher"]))
    for venue in VENUES:
        if any(norm(alias) in joined for alias in venue["aliases"]):
            return venue
    return None


def dblp_related(info: dict[str, Any]) -> bool:
    normalized = norm(info.get("title") or "")
    if any(norm(keyword) in normalized for keyword in KEYWORDS):
        return True
    return "credential" in normalized and any(
        marker in normalized
        for marker in [
            "anonymous",
            "privacy",
            "selective disclosure",
            "zero knowledge",
            "unlinkable",
            "revocation",
            "revocable",
            "traceable",
            "issuer hiding",
            "attribute based",
            "verifiable",
            "bbs",
        ]
    )


def fetch_dblp() -> list[dict[str, Any]]:
    session = requests.Session()
    items: dict[str, dict[str, Any]] = {}
    dblp_keywords = [
        "anonymous credential",
        "verifiable credential privacy",
        "selective disclosure credential",
        "zero knowledge credential",
        "revocable credential",
        "attribute based credential",
        "unlinkable credential",
        "anonymous authentication credential",
    ]
    for keyword in dblp_keywords:
        params = {"q": keyword, "format": "json", "h": 100}
        response = None
        for attempt in range(2):
            try:
                response = session.get(DBLP, params=params, timeout=45)
            except requests.RequestException:
                time.sleep(5 + attempt * 10)
                continue
            if response.status_code != 429:
                break
            time.sleep(8 + attempt * 12)
        if response is None:
            continue
        if response.status_code == 429:
            continue
        response.raise_for_status()
        hits = response.json().get("result", {}).get("hits", {}).get("hit", [])
        if isinstance(hits, dict):
            hits = [hits]
        for hit in hits:
            info = hit.get("info") or {}
            year = int(info.get("year", 0) or 0)
            if year < 2024 or year > 2026:
                continue
            if dblp_related(info) and dblp_venue_for(info):
                key = (info.get("doi") or info.get("url") or info.get("title") or "").lower()
                if key:
                    items[key] = info
        time.sleep(2)
    return list(items.values())


def format_work(work: dict[str, Any]) -> dict[str, Any]:
    venue = venue_for(work)
    assert venue
    abstract = inverted_to_text(work.get("abstract_inverted_index"))
    authors = [
        (a.get("author") or {}).get("display_name")
        for a in work.get("authorships", [])
        if (a.get("author") or {}).get("display_name")
    ]
    doi = work.get("doi")
    return {
        "id": work["id"],
        "title": work.get("title") or "Untitled",
        "authors": authors[:12],
        "year": work.get("publication_year"),
        "date": work.get("publication_date") or str(work.get("publication_year") or ""),
        "venueId": venue["id"],
        "venue": venue["name"],
        "venueShort": venue["short"],
        "ccfLevel": venue["ccfLevel"],
        "type": venue["type"],
        "abstract": abstract or "OpenAlex does not provide an abstract for this record.",
        "keywords": concepts_to_keywords(work, f"{work.get('title') or ''} {abstract}"),
        "doi": doi,
        "url": doi or work.get("id"),
        "citedBy": work.get("cited_by_count", 0),
        "source": "OpenAlex",
    }


def format_crossref(item: dict[str, Any]) -> dict[str, Any]:
    venue = crossref_venue_for(item)
    assert venue
    title = " ".join(item.get("title") or ["Untitled"])
    abstract = re.sub(r"<[^>]+>", " ", item.get("abstract") or "").strip()
    date_value = item_date(item)
    authors = [
        " ".join(part for part in [author.get("given"), author.get("family")] if part)
        for author in item.get("author") or []
    ]
    doi = item.get("DOI")
    text = f"{title} {abstract}"
    year = int(date_value[:4]) if date_value[:4].isdigit() else None
    return {
        "id": doi or item.get("URL") or title,
        "title": title,
        "authors": authors[:12],
        "year": year,
        "date": date_value,
        "venueId": venue["id"],
        "venue": venue["name"],
        "venueShort": venue["short"],
        "ccfLevel": venue["ccfLevel"],
        "type": venue["type"],
        "abstract": abstract or "Crossref did not provide an abstract for this record; use the DOI link for the publisher abstract/full text.",
        "keywords": concepts_to_keywords({"concepts": []}, text),
        "doi": doi,
        "url": item.get("URL") or (f"https://doi.org/{doi}" if doi else ""),
        "citedBy": item.get("is-referenced-by-count", 0),
        "source": "Crossref",
    }


def format_dblp(info: dict[str, Any]) -> dict[str, Any]:
    venue = dblp_venue_for(info)
    assert venue
    doi = info.get("doi")
    year = int(info.get("year", 0) or 0) or None
    url = info.get("ee") or info.get("url") or (f"https://doi.org/{doi}" if doi else "")
    return {
        "id": doi or info.get("url") or info.get("title"),
        "title": info.get("title") or "Untitled",
        "authors": [author for author in dblp_authors(info.get("authors")) if author][:12],
        "year": year,
        "date": f"{year}-01-01" if year else "",
        "venueId": venue["id"],
        "venue": venue["name"],
        "venueShort": venue["short"],
        "ccfLevel": venue["ccfLevel"],
        "type": venue["type"],
        "abstract": "DBLP does not provide abstracts for this record; use the DOI/source link for publisher details.",
        "keywords": concepts_to_keywords({"concepts": []}, info.get("title") or ""),
        "doi": doi,
        "url": url,
        "citedBy": 0,
        "source": "DBLP",
    }


def main() -> None:
    data_source = []
    papers = []
    try:
        raw = fetch_openalex()
        papers.extend(format_work(work) for work in raw)
        data_source.append("OpenAlex")
    except requests.HTTPError as exc:
        if exc.response is None or exc.response.status_code != 429:
            raise
    except requests.RequestException:
        pass
    raw_crossref = fetch_crossref()
    papers.extend(format_crossref(item) for item in raw_crossref)
    data_source.append("Crossref")
    if os.environ.get("INCLUDE_DBLP") == "1":
        try:
            raw_dblp = fetch_dblp()
        except requests.RequestException:
            raw_dblp = []
        if raw_dblp:
            papers.extend(format_dblp(item) for item in raw_dblp)
            data_source.append("DBLP")
    deduped = {}
    for paper in papers:
        key = (paper.get("doi") or norm(paper["title"])).lower()
        existing = deduped.get(key)
        if not existing:
            deduped[key] = paper
            continue
        if existing["abstract"].startswith(("Crossref did not", "DBLP does not")) and not paper["abstract"].startswith(("Crossref did not", "DBLP does not")):
            deduped[key] = {**paper, "source": f"{existing['source']} + {paper['source']}"}
        elif paper["source"] not in existing["source"]:
            existing["source"] = f"{existing['source']} + {paper['source']}"
            if not existing.get("doi") and paper.get("doi"):
                existing["doi"] = paper["doi"]
                existing["url"] = paper["url"]
    papers = list(deduped.values())
    papers = sorted(papers, key=lambda item: (item["venueShort"], item["date"], item["title"]))
    by_venue = defaultdict(list)
    for paper in papers:
        by_venue[paper["venueId"]].append(paper)
    active_venues = []
    for venue in [*VENUES, CANDIDATE_VENUE]:
        items = by_venue.get(venue["id"], [])
        if not items:
            continue
        yearly = defaultdict(int)
        for paper in items:
            yearly[str(paper["year"])] += 1
        active_venues.append(
            {
                **venue,
                "count": len(items),
                "yearly": dict(sorted(yearly.items())),
            }
        )
    active_venues.sort(key=lambda item: (-item["count"], item["short"]))
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text(
        json.dumps(
            {
                "generatedAt": date.today().isoformat(),
                "range": {"from": FROM_DATE, "to": TO_DATE},
                "keywords": KEYWORDS,
                "ccfSource": "/home/wkk/CCF_rank/Rank.pdf",
                "paperSource": " + ".join(data_source),
                "venues": active_venues,
                "papers": papers,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"Wrote {len(papers)} papers across {len(active_venues)} venues to {OUTPUT}")


if __name__ == "__main__":
    main()
