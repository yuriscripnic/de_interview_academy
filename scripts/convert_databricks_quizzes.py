#!/usr/bin/env python3
"""Convert scraped Databricks certification MCQs into DE Academy quiz banks.

Raw JSON stays in ../study_DE_interviews/scrap_data/. Output YAML is committed
under content/quizzes/ and attributed as community-recalled, unofficial content.
"""

from __future__ import annotations

import json
import re
import sys
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path
from typing import Any
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRAP_DIR = REPO_ROOT.parent / "study_DE_interviews" / "scrap_data"
QUIZ_DIR = REPO_ROOT / "content" / "de" / "quizzes"

ATTRIBUTION = (
    "Community-recalled Databricks certification practice question; "
    "not official Databricks content."
)
SOURCE_NAME = "databricks-certification-practice"
PROMO_PREFIX = "study materials from our"

DROP_TAGS = {"script", "style"}
VOID_TAGS = {"br", "img", "hr", "meta", "link", "input", "col", "source", "area"}
BLOCK_TAGS = {
    "p", "ul", "ol", "pre", "h1", "h2", "h3", "h4", "table",
    "blockquote", "div", "section",
}
URL_RE = re.compile(r"https?://[^\s)\]>\"']+")


@dataclass
class Node:
    tag: str
    attrs: dict[str, str] = field(default_factory=dict)
    children: list[Node | str] = field(default_factory=list)


class _TreeBuilder(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.root = Node("root")
        self.stack: list[Node] = [self.root]

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        node = Node(tag, {key.lower(): (value or "") for key, value in attrs})
        self.stack[-1].children.append(node)
        if tag not in VOID_TAGS:
            self.stack.append(node)

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        node = Node(tag, {key.lower(): (value or "") for key, value in attrs})
        self.stack[-1].children.append(node)

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        for index in range(len(self.stack) - 1, 0, -1):
            if self.stack[index].tag == tag:
                del self.stack[index:]
                break

    def handle_data(self, data: str) -> None:
        if data:
            self.stack[-1].children.append(data)


def clean_url(url: str) -> str:
    """Strip the ``referralCode`` query parameter from a URL."""
    try:
        parts = urlsplit(url)
    except ValueError:
        return url
    if not parts.query:
        return url
    query = [
        (key, value)
        for key, value in parse_qsl(parts.query, keep_blank_values=True)
        if key.lower() != "referralcode"
    ]
    return urlunsplit(
        (parts.scheme, parts.netloc, parts.path, urlencode(query), parts.fragment)
    )


def clean_urls_in_text(text: str) -> str:
    return URL_RE.sub(lambda match: clean_url(match.group(0)), text)


def _is_udemy(url: str) -> bool:
    host = (urlsplit(url).hostname or "").lower()
    return host == "udemy.com" or host.endswith(".udemy.com")


def _plain_text(node: Node) -> str:
    parts: list[str] = []
    for child in node.children:
        if isinstance(child, str):
            parts.append(child)
        elif child.tag == "br":
            parts.append("\n")
        else:
            parts.append(_plain_text(child))
    return "".join(parts)


def _find_links(node: Node) -> list[str]:
    links: list[str] = []
    for child in node.children:
        if isinstance(child, Node):
            if child.tag == "a" and child.attrs.get("href"):
                links.append(child.attrs["href"])
            links.extend(_find_links(child))
    return links


def _text_outside_links(node: Node) -> str:
    parts: list[str] = []
    for child in node.children:
        if isinstance(child, str):
            parts.append(child)
        elif child.tag == "a":
            continue
        else:
            parts.append(_text_outside_links(child))
    return "".join(parts)


def _cleanup(node: Node) -> None:
    kept: list[Node | str] = []
    for child in node.children:
        if isinstance(child, str):
            kept.append(child)
            continue
        if child.tag in DROP_TAGS:
            continue
        if child.tag == "p" and _plain_text(child).strip().lower().startswith(
            PROMO_PREFIX
        ):
            continue
        if child.tag in ("ul", "ol"):
            links = _find_links(child)
            if links and all(_is_udemy(link) for link in links):
                continue
        if child.tag in ("p", "li"):
            links = _find_links(child)
            if (
                links
                and all(_is_udemy(link) for link in links)
                and not _text_outside_links(child).strip()
            ):
                continue
        _cleanup(child)
        kept.append(child)
    node.children = kept


def _inline_children(children: Sequence[Node | str]) -> str:
    parts: list[str] = []
    for child in children:
        if isinstance(child, str):
            parts.append(re.sub(r"\s+", " ", child))
        else:
            parts.append(_inline_node(child))
    text = "".join(parts)
    return re.sub(r"[ \t]*\n[ \t]*", "\n", text)


def _inline_node(node: Node) -> str:
    tag = node.tag
    if tag == "br":
        return "\n"
    if tag in ("strong", "b"):
        inner = _inline_children(node.children).strip()
        return f"**{inner}**" if inner else ""
    if tag in ("em", "i"):
        inner = _inline_children(node.children).strip()
        return f"*{inner}*" if inner else ""
    if tag == "code":
        return f"`{_plain_text(node)}`"
    if tag == "a":
        href = clean_url(node.attrs.get("href", ""))
        text = _inline_children(node.children).strip() or href
        return f"[{text}]({href})" if href else text
    if tag in ("ul", "ol"):
        return "\n" + _render_list(node, ordered=(tag == "ol")) + "\n"
    if tag == "img":
        return node.attrs.get("alt", "")
    if tag in ("p", "div", "section", "blockquote"):
        return _inline_children(node.children).strip()
    return _inline_children(node.children)


def _render_list(node: Node, *, ordered: bool, depth: int = 0) -> str:
    lines: list[str] = []
    index = 0
    for child in node.children:
        if not isinstance(child, Node) or child.tag != "li":
            continue
        index += 1
        marker = f"{index}. " if ordered else "- "
        inline_parts: list[Node | str] = []
        nested: list[str] = []
        for item in child.children:
            if isinstance(item, Node) and item.tag in ("ul", "ol"):
                nested.append(
                    _render_list(
                        item, ordered=(item.tag == "ol"), depth=depth + 1
                    )
                )
            else:
                inline_parts.append(item)
        text = _inline_children(inline_parts).strip().replace("\n", " ")
        indent = "  " * depth
        lines.append(f"{indent}{marker}{text}")
        lines.extend(nested)
    return "\n".join(lines)


def _table_rows(node: Node) -> list[Node]:
    rows: list[Node] = []
    for child in node.children:
        if not isinstance(child, Node):
            continue
        if child.tag == "tr":
            rows.append(child)
        elif child.tag in ("thead", "tbody", "tfoot"):
            rows.extend(_table_rows(child))
    return rows


def _render_table(node: Node) -> str:
    rows = _table_rows(node)
    rendered: list[list[str]] = []
    for row in rows:
        cells = [
            child
            for child in row.children
            if isinstance(child, Node) and child.tag in ("th", "td")
        ]
        values = [
            _inline_children(cell.children)
            .strip()
            .replace("\n", " ")
            .replace("|", "\\|")
            for cell in cells
        ]
        rendered.append(values)
    if not rendered:
        return ""
    width = max(len(row) for row in rendered)
    padded = [row + [""] * (width - len(row)) for row in rendered]
    lines = [
        "| " + " | ".join(padded[0]) + " |",
        "| " + " | ".join(["---"] * width) + " |",
    ]
    for row in padded[1:]:
        lines.append("| " + " | ".join(row) + " |")
    return "\n".join(lines)


def _render_block(node: Node) -> str:
    tag = node.tag
    if tag == "p":
        return _inline_children(node.children).strip()
    if tag in ("h1", "h2", "h3", "h4"):
        text = _inline_children(node.children).strip()
        return f"{'#' * int(tag[1])} {text}" if text else ""
    if tag == "pre":
        text = _plain_text(node).strip("\n")
        return f"```\n{text}\n```"
    if tag in ("ul", "ol"):
        return _render_list(node, ordered=(tag == "ol"))
    if tag == "table":
        return _render_table(node)
    if tag == "br":
        return "\n"
    return _render_blocks(node.children)


def _render_blocks(children: Sequence[Node | str]) -> str:
    blocks: list[str] = []
    buffer: list[Node | str] = []

    def flush() -> None:
        if buffer:
            text = _inline_children(buffer).strip()
            if text:
                blocks.append(text)
            buffer.clear()

    for child in children:
        if isinstance(child, str):
            buffer.append(child)
        elif child.tag in BLOCK_TAGS:
            flush()
            rendered = _render_block(child)
            if rendered.strip():
                blocks.append(rendered)
        else:
            buffer.append(child)
    flush()
    return "\n\n".join(blocks)


def html_to_markdown(html: str) -> str:
    if not html or not html.strip():
        return ""
    builder = _TreeBuilder()
    builder.feed(html)
    builder.close()
    _cleanup(builder.root)
    markdown = _render_blocks(builder.root.children)
    markdown = clean_urls_in_text(markdown)
    markdown = re.sub(r"\n{3,}", "\n\n", markdown)
    return markdown.strip()


def normalize_question(text: str) -> str:
    return " ".join(text.strip().lower().split())


@dataclass
class ConversionResult:
    items: list[dict[str, Any]] = field(default_factory=list)
    skipped: list[dict[str, str]] = field(default_factory=list)
    duplicates: int = 0


def convert_many(
    entries: Iterable[tuple[str, Mapping[str, Any]]], *, id_prefix: str
) -> ConversionResult:
    result = ConversionResult()
    seen_questions: set[str] = set()

    for source_stem, record in entries:
        record_id = record.get("id")
        ref = f"{source_stem}:{record_id}"
        question_plain = record.get("question_plain")
        if not isinstance(question_plain, str) or not question_plain.strip():
            result.skipped.append({"ref": ref, "reason": "missing question_plain"})
            continue
        normalized = normalize_question(question_plain)
        if normalized in seen_questions:
            result.duplicates += 1
            continue
        seen_questions.add(normalized)
        if record_id is None:
            result.skipped.append({"ref": ref, "reason": "missing id"})
            continue
        prompt = record.get("prompt") or {}
        answers = prompt.get("answers") or []
        if not isinstance(answers, list) or len(answers) < 2:
            result.skipped.append(
                {"ref": ref, "reason": f"fewer than 2 options ({len(answers)})"}
            )
            continue
        correct_raw = record.get("correct_response")
        if not isinstance(correct_raw, list) or not correct_raw:
            result.skipped.append({"ref": ref, "reason": "empty correct_response"})
            continue
        letters = [str(item).strip().lower() for item in correct_raw]
        if any(len(letter) != 1 or not ("a" <= letter <= "z") for letter in letters):
            result.skipped.append(
                {"ref": ref, "reason": f"invalid correct_response: {correct_raw}"}
            )
            continue
        indices = [ord(letter) - ord("a") for letter in letters]
        if any(index >= len(answers) for index in indices):
            result.skipped.append(
                {"ref": ref, "reason": "correct_response index out of range"}
            )
            continue
        option_texts = [html_to_markdown(str(answer or "")) for answer in answers]
        if any(not text for text in option_texts):
            result.skipped.append({"ref": ref, "reason": "empty option text"})
            continue
        prompt_md = html_to_markdown(str(prompt.get("question") or ""))
        if not prompt_md:
            prompt_md = question_plain.strip()
        links = [
            clean_urls_in_text(str(link).strip())
            for link in (prompt.get("links") or [])
            if str(link).strip()
        ]
        if links:
            prompt_md = prompt_md + "\n\nReferences:\n" + "\n".join(
                f"- {link}" for link in links
            )
        explanation = html_to_markdown(str(prompt.get("explanation") or ""))
        if not explanation:
            explanation = "No explanation provided."
        correct_set = set(indices)
        result.items.append(
            {
                "id": f"{id_prefix}-{record_id}",
                "prompt": prompt_md,
                "options": [
                    {"text": text, "correct": index in correct_set}
                    for index, text in enumerate(option_texts)
                ],
                "explanation": explanation,
                "multi": len(letters) > 1,
                "community_recall": True,
                "source": {
                    "name": SOURCE_NAME,
                    "ref": ref,
                    "url": None,
                    "attribution": ATTRIBUTION,
                },
            }
        )
    return result


def convert_records(
    records: Iterable[Mapping[str, Any]],
    *,
    id_prefix: str,
    source_stem: str = "source",
) -> ConversionResult:
    return convert_many(
        ((source_stem, record) for record in records), id_prefix=id_prefix
    )


def convert_files(
    paths: Sequence[Path], *, id_prefix: str
) -> ConversionResult:
    entries: list[tuple[str, Mapping[str, Any]]] = []
    for path in paths:
        data = json.loads(path.read_text(encoding="utf-8"))
        records = data.get("results", []) if isinstance(data, dict) else data
        for record in records:
            entries.append((path.stem, record))
    return convert_many(entries, id_prefix=id_prefix)


def build_bank(
    *,
    slug: str,
    title: str,
    description: str,
    result: ConversionResult,
) -> dict[str, Any]:
    return {
        "slug": slug,
        "title": title,
        "track": "concepts",
        "description": description,
        "items": result.items,
    }


BANKS = [
    {
        "slug": "databricks-associate",
        "title": "Databricks Data Engineer Associate — Certification Practice",
        "description": (
            "Community-recalled practice questions for the Databricks Certified "
            "Data Engineer Associate exam. Unofficial; not affiliated with or "
            "endorsed by Databricks."
        ),
        "id_prefix": "assoc",
        "pattern": "databricks_associeted_certification_questions_*.json",
    },
    {
        "slug": "databricks-professional",
        "title": "Databricks Data Engineer Professional — Certification Practice",
        "description": (
            "Community-recalled practice questions for the Databricks Certified "
            "Data Engineer Professional exam. Unofficial; not affiliated with or "
            "endorsed by Databricks."
        ),
        "id_prefix": "prof",
        "pattern": "databricks_professional_certification_questions_*.json",
    },
]


def main() -> None:
    QUIZ_DIR.mkdir(parents=True, exist_ok=True)
    for spec in BANKS:
        paths = sorted(SCRAP_DIR.glob(spec["pattern"]))
        if not paths:
            print(f"no input files for {spec['slug']}: {SCRAP_DIR}", file=sys.stderr)
            continue
        result = convert_files(paths, id_prefix=spec["id_prefix"])
        for skipped in result.skipped:
            print(f"SKIP {skipped['ref']}: {skipped['reason']}", file=sys.stderr)
        bank = build_bank(
            slug=spec["slug"],
            title=spec["title"],
            description=spec["description"],
            result=result,
        )
        output = QUIZ_DIR / f"{spec['slug']}.yaml"
        output.write_text(
            yaml.safe_dump(bank, sort_keys=False, allow_unicode=True),
            encoding="utf-8",
        )
        print(
            f"{spec['slug']}: {len(result.items)} items "
            f"({result.duplicates} duplicates dropped, "
            f"{len(result.skipped)} skipped) -> {output.relative_to(REPO_ROOT)}"
        )


if __name__ == "__main__":
    main()
