"""Public posts: read one Bluesky post through its public API, and date an X post from its address.

Bluesky's API allows automated reading; its JSON is stored as evidence like any page. X does not: x.com needs
a sign-in and the robots.txt of its embed endpoint disallows /oembed. So the pipeline never fetches an X post.
It is read in a browser, and what was read is stored as a transcript, marked as one and as read by whom.
"""

from __future__ import annotations

import json
from datetime import UTC, datetime
from urllib.parse import quote, urlsplit
from zoneinfo import ZoneInfo

from . import policy

X_EPOCH_MS = 1288834974657  # X post ids carry their creation time, in milliseconds after this
NY = ZoneInfo("America/New_York")
TRANSCRIPT = "x-post-transcript"


def _parts(url: str) -> list[str]:
    return [p for p in urlsplit(url).path.split("/") if p]


def api_url(url: str) -> str | None:
    """The public endpoint for one post, or None when the URL is not a post."""
    h, p = policy.host(url), _parts(url)
    if h == "bsky.app" and len(p) >= 4 and p[0] == "profile" and p[2] == "post":
        return (
            "https://public.api.bsky.app/xrpc/app.bsky.feed.getPostThread?depth=0&parentHeight=0&uri="
            + quote(f"at://{p[1]}/app.bsky.feed.post/{p[3]}", safe="")
        )
    return None


def fetch(fetcher, url: str, keep: bool = False) -> dict:
    """Fetch any URL; posts go through their public endpoint but are recorded under their own address."""
    api = api_url(url)
    if not api:
        return fetcher.get(url, keep=keep)
    e = fetcher.get(api, keep=keep)
    return e | {"url": url, "final_url": url, "via": api}


def x_date(url: str) -> str | None:
    """The New York day an X post was made, worked out from its id without fetching anything."""
    p = _parts(url)
    if policy.host(url) not in policy.X_HOSTS or len(p) < 3 or p[1] != "status" or not p[2].isdigit():
        return None
    when = datetime.fromtimestamp(((int(p[2]) >> 22) + X_EPOCH_MS) / 1000, UTC)
    return when.astimezone(NY).date().isoformat()


def parse(body: bytes) -> dict | None:
    """{name, handle, date, text} of a stored post, or None when the JSON is not a post.

    The date is the day in New York, like every other date in the index.
    """
    try:
        d = json.loads(body)
    except ValueError:
        return None
    if not isinstance(d, dict):
        return None
    post = (d.get("thread") or {}).get("post")
    if post:
        when = datetime.fromisoformat(post["record"]["createdAt"].replace("Z", "+00:00"))
        return {
            "name": post["author"].get("displayName") or post["author"]["handle"],
            "handle": post["author"]["handle"],
            "date": when.astimezone(NY).date().isoformat(),
            "text": post["record"]["text"].strip(),
        }
    if d.get("type") == TRANSCRIPT:
        return {k: d[k] for k in ("name", "handle", "date", "text")}
    return None


def transcript(post: dict, read_by: str, read_on: str) -> bytes:
    """An X post as read in a browser: not a fetched copy, so it says who read it and when."""
    url, handle = post["url"], (post.get("handle") or "").lstrip("@")
    day = x_date(url)
    if not day:
        raise ValueError(f"not an X post: {url}")
    if not post.get("ok") or not (post.get("text") or "").strip():
        raise ValueError(f"the post was not read: {url}")
    if handle.casefold() != (policy.account(url) or "").casefold():
        raise ValueError(f"read @{handle}, but the address names another account: {url}")
    d = {
        "type": TRANSCRIPT,
        "url": url,
        "name": post["name"],
        "handle": handle,
        "date": day,
        "text": post["text"].strip(),
        "read_by": read_by,
        "read_on": read_on,
    }
    extra = {k: post[k] for k in ("shown_date", "kind", "quoted", "media", "label", "problem") if post.get(k)}
    return json.dumps(d | extra, ensure_ascii=False, indent=1, sort_keys=True).encode()
