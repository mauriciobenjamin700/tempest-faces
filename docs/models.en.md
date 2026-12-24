---
description: "Which license the weights tempest-faces downloads carry, how to pick buffalo_s or buffalo_l, fetch them at build time and use other ONNX weights."
---

# Weights and license

The package ships the **code** of the pipeline. The **weights** — the two
ONNX models that detect and recognize — are downloaded on first use, from an
InsightFace release on GitHub. They are different things, under different
licenses.

!!! warning "The default weights are for internal, non-commercial use"
    `buffalo_s` (the default) and `buffalo_l` are InsightFace models. Their
    README, read on 2026-12-24, says
    ([python-package](https://github.com/deepinsight/insightface/tree/master/python-package#license)):

    > The library code is released under the MIT License, for academic and
    > commercial use. The pretrained models provided with this library are for
    > non-commercial research only, whether downloaded automatically or
    > manually.

    So do not use the default weights in a commercial product or service.
    "Internal" alone is not enough: internal use that is part of a commercial
    activity is also outside "non-commercial research only".

    For commercial use, ask InsightFace for a license
    (`recognition-oss-pack@insightface.ai`) or [use other
    weights](#using-other-weights). The MIT license of this package does
    **not** cover the weights.

The search for openly licensed weights, to become the default, is issue
[tempest-fastapi-sdk#1242](https://github.com/mauriciobenjamin700/tempest-fastapi-sdk/issues/1242).

## The two built-in packs

| pack | constant | size | same person | diff max | gap |
| --- | --- | --- | --- | --- | --- |
| **`buffalo_s`** (default) | `LIGHT_PACK` | **16 MB** | 0.898–0.991 (n=30) | 0.285 (n=15) | 0.614 |
| `buffalo_l` | `LARGE_PACK` | 191 MB | 0.932–0.992 (n=29) | 0.231 (n=15) | 0.701 |

Measured with `scripts/face_separation.py`
([how](recognition.md#the-measured-margin)). In the same process, on CPU,
detection with the large pack took about 8 times longer per image. Its `n=29`
is one 112×112 crop where it found no face.

```python
from tempest_faces import LARGE_PACK, LIGHT_PACK, FaceRecognizer

print(FaceRecognizer().pack is LIGHT_PACK)  # True
print(FaceRecognizer(pack="buffalo_l").pack is LARGE_PACK)  # True
```

Building a `FaceRecognizer` downloads and loads nothing; that happens on the
first call, or on `load()`.

### Choosing through the environment

`TEMPEST_FACE_PACK` changes the default pack of the whole process, without
touching the code:

```bash
TEMPEST_FACE_PACK=buffalo_l
```

It applies to a `FaceRecognizer()` and an `ensure_models()` that receive no
`pack=`. An explicit `pack=` always wins over the variable, and an unknown name
raises `ValueError` with the list of the ones that exist.

```python
import os

from tempest_faces import FaceRecognizer, default_pack

os.environ["TEMPEST_FACE_PACK"] = "buffalo_l"
print(default_pack().name)  # buffalo_l
print(FaceRecognizer().pack.name)  # buffalo_l
print(FaceRecognizer(pack="buffalo_s").pack.name)  # buffalo_s
```

## Fetching at build time

```python
# docs-example: skip (downloads the model pack)
from tempest_faces import ensure_models

detector, recognizer = ensure_models()
print(detector, recognizer)
```

Leaving it to the first request makes one user pay the download inside their
timeout. The cache lives in `~/.cache/tempest/faces`;
`TEMPEST_FACE_MODEL_DIR` points it elsewhere, such as an image layer or a
mounted volume.

Both built-in packs pin the SHA-256 of each model, and `ensure_models` checks
the file every time it resolves it — freshly extracted or already cached —
raising `OSError` on a mismatch. A model that fails on extraction is never
written to the cache. So a model swapped in the third-party release, or a
cache another process wrote to, fails loudly instead of changing what
recognition matches.

## Using other weights

A pack is a `FaceModelPack`: the URL of a zip and the names of the two models
inside it. Pass yours in `pack=`:

```python
from tempest_faces import FaceModelPack, FaceRecognizer

MY_PACK: FaceModelPack = FaceModelPack(
    name="my_pack",
    url="https://models.example.com/my_pack.zip",
    detector="detector.onnx",
    recognizer="recognizer.onnx",
    embedding_dimensions=512,
    megabytes=20,
    detector_sha256="0" * 64,
    recognizer_sha256="0" * 64,
)

print(FaceRecognizer(pack=MY_PACK).pack.name)  # my_pack
```

Replace the two digests with the `sha256sum` of your files. Without them (the
default is `None`) the file is not checked.

With `register_pack` the pack works by name, in `pack=` and in
`TEMPEST_FACE_PACK`:

```python
from tempest_faces import FaceModelPack, FaceRecognizer, register_pack

register_pack(
    FaceModelPack(
        name="my_pack",
        url="https://models.example.com/my_pack.zip",
        detector="detector.onnx",
        recognizer="recognizer.onnx",
        embedding_dimensions=512,
        megabytes=20,
    )
)
print(FaceRecognizer(pack="my_pack").pack.name)  # my_pack
```

Call it at process startup, before the first `FaceRecognizer`. A name already
used by other weights is refused with `ValueError`: `buffalo_s` always means
the same models.

When the models are already on disk, point at the paths and nothing is
downloaded:

```python
from tempest_faces import FaceRecognizer

recognizer = FaceRecognizer(
    detector_model="/models/detector.onnx",
    recognizer_model="/models/recognizer.onnx",
)
print(recognizer.is_loaded)  # False
```

!!! info "The format the models must have"
    The pipeline decodes the output of an **SCRFD** detector and feeds an
    **ArcFace**-family recognizer:

    - detector: `[1, 3, 640, 640]` RGB input; nine outputs, in the order
      scores, boxes and landmarks, each group at strides 8, 16 and 32, with
      two anchors per location;
    - recognizer: `[1, 3, 112, 112]` RGB input, with the face aligned to the
      ArcFace template; `[1, N]` output.

    A detector of another architecture (YuNet, RetinaFace) does not work by
    swapping the file alone.

## Changing the pack invalidates stored vectors

Each recognizer has its own vector space. The same photo, embedded with
`buffalo_s` and with `buffalo_l`, scored between **−0.139 and 0.028** on the
six portraits of the script: "different" people. And both have 512
dimensions, so `compare_faces` has no way to refuse.

!!! tip "Whoever stores vectors pins the pack by name"
    Store `recognizer.pack.name` next to the vector and pass `pack=`
    explicitly. The default may move to openly licensed weights in a future
    version, and with the name pinned that changes nothing for you. When you
    change packs, embed every vector again.

## Why not the `insightface` package

It packages this pipeline. Measured on Python 3.12 with `insightface` 2.2
(2026-12-24): 22 packages and 611 MB installed, and the `opencv-python` it
requires does not import in `python:3.12-slim`, for lack of `libxcb.so.1`.
`tempest-faces[onnx]` is 19 packages and 160 MB, and runs in that image
without installing anything from the system.

## Recap

- Code: MIT. Default weights: **internal, non-commercial use**.
- Commercial use: an InsightFace license or your own weights in `pack=`.
- `pack=` at the call, `TEMPEST_FACE_PACK` for the process, `register_pack` to
  name your own weights.
- `ensure_models()` at build time; `TEMPEST_FACE_MODEL_DIR` picks the cache.
- Storing vectors? Pin the pack by name.
