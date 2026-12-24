"""Smoke test of an installed wheel, run by ``make smoke`` in a clean venv.

Run it with ``python -I`` from the venv the wheel went into, so the checkout
is not on ``sys.path`` and every import resolves from the installed copy.

Checks, in order: FastAPI, Starlette, SQLAlchemy and Alembic are refused at
import and none of them is installed; neither are the ``[onnx]`` runtimes,
since the base wheel has to import without them; every module of the wheel
imports; every exported name resolves; the recognizer builds without loading a
model and the built-in packs carry their digests.
"""

from __future__ import annotations

import importlib
import importlib.abc
import importlib.machinery
import importlib.util
import pkgutil
import sys
from collections.abc import Sequence
from types import ModuleType

BLOCKED: frozenset[str] = frozenset({"fastapi", "starlette", "sqlalchemy", "alembic"})
"""Top-level packages refused at import and required to be absent."""

EXTRA_ONLY: frozenset[str] = frozenset({"onnxruntime", "PIL", "numpy"})
"""Runtimes of the ``[onnx]`` extra, required to be absent from the base."""

MIN_MODULES: int = 5
"""Fewest modules the wheel must carry (the 0.1.0 count, measured)."""


class Refuse(importlib.abc.MetaPathFinder):
    """Meta-path finder that refuses every :data:`BLOCKED` package."""

    def find_spec(
        self,
        fullname: str,
        path: Sequence[str] | None,
        target: ModuleType | None = None,
    ) -> importlib.machinery.ModuleSpec | None:
        """Refuse a blocked package, let anything else through.

        Args:
            fullname (str): Dotted name being imported.
            path (Sequence[str] | None): Parent package path.
            target (ModuleType | None): Module being reloaded.

        Returns:
            importlib.machinery.ModuleSpec | None: Always ``None`` for
            packages that are not blocked.

        Raises:
            ImportError: When ``fullname`` is under a blocked package.
        """
        if fullname.split(".", 1)[0] in BLOCKED:
            raise ImportError(f"blocked framework import: {fullname}")
        return None


def main() -> None:
    """Run every check and print the version.

    Raises:
        AssertionError: When a check fails.
    """
    assert all(importlib.util.find_spec(name) is None for name in BLOCKED), (
        "a framework is installed with the base wheel"
    )
    assert all(importlib.util.find_spec(name) is None for name in EXTRA_ONLY), (
        "an [onnx] runtime is installed with the base wheel"
    )
    sys.meta_path.insert(0, Refuse())

    import tempest_faces

    modules = [
        info.name
        for info in pkgutil.walk_packages(
            tempest_faces.__path__, prefix="tempest_faces."
        )
    ]
    for name in modules:
        importlib.import_module(name)
    assert len(modules) >= MIN_MODULES, modules
    missing = [
        name for name in tempest_faces.__all__ if not hasattr(tempest_faces, name)
    ]
    assert missing == [], missing

    from tempest_faces import PACKS, FaceRecognizer, resolve_pack

    recognizer = FaceRecognizer()
    assert recognizer.is_loaded is False, "construction loaded the models"
    assert recognizer.pack is resolve_pack("buffalo_s"), recognizer.pack
    assert all(
        pack.detector_sha256 and pack.recognizer_sha256 for pack in PACKS.values()
    ), "a built-in pack has no digest"
    leaked = sorted(BLOCKED & {name.split(".", 1)[0] for name in sys.modules})
    assert leaked == [], f"framework imported: {leaked}"
    print("Smoke OK (base) · version =", tempest_faces.__version__)


if __name__ == "__main__":
    main()
