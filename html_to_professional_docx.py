#!/usr/bin/env python3
"""
Convert Confluence/HTML content into a professional-looking Word document.

Usage:
  python html_to_professional_docx.py --input input.html --output report.docx
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import Iterable

from bs4 import BeautifulSoup, NavigableString, Tag
from docx import Document
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


def _clean_text(value: str) -> str:
    value = value.replace("\xa0", " ")
    value = re.sub(r"[ \t]+", " ", value)
    value = re.sub(r"\n{3,}", "\n\n", value)
    return value.strip()


def _sanitize_html(raw_html: str) -> str:
    # Convert Confluence macro/task wrappers into neutral wrappers while keeping content.
    cleaned = raw_html
    cleaned = re.sub(r"</?(ac|ri):([a-zA-Z0-9_-]+)([^>]*)>", "", cleaned)
    cleaned = re.sub(r"</?time[^>]*>", "", cleaned)
    cleaned = re.sub(r"<br\s*/?>", "\n", cleaned, flags=re.IGNORECASE)
    return cleaned


def _set_cell_shading(cell, hex_color: str) -> None:
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tc_pr.append(shd)


def _configure_doc_styles(doc: Document) -> None:
    section = doc.sections[0]
    section.left_margin = Inches(0.7)
    section.right_margin = Inches(0.7)
    section.top_margin = Inches(0.7)
    section.bottom_margin = Inches(0.7)

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)

    h1 = doc.styles["Heading 1"]
    h1.font.name = "Calibri"
    h1.font.size = Pt(16)
    h1.font.bold = True
    h1.font.color.rgb = RGBColor(31, 78, 121)

    h2 = doc.styles["Heading 2"]
    h2.font.name = "Calibri"
    h2.font.size = Pt(13)
    h2.font.bold = True
    h2.font.color.rgb = RGBColor(47, 84, 150)

    h3 = doc.styles["Heading 3"]
    h3.font.name = "Calibri"
    h3.font.size = Pt(11)
    h3.font.bold = True
    h3.font.color.rgb = RGBColor(68, 114, 196)


def _extract_paragraph_text(tag: Tag) -> str:
    parts: list[str] = []
    for node in tag.descendants:
        if isinstance(node, NavigableString):
            text = str(node).strip()
            if text:
                parts.append(text)
        elif isinstance(node, Tag) and node.name == "a":
            href = node.get("href", "").strip()
            label = node.get_text(" ", strip=True)
            if href and label and href not in label:
                parts.append(f"{label} ({href})")
    text = _clean_text(" ".join(parts))
    return text


def _iter_top_blocks(soup: BeautifulSoup) -> Iterable[Tag]:
    body = soup.body if soup.body else soup
    for node in body.children:
        if isinstance(node, Tag):
            yield node


def _add_heading(doc: Document, text: str, level: int) -> None:
    text = _clean_text(text)
    if not text:
        return
    paragraph = doc.add_heading(text, level=min(level, 3))
    paragraph.paragraph_format.space_before = Pt(10)
    paragraph.paragraph_format.space_after = Pt(4)


def _add_paragraph(doc: Document, text: str) -> None:
    text = _clean_text(text)
    if not text:
        return
    p = doc.add_paragraph(text)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.15


def _add_list_items(doc: Document, list_tag: Tag, ordered: bool) -> None:
    style = "List Number" if ordered else "List Bullet"
    for li in list_tag.find_all("li", recursive=False):
        text = _clean_text(li.get_text("\n", strip=True))
        if text:
            p = doc.add_paragraph(text, style=style)
            p.paragraph_format.space_after = Pt(2)


def _render_table(doc: Document, table_tag: Tag) -> None:
    rows = table_tag.find_all("tr")
    if not rows:
        return

    row_cells: list[list[Tag]] = []
    max_cols = 0
    for row in rows:
        cells = row.find_all(["th", "td"], recursive=False)
        if cells:
            row_cells.append(cells)
            max_cols = max(max_cols, len(cells))

    if not row_cells or max_cols == 0:
        return

    doc_table = doc.add_table(rows=len(row_cells), cols=max_cols)
    doc_table.style = "Light Grid Accent 1"

    for r_idx, cells in enumerate(row_cells):
        for c_idx, cell_tag in enumerate(cells):
            text = _clean_text(cell_tag.get_text("\n", strip=True))
            cell = doc_table.cell(r_idx, c_idx)
            cell.text = text
            for paragraph in cell.paragraphs:
                paragraph.paragraph_format.space_after = Pt(2)
                paragraph.paragraph_format.line_spacing = 1.1

            if r_idx == 0:
                for run in cell.paragraphs[0].runs:
                    run.bold = True
                    run.font.color.rgb = RGBColor(255, 255, 255)
                _set_cell_shading(cell, "1F4E78")

    doc.add_paragraph("")


def convert_html_to_docx(input_html: str, output_path: Path) -> None:
    soup = BeautifulSoup(_sanitize_html(input_html), "html.parser")
    for bad in soup.find_all(["script", "style"]):
        bad.decompose()

    doc = Document()
    _configure_doc_styles(doc)

    title = doc.add_heading("Program Status Report", level=0)
    title.alignment = WD_PARAGRAPH_ALIGNMENT.LEFT
    title.runs[0].font.name = "Calibri"
    title.runs[0].font.size = Pt(20)
    title.runs[0].font.color.rgb = RGBColor(31, 78, 121)
    doc.add_paragraph("")

    for block in _iter_top_blocks(soup):
        name = block.name.lower()

        if name in {"h1", "h2", "h3", "h4"}:
            _add_heading(doc, block.get_text(" ", strip=True), int(name[1]))
        elif name == "p":
            _add_paragraph(doc, _extract_paragraph_text(block))
        elif name == "ul":
            _add_list_items(doc, block, ordered=False)
        elif name == "ol":
            _add_list_items(doc, block, ordered=True)
        elif name == "table":
            _render_table(doc, block)
        elif name == "pre":
            _add_paragraph(doc, block.get_text("\n", strip=True))
        else:
            # Process useful nested blocks that are wrapped in generic tags.
            for nested in block.find_all(["h1", "h2", "h3", "h4", "p", "ul", "ol", "table"], recursive=False):
                nested_name = nested.name.lower()
                if nested_name in {"h1", "h2", "h3", "h4"}:
                    _add_heading(doc, nested.get_text(" ", strip=True), int(nested_name[1]))
                elif nested_name == "p":
                    _add_paragraph(doc, _extract_paragraph_text(nested))
                elif nested_name == "ul":
                    _add_list_items(doc, nested, ordered=False)
                elif nested_name == "ol":
                    _add_list_items(doc, nested, ordered=True)
                elif nested_name == "table":
                    _render_table(doc, nested)

    doc.add_paragraph("")
    note = doc.add_paragraph("Controlled Unclassified Information (CUI) must not be included in this content.")
    note.runs[0].bold = True
    note.runs[0].font.color.rgb = RGBColor(128, 0, 0)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(output_path))


def main() -> None:
    parser = argparse.ArgumentParser(description="Convert Confluence-style HTML into a polished .docx file.")
    parser.add_argument("--input", required=True, help="Path to the source HTML file")
    parser.add_argument("--output", required=True, help="Path to the output DOCX file")
    args = parser.parse_args()

    in_path = Path(args.input).expanduser().resolve()
    out_path = Path(args.output).expanduser().resolve()

    html = in_path.read_text(encoding="utf-8")
    convert_html_to_docx(html, out_path)
    print(f"Wrote professional Word document to: {out_path}")


if __name__ == "__main__":
    main()

