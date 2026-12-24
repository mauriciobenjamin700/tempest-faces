---
description: "O que é o tempest-faces: detecção e reconhecimento facial em ONNX Runtime, sem framework web, sem OpenCV e sem biblioteca de sistema."
---

# tempest-faces

**Detecção e reconhecimento facial em ONNX Runtime, sem framework web.**

O pacote acha os rostos de uma imagem, alinha cada um e gera um vetor
comparável. Não importa FastAPI, Starlette, SQLAlchemy nem Alembic, e roda
igual num serviço FastAPI, numa view Django ou num script.

!!! warning "Os pesos padrão são para uso interno e não comercial"
    O código é MIT. Os pesos baixados por padrão são do InsightFace, liberados
    só para pesquisa não comercial. Uso comercial exige licença do InsightFace
    ou [outros pesos](models.md#usar-outros-pesos). Leia
    [Pesos e licença](models.md) antes de pôr em produção.

```python
# docs-example: skip (needs a photo and the model pack)
import asyncio

from tempest_faces import FaceRecognizer, compare_faces


async def main() -> None:
    """Compara as pessoas de duas fotos."""
    recognizer = FaceRecognizer()
    ana = await recognizer.embed_face("ana.jpg")
    outra = await recognizer.embed_face("outra.jpg")
    print(compare_faces(ana, outra) >= recognizer.threshold)


asyncio.run(main())
```

!!! danger "Vetor de rosto é dado biométrico"
    Pela LGPD é dado pessoal sensível, e exige consentimento específico e
    destacado. Veja [Reconhecimento facial](recognition.md).

!!! info "Você vem do `tempest-fastapi-sdk`?"
    Este pacote é o `tempest_fastapi_sdk.faces`, com os mesmos nomes. Veja
    [Vindo do tempest-fastapi-sdk](from-sdk.md).

## O que tem aqui

Todo nome público sai da raiz, `tempest_faces`:

| Tema | Nomes principais |
| --- | --- |
| [Reconhecimento facial](recognition.md) | `FaceRecognizer`, `compare_faces`, `DetectedFace`, `DEFAULT_MATCH_THRESHOLD` |
| [Pesos e licença](models.md) | `FaceModelPack`, `LIGHT_PACK`, `LARGE_PACK`, `register_pack`, `ensure_models` |
| [Referência](reference.md) | também `FaceDetector`, `align_face`, `similarity_transform` |

## Por onde começar

1. [Instalação](installation.md).
2. [Pesos e licença](models.md) — o que você pode fazer com o padrão.
3. [Reconhecimento facial](recognition.md) — detectar, gerar vetor, comparar.

## Recapitulando

- `tempest-faces` = o `tempest_fastapi_sdk.faces` sem framework web.
- Base: `pydantic` e `tempest-common`; a inferência vem no extra `[onnx]`.
- Pesos padrão: **uso interno e não comercial**.
