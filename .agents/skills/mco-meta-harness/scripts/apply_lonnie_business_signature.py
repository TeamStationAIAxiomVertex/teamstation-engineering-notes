#!/usr/bin/env python3
"""Append Lonnie's canonical business signature to an outbound MIME payload."""

from __future__ import annotations

import argparse
import copy
import html
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from typing import Any


ASSET_DIR = Path(__file__).with_name("email_assets")
PLAIN_SIGNATURE = (ASSET_DIR / "lonnie_business_signature.txt").read_text(encoding="utf-8").strip()
HTML_SIGNATURE = (ASSET_DIR / "lonnie_business_signature.html").read_text(encoding="utf-8").strip()
FORBIDDEN_SIGNOFF = re.compile(
    r"^(?:appreciate\s+(?:ya|you)|thanks(?:\s+man)?|thank\s+you|best|all\s+the\s+best|best\s+regards|regards|kind\s+regards|warm\s+regards|sincerely|yours(?:\s+(?:truly|sincerely))?|warmly|respectfully|with\s+appreciation|cordially|cheers|talk\s+soon|take\s+care)[,!]?$",
    re.IGNORECASE,
)
SUPPORTED_ROOT_TYPES = {"multipart/alternative", "multipart/mixed", "multipart/related"}


class _VisibleTextParser(HTMLParser):
    VOID_TAGS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}
    HIDDEN_TAGS = {"head", "script", "style", "template"}

    def __init__(self) -> None:
        super().__init__()
        self.chunks: list[str] = []
        self.hidden_stack: list[bool] = []

    def handle_data(self, data: str) -> None:
        if not any(self.hidden_stack):
            self.chunks.append(data)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        normalized = tag.lower()
        attributes = {str(name).lower(): str(value or "") for name, value in attrs}
        raw_style = attributes.get("style", "").lower()
        style_has_comment = "/*" in raw_style or "*/" in raw_style
        style = re.sub(r"\s+", "", raw_style)
        hidden = (
            normalized in self.HIDDEN_TAGS
            or "hidden" in attributes
            or attributes.get("aria-hidden", "").lower() == "true"
            or style_has_comment
            or "display:none" in style
            or "visibility:hidden" in style
        )
        parent_hidden = any(self.hidden_stack)
        if normalized == "br" and not parent_hidden:
            self.chunks.append("\n")
        if normalized not in self.VOID_TAGS:
            self.hidden_stack.append(parent_hidden or hidden)

    def handle_endtag(self, tag: str) -> None:
        normalized = tag.lower()
        if normalized in self.VOID_TAGS:
            return
        ended_hidden = self.hidden_stack.pop() if self.hidden_stack else False
        if not ended_hidden and not any(self.hidden_stack) and normalized in {"p", "div", "li", "h1", "h2", "h3", "h4", "h5", "h6"}:
            self.chunks.append("\n")


def _visible_html_lines(fragment: str) -> list[str]:
    parser = _VisibleTextParser()
    parser.feed(fragment)
    visible = html.unescape("".join(parser.chunks))
    return [re.sub(r"\s+", " ", line).strip() for line in visible.splitlines() if line.strip()]


def _is_lonnie_only_close(lines: list[str]) -> bool:
    if not lines or lines[-1] != "Lonnie":
        return False
    return len(lines) == 1 or not FORBIDDEN_SIGNOFF.fullmatch(lines[-2])


def body_closes_with_lonnie(content: str, mime_type: str) -> bool:
    if mime_type == "text/plain":
        lines = [line.strip() for line in content.rstrip().splitlines() if line.strip()]
        return _is_lonnie_only_close(lines)
    if mime_type == "text/html":
        return _is_lonnie_only_close(_visible_html_lines(content))
    return False


def signature_state(content: str, mime_type: str) -> tuple[bool, bool]:
    signature = PLAIN_SIGNATURE if mime_type == "text/plain" else HTML_SIGNATURE
    stripped = content.rstrip()
    if stripped.count(signature) != 1 or not stripped.endswith(signature):
        return False, False
    authored = stripped[: -len(signature)].rstrip()
    return True, body_closes_with_lonnie(authored, mime_type)


def _append_signature(content: str, mime_type: str) -> str:
    signature = PLAIN_SIGNATURE if mime_type == "text/plain" else HTML_SIGNATURE
    separator = "\n\n" if mime_type == "text/plain" else "<br><br>\n"
    signed, closes = signature_state(content, mime_type)
    if signed:
        if not closes:
            raise ValueError(f"{mime_type} authored body must close with exactly Lonnie")
        return content
    if signature in content:
        raise ValueError(f"{mime_type} contains an out-of-position or quoted business signature")
    if not body_closes_with_lonnie(content, mime_type):
        raise ValueError(f"{mime_type} authored body must close with exactly Lonnie")
    return content.rstrip() + separator + signature


def _parts(node: dict[str, Any]) -> list[dict[str, Any]]:
    found = [node]
    for child in node.get("parts") or []:
        if isinstance(child, dict):
            found.extend(_parts(child))
    return found


def _is_attachment(node: dict[str, Any]) -> bool:
    disposition = str(node.get("content_disposition") or node.get("contentDisposition") or "")
    headers = node.get("headers") or []
    if isinstance(headers, dict):
        disposition = disposition or str(headers.get("Content-Disposition") or headers.get("content-disposition") or "")
    elif isinstance(headers, list):
        for header in headers:
            if isinstance(header, dict) and str(header.get("name") or "").lower() == "content-disposition":
                disposition = disposition or str(header.get("value") or "")
    return disposition.strip().lower().startswith("attachment")


def outbound_body_parts(
    payload: dict[str, Any],
) -> tuple[str, int, bool, list[dict[str, Any]], list[dict[str, Any]], int, int]:
    root_type = str(payload.get("mime_type", "")).lower()
    all_nodes = _parts(payload)
    alternatives = [
        node for node in all_nodes if str(node.get("mime_type", "")).lower() == "multipart/alternative"
    ]
    if root_type == "multipart/alternative":
        primary = payload if len(alternatives) == 1 else None
    elif root_type in {"multipart/mixed", "multipart/related"}:
        direct_alternatives = [
            node
            for node in payload.get("parts") or []
            if isinstance(node, dict) and str(node.get("mime_type", "")).lower() == "multipart/alternative"
        ]
        primary = direct_alternatives[0] if len(direct_alternatives) == 1 and len(alternatives) == 1 else None
    else:
        primary = None
    body_path_valid = primary is not None and not _is_attachment(primary)
    body_nodes = _parts(primary) if primary else []
    plain = [node for node in body_nodes if str(node.get("mime_type", "")).lower() == "text/plain"]
    html_nodes = [node for node in body_nodes if str(node.get("mime_type", "")).lower() == "text/html"]
    attached_body_parts = sum(1 for node in plain + html_nodes if _is_attachment(node))
    body_node_ids = {id(node) for node in body_nodes}
    orphan_text = [
        node
        for node in all_nodes
        if str(node.get("mime_type", "")).lower() in {"text/plain", "text/html"}
        and id(node) not in body_node_ids
        and not _is_attachment(node)
    ]
    return root_type, len(alternatives), body_path_valid, plain, html_nodes, len(orphan_text), attached_body_parts


def apply_signature(payload: dict[str, Any]) -> dict[str, Any]:
    signed_payload = copy.deepcopy(payload)
    (
        root_type,
        alternative_count,
        body_path_valid,
        plain,
        html_nodes,
        orphan_text_count,
        attached_body_part_count,
    ) = outbound_body_parts(signed_payload)
    if root_type not in SUPPORTED_ROOT_TYPES:
        raise ValueError("root MIME type must support one multipart/alternative body")
    if alternative_count != 1:
        raise ValueError("exactly one multipart/alternative body is required before signing")
    if not body_path_valid:
        raise ValueError("multipart/alternative body must be the root or a direct body child")
    if orphan_text_count:
        raise ValueError("unsigned text body exists outside the primary multipart/alternative body")
    if attached_body_part_count:
        raise ValueError("primary text/plain and text/html body parts cannot be attachments")
    if not plain or not html_nodes:
        raise ValueError("both text/plain and text/html MIME parts are required before signing")
    for node in plain + html_nodes:
        mime_type = str(node.get("mime_type", "")).lower()
        body = node.setdefault("body", {})
        body["content"] = _append_signature(str(body.get("content") or ""), mime_type)
    return signed_payload


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("payload", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    payload = json.loads(args.payload.read_text(encoding="utf-8"))
    rendered = json.dumps(apply_signature(payload), ensure_ascii=False, indent=2) + "\n"
    if args.output:
        with args.output.open("x", encoding="utf-8") as output_file:
            output_file.write(rendered)
        print(json.dumps({"status": "signed", "output": str(args.output)}))
        return
    print(rendered, end="")


if __name__ == "__main__":
    main()
