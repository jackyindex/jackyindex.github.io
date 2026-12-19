"""Collect: fetch official press indexes and outlet feeds, follow links that mention the case.

Writes data/runs/<date>/manifest.json. Bodies go to data/raw/ by content hash, a checkout of the private
evidence repository (never the public one), so any past run can be re-extracted offline
from exactly the bytes it saw.
Fetch failures are recorded in the manifest, never fatal.
"""

from __future__ import annotations

import time
import xml.etree.ElementTree as ET
from datetime import UTC, datetime
from urllib import robotparser
from urllib.parse import urljoin, urlsplit

import httpx
from bs4 import BeautifulSoup

from . import policy, store
from .text import mentions

MAX_FOLLOW_PER_SOURCE = 10


class Fetcher:
    def __init__(self, user_agent: str, delay: float):
        self.ua = user_agent
        self.delay = delay
        self.client = httpx.Client(headers={"User-Agent": user_agent}, follow_redirects=True, timeout=30.0)
        self.robots: dict[str, robotparser.RobotFileParser | None] = {}
        self.last = 0.0

    def _robots_ok(self, url: str) -> bool:
        p = urlsplit(url)
        origin = f"{p.scheme}://{p.netloc}"
        if origin not in self.robots:
            rp = robotparser.RobotFileParser()
            try:
                r = self.client.get(origin + "/robots.txt")
                rp.parse(r.text.splitlines() if r.status_code == 200 else [])
                self.robots[origin] = rp
            except httpx.HTTPError:
                self.robots[origin] = None  # unreachable robots.txt: treat as no rules
        rp = self.robots[origin]
        return rp is None or rp.can_fetch(self.ua, url)

    def get(self, url: str, keep: bool = False) -> dict:
        """Fetch a URL. keep=True stores the body (evidence); otherwise only its hash is recorded."""
        entry: dict = {"url": url, "fetched_at": datetime.now(UTC).isoformat(timespec="seconds")}
        if not self._robots_ok(url):
            return entry | {"status": "robots-disallowed"}
        wait = self.delay - (time.monotonic() - self.last)
        if wait > 0:
            time.sleep(wait)
        try:
            r = self.client.get(url)
        except httpx.HTTPError as e:
            return entry | {"status": "error", "error": f"{type(e).__name__}: {e}"}
        finally:
            self.last = time.monotonic()
        entry |= {
            "status": r.status_code,
            "final_url": str(r.url),
            "content_type": r.headers.get("content-type", "").split(";")[0],
        }
        if r.status_code == 200:
            entry["sha256"] = store.put_raw(r.content) if keep else store.sha256(r.content)
            entry["stored"] = keep
            entry["_body"] = r.content
        return entry


def same_site(a: str, b: str) -> bool:
    ha, hb = policy.host(a) or "", policy.host(b) or ""
    return ha == hb or ha.endswith("." + hb) or hb.endswith("." + ha)


def matching_links(html: bytes, base: str, keywords: list[str]) -> list[str]:
    soup = BeautifulSoup(html, "html.parser")
    out: list[str] = []
    for a in soup.find_all("a", href=True):
        href = urljoin(base, a["href"]).split("#")[0]
        label = " ".join(a.get_text(" ").split()) + " " + href.replace("-", " ")
        if same_site(href, base) and mentions(label, keywords) and href not in out:
            out.append(href)
    return out


def feed_items(xml: bytes) -> list[dict]:
    """RSS 2.0 and Atom items as {title, link, summary, published}."""
    root = ET.fromstring(xml)
    items = []
    for it in root.iter():
        tag = it.tag.rsplit("}", 1)[-1]
        if tag not in ("item", "entry"):
            continue
        f = {c.tag.rsplit("}", 1)[-1]: c for c in it if not c.tag.endswith("link")}
        href = _item_link(it)
        items.append(
            {
                "title": _text(f, "title"),
                "link": href,
                "summary": _text(f, "description") or _text(f, "summary"),
                "published": _text(f, "pubDate") or _text(f, "published") or _text(f, "updated"),
            }
        )
    return items


def _item_link(item: ET.Element) -> str:
    """The article URL: RSS <link> text, or the Atom link with rel="alternate" (the default rel)."""
    for c in item:
        if c.tag.rsplit("}", 1)[-1] != "link":
            continue
        if c.get("href") is None:
            return (c.text or "").strip()
        if c.get("rel", "alternate") == "alternate":
            return c.get("href", "").strip()
    return ""


def _text(fields: dict, key: str) -> str:
    el = fields.get(key)
    return (el.text or "").strip() if el is not None else ""


def run(date: str) -> dict:
    case, watch = store.load(store.CASE), store.load(store.WATCH)
    keywords = case["incident"]["keywords"]
    pol = case["source_policy"]
    f = Fetcher(watch["user_agent"], watch["request_delay_seconds"])
    entries: list[dict] = []

    def add(e: dict, **meta) -> dict:
        body = e.pop("_body", None)
        entries.append(e | meta)
        return {"body": body, **e}

    seen: set[str] = set()
    for official, urls in watch["press"].items():
        for url in urls:
            idx = add(f.get(url, keep=True), kind="press-index", official=official)
            if not idx["body"]:
                continue
            for link in matching_links(idx["body"], idx["final_url"], keywords)[:MAX_FOLLOW_PER_SOURCE]:
                if link not in seen:
                    seen.add(link)
                    add(f.get(link, keep=True), kind="press-item", official=official, found_on=url)

    for feed in watch["feeds"]:
        fe = add(f.get(feed["url"], keep=True), kind="feed", outlet=feed["name"], lean=feed["lean"])
        if not fe["body"]:
            continue
        try:
            items = feed_items(fe["body"])
        except ET.ParseError as e:
            entries[-1]["parse_error"] = str(e)
            continue
        hits = [i for i in items if mentions(f"{i['title']} {i['summary']}", keywords)]
        for item in hits[:MAX_FOLLOW_PER_SOURCE]:
            link = item["link"]
            if not link or link in seen:
                continue
            seen.add(link)
            meta = {
                "kind": "article",
                "outlet": feed["name"],
                "lean": feed["lean"],
                "found_on": feed["url"],
                "feed_item": item,
            }
            if not policy.allowed(link, pol):
                entries.append({"url": link, "status": "outside-source-policy"} | meta)
                continue
            if policy.is_opinion(link):
                entries.append({"url": link, "status": "opinion-section"} | meta)
                continue
            add(f.get(link, keep=True), **meta)

    manifest = {
        "date": date,
        "keywords": keywords,
        "entries": sorted(entries, key=lambda e: (e["kind"], e["url"])),
    }
    store.save(store.RUNS / date / "manifest.json", manifest)
    return manifest
