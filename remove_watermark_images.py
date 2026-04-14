#!/usr/bin/env python3
"""Remove repeated watermark image objects from PDF files.

The defaults target the watermark image specs you shared from `pdfimages -list`:
1. 2480x3508, 1 bpc
2. 1894x1894, 1 bpc
3. 1894x1894, 8 bpc (soft-mask image)

The script does not depend on object IDs. It fingerprints candidate image streams
and can also fall back to spec-based matching for re-compressed watermark images.

Usage:
  python remove_watermark_images.py input.pdf output.pdf
"""

from __future__ import annotations

import argparse
import hashlib
import sys
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

try:
    import fitz  # PyMuPDF
except Exception:  # pragma: no cover - handled in main()
    fitz = None


# (width, height, bits_per_component)
DEFAULT_TARGET_SPECS: Set[Tuple[int, int, int]] = {
    (2480, 3508, 1),
    (1894, 1894, 1),
    (1894, 1894, 8),
}


def parse_spec(value: str) -> Tuple[int, int, int]:
    """Parse a spec in the form WxH:BPC (example: 2480x3508:1)."""
    try:
        wh, bpc_s = value.split(":")
        w_s, h_s = wh.lower().split("x")
        return int(w_s), int(h_s), int(bpc_s)
    except Exception as exc:  # noqa: BLE001
        raise argparse.ArgumentTypeError(
            f"Invalid --spec '{value}'. Expected format: WxH:BPC (e.g. 2480x3508:1)."
        ) from exc


def read_stream_bytes(doc: "fitz.Document", xref: int) -> Optional[bytes]:
    """Read raw stream bytes for an image xref."""
    if hasattr(doc, "xref_stream_raw"):
        try:
            data = doc.xref_stream_raw(xref)
            if data is not None:
                return data
        except Exception:  # noqa: BLE001
            pass
    try:
        data = doc.xref_stream(xref)
        if data is not None:
            return data
    except Exception:  # noqa: BLE001
        pass
    return None


def collect_watermark_xrefs(
    doc: "fitz.Document",
    target_specs: Set[Tuple[int, int, int]],
    min_page_ratio: float,
    spec_fallback: bool,
) -> Set[int]:
    """Return xrefs to remove, based on repeated watermark patterns across pages."""
    if doc.page_count == 0:
        return set()

    digest_to_pages: Dict[str, Set[int]] = defaultdict(set)
    digest_to_xrefs: Dict[str, Set[int]] = defaultdict(set)
    spec_to_pages: Dict[Tuple[int, int, int], Set[int]] = defaultdict(set)
    spec_to_xrefs: Dict[Tuple[int, int, int], Set[int]] = defaultdict(set)
    xref_to_smask: Dict[int, Set[int]] = defaultdict(set)

    for page_index in range(doc.page_count):
        page = doc[page_index]
        for img in page.get_images(full=True):
            xref, smask, width, height, bpc = img[:5]
            spec = (width, height, bpc)
            if spec not in target_specs:
                continue

            spec_to_pages[spec].add(page_index)
            spec_to_xrefs[spec].add(xref)

            stream = read_stream_bytes(doc, xref)
            if stream:
                digest = hashlib.sha1(stream).hexdigest()
                digest_to_pages[digest].add(page_index)
                digest_to_xrefs[digest].add(xref)

            if isinstance(smask, int) and smask > 0:
                xref_to_smask[xref].add(smask)

    threshold = min_page_ratio * doc.page_count
    xrefs_to_remove: Set[int] = set()

    for digest, pages in digest_to_pages.items():
        if len(pages) >= threshold:
            xrefs_to_remove.update(digest_to_xrefs[digest])

    if spec_fallback:
        for spec, pages in spec_to_pages.items():
            if len(pages) >= threshold:
                xrefs_to_remove.update(spec_to_xrefs[spec])

    for xref in list(xrefs_to_remove):
        xrefs_to_remove.update(xref_to_smask.get(xref, set()))

    return xrefs_to_remove


def remove_xrefs_from_document(doc: "fitz.Document", xrefs_to_remove: Set[int]) -> int:
    """Delete matching image references from every page."""
    if not xrefs_to_remove:
        return 0
    if doc.page_count and not hasattr(doc[0], "delete_image"):
        raise RuntimeError(
            "This script requires PyMuPDF with Page.delete_image(). "
            "Upgrade PyMuPDF to a recent version."
        )

    removed_occurrences = 0
    for page_index in range(doc.page_count):
        page = doc[page_index]
        page_xrefs = {img[0] for img in page.get_images(full=True)}
        for xref in page_xrefs.intersection(xrefs_to_remove):
            page.delete_image(xref)
            removed_occurrences += 1
    return removed_occurrences


def process_pdf(
    input_pdf: Path,
    output_pdf: Path,
    target_specs: Set[Tuple[int, int, int]],
    min_page_ratio: float,
    spec_fallback: bool,
) -> Tuple[int, int]:
    """Process one PDF. Returns (candidate_xrefs, removed_occurrences)."""
    doc = fitz.open(input_pdf)
    try:
        xrefs_to_remove = collect_watermark_xrefs(
            doc,
            target_specs,
            min_page_ratio,
            spec_fallback,
        )
        removed_occurrences = remove_xrefs_from_document(doc, xrefs_to_remove)

        output_pdf.parent.mkdir(parents=True, exist_ok=True)
        tmp_output = output_pdf.with_name(output_pdf.name + ".tmp")
        doc.save(tmp_output, garbage=4, clean=True, deflate=True)
    finally:
        doc.close()

    tmp_output.replace(output_pdf)
    return len(xrefs_to_remove), removed_occurrences


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Remove repeated watermark images from PDFs by fingerprint, "
            "without relying on object IDs."
        )
    )
    parser.add_argument(
        "input_pdf",
        type=Path,
        help="Input PDF file.",
    )
    parser.add_argument(
        "output_pdf",
        type=Path,
        help="Output cleaned PDF file.",
    )
    parser.add_argument(
        "--spec",
        action="append",
        type=parse_spec,
        default=None,
        help=(
            "Watermark image spec in WxH:BPC format. Repeat for multiple specs. "
            "If omitted, built-in specs for your watermark are used."
        ),
    )
    parser.add_argument(
        "--min-page-ratio",
        type=float,
        default=0.3,
        help=(
            "Require a watermark fingerprint to appear on at least this fraction "
            "of pages (0.0 to 1.0). Default: 0.3"
        ),
    )
    parser.add_argument(
        "--spec-fallback",
        dest="spec_fallback",
        action="store_false",
        default=False,
        help=(
            "Disable spec-based fallback matching. By default, spec fallback is disabled."
        ),
    )
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if fitz is None:
        print(
            "PyMuPDF is required. Install with:\n  pip install pymupdf",
            file=sys.stderr,
        )
        return 2

    if not (0.0 <= args.min_page_ratio <= 1.0):
        parser.error("--min-page-ratio must be between 0.0 and 1.0.")

    input_pdf = args.input_pdf.expanduser().resolve()
    output_pdf = args.output_pdf.expanduser()
    if not output_pdf.is_absolute():
        output_pdf = (Path.cwd() / output_pdf).resolve()
    else:
        output_pdf = output_pdf.resolve()

    if not input_pdf.is_file() or input_pdf.suffix.lower() != ".pdf":
        parser.error("input_pdf must be an existing .pdf file.")
    if output_pdf.suffix.lower() != ".pdf":
        parser.error("output_pdf must end with .pdf.")

    target_specs = set(args.spec) if args.spec else set(DEFAULT_TARGET_SPECS)
    try:
        candidate_count, removed_occurrences = process_pdf(
            input_pdf=input_pdf,
            output_pdf=output_pdf,
            target_specs=target_specs,
            min_page_ratio=args.min_page_ratio,
            spec_fallback=args.spec_fallback,
        )
        print(
            f"[OK] {input_pdf} -> {output_pdf} | "
            f"candidate_xrefs={candidate_count}, removed_occurrences={removed_occurrences}"
        )
        return 0
    except Exception as exc:  # noqa: BLE001
        print(f"[ERROR] {input_pdf}: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
