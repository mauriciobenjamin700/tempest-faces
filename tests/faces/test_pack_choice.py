"""The weights are a choice: per call, per process, or registered by name.

The default pack may move to openly licensed weights (issue #1242 of
``tempest-fastapi-sdk``). What keeps that from being a break is that the
choice has a place to live outside the code that recognizes faces, and that a
name, once registered, keeps meaning the same weights.
"""

from __future__ import annotations

import dataclasses
import inspect
from collections.abc import Iterator

import pytest

from tempest_faces import (
    LARGE_PACK,
    LIGHT_PACK,
    PACKS,
    FaceModelPack,
    FaceRecognizer,
    default_pack,
    ensure_models,
    models,
    register_pack,
    resolve_pack,
)

OPEN_PACK: FaceModelPack = FaceModelPack(
    name="open_pack",
    url="https://models.example.com/open_pack.zip",
    detector="detector.onnx",
    recognizer="recognizer.onnx",
    embedding_dimensions=256,
    megabytes=10,
)


@pytest.fixture(autouse=True)
def _clean_choice(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """Run each test without the variable and with the built-in registry.

    Args:
        monkeypatch (pytest.MonkeyPatch): Restores the environment.

    Yields:
        None: Control to the test.
    """
    monkeypatch.delenv("TEMPEST_FACE_PACK", raising=False)
    before = dict(models._REGISTRY)
    yield
    models._REGISTRY.clear()
    models._REGISTRY.update(before)


class TestDefaultPack:
    def test_without_the_variable_it_is_the_light_one(self) -> None:
        """Nothing changes for whoever sets nothing."""
        assert default_pack() is LIGHT_PACK
        assert FaceRecognizer().pack is LIGHT_PACK
        assert resolve_pack() is LIGHT_PACK

    def test_the_variable_picks_the_pack(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """A deployment changes the weights without touching the code."""
        monkeypatch.setenv("TEMPEST_FACE_PACK", "buffalo_l")
        assert default_pack() is LARGE_PACK
        assert FaceRecognizer().pack is LARGE_PACK

    def test_an_empty_variable_is_an_unset_one(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """``TEMPEST_FACE_PACK=`` in an env file means no choice."""
        monkeypatch.setenv("TEMPEST_FACE_PACK", "")
        assert default_pack() is LIGHT_PACK

    def test_an_explicit_pack_wins(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """Code that stores vectors pins its pack whatever the variable says."""
        monkeypatch.setenv("TEMPEST_FACE_PACK", "buffalo_l")
        assert FaceRecognizer(pack="buffalo_s").pack is LIGHT_PACK
        assert FaceRecognizer(pack=LIGHT_PACK).pack is LIGHT_PACK

    def test_a_typo_names_the_variable(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """The error points at the environment, not at a call nobody wrote."""
        monkeypatch.setenv("TEMPEST_FACE_PACK", "buffalo_xl")
        with pytest.raises(ValueError, match=r"TEMPEST_FACE_PACK.*buffalo_l"):
            FaceRecognizer()

    def test_ensure_models_follows_it(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: object
    ) -> None:
        """The build step fetches the pack the service will load."""
        seen: list[str] = []

        def refuse(url: str, destination: object) -> None:
            seen.append(url)
            raise OSError("no network in this test")

        monkeypatch.setattr(models, "_download", refuse)
        monkeypatch.setenv("TEMPEST_FACE_PACK", "buffalo_l")
        with pytest.raises(OSError, match="no network"):
            ensure_models(cache_dir=str(tmp_path))
        assert seen == [LARGE_PACK.url]


class TestRegisterPack:
    def test_a_registered_pack_resolves_by_name(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """By string, in :data:`PACKS` and through the variable."""
        register_pack(OPEN_PACK)
        assert resolve_pack("open_pack") is OPEN_PACK
        assert PACKS["open_pack"] is OPEN_PACK
        monkeypatch.setenv("TEMPEST_FACE_PACK", "open_pack")
        assert FaceRecognizer().pack is OPEN_PACK

    def test_registering_the_same_pack_twice_is_fine(self) -> None:
        """A module imported by two paths registers twice."""
        register_pack(OPEN_PACK)
        register_pack(dataclasses.replace(OPEN_PACK))
        assert resolve_pack("open_pack") == OPEN_PACK

    def test_a_name_never_changes_weights(self) -> None:
        """Replacing ``buffalo_s`` would mix two vector spaces under one name."""
        impostor = dataclasses.replace(LIGHT_PACK, url="https://example.com/x.zip")
        with pytest.raises(ValueError, match="buffalo_s"):
            register_pack(impostor)
        assert resolve_pack("buffalo_s") is LIGHT_PACK


def test_the_sdk_calls_still_type_and_bind() -> None:
    """Every call written against the SDK's signature binds here.

    ``pack`` was ``FaceModelPack | str = LIGHT_PACK`` there; it accepts the
    same values here, and leaving it out resolves to the same pack.
    """
    signature = inspect.signature(FaceRecognizer)
    signature.bind(pack=LIGHT_PACK)
    signature.bind(pack="buffalo_l", threshold=0.6)
    inspect.signature(ensure_models).bind(LIGHT_PACK, "/tmp/cache")
    inspect.signature(resolve_pack).bind("buffalo_s")
