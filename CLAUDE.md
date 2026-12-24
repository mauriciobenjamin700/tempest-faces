# CLAUDE.md — tempest-faces

Pacote PyPI público de **detecção e reconhecimento facial em ONNX Runtime**,
extraído de `tempest_fastapi_sdk.faces` (issue #1241 do SDK) para um projeto
sem FastAPI usar. Segue as regras do SDK — leia o `CLAUDE.md`, o
`tests/CLAUDE.md` e o `docs/CLAUDE.md` de
`/home/mauriciobenjamin700/projects/my/packages/tempest-fastapi-sdk` — e o
global. Aqui fica só o que difere. Base: `tempest-common`. Irmãos:
`tempest-geo` (molde deste repo) e `tempest-agents`.

## O que é diferente do SDK

- **Os pesos padrão não são livres, e o aviso é obrigatório.** `buffalo_s` e
  `buffalo_l` são do InsightFace, *"for non-commercial research only"*. O
  aviso de **uso interno e não comercial** fica no README, nas páginas da doc
  (PT e EN), na docstring da raiz e na de `tempest_faces/models.py`. Guard:
  `tests/test_license_notice_guard.py`. Ele só sai se o pack padrão virar um
  de licença aberta (issue #1242 do SDK) — e aí a frase muda, não some,
  enquanto os packs do InsightFace existirem como opção.
- **Trocar o pack padrão invalida vetor guardado.** Os dois packs têm 512
  dimensões, então `compare_faces` não acusa a mistura: a mesma foto deu
  −0,139 a 0,028 entre `buffalo_s` e `buffalo_l`. Mudança de padrão é major e
  diz no CHANGELOG para fixar `pack="buffalo_s"`.
- **O pack é escolha, e nome não muda de pesos.** `pack=` vence
  `TEMPEST_FACE_PACK`, que vence `LIGHT_PACK`; `register_pack` recusa nome já
  usado por outros pesos. `default_pack`, `register_pack` e o `None` em
  `pack=` nasceram aqui: o SDK não os tinha
  (`tests/faces/test_pack_choice.py`).
- **Nenhum import de framework, nem do SDK.** Guard:
  `tests/test_no_framework_import_guard.py`. `onnxruntime`, `PIL` e `numpy`
  são import dentro de função: a raiz importa sem o extra `[onnx]`, e o SDK
  depende disso para reexportar o pacote na instalação base dele
  (`tests/faces/test_faces.py::TestConfiguration::test_imports_without_the_extra`).
- **Os nomes públicos são os do SDK**, e o SDK vai reexportar os mesmos
  objetos. Renomear aqui quebra o SDK. As mensagens de erro também são as
  dele, menos o comando de instalação do `ImportError`.
- **A raiz é eager**, ao contrário do `tempest-geo`: são cinco módulos leves,
  e o peso (`onnxruntime`) já é lazy.
- **O formato do modelo é fixo:** detector SCRFD (nove saídas, strides 8/16/32,
  duas âncoras) e reconhecedor ArcFace 112×112. Pesos de outra arquitetura
  pedem outro decodificador em `detector.py`, não só outro `FaceModelPack`.
- **Exemplo de doc que precisa de foto ou de pesos** leva
  `# docs-example: skip (<motivo>)` na primeira linha: não executa, mas passa
  no `mypy --strict` (`tests/test_docs_examples_guard.py`).

## Medições

`scripts/face_separation.py` é a fonte dos números de separação da doc e das
docstrings. Mexeu em `detector.py`, `geometry.py`, `recognizer.py` ou nos
packs? Rode de novo e confira os números. Os retratos ficam em
`.cache/face-separation` (fora do git).

## Release

Igual ao `tempest-geo`, local: `make release VERSION=X.Y.Z SUBJECT="..."` →
`git push origin main && git push origin vX.Y.Z` → `make publish
VERSION=X.Y.Z` → `make docs-deploy`. O token do PyPI é digitado no prompt
oculto ou chega por uma linha do stdin, e **nunca é exportado**. Guards:
`tests/test_publish_guard.py` e `tests/test_publish_token_guard.py`. Sem
`.github/workflows/` e sem Dependabot (`tests/test_release_flow_guard.py`).
