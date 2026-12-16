import hashlib
from collections.abc import Sequence
from typing import Any


def _sha256(text: str) -> str:
    """Helper to ensure consistent encoding."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def get_content_hash(url: str) -> str:
    """
    Cross-feed deduplication hash based on Article URL.
    """
    if not url:
        return ""
    return _sha256(url.strip().lower())


def get_guid_hash(guid: str, fallback_link: str | None = None) -> str:
    """
    Single-feed deduplication hash.
    Prefer RSS <guid>, fallback to <link>.
    """
    value = guid.strip() if guid else ""

    if not value:
        if not fallback_link:
            raise ValueError("Cannot generate hash: both guid and link are empty")
        value = fallback_link.strip()

    return _sha256(value)


def hash_headline_pairs(pairs: Sequence[tuple[str, str]]) -> str:
    """Fingerprint a list of (title, link) pairs.

    Shared by the parsed and pre-parse paths so both produce the identical digest for the
    same feed content.
    """
    if not pairs:
        return ""

    return _sha256("||".join(f"{title}|{link}" for title, link in pairs))


def calculate_feed_content_hash(entries: list[Any]) -> str:
    """
    Fingerprint of the feed's current state.
    Hashes the Title+Link of the top 10 entries.
    Used to detect if a feed has updated without parsing the whole thing.
    """
    pairs = [(getattr(entry, "title", "") or "", getattr(entry, "link", "") or "") for entry in entries[:10]]
    return hash_headline_pairs(pairs)
