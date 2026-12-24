---
description: "Qual licença têm os pesos que o tempest-faces baixa, como escolher entre buffalo_s e buffalo_l, baixar no build e usar outros pesos ONNX."
---

# Pesos e licença

O pacote traz o **código** do pipeline. Os **pesos** — os dois modelos ONNX
que detectam e reconhecem — são baixados no primeiro uso, de um release do
InsightFace no GitHub. São coisas diferentes, com licenças diferentes.

!!! warning "Os pesos padrão são para uso interno e não comercial"
    `buffalo_s` (o padrão) e `buffalo_l` são modelos do InsightFace. O README
    deles, lido em 2026-12-24, diz
    ([python-package](https://github.com/deepinsight/insightface/tree/master/python-package#license)):

    > The library code is released under the MIT License, for academic and
    > commercial use. The pretrained models provided with this library are for
    > non-commercial research only, whether downloaded automatically or
    > manually.

    Então não use os pesos padrão em produto ou serviço comercial. "Interno"
    sozinho não basta: uso interno que faz parte de uma atividade comercial
    também está fora de "non-commercial research only".

    Para uso comercial, peça uma licença ao InsightFace
    (`recognition-oss-pack@insightface.ai`) ou [use outros
    pesos](#usar-outros-pesos). A licença MIT deste pacote **não** cobre os
    pesos.

A busca por pesos de licença aberta, para virarem o padrão, está na issue
[tempest-fastapi-sdk#1242](https://github.com/mauriciobenjamin700/tempest-fastapi-sdk/issues/1242).

## Os dois packs embutidos

| pack | constante | tamanho | mesma pessoa | dif. máx | folga |
| --- | --- | --- | --- | --- | --- |
| **`buffalo_s`** (padrão) | `LIGHT_PACK` | **16 MB** | 0,898–0,991 (n=30) | 0,285 (n=15) | 0,614 |
| `buffalo_l` | `LARGE_PACK` | 191 MB | 0,932–0,992 (n=29) | 0,231 (n=15) | 0,701 |

Medido com `scripts/face_separation.py`
([como](recognition.md#a-folga-medida)). No mesmo processo, em CPU, a
detecção do pack grande demorou cerca de 8 vezes mais por imagem. O `n=29`
dele é um recorte de 112×112 em que não achou o rosto.

```python
from tempest_faces import LARGE_PACK, LIGHT_PACK, FaceRecognizer

print(FaceRecognizer().pack is LIGHT_PACK)  # True
print(FaceRecognizer(pack="buffalo_l").pack is LARGE_PACK)  # True
```

Construir o `FaceRecognizer` não baixa nem carrega nada; isso acontece na
primeira chamada, ou no `load()`.

### Escolher pelo ambiente

`TEMPEST_FACE_PACK` troca o pack padrão do processo inteiro, sem mexer no
código:

```bash
TEMPEST_FACE_PACK=buffalo_l
```

Vale para o `FaceRecognizer()` e para o `ensure_models()` que não recebem
`pack=`. Um `pack=` explícito sempre vence a variável, e um nome desconhecido
levanta `ValueError` com a lista dos que existem.

```python
import os

from tempest_faces import FaceRecognizer, default_pack

os.environ["TEMPEST_FACE_PACK"] = "buffalo_l"
print(default_pack().name)  # buffalo_l
print(FaceRecognizer().pack.name)  # buffalo_l
print(FaceRecognizer(pack="buffalo_s").pack.name)  # buffalo_s
```

## Baixar no build

```python
# docs-example: skip (downloads the model pack)
from tempest_faces import ensure_models

detector, recognizer = ensure_models()
print(detector, recognizer)
```

Deixar para a primeira requisição faz um usuário pagar o download dentro do
timeout dele. O cache fica em `~/.cache/tempest/faces`;
`TEMPEST_FACE_MODEL_DIR` aponta para outro lugar, como uma camada da imagem ou
um volume montado.

Os dois packs embutidos fixam o SHA-256 de cada modelo, e o `ensure_models`
confere o arquivo toda vez que o resolve — extraído agora ou já no cache —,
levantando `OSError` se não bater. O modelo que falha na extração nunca é
gravado no cache. Assim, um modelo trocado no release de terceiro, ou um cache
em que outro processo escreveu, falha alto em vez de mudar o que o
reconhecimento casa.

## Usar outros pesos

Um pack é um `FaceModelPack`: a URL de um zip e o nome dos dois modelos dentro
dele. Passe o seu em `pack=`:

```python
from tempest_faces import FaceModelPack, FaceRecognizer

MEU_PACK: FaceModelPack = FaceModelPack(
    name="meu_pack",
    url="https://modelos.example.com/meu_pack.zip",
    detector="detector.onnx",
    recognizer="recognizer.onnx",
    embedding_dimensions=512,
    megabytes=20,
    detector_sha256="0" * 64,
    recognizer_sha256="0" * 64,
)

print(FaceRecognizer(pack=MEU_PACK).pack.name)  # meu_pack
```

Troque os dois digests pelos do `sha256sum` dos seus arquivos. Sem eles (o
padrão é `None`), o arquivo não é conferido.

Com `register_pack` o pack passa a valer pelo nome, em `pack=` e em
`TEMPEST_FACE_PACK`:

```python
from tempest_faces import FaceModelPack, FaceRecognizer, register_pack

register_pack(
    FaceModelPack(
        name="meu_pack",
        url="https://modelos.example.com/meu_pack.zip",
        detector="detector.onnx",
        recognizer="recognizer.onnx",
        embedding_dimensions=512,
        megabytes=20,
    )
)
print(FaceRecognizer(pack="meu_pack").pack.name)  # meu_pack
```

Chame na subida do processo, antes do primeiro `FaceRecognizer`. Um nome já
usado por outros pesos é recusado com `ValueError`: `buffalo_s` significa
sempre os mesmos modelos.

Se os modelos já estão no disco, aponte os caminhos, e nada é baixado:

```python
from tempest_faces import FaceRecognizer

recognizer = FaceRecognizer(
    detector_model="/modelos/detector.onnx",
    recognizer_model="/modelos/recognizer.onnx",
)
print(recognizer.is_loaded)  # False
```

!!! info "Que formato os modelos precisam ter"
    O pipeline decodifica a saída de um **SCRFD** e alimenta um reconhecedor
    da família **ArcFace**:

    - detector: entrada `[1, 3, 640, 640]` RGB; nove saídas, na ordem
      pontuações, caixas e pontos de referência, cada grupo nos strides 8, 16
      e 32, com duas âncoras por posição;
    - reconhecedor: entrada `[1, 3, 112, 112]` RGB, com o rosto alinhado no
      template do ArcFace; saída `[1, N]`.

    Detector de outra arquitetura (YuNet, RetinaFace) não funciona só
    trocando o arquivo.

## Trocar de pack invalida os vetores guardados

Cada reconhecedor tem o próprio espaço de vetores. A mesma foto, gerada com
`buffalo_s` e com `buffalo_l`, deu similaridade entre **−0,139 e 0,028** nos
seis retratos do script: pessoas "diferentes". E os dois têm 512 dimensões,
então `compare_faces` não tem como recusar.

!!! tip "Quem guarda vetor fixa o pack pelo nome"
    Guarde `recognizer.pack.name` junto do vetor e passe `pack=` explícito. O
    padrão pode mudar para pesos de licença aberta numa versão futura, e com
    o nome fixado isso não muda nada para você. Ao trocar de pack, gere de
    novo todos os vetores.

## Por que não o pacote `insightface`

Ele empacota esse pipeline. Medido em Python 3.12 com o `insightface` 2.2
(2026-12-24): 22 pacotes e 611 MB instalados, e o `opencv-python` que ele
exige não importa em `python:3.12-slim`, por falta da `libxcb.so.1`. O
`tempest-faces[onnx]` são 19 pacotes e 160 MB, e roda nessa imagem sem
instalar nada do sistema.

## Recapitulando

- Código: MIT. Pesos padrão: **uso interno e não comercial**.
- Uso comercial: licença do InsightFace ou os seus pesos em `pack=`.
- `pack=` na chamada, `TEMPEST_FACE_PACK` no processo, `register_pack` para dar
  nome aos seus pesos.
- `ensure_models()` no build; `TEMPEST_FACE_MODEL_DIR` escolhe o cache.
- Guarda vetor? Fixe o pack pelo nome.
