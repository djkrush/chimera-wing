"""The approval-page builder: turns a short description into one self-contained HTML page for the owner.

  python tools/review/build_page.py <description.json> [--name <name>]

The description:
  { "title": "...", "intro": "...",
    "cards": [ { "id": "A1", "heading": "...", "text": "...",
                 one of  "images": ["path.png", {"path": "...", "caption": "...", "scale": 2}]   shown at x1 and x4
                                   (or at x1 and the "scale" given; "scale": 1 shows it once)
                         "audio":  ["path.ogg", {"path": "...", "caption": "..."}]
                         "table":  {"columns": ["...", "..."], "rows": [["...", "..."]]},
                 "choices": ["Approve", "Revise", "Leave out"] } ] }
Text may hold several paragraphs, separated by a blank line. Picture and sound paths are from the
description file's folder. The cost of any paid take belongs in the card's text.

Output: tools/out/pages/<name>/index.html (name defaults to the description's file name). The session then
publishes that file as a private artifact, gives the owner the link, and writes his choice, his words and
the date into docs/decisions.md (docs/process.md "Approval pages").
"""
import argparse
import base64
import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TEMPLATE = Path(__file__).resolve().parent / "page.html"
PAGES = ROOT / "tools/out/pages"
MIME = {".png": "image/png", ".gif": "image/gif", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp",
        ".ogg": "audio/ogg", ".wav": "audio/wav", ".mp3": "audio/mpeg"}
KINDS = ("images", "audio", "table")
SCALE = 4


class PageError(ValueError):
    """A description the builder cannot turn into a page; the message says what to fix."""


def esc(text: object) -> str:
    return html.escape(str(text), quote=True)


def paragraphs(text: str) -> str:
    return "\n".join(f"<p>{esc(p.strip())}</p>" for p in str(text).split("\n\n") if p.strip())


def data_uri(path: Path) -> str:
    if path.suffix.lower() not in MIME:
        raise PageError(f"{path.name}: use one of {', '.join(sorted(MIME))}")
    if not path.is_file():
        raise PageError(f"{path}: no such file")
    return f"data:{MIME[path.suffix.lower()]};base64,{base64.b64encode(path.read_bytes()).decode('ascii')}"


def png_size(path: Path) -> tuple[int, int] | None:
    """A PNG's size from its header, so the x4 copy is exactly four times, with no library."""
    head = path.read_bytes()[:24]
    if head[:8] == b"\x89PNG\r\n\x1a\n":
        return int.from_bytes(head[16:20], "big"), int.from_bytes(head[20:24], "big")
    return None


def items(entries: list, base: Path) -> list[tuple[Path, str]]:
    out = []
    for e in entries:
        path, caption = (e, "") if isinstance(e, str) else (e["path"], e.get("caption", ""))
        out.append((base / path, caption or Path(path).name))
    return out


def images_html(entries: list, base: Path) -> str:
    """Each picture at x1 and enlarged. An entry may give "scale": how many times larger its second copy is (4
    unless told); with 1 it is shown once, for a picture too wide to enlarge."""
    figs = []
    for (path, caption), entry in zip(items(entries, base), entries):
        scale = SCALE if isinstance(entry, str) else int(entry.get("scale", SCALE))
        uri, size = data_uri(path), png_size(path)
        one = f' width="{size[0]}" height="{size[1]}"' if size else ""
        if scale <= 1:
            figs.append(f'<figure><div class="px"><img src="{uri}" alt="{esc(caption)} at x1"{one}></div>'
                        f"<figcaption>{esc(caption)} (x1)</figcaption></figure>")
            continue
        big = f' width="{size[0] * scale}" height="{size[1] * scale}"' if size else f' style="zoom: {scale}"'
        figs.append(f'<figure><div class="px"><img src="{uri}" alt="{esc(caption)} at x1"{one}>'
                    f'<img src="{uri}" alt="{esc(caption)} at x{scale}"{big}></div>'
                    f"<figcaption>{esc(caption)} (x1 and x{scale})</figcaption></figure>")
    return '<div class="takes">' + "\n".join(figs) + "</div>"


def audio_html(entries: list, base: Path) -> str:
    figs = [f'<figure><audio controls preload="metadata" src="{data_uri(path)}"></audio>'
            f"<figcaption>{esc(caption)}</figcaption></figure>" for path, caption in items(entries, base)]
    return '<div class="takes sounds">' + "\n".join(figs) + "</div>"


def table_html(table: dict) -> str:
    columns, rows = table.get("columns", []), table.get("rows", [])
    for row in rows:
        if len(row) != len(columns):
            raise PageError(f"a table row has {len(row)} cells for {len(columns)} columns: {row}")
    head = "".join(f'<th scope="col">{esc(c)}</th>' for c in columns)
    body = "\n".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in row) + "</tr>" for row in rows)
    return f'<div class="table-wrap"><table><thead><tr>{head}</tr></thead><tbody>\n{body}\n</tbody></table></div>'


def card_html(card: dict, base: Path) -> str:
    for key in ("id", "heading"):
        if not card.get(key):
            raise PageError(f"a card has no {key}: {card}")
    kinds = [k for k in KINDS if k in card]
    if len(kinds) > 1:
        raise PageError(f"card {card['id']}: one of {', '.join(KINDS)}, not {' and '.join(kinds)}")
    cid = esc(card["id"])
    parts = [f'<section class="card" data-card="{cid}" id="card-{cid}">',
             f'<div class="card-id">{cid}</div>', f"<h2>{esc(card['heading'])}</h2>"]
    if card.get("text"):
        parts.append(paragraphs(card["text"]))
    if "images" in card:
        parts.append(images_html(card["images"], base))
    elif "audio" in card:
        parts.append(audio_html(card["audio"], base))
    elif "table" in card:
        parts.append(table_html(card["table"]))
    if card.get("choices"):
        radios = "\n".join(f'<label><input type="radio" name="choice-{cid}" id="choice-{cid}-{i}" value="{esc(c)}"> {esc(c)}</label>'
                           for i, c in enumerate(card["choices"]))
        parts.append(f"<fieldset><legend>Your choice</legend>\n{radios}\n"
                     f'<input class="note" id="note-{cid}" type="text" placeholder="Notes or changes (optional)" '
                     f'aria-label="Notes for {cid}"></fieldset>')
    return "\n".join(parts) + "\n</section>"


def build(desc: dict, base: Path) -> str:
    """The whole page as text, from a description and the folder its picture and sound paths start from."""
    if not desc.get("title"):
        raise PageError("the description has no title")
    ids = [c.get("id") for c in desc.get("cards", [])]
    if len(set(ids)) != len(ids):
        raise PageError("two cards share an id")
    cards = "\n".join(card_html(c, base) for c in desc.get("cards", []))
    page = TEMPLATE.read_text(encoding="utf-8")
    return (page.replace("{{TITLE}}", esc(desc["title"])).replace("{{INTRO}}", paragraphs(desc.get("intro", "")))
            .replace("{{CARDS}}", cards))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Build an approval page.")
    ap.add_argument("description", type=Path)
    ap.add_argument("--name")
    ap.add_argument("--out", type=Path, default=PAGES)
    a = ap.parse_args(argv)
    try:
        page = build(json.loads(a.description.read_text(encoding="utf-8")), a.description.resolve().parent)
    except PageError as e:
        print(f"Cannot build the page: {e}")
        return 1
    target = a.out / (a.name or a.description.stem) / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(page.encode("utf-8"))
    print(f"{target} ({len(page) // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
