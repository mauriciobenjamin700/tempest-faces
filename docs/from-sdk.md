---
description: "Para quem usa tempest_fastapi_sdk.faces: o de-para dos imports, o extra [onnx] no lugar de [faces] e o que continua igual."
---

# Vindo do tempest-fastapi-sdk

O `tempest_fastapi_sdk.faces` mora aqui agora. Se o seu serviço usa o SDK,
**não mude nada**: o desenho é o SDK depender do `tempest-faces` e continuar
exportando os mesmos nomes, como os mesmos objetos.

Instale o `tempest-faces` direto quando o projeto **não** usa o SDK — um
projeto Django, um worker, um script.

| No SDK | Aqui |
| --- | --- |
| `from tempest_fastapi_sdk.faces import X` | `from tempest_faces import X` |
| `tempest_fastapi_sdk.faces.<módulo>` | `tempest_faces.<módulo>` (mesmo nome de módulo) |
| extra `[faces]` | extra `[onnx]` |
| `scripts/face_separation.py` | o mesmo script, neste repositório |

## O que mudou

- A mensagem do `ImportError` sem o runtime manda instalar
  `tempest-faces[onnx]`.
- A documentação diz a licença dos pesos: os padrão são para **uso interno e
  não comercial**. Os pesos são os mesmos de antes, e a licença também. Veja
  [Pesos e licença](models.md).

O cache dos modelos continua em `~/.cache/tempest/faces` e a variável
`TEMPEST_FACE_MODEL_DIR` continua valendo, então nada é baixado de novo. Os
vetores guardados continuam comparáveis: mesmos pesos, mesmo código.

## Recapitulando

- No SDK, nada muda.
- Fora dele, troque `tempest_fastapi_sdk.faces` por `tempest_faces` e o extra
  `[faces]` por `[onnx]`.
