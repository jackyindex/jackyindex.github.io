"""HTML to plain text, and keyword matching. Pure functions."""

from __future__ import annotations

import io
import re
import unicodedata

from bs4 import BeautifulSoup
from pypdf import PdfReader

DROP = ["script", "style", "noscript", "nav", "header", "footer", "aside", "form", "svg", "iframe"]
_QUOTES = str.maketrans({"‘": "'", "’": "'", "“": '"', "”": '"', " ": " "})


def normalize(s: str) -> str:
    s = unicodedata.normalize("NFKC", s).translate(_QUOTES)
    return re.sub(r"\s+", " ", s).strip()


def mentions(text: str, keywords: list[str]) -> bool:
    t = normalize(text).casefold()
    return any(normalize(k).casefold() in t for k in keywords)


def document_to_text(body: bytes) -> tuple[str, str]:
    """Return (title, text) for an HTML page, a PDF or a stored Bluesky post."""
    if body.lstrip()[:5] == b"%PDF-":
        return pdf_to_text(body)
    if body.lstrip()[:1] == b"{":
        from . import social  # only stored posts need it

        p = social.parse(body)
        if p:
            return f"{p['name']} (@{p['handle']}), {p['date']}", p["text"]
    return html_to_text(body)


def pdf_to_text(pdf: bytes) -> tuple[str, str]:
    reader = PdfReader(io.BytesIO(pdf))
    title = normalize(str((reader.metadata or {}).get("/Title") or ""))
    lines = [normalize(x) for page in reader.pages for x in (page.extract_text() or "").split("\n")]
    return title, "\n".join(x for x in lines if x)


def html_to_text(html: bytes) -> tuple[str, str]:
    """Return (title, main text): the <article>, or the whole page body when the story is in several.

    A live blog puts each update in its own <article>, so taking the first one would drop the rest.
    """
    soup = BeautifulSoup(html, "html.parser")
    title = normalize(soup.title.get_text()) if soup.title else ""
    for tag in soup(DROP):
        tag.decompose()
    articles = soup.find_all("article")
    main = articles[0] if len(articles) == 1 else soup.find("main") or soup.body or soup
    lines = [normalize(x) for x in main.get_text("\n").split("\n")]
    return title, "\n".join(x for x in lines if x)


def contains_verbatim(haystack: str, needle: str) -> bool:
    return normalize(needle).casefold() in normalize(haystack).casefold()
