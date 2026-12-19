"""Paths and canonical JSON I/O. Canonical output keeps reruns byte-identical."""

from __future__ import annotations

import gzip
import hashlib
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
CASE = DATA / "jacky-liang.json"
TIMELINE = DATA / "timeline.json"
WATCH = DATA / "watch.json"
INQUIRIES = DATA / "inquiries.json"
SCORES = DATA / "scores.json"
RAW = DATA / "raw"
RUNS = DATA / "runs"
SAVED = DATA / "sources" / "manifest.json"  # pages and posts saved by hand
CANDIDATES = DATA / "candidates"
LLM_CACHE = DATA / "llm-cache"
AUDITS = DATA / "audits"

NY = ZoneInfo("America/New_York")


def today_ny() -> str:
    return datetime.now(NY).date().isoformat()


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def dumps(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, indent=1, sort_keys=False) + "\n"


def save(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(dumps(obj), encoding="utf-8")


def sha256(data: bytes | str) -> str:
    if isinstance(data, str):
        data = data.encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def put_raw(body: bytes) -> str:
    """Store fetched bytes by content hash; identical pages are stored once."""
    digest = sha256(body)
    path = RAW / digest[:2] / f"{digest}.gz"
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(gzip.compress(body, mtime=0))
    return digest


class MissingEvidence(FileNotFoundError):
    pass


def get_raw(digest: str) -> bytes:
    path = RAW / digest[:2] / f"{digest}.gz"
    if not path.exists():
        raise MissingEvidence(
            f"no stored copy of source page {digest}. Copies are kept in the private evidence repository, "
            f"not the public one: clone it into {RAW.relative_to(ROOT)} (see README, 'Evidence copies')."
        )
    body = gzip.decompress(path.read_bytes())
    if sha256(body) != digest:
        raise ValueError(
            f"stored copy {digest} does not match its fingerprint; the evidence store is damaged"
        )
    return body
