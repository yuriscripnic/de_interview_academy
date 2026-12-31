"""Safe allowlist HTML-to-Markdown conversion for untrusted fetched HTML."""

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass, field
from html.parser import HTMLParser

DROP_TAGS = {"script", "style"}
VOID_TAGS = {"br", "img", "hr", "meta", "link", "input", "col", "source", "area"}
BLOCK_TAGS = {
    "p", "ul", "ol", "pre", "h1", "h2", "h3", "h4", "table",
    "blockquote", "div", "section",
}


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
        node = Node(tag.lower(), {key.lower(): (value or "") for key, value in attrs})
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


def _cleanup(node: Node) -> None:
    kept: list[Node | str] = []
    for child in node.children:
        if isinstance(child, str):
            kept.append(child)
            continue
        if child.tag in DROP_TAGS:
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
    if tag == "img":
        return node.attrs.get("alt", "")
    if tag in ("strong", "b"):
        inner = _inline_children(node.children).strip()
        return f"**{inner}**" if inner else ""
    if tag in ("em", "i"):
        inner = _inline_children(node.children).strip()
        return f"*{inner}*" if inner else ""
    if tag == "code":
        return f"`{_plain_text(node)}`"
    if tag == "a":
        href = node.attrs.get("href", "")
        text = _inline_children(node.children).strip() or href
        return f"[{text}]({href})" if href else text
    if tag in ("ul", "ol"):
        return "\n" + _render_list(node, ordered=(tag == "ol")) + "\n"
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
                    _render_list(item, ordered=(item.tag == "ol"), depth=depth + 1)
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
    for row_node in rows:
        cells = [
            child
            for child in row_node.children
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
    for padded_row in padded[1:]:
        lines.append("| " + " | ".join(padded_row) + " |")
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
    markdown = re.sub(r"\n{3,}", "\n\n", markdown)
    return markdown.strip()
