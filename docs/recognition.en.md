---
description: "Use to detect faces and compare whether two photos show the same person with FaceRecognizer: weight license, LGPD, threshold and measured margin."
---

# Face recognition

Finds faces in an image and turns each one into a comparable vector — enough
to count people in a photo, locate the face to crop, or tell whether two
photos show the same person.

!!! warning "The default weights are for internal, non-commercial use"
    The code of this package is MIT. The weights it downloads by default
    (`buffalo_s` and `buffalo_l`) belong to InsightFace, which releases them
    for non-commercial research only. Commercial use needs a license from
    InsightFace or [other weights](models.md#using-other-weights). The license
    text is in [Weights and license](models.md).

!!! danger "This is biometric data. Read before storing it."
    A face vector identifies a person the way a fingerprint template does.
    Under Brazil's LGPD it is **sensitive personal data** (Art. 5, II), and
    processing it needs consent that is **specific and highlighted** for
    that purpose (Art. 11, I) — general terms of service do not cover it.

    This package **produces** the vectors. Storing them is a decision with
    obligations attached: recorded consent, deletion on request, and never
    keeping the original image longer than needed.

!!! info "Required extra"
    ```bash
    uv add "tempest-faces[onnx]"
    ```
    Brings `onnxruntime`, `pillow` and `numpy`. See
    [Installation](installation.md).

## Your first recognition

```python title="faces.py"
# docs-example: skip (needs a photo and the model pack)
import asyncio

from tempest_faces import FaceRecognizer, compare_faces


async def main() -> None:
    """Count the faces of a photo and compare the first two."""
    recognizer = FaceRecognizer()
    faces = await recognizer.recognize("group.jpg")
    print(f"{len(faces)} faces")
    for face in faces:
        width, height = face.box.width, face.box.height
        print(f"  {width:.0f}x{height:.0f}px  conf={face.confidence:.2f}")
    if len(faces) >= 2:
        print("similarity:", compare_faces(faces[0].embedding, faces[1].embedding))


asyncio.run(main())
```

Faces come back **largest first** — the subject of a photo is usually the
biggest face in it, so a caller taking `faces[0]` gets what they meant.

## Detecting without touching biometrics

```python
# docs-example: skip (needs a photo and the model pack)
from tempest_faces import FaceRecognizer


async def has_one_face(path: str) -> bool:
    """Check that the image holds exactly one face."""
    faces = await FaceRecognizer().detect(path)
    return len(faces) == 1
```

`detect()` returns the box, the score and the landmarks — and **no vector**.
For "is there a face here", "how many people" or "where do I crop the
thumbnail", it is cheaper and touches no biometric data.

## Comparing two photos

```python
# docs-example: skip (needs two photos and the model pack)
from tempest_faces import FaceRecognizer, compare_faces


async def same_person(first: str, second: str) -> bool:
    """Whether two photos show the same person."""
    recognizer = FaceRecognizer()
    left = await recognizer.embed_face(first)
    right = await recognizer.embed_face(second)
    return compare_faces(left, right) >= recognizer.threshold
```

`embed_face()` takes the largest face and **refuses** (`ValueError`) when
there is none, or when it is too small — because at enrolment time a bad
vector is not a bad answer, it is a permanently wrong profile.

`compare_faces()` is the cosine similarity, and it refuses vectors of
different lengths:

```python
from tempest_faces import DEFAULT_MATCH_THRESHOLD, compare_faces

print(compare_faces([1.0, 0.0], [1.0, 0.0]))  # 1.0
print(compare_faces([1.0, 0.0], [0.0, 1.0]))  # 0.0
print(DEFAULT_MATCH_THRESHOLD)  # 0.45

try:
    compare_faces([1.0, 0.0], [1.0, 0.0, 0.0])
except ValueError as error:
    print(type(error).__name__)  # ValueError
```

### The measured margin

Run it yourself, from the repository root:

```bash
uv run --with "tempest-agents[local,image]" python scripts/face_separation.py
```

The script generates six portraits with `sdxl-turbo` at fixed seeds (1000 to
1005) and measures both ends — the same face under five transformations, and
the 15 pairs of different faces. The faces are generated rather than
photographed for two reasons: it ships nobody's real biometrics, and it puts
the measurement's **input** in the repository instead of on somebody's disk.

With the default pack (`buffalo_s`), `n=30` positive comparisons and `n=15`
negative:

| comparison | similarity |
| --- | --- |
| same person (re-encoded jpeg q40) | 0.974–0.990 |
| same person (rescaled 50%) | 0.968–0.991 |
| same person (rotated 8°) | 0.948–0.984 |
| same person (mirrored) | 0.938–0.971 |
| same person (tight 112×112 crop) | 0.898–0.974 |
| **different people (15 pairs)** | **max 0.285** |

The default threshold is **0.45**, with a **0.614** gap between the worst
positive and the best negative.

!!! warning "This is the easy end of the range"
    A generated portrait is frontal, evenly lit and unoccluded. Expect lower
    scores from a face that is small, turned or badly lit, and that is where
    the threshold stops being a free choice. Measure with your own photos.

!!! warning "Raise the threshold to grant access"
    Where recognition unlocks something, the expensive error stops being "did
    not recognise" and becomes "recognised the wrong person" — and then a
    stricter threshold trades that for asking the person to try again.

## Details that bite

**A small face is detected but gets no vector.** Below 40 px on a side
(`MIN_FACE_PIXELS`) the aligned crop is mostly interpolation, and the vector
would describe the upscaling rather than the person. The face comes back with
an empty `embedding`, so a caller can tell "nobody recognisable" from "no
face".

**A tight crop needs a margin.** The detector needs context around a face. On
the six portraits of the script, cropped to 112×112, it found a face in
**one** of them without a margin and in all **six** with the 20% margin
(`TIGHT_CROP_MARGIN`) — so the module adds the margin itself.

**Alignment is not a refinement.** The recognition models were trained with
eyes, nose and mouth corners at fixed positions. That is why the pipeline
aligns every face (`align_face`) before embedding it.

**Unloading does not pull the models from under a call.** With
`idle_unload_seconds`, `unload_if_idle()` frees the models only when nothing
uses them: during a `recognize()` `seconds_idle` reads `0.0` and the answer
is `False`. An `unload()` mid-call waits for it to finish, and several
simultaneous first calls load the models **once**.

## Recap

- `FaceRecognizer.recognize()` detects and embeds; `detect()` only detects
  and touches no biometrics; `embed_face()` is the enrolment shape and
  refuses bad input.
- Measured margin (`scripts/face_separation.py`, default pack): 0.898–0.991
  same person (n=30) against max 0.285 for different ones (n=15). Default
  threshold 0.45; raise it to grant access.
- A face vector is **sensitive biometric data** — storing it has
  obligations.
- The default weights are for **internal, non-commercial use**.

Next: [Weights and license](models.md).
