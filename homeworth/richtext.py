"""Structured inline copy for HomeWorth SEO pages.

A rich-text value is either a plain string or a list of segments. Each segment
is a string or ``{"text": "...", "href": "/internal-path"}``. Rendering always
escapes text, allows only same-site paths, never links a page to itself, and
emits at most one in-body link per target URL.
"""
from __future__ import annotations

import html
import re
from typing import Any

INTERNAL_HREF = re.compile(r"^/[a-z0-9\-/]*$")

RichSegment = str | dict[str, str]
RichText = str | list[RichSegment]


def a(text: str, href: str) -> dict[str, str]:
    return {"text": text, "href": href}


def esc(value: Any) -> str:
    return html.escape("" if value is None else str(value), quote=True)


def plain_text(value: RichText | None) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    parts: list[str] = []
    for segment in value:
        if isinstance(segment, str):
            parts.append(segment)
        elif isinstance(segment, dict):
            parts.append(str(segment.get("text") or ""))
        else:
            raise TypeError(f"Unsupported rich-text segment: {segment!r}")
    return "".join(parts)


def is_internal_href(href: str) -> bool:
    return bool(INTERNAL_HREF.fullmatch(href or ""))


class LinkBudget:
    """Tracks in-body destinations already used on the current page."""

    def __init__(self, current_path: str):
        self.current_path = current_path
        self.used: set[str] = set()

    def render(self, value: RichText | None) -> str:
        if value is None:
            return ""
        if isinstance(value, str):
            return esc(value)
        chunks: list[str] = []
        for segment in value:
            if isinstance(segment, str):
                chunks.append(esc(segment))
                continue
            if not isinstance(segment, dict):
                raise TypeError(f"Unsupported rich-text segment: {segment!r}")
            text = str(segment.get("text") or "")
            href = str(segment.get("href") or "")
            if (
                text
                and is_internal_href(href)
                and href != self.current_path
                and href not in self.used
            ):
                self.used.add(href)
                chunks.append(
                    f'<a class="geo-inline-link" href="{esc(href)}">{esc(text)}</a>'
                )
            else:
                chunks.append(esc(text))
        return "".join(chunks)
