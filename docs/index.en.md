---
description: "What tempest-faces is: face detection and recognition on ONNX Runtime, with no web framework, no OpenCV and no system library."
---

# tempest-faces

**Face detection and recognition on ONNX Runtime, without a web framework.**

The package finds the faces of an image, aligns each one and turns it into a
comparable vector. It imports no FastAPI, Starlette, SQLAlchemy or Alembic,
and runs the same in a FastAPI service, a Django view or a script.

!!! warning "The default weights are for internal, non-commercial use"
    The code is MIT. The weights downloaded by default belong to InsightFace,
    released for non-commercial research only. Commercial use needs a license
    from InsightFace or [other weights](models.md#using-other-weights). Read
    [Weights and license](models.md) before going to production.

```python
# docs-example: skip (needs a photo and the model pack)
import asyncio

from tempest_faces import FaceRecognizer, compare_faces


async def main() -> None:
    """Compare the people of two photos."""
    recognizer = FaceRecognizer()
    ana = await recognizer.embed_face("ana.jpg")
    other = await recognizer.embed_face("other.jpg")
    print(compare_faces(ana, other) >= recognizer.threshold)


asyncio.run(main())
```

!!! danger "A face vector is biometric data"
    Under Brazil's LGPD it is sensitive personal data, and needs specific,
    highlighted consent. See [Face recognition](recognition.md).

!!! info "Coming from `tempest-fastapi-sdk`?"
    This package is `tempest_fastapi_sdk.faces`, with the same names. See
    [Coming from tempest-fastapi-sdk](from-sdk.md).

## What is in it

Every public name comes from the root, `tempest_faces`:

| Theme | Main names |
| --- | --- |
| [Face recognition](recognition.md) | `FaceRecognizer`, `compare_faces`, `DetectedFace`, `DEFAULT_MATCH_THRESHOLD` |
| [Weights and license](models.md) | `FaceModelPack`, `LIGHT_PACK`, `LARGE_PACK`, `register_pack`, `ensure_models` |
| [Reference](reference.md) | also `FaceDetector`, `align_face`, `similarity_transform` |

## Where to start

1. [Installation](installation.md).
2. [Weights and license](models.md) — what you may do with the default.
3. [Face recognition](recognition.md) — detect, embed, compare.

## Recap

- `tempest-faces` = `tempest_fastapi_sdk.faces` without the web framework.
- Base: `pydantic` and `tempest-common`; inference comes in the `[onnx]`
  extra.
- Default weights: **internal, non-commercial use**.
