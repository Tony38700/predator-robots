# Replicação do CCPSO-R no domínio de perseguição

Trabalho de faculdade que replica o **Experimento 1** do artigo *Cooperative coevolution of real predator robots and virtual robots in the pursuit domain* (Sun, Lyu, Shi; arXiv:1901.07865v2). Quatro predadores, ou mais, perseguem uma presa num mapa 30 x 30 e a capturam cercando-a pelas quatro células vizinhas. Os predadores são guiados pelo algoritmo CCPSO-R (otimização por enxame de partículas com coevolução cooperativa).

O artigo é a fonte da pesquisa e não é nosso. Os direitos sobre ele pertencem aos autores. Este repositório contém só a nossa implementação e os nossos resultados.

**Integrantes:** Antônio Lucas, Ana Clara, Enzo Guimarães e Gabriel Gonçalves.

## O que está e o que não está no escopo

| Item | Situação |
|---|---|
| Experimento 1 (CCPSO-R, mapa 30 x 30, 4, 8, 12, 16 e 24 predadores, presas parada, aleatória, linear e linear esperta, 100 sementes) | Feito |
| Comparação com a Tabela 1 do artigo | Feita |
| 26 variações das regras que o artigo não especifica | Feitas, com 100 sementes cada |
| Experimento 2 (MAPS) e mapa 150 x 150 | Fora do escopo |

Os resultados não reproduzem os números do artigo exatamente. O baseline fica, em média, a 18,2% de diferença absoluta da Tabela 1, e com 8 e 12 predadores os nossos predadores são de 20% a 40% mais rápidos. Nenhuma das 26 variações elimina essa diferença. O motivo mais provável são os cenários iniciais e as regras que o artigo não especifica. A análise completa está no `analysis.ipynb`.

## Estrutura do repositório

| Caminho | O que contém |
|---|---|
| `pursuit/` | O simulador e o algoritmo (pacote Python, só biblioteca padrão) |
| `tests/` | Testes automatizados (pytest) |
| `analysis.ipynb` | Tabelas e gráficos: ranking das variações, comparação com o artigo, custo das execuções, passo a passo das perseguições |
| `results/runs.csv` | Um registro por episódio: variante, presa, predadores, semente, captura, passos, tempo e contadores |
| `article-data/` | Documentação: decisões, protocolo e variações |
| `explicacao-artigo-e-recorte.md`, `resumo-simples.md` | Explicações do artigo e do recorte feito |
| `ordem-apresentacao.md` | Roteiro da apresentação |

Arquivos de `article-data/`:
- `questions.md`: cada ponto que o artigo não especifica (Q1 a Q24), o que assumimos e o que a sensibilidade mostrou.
- `experiment-protocol.md`: a configuração fixa, a equação que guia os robôs, os parâmetros do PSO e como rodar uma variação.
- `variations.md`: o que cada uma das variações muda, com exemplos.
- `variations-log.md`: ranking e cronologia das variações.

## Módulos do pacote `pursuit`

| Módulo | Função |
|---|---|
| `config.py` | `Config`: todos os parâmetros. Os padrões são o baseline |
| `world.py`, `geometry.py` | Mapa, ocupação, movimentos legais, casco convexo, captura |
| `fitness.py` | A nota de uma posição (`f_repel`, `f_closure`, `f_expanse`, `f_uniformity`, Eqs. 6 e 7) |
| `ccpsor.py` | O CCPSO-R: subpopulações, PSO, travamento e ruído |
| `prey.py` | As quatro presas |
| `episode.py` | Um episódio completo (`run_episode`) |
| `exp1.py`, `sensitivity.py` | Linhas de comando que rodam grades de episódios |
| `store.py`, `trace.py`, `report.py`, `reference.py` | Gravação em `runs.csv`, rastro passo a passo, resumos e a Tabela 1 do artigo |

## Como usar

Requisitos: Python 3.12 ou mais recente. O pacote `pursuit` usa só a biblioteca padrão. O notebook precisa de `pandas`, `matplotlib`, `jupyter` e `nbformat`, e os testes de `pytest`.

Rodar os testes:

```
python -m pytest
```

Rodar o baseline (Experimento 1, 20 células, 100 sementes cada):

```
python -m pursuit.exp1 --predators 4 8 12 16 24 --prey still random linear linear_smart --runs 100
```

Rodar uma variação (combinações usam `+`):

```
python -m pursuit.sensitivity --variants smart_tie_fewer --predators 4 8 12 16 24 --prey still random linear linear_smart --runs 100 --experiment sensitivity
```

Os nomes das variações estão em `pursuit/sensitivity.py` e a explicação de cada uma em `article-data/variations.md`. Guardar uma variação substitui as linhas anteriores dela no `results/runs.csv`.

Rodar um único episódio com o passo a passo:

```python
from pursuit.episode import run_episode
from pursuit.sensitivity import build_config

result = run_episode("linear_smart", 4, 1, cfg=build_config("smart_tie_fewer"), trace=True)
print(result.captured, result.steps)
```

O `analysis.ipynb` tem a função `chase_variant`, que desenha o passo a passo de qualquer variação. A execução é determinística por semente, então a mesma semente reproduz o mesmo episódio.

## Protocolo

Todas as execuções usam exatamente os mesmos parâmetros fixos (mapa 30 x 30, população de 20 por subpopulação, `w` = 1, `c1` = `c2` = 2, `Dmin` = 1, `Tv` = 9, 1000 passos no máximo, sementes 1 a 100) e diferem só nas regras que o artigo não especifica. Nenhum parâmetro fixo foi alterado para aproximar uma variação do artigo. Os detalhes estão no `article-data/experiment-protocol.md`.

## Uso de IA generativa

Este trabalho usou IA generativa (Claude, via Claude Code) para apoiar a implementação, a análise e a documentação. A declaração completa, com a versão usada e como os resultados foram validados, está no início do `analysis.ipynb`.
