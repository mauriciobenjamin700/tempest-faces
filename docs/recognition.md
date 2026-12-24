---
description: "Use para detectar rostos e comparar se duas fotos são da mesma pessoa com FaceRecognizer: licença dos pesos, LGPD, limiar e a folga medida."
---

# Reconhecimento facial

Detecta rostos numa imagem e transforma cada um num vetor comparável — o
suficiente para contar pessoas numa foto, achar o rosto para recortar, ou
dizer se duas fotos são da mesma pessoa.

!!! warning "Os pesos padrão são para uso interno e não comercial"
    O código deste pacote é MIT. Os pesos que ele baixa por padrão
    (`buffalo_s` e `buffalo_l`) são do InsightFace, que os libera só para
    pesquisa não comercial. Uso comercial exige licença do InsightFace ou
    [outros pesos](models.md#usar-outros-pesos). O texto da licença está em
    [Pesos e licença](models.md).

!!! danger "Isso é dado biométrico. Leia antes de guardar."
    Um vetor de rosto identifica uma pessoa como um template de digital.
    Pela LGPD é **dado pessoal sensível** (Art. 5º, II), e o tratamento
    exige consentimento **específico e destacado** para essa finalidade
    (Art. 11, I) — termo de uso genérico não cobre.

    Este pacote **produz** os vetores. Guardá-los é decisão com obrigações
    anexadas: consentimento registrado, exclusão a pedido, e nunca manter a
    imagem original sem necessidade.

!!! info "Extra necessário"
    ```bash
    uv add "tempest-faces[onnx]"
    ```
    Traz `onnxruntime`, `pillow` e `numpy`. Veja [Instalação](installation.md).

## Seu primeiro reconhecimento

```python title="rostos.py"
# docs-example: skip (needs a photo and the model pack)
import asyncio

from tempest_faces import FaceRecognizer, compare_faces


async def main() -> None:
    """Conta os rostos de uma foto e compara os dois primeiros."""
    recognizer = FaceRecognizer()
    faces = await recognizer.recognize("grupo.jpg")
    print(f"{len(faces)} rostos")
    for face in faces:
        largura, altura = face.box.width, face.box.height
        print(f"  {largura:.0f}x{altura:.0f}px  conf={face.confidence:.2f}")
    if len(faces) >= 2:
        print("similaridade:", compare_faces(faces[0].embedding, faces[1].embedding))


asyncio.run(main())
```

Os rostos voltam **do maior para o menor** — o sujeito de uma foto costuma
ser o rosto maior nela, então quem pega `faces[0]` recebe o que quis dizer.

## Só detectar, sem biometria

```python
# docs-example: skip (needs a photo and the model pack)
from tempest_faces import FaceRecognizer


async def tem_um_rosto(caminho: str) -> bool:
    """Confere se a imagem tem exatamente um rosto."""
    faces = await FaceRecognizer().detect(caminho)
    return len(faces) == 1
```

`detect()` devolve caixa, confiança e pontos de referência — e **nenhum
vetor**. Para "tem rosto nessa foto?", "quantas pessoas?" ou "onde recortar
a miniatura?", é mais barato e não toca em dado biométrico.

## Comparar duas fotos

```python
# docs-example: skip (needs two photos and the model pack)
from tempest_faces import FaceRecognizer, compare_faces


async def mesma_pessoa(a: str, b: str) -> bool:
    """Diz se duas fotos são da mesma pessoa."""
    recognizer = FaceRecognizer()
    va = await recognizer.embed_face(a)
    vb = await recognizer.embed_face(b)
    return compare_faces(va, vb) >= recognizer.threshold
```

`embed_face()` pega o maior rosto e **recusa** (`ValueError`) quando não há
rosto ou ele é pequeno demais — porque na hora de cadastrar, um vetor ruim
não é uma resposta ruim, é um perfil permanentemente errado.

`compare_faces()` é a similaridade de cosseno, e recusa vetores de tamanhos
diferentes:

```python
from tempest_faces import DEFAULT_MATCH_THRESHOLD, compare_faces

print(compare_faces([1.0, 0.0], [1.0, 0.0]))  # 1.0
print(compare_faces([1.0, 0.0], [0.0, 1.0]))  # 0.0
print(DEFAULT_MATCH_THRESHOLD)  # 0.45

try:
    compare_faces([1.0, 0.0], [1.0, 0.0, 0.0])
except ValueError as erro:
    print(type(erro).__name__)  # ValueError
```

### A folga medida

Rode você mesmo, na raiz do repositório:

```bash
uv run --with "tempest-agents[local,image]" python scripts/face_separation.py
```

O script gera seis retratos com `sdxl-turbo` em seeds fixas (1000 a 1005) e
mede as duas pontas — a mesma face sob cinco transformações, e os 15 pares de
faces diferentes. As faces são geradas, e não fotografadas, por dois motivos:
não distribui biometria de pessoa real, e coloca a **entrada** da medição
dentro do repositório em vez de no disco de alguém.

No pack padrão (`buffalo_s`), `n=30` comparações positivas e `n=15`
negativas:

| comparação | similaridade |
| --- | --- |
| mesma pessoa (re-encode jpeg q40) | 0,974–0,990 |
| mesma pessoa (reescalada 50%) | 0,968–0,991 |
| mesma pessoa (rotacionada 8°) | 0,948–0,984 |
| mesma pessoa (espelhada) | 0,938–0,971 |
| mesma pessoa (recorte apertado 112×112) | 0,898–0,974 |
| **pessoas diferentes (15 pares)** | **máx 0,285** |

O limiar padrão é **0,45**, com folga de **0,614** entre o pior positivo e
o melhor negativo.

!!! warning "Este é o extremo fácil da faixa"
    Retrato gerado é frontal, bem iluminado e sem oclusão. Espere pontuação
    mais baixa em face pequena, virada ou mal iluminada, e é aí que o limiar
    deixa de ser escolha livre. Meça com as suas fotos.

!!! warning "Suba o limiar para conceder acesso"
    Onde o reconhecimento libera algo, o erro caro deixa de ser "não
    reconheceu" e passa a ser "reconheceu errado" — e aí um limiar mais
    estrito troca isso por pedir à pessoa que tente de novo.

## Detalhes que mordem

**Rosto pequeno detecta mas não vira vetor.** Abaixo de 40 px de lado
(`MIN_FACE_PIXELS`), o recorte alinhado é quase interpolação, e o vetor
descreveria a ampliação em vez da pessoa. O rosto volta com `embedding` vazio
— assim quem chama distingue "ninguém reconhecível" de "nenhum rosto".

**Recorte apertado precisa de moldura.** O detector precisa de contexto ao
redor do rosto. Nos seis retratos do script, recortados em 112×112, ele achou
um rosto em **um** deles sem moldura e nos **seis** com a moldura de 20%
(`TIGHT_CROP_MARGIN`) — então o módulo adiciona a moldura sozinho.

**Alinhamento não é refinamento.** Os modelos de reconhecimento foram
treinados com olhos, nariz e cantos da boca em posições fixas. Por isso o
pipeline alinha cada rosto (`align_face`) antes de gerar o vetor.

**Descarregar não derruba chamada em andamento.** Com `idle_unload_seconds`,
`unload_if_idle()` solta os modelos só quando nada os usa: durante um
`recognize()` o `seconds_idle` lê `0.0` e a resposta é `False`. Um
`unload()` no meio de uma chamada espera ela terminar, e várias primeiras
chamadas simultâneas carregam os modelos **uma** vez só.

## Recapitulando

- `FaceRecognizer.recognize()` detecta e gera vetor; `detect()` só detecta e
  não toca em biometria; `embed_face()` é a forma de cadastro e recusa
  entrada ruim.
- Folga medida (`scripts/face_separation.py`, pack padrão): 0,898–0,991 na
  mesma pessoa (n=30) contra máx 0,285 entre diferentes (n=15). Limiar
  padrão 0,45; suba para conceder acesso.
- Vetor de rosto é **dado biométrico sensível** — guardar tem obrigações.
- Os pesos padrão são para **uso interno e não comercial**.

Próximo: [Pesos e licença](models.md).
