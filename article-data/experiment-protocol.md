# Protocolo dos experimentos: o que fica fixo em toda execução

Toda execução que entra na comparação com o artigo usa exatamente a configuração do primeiro experimento (o baseline). Uma execução difere do baseline apenas nas regras não especificadas que ela altera (as questões do `questions.md`). Os gráficos só comparam execuções que seguem este protocolo.

## Configuração fixa (igual em toda execução)

| Item | Valor | Fonte |
|---|---|---|
| Mapa | 30 x 30 | artigo, Experimento 1 |
| Tipos de presa | parada, aleatória, linear, linear esperta (os quatro) | artigo |
| Tamanhos de enxame | 4, 8, 12, 16, 24 predadores (os cinco) | artigo |
| Células por execução | 4 tipos de presa x 5 tamanhos de enxame = 20 | artigo |
| Sementes | 1 a 100 por célula (100 episódios por célula, 2000 por execução) | artigo (100 execuções) |
| Parada | captura, ou 1000 passos | artigo |
| Movimento da presa | com probabilidade 0.9 por passo, a presa primeiro, depois os predadores em ordem | artigo |
| População | Np = 20 por subpopulação (1 real, 19 virtuais) | artigo |
| PSO | w = 1, c1 = c2 = 2, Dmin = 1, Tv = 9 | artigo |
| Impasse / enxame convergido | mais de 5 / mais de 10 iterações parado | artigo |
| Vizinhança do robô real | 5 x 5 (raio 2) | artigo |
| Captura | todos os vizinhos ortogonais da presa dentro do mapa ocupados | artigo |
| Passo contado | um movimento do time inteiro (Q18) | assumido |
| Armazenamento | `results/runs.csv`, mesmo executor paralelo | |

## As regras não especificadas (a única coisa que pode mudar)

O valor do baseline está em `pursuit/config.py` (padrões de `Config()`). Uma variação muda uma destas regras, ou uma combinação delas, e nada mais.

| Campo da configuração | Questão | Valor do baseline | Alternativas já testadas |
|---|---|---|---|
| `diag_rule` | Q1 | `either` | `both` |
| `heading_count` | Q5 | `sector` | `halfplane` |
| `heading_tie` | Q5 | `random` | `first` |
| `degenerate_edge` | Q7 | `True` | `False` (hull_outside) |
| `expanse_norm` | Q8 | `l2` | `l1` |
| `std_ddof` | Q9 | `0` | `1` |
| `uniformity_mode` | Q10 | `switch` | `eq6`, `eq7` |
| `init_velocity` | Q14 | `zero` | `random` |
| `r_mode` | Q15 | `scalar` | `axis` |
| `illegal_step` | Q16 | `stay` | `best_legal` |
| `noise_radius` | Q17 | `1` | `2` |
| `gbest_tie` | Q20 | `real` | `last` |
| `edge_rule` | Q21 | `on_edge` | `on_wall` |
| `heading_in_bounds` | Q22 | `True` | `False` |
| `pbest_inherit` | Q23 | `False` | `True` |
| `smart_blocked` | Q24 | `min_angle` | `unoccupied`, `tie_random`, `tie_fewer_predators` |

## Como rodar uma variação

```
python -m pursuit.sensitivity --variants <nome> --predators 4 8 12 16 24 --prey still random linear linear_smart --runs 100 --experiment sensitivity
```

Regras para guardar e desenhar os resultados:
- Os resultados vão para `results/runs.csv`, no experimento `sensitivity` e com o nome da variante. Guardar uma variante substitui as linhas anteriores dela, então rodar de novo sobrescreve a versão parcial antiga.
- Variantes combinadas usam `+` no nome (por exemplo `smart_unoccupied+count_halfplane`).
- O baseline é `exp1` / `baseline`. Ele não é uma variação: é a referência, com toda regra não especificada no padrão, e é com ele que toda variação é comparada.
- Uma variação só entra nos gráficos quando tem as 20 células com 100 sementes. Execuções com mais sementes são cortadas nas sementes 1 a 100 pelo notebook.
- Não mude nenhum parâmetro fixo para aproximar uma variação do artigo.
