"""Command line: abo-finder search|sheet|get|credit."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import CREDIT, by_id, contact_sheet, download, load_meta, remote_file, row, search


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="abo-finder", description="Search, preview and download ABO 3D models")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, help_ in (("search", "list matching models"), ("sheet", "contact sheet of thumbnails")):
        s = sub.add_parser(name, help=help_)
        s.add_argument("words", nargs="+", help="English or Korean words")
        s.add_argument("--color")
        s.add_argument("--max-size", type=float, help="longest side, max (m)")
        s.add_argument("--min-size", type=float)
        s.add_argument("--max-tris", type=int)
        s.add_argument("-n", type=int, default=20, help="how many results to show")
        s.add_argument("--strict", action="store_true", help="all words must be in the product name")
        if name == "sheet":
            s.add_argument("--out", help="output jpg (default: ./sheet.jpg)")
    g = sub.add_parser("get", help="download glb files")
    g.add_argument("ids", nargs="+")
    g.add_argument("--dest", required=True, help="folder to put the glb files in")
    g.add_argument("--lod", type=int, choices=[1, 2, 3], help="lighter version")
    sub.add_parser("credit", help="print the attribution string")
    return ap


def main(argv: list[str] | None = None) -> int:
    a = build_parser().parse_args(argv)
    if a.cmd == "credit":
        print(CREDIT)
        return 0
    meta = load_meta()
    if a.cmd in ("search", "sheet"):
        hits = search(meta, a.words, a.color, a.max_size, a.min_size, a.max_tris, a.strict)
        print(f"{len(hits)} found (showing {min(a.n, len(hits))})")
        if a.cmd == "search":
            for m in hits[: a.n]:
                print(row(m))
        else:
            print(f"contact sheet: {contact_sheet(hits[: a.n], Path(a.out or 'sheet.jpg'))}")
        return 0
    dest = Path(a.dest)
    for oid in a.ids:
        rel = remote_file(by_id(meta, oid), a.lod)
        glb = download(rel, dest / Path(rel).name)
        print(f"saved: {glb}  ({glb.stat().st_size / 1e6:.2f} MB)")
    print(f"credit line (put it in your description): {CREDIT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
