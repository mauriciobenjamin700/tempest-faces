"""Guard: the license notice of the default weights is everywhere it must be.

The code is MIT and the default weights are not: InsightFace releases them for
non-commercial research only. ``tempest-fastapi-sdk`` shipped this pipeline
without saying so anywhere, so a reader had no way to know. Issue #1241 there
makes the notice part of the package: README, the documentation in both
languages, the package docstring and the docstring of the models module.

Blind spot: the wording. The guard finds the title sentence and InsightFace's
own words; it does not judge whether the paragraph around them is accurate.
"""

from __future__ import annotations

from pathlib import Path

import pytest

import tempest_faces
import tempest_faces.models

ROOT: Path = Path(__file__).resolve().parent.parent

QUOTE: str = "non-commercial research only"
"""The words of InsightFace's README the notice rests on."""

PT_TITLE: str = '!!! warning "Os pesos padrão são para uso interno e não comercial"'
EN_TITLE: str = '!!! warning "The default weights are for internal, non-commercial use"'

PAGES: tuple[str, ...] = ("index", "installation", "models", "recognition")
"""Pages a reader can land on before downloading the weights."""


def flat(text: str) -> str:
    """Join wrapped lines, so a phrase is found across a line break.

    Args:
        text (str): Markdown or docstring text.

    Returns:
        str: The words separated by single spaces, quote markers removed.
    """
    return " ".join(word for word in text.split() if word != ">")


@pytest.mark.parametrize("page", PAGES)
def test_the_page_opens_with_the_warning(page: str) -> None:
    """Each page carries the admonition, in both languages."""
    pt = (ROOT / "docs" / f"{page}.md").read_text(encoding="utf-8")
    en = (ROOT / "docs" / f"{page}.en.md").read_text(encoding="utf-8")
    assert PT_TITLE in pt
    assert EN_TITLE in en


def test_the_license_page_quotes_insightface() -> None:
    """The models page shows the original words, not only a summary."""
    for name in ("models.md", "models.en.md"):
        text = flat((ROOT / "docs" / name).read_text(encoding="utf-8"))
        assert QUOTE in text, name


def test_the_readme_carries_the_warning() -> None:
    """The README is what PyPI and GitHub show first."""
    text = flat((ROOT / "README.md").read_text(encoding="utf-8"))
    assert "[!WARNING]" in text
    assert "default weights are for internal, non-commercial use only" in text
    assert QUOTE in text


@pytest.mark.parametrize("module", [tempest_faces, tempest_faces.models])
def test_the_docstring_carries_the_warning(module: object) -> None:
    """``help(tempest_faces.models)`` says it too."""
    text = flat(module.__doc__ or "")
    assert ".. warning::" in text
    assert "default weights are for internal, non-commercial use only" in text
    assert QUOTE in text


def test_the_guard_fires_without_the_notice() -> None:
    """The docstring the SDK shipped, which named no license, is caught."""
    shipped = (
        "The ONNX models the face pipeline runs, and fetching them. Neither is "
        "bundled, and ``ensure_models`` fetches them once into a cache."
    )
    assert QUOTE not in flat(shipped)
    assert QUOTE in flat("for\n> non-commercial\n> research only")
