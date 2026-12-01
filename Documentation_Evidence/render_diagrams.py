from __future__ import annotations

import re
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "Documentation_Evidence" / "diagrams"
FONT_DIR = Path("C:/Windows/Fonts")
FONT = ImageFont.truetype(str(FONT_DIR / "arial.ttf"), 22)
BOLD = ImageFont.truetype(str(FONT_DIR / "arialbd.ttf"), 26)
TITLE = ImageFont.truetype(str(FONT_DIR / "arialbd.ttf"), 36)
SMALL = ImageFont.truetype(str(FONT_DIR / "arial.ttf"), 18)
BG = "#FFFFFF"
INK = "#17324D"
BLUE = "#2F6F9F"
PALE = "#EAF3FB"
LINE = "#456B88"


def render(source: Path, output: Path, kind: str, columns: int) -> None:
    text = source.read_text(encoding="utf-8")
    nodes: dict[str, list[str]] = {}
    relations: list[tuple[str, str, str, str]] = []
    current: str | None = None

    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("%%") or line in {"classDiagram", "erDiagram", "direction TB"}:
            continue
        if kind == "class" and line.startswith("class "):
            current = line[6:].split(" ", 1)[0].split("{", 1)[0]
            nodes[current] = []
            continue
        if kind == "erd" and re.fullmatch(r"[A-Za-z_][\w]*\s*\{", line):
            current = line[:-1].strip()
            nodes[current] = []
            continue
        if current and line == "}":
            current = None
            continue
        if current:
            nodes[current].append(line)
            continue
        if kind == "class":
            match = re.match(r'([\w]+)\s+"?([^"\s]+)"?\s+(-->|\.\.>)\s+"?([^"\s]+)"?\s+([\w]+)(?:\s*:\s*(.*))?', line)
            if match:
                left, left_card, arrow, right_card, right, label = match.groups()
                relation_label = ": ".join(x for x in (left_card + (" " + right_card if right_card else ""), label) if x)
                relations.append((left, right, relation_label, line))
            else:
                match = re.match(r'([\w]+)\s+\.\.>\s+([\w]+)\s*:\s*(.*)', line)
                if match:
                    relations.append((match.group(1), match.group(2), match.group(3), line))
        else:
            match = re.match(r'([\w]+)\s+([|o}{-]+)\s+([\w]+)\s*:\s*(.*)', line)
            if match:
                relations.append((match.group(1), match.group(3), f"{match.group(2)} {match.group(4)}", line))

    if not nodes:
        raise ValueError(f"No diagram entities parsed from {source}")

    fields_by_node: dict[str, list[str]] = {}
    for name, fields in nodes.items():
        fields_by_node[name] = []
        for field in fields:
            label = field.replace(' "', "  • ").rstrip('"')
            fields_by_node[name].extend(textwrap.wrap(label, width=64, break_long_words=False, break_on_hyphens=False) or [""])

    margin = 90
    cell_w = 850 if kind == "erd" else 690
    gap_x = 80
    gap_y = 110
    title_h = 95
    row_heights = []
    for row in range((len(nodes) + columns - 1) // columns):
        count = min(columns, len(nodes) - row * columns)
        height = max((len(fields_by_node[name]) for name in list(nodes)[row * columns: row * columns + count]), default=1)
        row_heights.append(max(150, 66 + height * 31))
    positions: dict[str, tuple[int, int, int, int]] = {}
    y = title_h + margin
    names = list(nodes)
    for row, height in enumerate(row_heights):
        for col in range(columns):
            index = row * columns + col
            if index >= len(names):
                break
            x = margin + col * (cell_w + gap_x)
            positions[names[index]] = (x, y, cell_w, height)
        y += height + gap_y
    width = margin * 2 + columns * cell_w + (columns - 1) * gap_x
    relation_lines = [item[3] for item in relations]
    height = y + margin + 75 + len(relation_lines) * 29
    image = Image.new("RGB", (width, height), BG)
    draw = ImageDraw.Draw(image)
    draw.text((margin, 34), "Class diagram" if kind == "class" else "Entity relationship diagram", fill=INK, font=TITLE)

    for left, right, label, raw in relations:
        if left not in positions or right not in positions:
            continue
        lx, ly, lw, lh = positions[left]
        rx, ry, rw, rh = positions[right]
        start = (lx + lw // 2, ly + lh // 2)
        end = (rx + rw // 2, ry + rh // 2)
        draw.line((start, end), fill=LINE, width=4)

    for name, fields in nodes.items():
        x, y, w, h = positions[name]
        draw.rounded_rectangle((x, y, x + w, y + h), radius=12, fill=PALE, outline=BLUE, width=4)
        draw.rectangle((x + 2, y + 2, x + w - 2, y + 56), fill="#D6E8F6")
        draw.text((x + 18, y + 13), name, fill=INK, font=BOLD)
        for index, label in enumerate(fields_by_node[name]):
            draw.text((x + 18, y + 67 + index * 31), label, fill=INK, font=FONT)

    diagram_bottom = max(node_y + node_height for _, node_y, _, node_height in positions.values())
    relation_y = diagram_bottom + 58
    draw.text((margin, relation_y), "Relationships (source order)", fill=INK, font=BOLD)
    relation_y += 42
    for relation in relation_lines:
        draw.text((margin + 8, relation_y), relation, fill=INK, font=SMALL)
        relation_y += 29

    image.save(output, format="PNG", optimize=True)
    print(f"Rendered {source.relative_to(ROOT)} -> {output.relative_to(ROOT)} ({len(nodes)} nodes, {len(relations)} relationships)")


OUT.mkdir(parents=True, exist_ok=True)
render(ROOT / "docs" / "diagrams" / "class-diagram.mmd", OUT / "class-diagram.png", "class", 3)
render(ROOT / "docs" / "diagrams" / "erd.mmd", OUT / "erd.png", "erd", 4)
