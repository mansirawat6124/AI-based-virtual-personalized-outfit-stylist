import os
from math import ceil
from pathlib import Path

import requests
from dotenv import dotenv_values

UNSPLASH_SEARCH_URL = "https://api.unsplash.com/search/photos"
UNSPLASH_MAX_PER_PAGE = 30
MAX_CLIENT_PER_PAGE = 100


def _empty_result(page: int, per_page: int) -> dict:
    return {
        "images": [],
        "total_pages": 0,
        "total_results": 0,
        "page": page,
        "per_page": per_page,
    }


def _get_unsplash_key() -> str:
    key = os.getenv("UNSPLASH_ACCESS_KEY", "").strip()
    if key:
        return key

    env_path = Path(__file__).resolve().parent.parent / ".env"
    if env_path.exists():
        return str(dotenv_values(env_path).get("UNSPLASH_ACCESS_KEY", "")).strip()
    return ""


def _build_query(query: str, category: str | None = None, gender: str | None = None) -> str:
    parts = [str(query or "").strip()]
    if category:
        parts.append(str(category).strip())
    if gender and gender.strip().lower() != "all":
        parts.append(str(gender).strip())
    parts.extend(["fashion", "outfit", "model", "full body"])
    return " ".join(part for part in parts if part)


def _fetch_unsplash_page(access_key: str, query: str, page: int, per_page: int) -> dict:
    try:
        response = requests.get(
            UNSPLASH_SEARCH_URL,
            params={
                "query": query,
                "page": page,
                "per_page": max(1, min(per_page, UNSPLASH_MAX_PER_PAGE)),
                "orientation": "portrait",
                "content_filter": "high",
            },
            headers={"Authorization": f"Client-ID {access_key}"},
            timeout=20,
        )
        response.raise_for_status()
        return response.json() if response.content else {}
    except Exception:
        return {}


def search_outfits(
    query: str,
    per_page: int = 24,
    page: int = 1,
    category: str | None = None,
    gender: str | None = None,
) -> dict:
    per_page = max(1, min(int(per_page), MAX_CLIENT_PER_PAGE))
    page = max(1, int(page))
    access_key = _get_unsplash_key()
    search_query = _build_query(query, category=category, gender=gender)

    if not search_query.strip() or not access_key:
        return _empty_result(page, per_page)

    start_index = (page - 1) * per_page
    end_index = start_index + per_page
    source_pages = max(1, int(ceil(end_index / float(UNSPLASH_MAX_PER_PAGE))))

    images: list[str] = []
    seen: set[str] = set()
    total_results = 0

    for source_page in range(1, source_pages + 1):
        data = _fetch_unsplash_page(access_key, search_query, source_page, UNSPLASH_MAX_PER_PAGE)
        total_results = max(total_results, int(data.get("total", 0) or 0))

        for item in data.get("results", []) or []:
            url = str(((item.get("urls") or {}).get("regular") or "")).strip()
            if url and url not in seen:
                seen.add(url)
                images.append(url)

        if len(images) >= end_index:
            break

    paged_images = images[start_index:end_index]
    total_pages = int(ceil(float(max(total_results, len(images))) / float(per_page))) if per_page else 0

    return {
        "images": paged_images,
        "total_pages": total_pages,
        "total_results": max(total_results, len(images)),
        "page": page,
        "per_page": per_page,
    }


def search_outfits_payload(
    query: str,
    per_page: int,
    page: int,
    category: str | None = None,
    gender: str | None = None,
) -> dict:
    result = search_outfits(query=query, per_page=per_page, page=page, category=category, gender=gender)
    return {
        "outfits": result.get("images", []),
        "total_pages": result.get("total_pages", 0),
        "total_results": result.get("total_results", 0),
        "page": result.get("page", page),
        "per_page": result.get("per_page", per_page),
    }
