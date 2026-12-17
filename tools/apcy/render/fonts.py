"""The vendored fonts: which PostScript names may appear in an output PDF, and their files."""

from __future__ import annotations

import re
from pathlib import Path

FONT_DIR = Path(__file__).resolve().parent / "fonts"
LICENCE = FONT_DIR / "OFL.txt"

# PostScript name -> vendored file. Every font in an output PDF must be one of these.
FONTS = {
    "IBMPlexSerif-Regular": "IBMPlexSerif-Regular.otf",
    "IBMPlexSerif-Italic": "IBMPlexSerif-Italic.otf",
    "IBMPlexSerif-Bold": "IBMPlexSerif-Bold.otf",
    "IBMPlexSerif-BoldItalic": "IBMPlexSerif-BoldItalic.otf",
    "IBMPlexSans": "IBMPlexSans-Regular.otf",
    "IBMPlexSans-Italic": "IBMPlexSans-Italic.otf",
    "IBMPlexSans-Bold": "IBMPlexSans-Bold.otf",
    "IBMPlexSans-BoldItalic": "IBMPlexSans-BoldItalic.otf",
    "IBMPlexMono": "IBMPlexMono-Regular.otf",
    "IBMPlexMono-Italic": "IBMPlexMono-Italic.otf",
    "IBMPlexMono-Bold": "IBMPlexMono-Bold.otf",
    "IBMPlexMono-BoldItalic": "IBMPlexMono-BoldItalic.otf",
}

_SUBSET_TAG = re.compile(r"^[A-Z]{6}\+")


def base_name(pdf_font_name: str) -> str:
    """The font name without its six-letter subset tag."""
    return _SUBSET_TAG.sub("", pdf_font_name)


def licensed_file(pdf_font_name: str) -> Path | None:
    """The vendored file for a font name found in a PDF, if it is ours and licensed."""
    file_name = FONTS.get(base_name(pdf_font_name))
    if file_name is None:
        return None
    path = FONT_DIR / file_name
    if not path.is_file() or not LICENCE.is_file():
        return None
    return path
