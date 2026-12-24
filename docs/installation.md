---
description: "Como instalar o tempest-faces com uv ou pip, o que o extra [onnx] traz e como conferir que nenhum framework veio junto."
---

# Instalação

```bash
uv add "tempest-faces[onnx]"
```

ou

```bash
pip install "tempest-faces[onnx]"
```

Python 3.12 ou mais novo.

!!! warning "Os pesos padrão são para uso interno e não comercial"
    O primeiro uso baixa 16 MB de pesos do InsightFace, liberados só para
    pesquisa não comercial. Veja [Pesos e licença](models.md).

## O que vem

| Pacote | Onde | Para quê |
| --- | --- | --- |
| `pydantic` | base | `DetectedFace`, `BoundingBox`, `FaceMatch` |
| `tempest-common` | base | `BaseSchema`, `ModelLifecycle`, `decode_image` |
| `onnxruntime` | `[onnx]` | rodar os dois modelos |
| `pillow` | `[onnx]` | abrir a imagem e alinhar o rosto |
| `numpy` | `[onnx]` | decodificar a detecção e comparar vetores |

Sem o extra, `import tempest_faces` funciona, e a primeira detecção levanta
`ImportError` com o comando de instalação. É assim para outro pacote poder
importar os tipos sem carregar o ONNX Runtime.

Nenhuma biblioteca de sistema: o reconhecimento roda em `python:3.12-slim`
como ela vem.

## Conferindo a instalação

```python
import sys

from tempest_faces import FaceRecognizer

recognizer = FaceRecognizer()
print(recognizer.is_loaded)  # False
print(recognizer.pack.name)  # buffalo_s
print(sorted({"fastapi", "sqlalchemy", "onnxruntime"} & set(sys.modules)))  # []
```

Construir não baixa nem carrega modelo, e o ONNX Runtime só é importado
quando o modelo carrega.

## Recapitulando

- `uv add "tempest-faces[onnx]"`.
- Base: `pydantic` e `tempest-common`. Inferência: o extra `[onnx]`.
- Framework web e banco são do seu projeto, não do pacote.
