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


def allowed(url: str, policy: dict, groups: tuple[str, ...] = ("official", "news", "regional")) -> bool:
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
# Other platforms where an official's own account counts, and where the account name sits in the path.
SOCIAL_HOSTS = {
    "bsky.app": 1,  # /profile/<handle>/post/...
    "facebook.com": 0,
    "instagram.com": 0,
    "threads.net": 0,
    "threads.com": 0,
    "youtube.com": 0,
}


def handles(official: dict) -> list[str]:
    """Every account of an official: X handles as they are, others as "host/handle"."""
    own = [official.get("x"), *(official.get("x_also") or []), *(official.get("accounts") or [])]
    return [h for h in own if h]


def account(url: str) -> str | None:
    """The account a post belongs to, in the form `handles` uses; None when the URL is not on a platform."""
    h = host(url)
    parts = [p for p in urlsplit(url).path.split("/") if p]
    if h in X_HOSTS:
        return parts[0] if parts else ""
    if h in SOCIAL_HOSTS:
        at = SOCIAL_HOSTS[h]
        return f"{h}/{parts[at]}" if len(parts) > at else f"{h}/"
    return None


def own_account(url: str, accounts: list[str]) -> bool:
    """A post counts only from one of the official's own accounts. A URL that is not a post: True."""
    a = account(url)
    return a is None or a.casefold() in {x.casefold() for x in accounts}
