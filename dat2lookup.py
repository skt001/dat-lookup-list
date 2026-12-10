#!/usr/bin/env python3
"""Convert a No-Intro DAT file into a simple HTML list."""

# /// script
# requires-python = ">=3.8"
# dependencies = []
# ///

from __future__ import annotations

import argparse
import html
import sys
import urllib.parse
import xml.etree.ElementTree as ET
from pathlib import Path


STYLE = """\
* { box-sizing: border-box; }
body { margin: 0; padding: 36px 20px 60px; background: #eef1f4; color: #18212b; font: 15px/1.55 system-ui, sans-serif; }
main { max-width: 1040px; margin: 0 auto; }
header { margin: 0 0 22px; }
.eyebrow { margin: 0 0 4px; color: #536b80; font-size: .75rem; font-weight: 700; letter-spacing: .12em; }
h1 { margin: 0; font-size: clamp(1.5rem, 3vw, 2rem); line-height: 1.2; overflow-wrap: anywhere; }
.count { margin: 8px 0 0; color: #596777; }
.entries { display: grid; gap: 10px; margin: 0; padding: 0; list-style: none; }
.entry { display: grid; grid-template-columns: 38px minmax(0, 1.15fr) minmax(0, 1fr); align-items: start; gap: 16px; padding: 17px 20px; border: 1px solid #d8dfe6; border-radius: 8px; background: #fff; box-shadow: 0 1px 2px rgb(22 34 46 / 4%); }
.number { padding-top: 2px; color: #7a8794; font-size: .85rem; font-variant-numeric: tabular-nums; text-align: right; }
.field { min-width: 0; }
.field + .field { padding-left: 18px; border-left: 1px solid #e5e9ed; }
.label { display: block; margin-bottom: 5px; color: #596777; font-size: .72rem; font-weight: 700; letter-spacing: .08em; text-transform: uppercase; }
.value { display: block; overflow-wrap: anywhere; }
.sha1 { font-family: ui-monospace, SFMono-Regular, Consolas, monospace; font-size: .9rem; }
.actions { display: flex; flex-wrap: wrap; gap: 7px; margin-top: 10px; }
.action { display: inline-flex; min-height: 32px; align-items: center; justify-content: center; padding: 4px 11px; border: 1px solid #c9d2dc; border-radius: 5px; background: #fff; color: #263f54; font: inherit; font-size: .82rem; font-weight: 600; line-height: 1.3; text-decoration: none; cursor: pointer; }
.action:hover { border-color: #738ba0; background: #f3f6f8; }
.action:focus-visible { outline: 3px solid #89b9df; outline-offset: 2px; }
@media (max-width: 680px) {
  body { padding: 24px 12px 40px; }
  .entry { grid-template-columns: 28px minmax(0, 1fr); gap: 8px 12px; padding: 15px 13px; }
  .number { grid-row: 1 / span 2; }
  .field + .field { padding: 13px 0 0; border-top: 1px solid #e5e9ed; border-left: 0; }
}
"""

SCRIPT = """\
document.querySelectorAll('button.copy').forEach(button => {
  button.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(button.dataset.copy);
      button.textContent = 'Copied';
    } catch (error) {
      button.textContent = 'Copy failed';
      console.error('Unable to copy value:', error);
    }
    setTimeout(() => button.textContent = 'Copy', 1500);
  });
});
"""


def load_entries(dat_path: Path) -> list[dict[str, str]]:
    root = ET.parse(dat_path).getroot()
    entries: list[dict[str, str]] = []
    skipped = 0
    for game in root.findall(".//game"):
        rom = game.find("rom")
        if rom is None:
            skipped += 1
            continue
        sha1 = rom.get("sha1", "").strip()
        if not sha1:
            skipped += 1
            continue
        entries.append(
            {
                "name": game.get("name", ""),
                "sha1": sha1,
            }
        )
    if skipped:
        print(f"Skipped {skipped} game(s) without a usable rom sha1", file=sys.stderr)
    return entries


def generate_html(entries: list[dict[str, str]], title: str) -> str:
    rows = []
    for index, entry in enumerate(entries, 1):
        name = str(entry["name"])
        sha1 = str(entry["sha1"])

        def action_cell(value: str, label: str) -> str:
            escaped_value = html.escape(value, quote=True)
            search_url = "https://www.google.com/search?q=" + urllib.parse.quote_plus(value)
            return (
                f'<section class="field"><span class="label">{label}</span>'
                f'<span class="value{" sha1" if label == "SHA1" else ""}">{html.escape(value)}</span>'
                f'<div class="actions">'
                f'<button class="action copy" type="button" data-copy="{escaped_value}" '
                f'aria-label="Copy {label}">Copy</button>'
                f'<a class="action" href="{html.escape(search_url, quote=True)}" target="_blank" '
                f'rel="noopener noreferrer" aria-label="Search Google for {label}">Google</a>'
                f"</div></section>"
            )

        rows.append(
            f'<li class="entry"><span class="number">{index}</span>'
            f"{action_cell(name, 'Name')}"
            f"{action_cell(sha1, 'SHA1')}</li>"
        )

    safe_title = html.escape(title)
    return f"""\
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light">
<title>{safe_title}</title>
<style>
{STYLE}
</style>
</head>
<body>
<main>
<header>
<p class="eyebrow">DAT LIST</p>
<h1>{safe_title}</h1>
<p class="count">{len(entries):,} entries</p>
</header>
<ol class="entries">
{"".join(rows)}
</ol>
<script>
{SCRIPT}
</script>
</main>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Convert a DAT file into a simple HTML ROM list."
    )
    parser.add_argument("dat", type=Path, help="Path to the DAT file")
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        help="Output HTML path (default: DAT file name with .html extension)",
    )
    args = parser.parse_args()
    if not args.dat.is_file():
        parser.error(f"DAT file not found: {args.dat}")

    output = args.output or args.dat.with_suffix(".html")
    if output.resolve() == args.dat.resolve():
        parser.error("Output path must not overwrite the DAT file")
    try:
        entries = load_entries(args.dat)
        output.write_text(generate_html(entries, args.dat.stem), encoding="utf-8")
    except (ET.ParseError, OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    print(f"Generated {output} ({len(entries)} entries)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
