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

## A equação que guia os robôs

Cada predador tem uma subpopulação de 20 indivíduos: o robô real (índice 0) e 19 virtuais, que testam posições na vizinhança 5 x 5 do real. A cada passo, para cada predador, o algoritmo avalia as posições com uma nota (aptidão) e leva o robô real um passo em direção à melhor posição encontrada. **Menor nota é melhor.** Os outros predadores ficam parados na posição atual enquanto um predador é avaliado (coevolução cooperativa): a nota de uma posição candidata é a nota do time formado pelos outros predadores mais essa posição.

### A nota de uma posição

```
f = f_repel x (f_closure + f_expanse + f_uniformity)
```

| Parcela | O que mede | Valor | Efeito |
|---|---|---|---|
| `f_repel` | Distância ao predador mais próximo (`nnd`) | `1` se `nnd >= Dmin`; `exp(-2 (nnd - Dmin))` se `nnd < Dmin` | Multiplica a soma. Penaliza posições coladas em outro predador, porque o valor passa de 1 e cresce rápido. Com Dmin = 1, só a mesma célula de outro predador é penalizada |
| `f_closure` | Se a presa está dentro do casco convexo do time (o polígono que envolve todos os predadores, com a candidata) | `0` dentro; `0.5` sobre a borda; `1` fora | Premia os times que cercam a presa. Quando a presa está dentro, a parcela some |
| `f_expanse` | Distância média do time à presa | média das distâncias euclidianas (`l2`) de cada predador, e da candidata, à presa | Puxa o time para perto da presa. É a parcela que mais pesa quando o time ainda está longe |
| `f_uniformity` | Se o time está bem distribuído ao redor da presa | desvio padrão do número de predadores por quadrante (Eq. 6); quando dá 0, usa a Eq. 7 | Quanto menor, mais parelha a distribuição. Evita o time todo de um lado só |

Uma posição igual à da presa recebe nota infinita (não pode ser escolhida).

**Uniformidade, Eq. 6.** O plano ao redor da presa é dividido em 4 quadrantes (esquerda/direita, cima/baixo). Cada predador conta 1 no quadrante em que está. Quem está exatamente na linha ou na coluna da presa conta meio em cada lado. A parcela é o desvio padrão dos 4 contadores. Um time bem dividido (por exemplo 2, 2, 2, 2) dá 0.

**Uniformidade, Eq. 7.** A Eq. 6 dá 0 também para times mal posicionados, por exemplo quando os predadores estão todos alinhados com a presa e se repartem igualmente pelos quadrantes. Nesse caso a parcela deixa de diferenciar posições e o time trava. A Eq. 7 usa uma grade 3 x 3 centrada na presa: soma o desvio padrão dos 4 contadores axiais (acima, abaixo, esquerda, direita) com o desvio padrão dos 4 diagonais. O algoritmo usa a Eq. 6 e troca para a Eq. 7 só quando a Eq. 6 dá 0 (modo `switch`, o baseline).

### Como a nota vira movimento (PSO)

Os 19 virtuais se movem a cada iteração pela regra da velocidade do PSO:

```
v = w v + c1 r1 (pbest - p) + c2 r2 (gbest - p)
```

- `p` é a posição do virtual, `pbest` a melhor posição que ele já teve e `gbest` a melhor da subpopulação (a de menor nota).
- `r1` e `r2` são sorteados em [0, 1] a cada iteração (um por iteração; um por eixo na variação `r_axis`).
- A velocidade é convertida em um passo de uma célula: a direção, entre as 8 vizinhas, cujo ângulo fica mais perto de `v`. O virtual anda uma célula por iteração, dentro da vizinhança 5 x 5 do robô real. O `v` que entra na iteração seguinte é esse passo de uma célula (e não o `v` bruto), e começa em zero.
- Um virtual só troca de posição se a nova nota for menor ou igual à anterior.
- No fim, o robô real dá um passo na direção do `gbest`. Se esse passo é ilegal (fora do mapa ou célula ocupada), ele fica parado.

### Os parâmetros do PSO

| Parâmetro | Valor | Significado | O que acontece se mudar |
|---|---|---|---|
| `w` | 1 | Peso de inércia: quanto da velocidade anterior o virtual conserva | Maior, o virtual insiste na direção em que ia; menor, ele reage mais rápido aos atratores. Com `w` = 1 a velocidade anterior entra inteira |
| `c1` | 2 | Coeficiente cognitivo: atração para o `pbest`, a melhor posição do próprio virtual | Maior, cada virtual explora em torno do que ele mesmo achou de bom |
| `c2` | 2 | Coeficiente social: atração para o `gbest`, a melhor posição da subpopulação | Maior, os virtuais convergem mais depressa para o melhor ponto do grupo, com risco de convergir cedo demais |
| `Dmin` | 1 | Distância mínima desejada entre predadores, usada no `f_repel` | Maior, mais predadores passam a ser penalizados por ficarem perto. Com 1, a penalidade só vale para a mesma célula |
| `Tv` | 9 | Limite de diversidade: se a subpopulação virtual tem menos de 9 posições diferentes, ela é sorteada de novo na vizinhança do robô real | Maior, a subpopulação é reiniciada com mais frequência; menor, ela pode ficar presa em poucas posições |

O sorteio de nova população virtual também acontece quando o melhor do grupo é o próprio robô real (`gbest` = 0): ele já está na melhor posição que o grupo achou, e a subpopulação é reiniciada.

### Quando o robô trava

| Parâmetro | Valor | Efeito |
|---|---|---|
| Impasse | mais de 5 passos sem o robô real se mover | o robô real dá um passo aleatório (ruído) |
| Enxame convergido | mais de 10 passos sem nenhum robô do time se mover | todos os robôs dão um passo aleatório |

Os valores de `w`, `c1`, `c2`, `Dmin` e `Tv` vêm do artigo. As regras de desempate e o formato dos sorteios não vêm, e por isso aparecem como variações abaixo.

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
