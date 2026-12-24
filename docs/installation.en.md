---
description: "How to install tempest-faces with uv or pip, what the [onnx] extra brings and how to check that no framework came along."
---

# Installation

```bash
uv add "tempest-faces[onnx]"
```

or

```bash
pip install "tempest-faces[onnx]"
```

Python 3.12 or newer.

!!! warning "The default weights are for internal, non-commercial use"
    The first use downloads 16 MB of InsightFace weights, released for
    non-commercial research only. See [Weights and license](models.md).

## What comes with it

| Package | Where | What for |
| --- | --- | --- |
| `pydantic` | base | `DetectedFace`, `BoundingBox`, `FaceMatch` |
| `tempest-common` | base | `BaseSchema`, `ModelLifecycle`, `decode_image` |
| `onnxruntime` | `[onnx]` | running the two models |
| `pillow` | `[onnx]` | opening the image and aligning the face |
| `numpy` | `[onnx]` | decoding the detection and comparing vectors |

Without the extra, `import tempest_faces` works, and the first detection
raises `ImportError` with the install command. That lets another package
import the types without loading ONNX Runtime.

No system library: recognition runs in `python:3.12-slim` as it comes.

## Checking the installation

```python
import sys

from tempest_faces import FaceRecognizer

recognizer = FaceRecognizer()
print(recognizer.is_loaded)  # False
print(recognizer.pack.name)  # buffalo_s
print(sorted({"fastapi", "sqlalchemy", "onnxruntime"} & set(sys.modules)))  # []
```

Building it downloads and loads no model, and ONNX Runtime is imported only
when the model loads.

## Recap

- `uv add "tempest-faces[onnx]"`.
- Base: `pydantic` and `tempest-common`. Inference: the `[onnx]` extra.
- Web framework and database belong to your project, not to the package.
