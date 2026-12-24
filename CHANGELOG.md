# Changelog

Todas as mudanças relevantes deste pacote. O formato segue o
[Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/) e o versionamento,
o [SemVer](https://semver.org/lang/pt-BR/).

## [Unreleased]

### Adicionado

- Primeira versão: o `tempest_fastapi_sdk.faces` num pacote próprio, sem
  framework web, com os mesmos 24 nomes públicos
  ([tempest-fastapi-sdk#1241](https://github.com/mauriciobenjamin700/tempest-fastapi-sdk/issues/1241)).
  Base `pydantic` e `tempest-common`; `onnxruntime`, `pillow` e `numpy` no
  extra `[onnx]`. Nenhum módulo importa FastAPI, Starlette, SQLAlchemy,
  Alembic nem o SDK (`tests/test_no_framework_import_guard.py`).
- Aviso de licença dos pesos: `buffalo_s` e `buffalo_l` são do InsightFace e
  servem para uso interno e não comercial. Está no README, na documentação
  (PT-BR e EN-US) e nas docstrings do pacote e de `tempest_faces.models`
  (`tests/test_license_notice_guard.py`).
- `scripts/face_separation.py`: a medição de separação que a documentação
  cita, agora com o `tempest-agents` importado só quando falta retrato.
