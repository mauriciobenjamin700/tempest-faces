# Changelog

Todas as mudanças relevantes deste pacote. O formato segue o
[Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/) e o versionamento,
o [SemVer](https://semver.org/lang/pt-BR/).

## [Unreleased]

## [0.1.0] — 2026-12-26

### Adicionado

- Primeira versão: o `tempest_fastapi_sdk.faces` num pacote próprio, sem
  framework web, com os 24 nomes públicos de lá
  ([tempest-fastapi-sdk#1241](https://github.com/mauriciobenjamin700/tempest-fastapi-sdk/issues/1241)).
  Base `pydantic` e `tempest-common`; `onnxruntime`, `pillow` e `numpy` no
  extra `[onnx]`. Nenhum módulo importa FastAPI, Starlette, SQLAlchemy,
  Alembic nem o SDK (`tests/test_no_framework_import_guard.py`).
- Aviso de licença dos pesos: `buffalo_s` e `buffalo_l` são do InsightFace e
  servem para uso interno e não comercial. Está no README, na documentação
  (PT-BR e EN-US) e nas docstrings do pacote e de `tempest_faces.models`
  (`tests/test_license_notice_guard.py`).
- Escolha do pack de pesos fora do código: `TEMPEST_FACE_PACK` troca o padrão
  do processo (`default_pack()`), e `register_pack()` faz um `FaceModelPack`
  seu valer pelo nome. Nome já registrado com outros pesos é recusado.
  `pack=` aceita `None` em `FaceRecognizer`, `ensure_models` e `resolve_pack`,
  e sem a variável o padrão continua `LIGHT_PACK`
  (`tests/faces/test_pack_choice.py`).
- `scripts/face_separation.py`: a medição de separação que a documentação
  cita, agora com o `tempest-agents` importado só quando falta retrato.
