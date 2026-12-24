---
description: "For users of tempest_fastapi_sdk.faces: the import mapping, the [onnx] extra in place of [faces] and what stays the same."
---

# Coming from tempest-fastapi-sdk

`tempest_fastapi_sdk.faces` lives here now. If your service uses the SDK,
**change nothing**: the design is for the SDK to depend on `tempest-faces` and
keep exporting the same names, as the same objects.

Install `tempest-faces` directly when the project does **not** use the SDK — a
Django project, a worker, a script.

| In the SDK | Here |
| --- | --- |
| `from tempest_fastapi_sdk.faces import X` | `from tempest_faces import X` |
| `tempest_fastapi_sdk.faces.<module>` | `tempest_faces.<module>` (same module name) |
| `[faces]` extra | `[onnx]` extra |
| `scripts/face_separation.py` | the same script, in this repository |

## What changed

- The `ImportError` raised without the runtime tells you to install
  `tempest-faces[onnx]`.
- The documentation states the license of the weights: the default ones are
  for **internal, non-commercial use**. The weights are the same as before,
  and so is their license. See [Weights and license](models.md).
- The default pack can now also be picked with `TEMPEST_FACE_PACK`, and
  `register_pack` names your own weights
  ([Weights and license](models.md#choosing-through-the-environment)). Without
  the variable, the default is the one from before.

The model cache stays in `~/.cache/tempest/faces` and
`TEMPEST_FACE_MODEL_DIR` still applies, so nothing is downloaded again. Stored
vectors stay comparable: same weights, same code.

## Recap

- In the SDK, nothing changes.
- Outside it, replace `tempest_fastapi_sdk.faces` with `tempest_faces` and the
  `[faces]` extra with `[onnx]`.
