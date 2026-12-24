# tempest-faces

> **Docs:** [PT-BR](https://mauriciobenjamin700.github.io/tempest-faces/) · [EN-US](https://mauriciobenjamin700.github.io/tempest-faces/en/)

Framework-free face detection and recognition on ONNX Runtime: SCRFD
detection, five-point alignment, ArcFace embeddings and model packs pinned by
SHA-256. No FastAPI, Starlette, SQLAlchemy or Alembic, no OpenCV, no torch and
no system library.

> [!WARNING]
> **The default weights are for internal, non-commercial use only.** The code
> of this package is MIT, but the `buffalo_s` and `buffalo_l` weights it
> downloads belong to [InsightFace](https://github.com/deepinsight/insightface),
> whose README (read on 2026-12-24) says: *"The pretrained models provided with
> this library are for non-commercial research only, whether downloaded
> automatically or manually."* Commercial use needs a license from InsightFace
> (`recognition-oss-pack@insightface.ai`) or
> [other weights](https://mauriciobenjamin700.github.io/tempest-faces/en/models/#using-other-weights).

> [!CAUTION]
> **A face vector is biometric data.** Under Brazil's LGPD it is sensitive
> personal data (Art. 5, II), and processing it needs specific, highlighted
> consent (Art. 11, I).

## Install

```bash
uv add "tempest-faces[onnx]"
```

Python 3.12+. The base depends on `pydantic` and `tempest-common` only; the
`[onnx]` extra brings `onnxruntime`, `pillow` and `numpy`, which inference
needs. The default weights (16 MB) are downloaded on first use.

## Example

```python
# docs-example: skip (needs a photo and the model pack)
import asyncio

from tempest_faces import FaceRecognizer, compare_faces


async def main() -> None:
    """Count the faces of a photo and compare the first two."""
    recognizer = FaceRecognizer()
    faces = await recognizer.recognize("group.jpg")
    print(len(faces), "faces")
    if len(faces) >= 2:
        score = compare_faces(faces[0].embedding, faces[1].embedding)
        print("same person" if score >= recognizer.threshold else "different people")


asyncio.run(main())
```

Choosing the weights is one argument, or the `TEMPEST_FACE_PACK` variable for
the whole process:

```python
from tempest_faces import FaceRecognizer

print(FaceRecognizer().pack.name)  # buffalo_s
print(FaceRecognizer(pack="buffalo_l").pack.name)  # buffalo_l
```

`register_pack` gives your own weights a name. Code that stores vectors should
name its pack: vectors from two packs cannot be compared.

## What is in it

Every public name is exported from the `tempest_faces` root.

| Theme | Main names |
| --- | --- |
| Recognition | `FaceRecognizer`, `compare_faces`, `DEFAULT_MATCH_THRESHOLD`, `DetectedFace` |
| Detection only | `FaceRecognizer.detect`, `FaceDetector`, `BoundingBox` |
| Weights | `FaceModelPack`, `LIGHT_PACK`, `LARGE_PACK`, `register_pack`, `default_pack`, `ensure_models` |
| Geometry | `align_face`, `similarity_transform`, `ARCFACE_TEMPLATE` |

## Coming from tempest-fastapi-sdk

This is `tempest_fastapi_sdk.faces`, with the same names. A service that uses
the SDK changes nothing: the design is for the SDK to depend on
`tempest-faces` and re-export the same objects. See
[Coming from tempest-fastapi-sdk](https://mauriciobenjamin700.github.io/tempest-faces/en/from-sdk/).

## Development

```bash
make install     # uv sync with the [onnx] extra and the docs group
make check       # ruff + format check + mypy --strict + pytest
make docs-build  # mkdocs build --strict, both locales
make smoke       # build the wheel, install it in a clean venv, import everything
```

Releases run locally (`make release`, `make publish`, `make docs-deploy`);
nothing depends on GitHub Actions.

## License

MIT, for the code. The model weights are not part of this package and carry
their own license; see the warning at the top.
