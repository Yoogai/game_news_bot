from __future__ import annotations

import xml.etree.ElementTree as ET
from datetime import datetime
from email.utils import parsedate_to_datetime
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

from game_news_bot.content.sources import SOURCES, SourceConfig


HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/132.0.0.0 Safari/537.36"
    )
}


def _clean_text(text: str | None) -> str:
    if not text:
        return ""
    return " ".join(text.split()).strip()


def _clean_title(title: str) -> str:
    suffixes = (
        " — Игромания",
        " | Игромания",
        " - Игромания",
        " — StopGame",
        " | StopGame",
        " - StopGame",
        " — GoHa.Ru",
        " | GoHa.Ru",
        " - GoHa.Ru",
        " — iXBT.games",
        " | iXBT.games",
        " - iXBT.games",
        " — IXBT.games",
        " | IXBT.games",
        " - IXBT.games",
    )
    cleaned = _clean_text(title)
    for suffix in suffixes:
        if cleaned.endswith(suffix):
            return cleaned[: -len(suffix)].strip()
    return cleaned


def _parse_datetime(value: str | None) -> str | None:
    if not value:
        return None
    value = value.strip()
    try:
        return parsedate_to_datetime(value).isoformat()
    except Exception:
        pass
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).isoformat()
    except Exception:
        return None


def _meta_content(soup: BeautifulSoup, property_name: str | None = None, name: str | None = None) -> str | None:
    tag = None
    if property_name:
        tag = soup.find("meta", property=property_name)
    if not tag and name:
        tag = soup.find("meta", attrs={"name": name})
    if tag and tag.get("content"):
        return _clean_text(tag["content"])
    return None


def _article_metadata(session: requests.Session, url: str) -> dict:
    response = session.get(url, timeout=20)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")

    title = (
        _meta_content(soup, property_name="og:title")
        or (_clean_text(soup.find("h1").get_text(" ", strip=True)) if soup.find("h1") else "")
        or (_clean_text(soup.title.get_text(" ", strip=True)) if soup.title else "")
    )
    image_url = _meta_content(soup, property_name="og:image") or _meta_content(soup, name="twitter:image")
    published_at = (
        _meta_content(soup, property_name="article:published_time")
        or _meta_content(soup, property_name="og:published_time")
    )
    if not published_at:
        time_tag = soup.find("time")
        if time_tag:
            published_at = time_tag.get("datetime") or _clean_text(time_tag.get_text(" ", strip=True))

    summary = _meta_content(soup, property_name="og:description") or _meta_content(soup, name="description") or ""

    tags: list[str] = []
    keywords = _meta_content(soup, name="keywords")
    if keywords:
        tags.extend([_clean_text(x) for x in keywords.split(",") if _clean_text(x)])

    for tag_link in soup.find_all("a", rel=lambda value: value and "tag" in str(value).lower()):
        tag_text = _clean_text(tag_link.get_text(" ", strip=True))
        if tag_text:
            tags.append(tag_text)

    return {
        "title": _clean_title(title),
        "url": url,
        "published_at": _parse_datetime(published_at),
        "image_url": image_url,
        "summary": summary,
        "tags": list(dict.fromkeys(tags))[:10],
    }


def _local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _child_text(element: ET.Element, name: str) -> str | None:
    for child in element:
        if _local_name(child.tag) == name:
            return _clean_text("".join(child.itertext()))
    return None


def _child_texts(element: ET.Element, name: str) -> list[str]:
    values: list[str] = []
    for child in element:
        if _local_name(child.tag) == name:
            value = _clean_text("".join(child.itertext()))
            if value:
                values.append(value)
    return values


def _child_link(element: ET.Element) -> str | None:
    for child in element:
        if _local_name(child.tag) != "link":
            continue
        href = child.attrib.get("href")
        if href:
            return href
        text_value = _clean_text("".join(child.itertext()))
        if text_value:
            return text_value
    return None


def _fetch_html_source(source: SourceConfig, limit: int) -> list[dict]:
    session = requests.Session()
    session.headers.update(HEADERS)
    response = session.get(source.endpoint, timeout=20)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")

    article_urls: list[str] = []
    seen_urls: set[str] = set()
    for link in soup.find_all("a", href=True):
        href = urljoin(source.base_url, link["href"].strip())
        if not href.startswith(source.base_url):
            continue
        if source.article_url_re and not source.article_url_re.match(href):
            continue
        if href in seen_urls:
            continue
        seen_urls.add(href)
        article_urls.append(href)
        if len(article_urls) >= limit * 3:
            break

    items: list[dict] = []
    for article_url in article_urls:
        try:
            item = _article_metadata(session, article_url)
        except Exception:
            continue
        if not item["title"]:
            continue
        items.append(item)
        if len(items) >= limit:
            break
    return items


def _fetch_rss_source(source: SourceConfig, limit: int) -> list[dict]:
    session = requests.Session()
    session.headers.update(HEADERS)
    response = session.get(source.endpoint, timeout=20)
    response.raise_for_status()
    root = ET.fromstring(response.content)

    entries = root.findall('.//item')
    if not entries:
        entries = root.findall('.//{http://www.w3.org/2005/Atom}entry')

    items: list[dict] = []
    for entry in entries[: limit * 3]:
        link = _child_link(entry)
        title = _child_text(entry, 'title') or ''
        pub_date = _child_text(entry, 'pubDate') or _child_text(entry, 'published') or _child_text(entry, 'updated')
        categories = _child_texts(entry, 'category')
        if not link or not title:
            continue
        try:
            article = _article_metadata(session, link)
        except Exception:
            article = {
                'title': _clean_title(title),
                'url': link,
                'published_at': _parse_datetime(pub_date),
                'image_url': None,
                'summary': _child_text(entry, 'description') or '',
                'tags': categories,
            }
        items.append({
            'title': article['title'] or _clean_title(title),
            'url': link,
            'published_at': article['published_at'] or _parse_datetime(pub_date),
            'image_url': article['image_url'],
            'summary': article['summary'],
            'tags': list(dict.fromkeys((article.get('tags') or []) + categories))[:10],
        })
        if len(items) >= limit:
            break
    return items


def fetch_source_items(source_code: str, limit: int = 5) -> list[dict]:
    source = SOURCES[source_code]
    if source.kind == 'rss':
        return _fetch_rss_source(source, limit)
    if source.kind == 'html':
        return _fetch_html_source(source, limit)
    raise ValueError(f'Unknown source kind: {source.kind}')
