"""LaTeX helpers."""
from __future__ import annotations

_SPECIAL = {
    "\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_",
    "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}",
}


def tex_escape(text: object) -> str:
    """Escape text for use in LaTeX body text."""
    return "".join(_SPECIAL.get(ch, ch) for ch in str(text))


# The names the paper uses for the model runs (the configs call them gpt-oss, qwen, qwen-nothink, ...).
MODEL_NAMES = {"gpt-oss": "gpt-oss", "qwen": "Qwen3", "qwen-nothink": "Qwen3 without thinking",
               "deepseek": "DeepSeek-V4-Flash", "mistral": "Mistral Medium 3.5"}


def model_name(model: object) -> str:
    """The paper's name for a model run; unknown names, and comparisons such as 'qwen vs qwen-nothink', are
    translated part by part."""
    text = str(model)
    if text in MODEL_NAMES:
        return MODEL_NAMES[text]
    if " vs " in text:
        return " vs ".join(model_name(part) for part in text.split(" vs "))
    return text
