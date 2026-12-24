"""Face detection and recognition on ONNX Runtime, without a web framework.

    from tempest_faces import FaceRecognizer, compare_faces

    recognizer = FaceRecognizer()
    faces = await recognizer.recognize("group.jpg")
    print(len(faces), "faces")
    print(compare_faces(faces[0].embedding, faces[1].embedding))

Inference needs the ``[onnx]`` extra (``onnxruntime`` + ``pillow`` + ``numpy``) and
**no system libraries**. The models are fetched on first use — 16 MB for
the default pack — and ``ensure_models()`` moves that into a build step.

.. warning::
    **The default weights are for internal, non-commercial use only.** The
    code of this package is MIT, but the ``buffalo_s`` and ``buffalo_l``
    packs it downloads belong to InsightFace, whose README (read on
    2026-12-24) says: "The pretrained models provided with this library are
    for non-commercial research only, whether downloaded automatically or
    manually." Commercial use needs a license from InsightFace
    (recognition-oss-pack@insightface.ai) or other weights
    (:mod:`tempest_faces.models`).

**A face embedding is biometric data.** Under Brazil's LGPD it is
sensitive personal data (Art. 5, II) whose processing needs specific,
highlighted consent (Art. 11, I). This module produces the vectors;
storing them is a decision with obligations attached, and the recipe
covers what they are.
"""

from tempest_faces.detector import (
    DEFAULT_NMS_THRESHOLD as DEFAULT_NMS_THRESHOLD,
)
from tempest_faces.detector import (
    DEFAULT_SCORE_THRESHOLD as DEFAULT_SCORE_THRESHOLD,
)
from tempest_faces.detector import DETECT_SIZE as DETECT_SIZE
from tempest_faces.detector import MIN_DETECT_PIXELS as MIN_DETECT_PIXELS
from tempest_faces.detector import TIGHT_CROP_MARGIN as TIGHT_CROP_MARGIN
from tempest_faces.detector import FaceDetector as FaceDetector
from tempest_faces.geometry import ARCFACE_TEMPLATE as ARCFACE_TEMPLATE
from tempest_faces.geometry import FACE_SIZE as FACE_SIZE
from tempest_faces.geometry import align_face as align_face
from tempest_faces.geometry import (
    similarity_transform as similarity_transform,
)
from tempest_faces.models import LARGE_PACK as LARGE_PACK
from tempest_faces.models import LIGHT_PACK as LIGHT_PACK
from tempest_faces.models import PACKS as PACKS
from tempest_faces.models import FaceModelPack as FaceModelPack
from tempest_faces.models import default_cache_dir as default_cache_dir
from tempest_faces.models import default_pack as default_pack
from tempest_faces.models import ensure_models as ensure_models
from tempest_faces.models import register_pack as register_pack
from tempest_faces.models import resolve_pack as resolve_pack
from tempest_faces.recognizer import (
    DEFAULT_MATCH_THRESHOLD as DEFAULT_MATCH_THRESHOLD,
)
from tempest_faces.recognizer import MIN_FACE_PIXELS as MIN_FACE_PIXELS
from tempest_faces.recognizer import FaceRecognizer as FaceRecognizer
from tempest_faces.recognizer import compare_faces as compare_faces
from tempest_faces.schemas import BoundingBox as BoundingBox
from tempest_faces.schemas import DetectedFace as DetectedFace
from tempest_faces.schemas import FaceMatch as FaceMatch

__version__: str = "0.1.0"

__all__: list[str] = [
    "ARCFACE_TEMPLATE",
    "DEFAULT_MATCH_THRESHOLD",
    "DEFAULT_NMS_THRESHOLD",
    "DEFAULT_SCORE_THRESHOLD",
    "DETECT_SIZE",
    "FACE_SIZE",
    "LARGE_PACK",
    "LIGHT_PACK",
    "MIN_DETECT_PIXELS",
    "MIN_FACE_PIXELS",
    "PACKS",
    "TIGHT_CROP_MARGIN",
    "BoundingBox",
    "DetectedFace",
    "FaceDetector",
    "FaceMatch",
    "FaceModelPack",
    "FaceRecognizer",
    "__version__",
    "align_face",
    "compare_faces",
    "default_cache_dir",
    "default_pack",
    "ensure_models",
    "register_pack",
    "resolve_pack",
    "similarity_transform",
]
