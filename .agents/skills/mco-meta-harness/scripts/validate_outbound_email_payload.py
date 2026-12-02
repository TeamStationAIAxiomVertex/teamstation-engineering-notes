#!/usr/bin/env python3
"""Fail-closed checks for a formatted outbound email MIME payload."""

from __future__ import annotations

import argparse
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

from apply_lonnie_business_signature import SUPPORTED_ROOT_TYPES, outbound_body_parts, signature_state


MARKDOWN_PATTERNS = (
    re.compile(r"(?m)^#{1,6}\s+"),
    re.compile(r"\*\*[^*\n]+\*\*"),
    re.compile(r"(?m)^\s*\|.+\|\s*$"),
    re.compile(r"\[[^\]\n]+\]\(https?://[^)\n]+\)"),
)


class _BalancedHTMLParser(HTMLParser):
    VOID_TAGS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}

    def __init__(self) -> None:
        super().__init__()
        self.stack: list[str] = []
        self.invalid = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        normalized = tag.lower()
        if normalized not in self.VOID_TAGS:
            self.stack.append(normalized)

    def handle_endtag(self, tag: str) -> None:
        normalized = tag.lower()
        if normalized in self.VOID_TAGS:
            return
        if not self.stack or self.stack[-1] != normalized:
            self.invalid = True
            return
        self.stack.pop()


def _balanced_html(content: str) -> bool:
    if re.search(r"<\s*(?:script|style|link)\b", content, re.IGNORECASE):
        return False
    remaining = content
    while "<!--" in remaining:
        start = remaining.find("<!--")
        end = remaining.find("-->", start + 4)
        if end == -1:
            return False
        remaining = remaining[:start] + remaining[end + 3 :]
    if "-->" in remaining or "<!" in remaining or "<?" in remaining:
        return False
    if remaining.rfind("<") > remaining.rfind(">"):
        return False
    parser = _BalancedHTMLParser()
    try:
        parser.feed(content)
        parser.close()
    except Exception:
        return False
    return not parser.invalid and not parser.stack


def validate(payload: dict[str, Any]) -> dict[str, Any]:
    (
        root_type,
        alternative_count,
        body_path_valid,
        plain,
        html,
        orphan_text_count,
        attached_body_part_count,
    ) = outbound_body_parts(payload)
    leaks: list[str] = []
    for index, node in enumerate(plain):
        content = str((node.get("body") or {}).get("content") or "")
        for pattern in MARKDOWN_PATTERNS:
            if pattern.search(content):
                leaks.append(f"text/plain[{index}] matched {pattern.pattern}")
    html_without_markup = [
        index
        for index, node in enumerate(html)
        if not re.search(r"<(?:p|h[1-6]|strong|ul|ol|li|a|br)\b", str((node.get("body") or {}).get("content") or ""), re.I)
    ]
    malformed_html = [
        index
        for index, node in enumerate(html)
        if not _balanced_html(str((node.get("body") or {}).get("content") or ""))
    ]
    plain_signature_states = [
        signature_state(str((node.get("body") or {}).get("content") or ""), "text/plain")
        for node in plain
    ]
    html_signature_states = [
        signature_state(str((node.get("body") or {}).get("content") or ""), "text/html")
        for node in html
    ]
    plain_signature_count = sum(1 for signed, _ in plain_signature_states if signed)
    html_signature_count = sum(1 for signed, _ in html_signature_states if signed)
    plain_lonnie_close_count = sum(1 for _, closes in plain_signature_states if closes)
    html_lonnie_close_count = sum(1 for _, closes in html_signature_states if closes)
    signature_pass = (
        bool(plain)
        and bool(html)
        and plain_signature_count == len(plain)
        and html_signature_count == len(html)
        and plain_lonnie_close_count == len(plain)
        and html_lonnie_close_count == len(html)
    )
    failures: list[str] = []
    if root_type not in SUPPORTED_ROOT_TYPES:
        failures.append("root mime_type must support one multipart/alternative body")
    if alternative_count != 1:
        failures.append("exactly one multipart/alternative body is required")
    if not body_path_valid:
        failures.append("multipart/alternative body must be the root or a direct body child")
    if orphan_text_count:
        failures.append("unsigned text body exists outside the primary multipart/alternative body")
    if attached_body_part_count:
        failures.append("primary text/plain and text/html body parts cannot be attachments")
    if not plain:
        failures.append("readable text/plain fallback is required")
    if not html:
        failures.append("rendered text/html part is required")
    if leaks:
        failures.append("raw Markdown formatting leaked into text/plain")
    if html_without_markup:
        failures.append("text/html part lacks supported HTML structure")
    if malformed_html:
        failures.append("text/html part contains unbalanced or malformed markup")
    if plain_signature_count != len(plain):
        failures.append("canonical business signature is required at the end of every text/plain part")
    if html_signature_count != len(html):
        failures.append("canonical business signature is required at the end of every text/html part")
    if plain_lonnie_close_count != len(plain):
        failures.append("every text/plain authored body must close with exactly Lonnie before the signature")
    if html_lonnie_close_count != len(html):
        failures.append("every text/html authored body must close with exactly Lonnie before the signature")
    return {
        "status": "pass" if not failures else "fail",
        "root_mime_type": root_type,
        "body_alternative_count": alternative_count,
        "body_path_valid": body_path_valid,
        "orphan_text_body_count": orphan_text_count,
        "attached_primary_body_part_count": attached_body_part_count,
        "plain_part_count": len(plain),
        "html_part_count": len(html),
        "raw_markdown_leak_count": len(leaks),
        "raw_markdown_leaks": leaks,
        "malformed_html_count": len(malformed_html),
        "plain_signature_count": plain_signature_count,
        "html_signature_count": html_signature_count,
        "plain_lonnie_close_count": plain_lonnie_close_count,
        "html_lonnie_close_count": html_lonnie_close_count,
        "signature_status": "pass" if signature_pass else "fail",
        "failures": failures,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("payload", type=Path)
    args = parser.parse_args()
    data = json.loads(args.payload.read_text(encoding="utf-8"))
    result = validate(data)
    print(json.dumps(result, indent=2, sort_keys=True))
    raise SystemExit(0 if result["status"] == "pass" else 1)


if __name__ == "__main__":
    main()
