"""LaTeX helpers."""
from __future__ import annotations

_SPECIAL = {
    "\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_",
    "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}",
}


def tex_escape(text: object) -> str:
    """Escape text for use in LaTeX body text."""
    return "".join(_SPECIAL.get(ch, ch) for ch in str(text))
