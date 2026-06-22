from __future__ import annotations

import asyncio
import os
import re
from urllib.parse import urljoin, urlparse

import httpx
from bs4 import BeautifulSoup
from firecrawl import FirecrawlApp


SERVICE_TERMS = [
    "invisalign",
    "teeth whitening",
    "root canal",
    "dental implants",
    "emergency dentist",
    "family dentistry",
    "cosmetic dentistry",
    "dental cleaning",
    "crowns",
    "veneers",
]


def normalize_url(value: str) -> str:
    raw = value.strip()
    if not raw:
        raise ValueError("Website URL is required")
    parsed = urlparse(raw)
    if not parsed.scheme:
        raw = f"https://{raw}"
        parsed = urlparse(raw)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("Website URL must be a valid http(s) URL")
    return raw


def _text(value: str | None) -> str:
    return re.sub(r"\s+", " ", value or "").strip()


def _meta_content(soup: BeautifulSoup, *selectors: str) -> str:
    for selector in selectors:
        tag = soup.select_one(selector)
        if tag and tag.get("content"):
            return _text(tag.get("content"))
    return ""


def _as_dict(value) -> dict:
    if isinstance(value, dict):
        return value
    if hasattr(value, "model_dump"):
        return value.model_dump()
    if hasattr(value, "dict"):
        return value.dict()
    data = {}
    for key in ("html", "markdown", "metadata", "links", "url"):
        if hasattr(value, key):
            data[key] = getattr(value, key)
    return data


def _firecrawl_app() -> FirecrawlApp:
    return FirecrawlApp(
        api_url=os.environ.get("FIRECRAWL_API_URL", "http://localhost:3002"),
        api_key=os.environ.get("FIRECRAWL_API_KEY", "fc-local-key"),
        timeout=float(os.environ.get("FIRECRAWL_TIMEOUT_SECONDS", "10")),
    )


def _scrape_with_firecrawl(url: str) -> dict:
    app = _firecrawl_app()
    if hasattr(app, "scrape"):
        result = app.scrape(
            url,
            formats=["markdown", "html", "links"],
            only_main_content=True,
            timeout=int(os.environ.get("FIRECRAWL_TIMEOUT_SECONDS", "10")) * 1000,
        )
    else:
        result = app.scrape_url(
            url,
            params={"formats": ["markdown", "html", "links"], "onlyMainContent": True},
        )
    return _as_dict(result)


def parse_firecrawl_result(url: str, result: dict) -> dict:
    metadata = result.get("metadata") or {}
    html = result.get("html") or result.get("rawHtml") or ""
    markdown = result.get("markdown") or ""
    parsed = parse_homepage(url, html) if html else {
        "sourceUrl": url,
        "finalUrl": metadata.get("sourceURL") or metadata.get("url") or url,
        "title": _text(metadata.get("title")),
        "description": _text(metadata.get("description")),
        "headings": [],
        "serviceHints": [],
        "contactHints": [],
        "schemaTypes": [],
        "links": [],
        "status": "fetched",
    }

    text_for_hints = f"{markdown} {html}".lower()
    parsed["serviceHints"] = parsed["serviceHints"] or [term for term in SERVICE_TERMS if term in text_for_hints]
    parsed["title"] = parsed["title"] or _text(metadata.get("title"))
    parsed["description"] = parsed["description"] or _text(metadata.get("description"))
    parsed["finalUrl"] = metadata.get("sourceURL") or metadata.get("url") or parsed["finalUrl"]
    parsed["markdownPreview"] = _text(markdown)[:4000]
    parsed["crawlProvider"] = "firecrawl"
    parsed["status"] = "fetched"

    links = result.get("links") or []
    if links and not parsed["links"]:
        parsed["links"] = [{"label": "", "url": link} if isinstance(link, str) else link for link in links[:30]]
    return parsed


def parse_homepage(url: str, html: str) -> dict:
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()

    title = _text(soup.title.string if soup.title else "")
    description = _meta_content(
        soup,
        'meta[name="description"]',
        'meta[property="og:description"]',
        'meta[name="twitter:description"]',
    )
    canonical = ""
    canonical_tag = soup.select_one('link[rel="canonical"]')
    if canonical_tag and canonical_tag.get("href"):
        canonical = urljoin(url, canonical_tag.get("href"))

    headings = []
    for tag in soup.select("h1, h2, h3"):
        value = _text(tag.get_text(" "))
        if value and value not in headings:
            headings.append(value)
        if len(headings) >= 20:
            break

    body_text = _text(soup.get_text(" ")).lower()
    service_hints = [term for term in SERVICE_TERMS if term in body_text]

    links = []
    for tag in soup.select("a[href]"):
        href = urljoin(url, tag.get("href"))
        parsed_href = urlparse(href)
        if parsed_href.scheme not in {"http", "https"}:
            continue
        label = _text(tag.get_text(" "))
        links.append({"label": label[:120], "url": href})
        if len(links) >= 30:
            break

    contact_hints = []
    phone_matches = re.findall(r"(?:\+?1[\s.-]?)?\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4}", soup.get_text(" "))
    if phone_matches:
        contact_hints.extend(sorted(set(_text(match) for match in phone_matches))[:3])
    for link in links:
        if link["url"].startswith("mailto:") or "contact" in link["url"].lower() or "contact" in link["label"].lower():
            contact_hints.append(link["label"] or link["url"])
    contact_hints = list(dict.fromkeys([hint for hint in contact_hints if hint]))[:8]

    schema_types = []
    for script in soup.select('script[type="application/ld+json"]'):
        text = script.string or script.get_text()
        schema_types.extend(re.findall(r'"@type"\s*:\s*"([^"]+)"', text))
    schema_types = list(dict.fromkeys(schema_types))[:12]

    return {
        "sourceUrl": url,
        "finalUrl": canonical or url,
        "title": title,
        "description": description,
        "headings": headings,
        "serviceHints": service_hints,
        "contactHints": contact_hints,
        "schemaTypes": schema_types,
        "links": links,
        "status": "fetched",
    }


async def crawl_website(website_url: str, timeout_seconds: float = 8.0) -> dict:
    url = normalize_url(website_url)
    firecrawl_error = ""
    try:
        result = await asyncio.to_thread(_scrape_with_firecrawl, url)
        return parse_firecrawl_result(url, result)
    except Exception as exc:
        firecrawl_error = str(exc)[:500]

    try:
        async with httpx.AsyncClient(
            timeout=timeout_seconds,
            follow_redirects=True,
            headers={"User-Agent": "AI Growth OS crawler/0.1"},
        ) as client:
            response = await client.get(url)
            response.raise_for_status()
            content_type = response.headers.get("content-type", "")
            if "html" not in content_type.lower():
                return {"sourceUrl": url, "status": "skipped", "error": f"Firecrawl failed: {firecrawl_error}; unsupported content type: {content_type}"}
            parsed = parse_homepage(str(response.url), response.text[:1_000_000])
            parsed["crawlProvider"] = "httpx_fallback"
            parsed["firecrawlError"] = firecrawl_error
            return parsed
    except Exception as exc:
        return {"sourceUrl": url, "status": "failed", "crawlProvider": "firecrawl", "error": f"Firecrawl failed: {firecrawl_error}; fallback failed: {str(exc)[:500]}"}
