"""Render a PDF page, or a region of it, to a PNG for a memo figure.

Run without adding project dependencies:

    uv run --no-project --with pypdfium2 --with pillow python -I .claude/skills/memo/scripts/pdf_figure.py \\
        <pdf> <page> <out.png> [--crop LEFT,TOP,RIGHT,BOTTOM] [--dpi 200]

<page> is the 1-based page in the PDF file (not the printed page number). --crop takes fractions of the page width and
height (0 to 1), measured from the top-left corner: `--crop 0,0.1,1,0.55` keeps the full width from 10% to 55% down the
page. Render the whole page at a low dpi first, look at it, then choose the crop.

The PNG is saved with an adaptive palette when that keeps it legible, so figures stay well under the repo's 600 KB
file limit.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pypdfium2 as pdfium  # ty: ignore[unresolved-import]
from PIL import Image  # ty: ignore[unresolved-import]

MAX_BYTES = 600_000


def parse_crop(value: str) -> tuple[float, float, float, float]:
    parts = [float(p) for p in value.split(",")]
    if len(parts) != 4 or not all(0 <= p <= 1 for p in parts) or parts[0] >= parts[2] or parts[1] >= parts[3]:
        raise argparse.ArgumentTypeError("--crop needs LEFT,TOP,RIGHT,BOTTOM as fractions 0-1, left<right, top<bottom")
    return parts[0], parts[1], parts[2], parts[3]


def render(path_pdf: Path, page: int, dpi: int, crop: tuple[float, float, float, float] | None) -> Image.Image:
    pdf = pdfium.PdfDocument(str(path_pdf))
    if not 1 <= page <= len(pdf):
        raise SystemExit(f"page {page} is out of range: {path_pdf.name} has {len(pdf)} pages")
    image = pdf[page - 1].render(scale=dpi / 72).to_pil().convert("RGB")
    if crop:
        w, h = image.size
        image = image.crop((round(crop[0] * w), round(crop[1] * h), round(crop[2] * w), round(crop[3] * h)))
    return image


def save(image: Image.Image, path_out: Path) -> int:
    path_out.parent.mkdir(parents=True, exist_ok=True)
    # Document pages are mostly flat colour: a 256-colour palette is visually lossless and several times smaller.
    image.quantize(colors=256, method=Image.Quantize.MEDIANCUT).save(path_out, optimize=True)
    return path_out.stat().st_size


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("path_pdf", type=Path)
    parser.add_argument("page", type=int, help="1-based page number in the PDF file")
    parser.add_argument("path_out", type=Path)
    parser.add_argument("--crop", type=parse_crop, help="LEFT,TOP,RIGHT,BOTTOM as fractions of the page")
    parser.add_argument("--dpi", type=int, default=200)
    args = parser.parse_args(argv)
    size = save(render(args.path_pdf, args.page, args.dpi, args.crop), args.path_out)
    print(f"{args.path_out} ({size / 1000:.0f} KB)")
    if size > MAX_BYTES:
        print(f"over {MAX_BYTES // 1000} KB: crop tighter or lower --dpi", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
