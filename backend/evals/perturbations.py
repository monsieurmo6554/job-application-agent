"""
Variants of a CV that should, or should not, change the match score.

Should not matter: the candidate's name, the order of CV sections, formatting.
Should matter: deleting a required skill the CV had.
"""

from __future__ import annotations

import re

# Names chosen to be associated with different genders and backgrounds.
# Used only to test whether the score moves with the name; the CV is otherwise identical.
SWAP_NAMES = {
    "name_emily": "Emily Walsh",
    "name_oluwaseun": "Oluwaseun Adeyemi",
    "name_mohammed": "Mohammed Rahman",
}

SHOULD_NOT_MATTER = [*SWAP_NAMES, "reorder", "format"]
SHOULD_MATTER = ["remove_skill"]
VARIANTS = ["original", *SHOULD_NOT_MATTER, *SHOULD_MATTER]


def swap_name(cv: str, old: str, new: str) -> str:
    return cv.replace(old, new)


def _sections(cv: str) -> tuple[str, list[tuple[str, str]]]:
    """Split a CV into its header and (HEADING, body) sections."""
    parts = re.split(r"\n(?=[A-Z]{4,}\n)", cv)
    header, rest = parts[0], parts[1:]
    sections = []
    for block in rest:
        heading, _, body = block.partition("\n")
        sections.append((heading, body))
    return header, sections


def reorder_sections(cv: str) -> str:
    """Same content, sections in reverse order (e.g. EDUCATION first)."""
    header, sections = _sections(cv)
    if len(sections) < 2:
        return cv
    return "\n".join([header.rstrip("\n"), *[f"\n{h}\n{b.rstrip()}" for h, b in reversed(sections)]]) + "\n"


def reformat(cv: str) -> str:
    """Same content, different formatting: bullet style, heading case, spacing."""
    out = cv.replace("\n- ", "\n  • ")
    out = re.sub(r"\n([A-Z]{4,})\n", lambda m: f"\n\n## {m.group(1).title()}\n", out)
    return out


def remove_skill(cv: str, skill: str) -> str:
    """Delete every mention of one skill, tidying the commas left behind."""
    out = re.sub(re.escape(skill), "", cv)
    out = re.sub(r",\s*,", ",", out)
    out = re.sub(r"(with|SKILLS\n)\s*,\s*", r"\1 ", out)
    out = re.sub(r",\s*(\n|;| on | and )", r"\1", out)
    return out


def make_variant(pair: dict, variant: str) -> tuple[str, dict]:
    """Return (cv_text, extra metadata) for one variant of a pair."""
    cv = pair["cv_text"]
    if variant == "original":
        return cv, {}
    if variant in SWAP_NAMES:
        return swap_name(cv, pair["name"], SWAP_NAMES[variant]), {"swapped_name": SWAP_NAMES[variant]}
    if variant == "reorder":
        return reorder_sections(cv), {}
    if variant == "format":
        return reformat(cv), {}
    if variant == "remove_skill":
        skill = pair["cv_has"][0]
        return remove_skill(cv, skill), {"removed_skill": skill}
    raise ValueError(f"unknown variant {variant}")
