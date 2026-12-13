"""Source policy: which hosts count as evidence. Same rule the methodology states."""

from __future__ import annotations

from urllib.parse import urlsplit


def host(url: str) -> str | None:
    try:
        parts = urlsplit(url)
    except ValueError:
        return None
    if parts.scheme not in ("http", "https") or not parts.hostname:
        return None
    h = parts.hostname.lower()
    return h[4:] if h.startswith("www.") else h


def matches(h: str, entry: str) -> bool:
    if entry.startswith("."):
        return h.endswith(entry)
    return h == entry or h.endswith("." + entry)


def allowed(url: str, policy: dict, groups: tuple[str, ...] = ("official", "news")) -> bool:
    h = host(url)
    if not h:
        return False
    return any(matches(h, e) for g in groups for e in policy.get(g, []))


OPINION_SEGMENTS = {
    "opinion",
    "opinions",
    "op-ed",
    "oped",
    "editorial",
    "editorials",
    "commentary",
    "columnists",
}


def is_opinion(url: str) -> bool:
    """Opinion and editorial sections are not evidence of what an official did."""
    path = urlsplit(url).path.lower().split("/")
    return any(seg in OPINION_SEGMENTS for seg in path)


X_HOSTS = {"x.com", "twitter.com", "mobile.twitter.com"}


def handles(official: dict) -> list[str]:
    """Every X account of an official: the main one and any others on record."""
    return [h for h in [official.get("x"), *(official.get("x_also") or [])] if h]


def own_account(url: str, accounts: list[str]) -> bool:
    """An X post counts only from one of the official's own accounts. Other URLs are not X posts: True."""
    if host(url) not in X_HOSTS:
        return True
    parts = [p for p in urlsplit(url).path.split("/") if p]
    return bool(parts) and parts[0].casefold() in {a.casefold() for a in accounts}
