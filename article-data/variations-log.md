# Registro de execuções e variações

Atualizado à mão depois de cada execução. **Completa** significa as 20 células (4 tipos de presa x 5 tamanhos de enxame) com 100 sementes, como exige o `experiment-protocol.md`. Só execuções completas entram nos gráficos do `analysis.ipynb`. Diferença = diferença absoluta média em relação à Tabela 1 do artigo, sobre as 20 células (média de movimentos, em percentual); a diferença com sinal é negativa quando nossos predadores são mais rápidos.

## Referência

| Execução | Guardada como | Situação |
|---|---|---|
| Baseline (nenhuma regra alterada; não é uma variação) | `exp1` / `baseline` | Completa, diferença 18.2%, com sinal -12.9% |
| Cópia do baseline das primeiras execuções de sensibilidade | `sensitivity` / `baseline` | Duplicata, ignorada |

## Variações de uma regra (todas completas, ordenadas pela diferença)

| # | Variação | Mudança na configuração | Questão | Guardada como | Diferença | Diferença com sinal |
|---|---|---|---|---|---|---|
| 1 | Presa esperta: empate vai à célula menos cercada | `smart_blocked=tie_fewer_predators` | Q24 | `sensitivity` / `smart_tie_fewer` | 16.5% | -11.2% |
| 2 | Só Eq. 6 | `uniformity_mode=eq6` | Q10 | `sensitivity` / `eq6` | 17.0% | +3.2% |
| 3 | Herdar pbest | `pbest_inherit=True` | Q23 | `sensitivity` / `pbest_inherit` | 17.2% | -12.8% |
| 4 | Direção: só na parede | `edge_rule=on_wall` | Q21 | `sensitivity` / `edge_on_wall` | 17.3% | -10.4% |
| 5 | Desvio padrão amostral | `std_ddof=1` | Q9 | `sensitivity` / `std_sample` | 17.4% | -15.8% |
| 6 | Casco: ponto fora | `degenerate_edge=False` | Q7 | `sensitivity` / `hull_outside` | 18.1% | -12.8% |
| 7 | Ruído de raio 2 | `noise_radius=2` | Q17 | `sensitivity` / `noise_r2` | 18.5% | -13.4% |
| 8 | Presa esperta: empates aleatórios | `smart_blocked=tie_random` | Q24 | `sensitivity` / `smart_tie_random` | 18.5% | -13.2% |
| 9 | Velocidade aleatória | `init_velocity=random` | Q14 | `sensitivity` / `vel_random` | 20.1% | -20.1% |
| 10 | r1, r2 por eixo | `r_mode=axis` | Q15 | `sensitivity` / `r_axis` | 20.4% | -20.4% |
| 11 | Direção: semiplano | `heading_count=halfplane` | Q5 | `sensitivity` / `count_halfplane` | 21.0% | -15.5% |
| 12 | Presa esperta: qualquer célula livre | `smart_blocked=unoccupied` | Q24 | `sensitivity` / `smart_unoccupied` | 21.8% | +0.9% |
| 13 | Empate de direção: primeira da ordem | `heading_tie=first` | Q5 | `sensitivity` / `heading_tie_first` | 22.3% | -17.0% |
| 14 | Empate: último índice | `gbest_tie=last` | Q20 | `sensitivity` / `tie_last` | 22.6% | -19.6% |
| 15 | Expansão L1 | `expanse_norm=l1` | Q8 | `sens1000` / `expanse_l1` (sementes 1 a 100) | 26.8% | -26.7% |
| 16 | Direções fora do mapa | `heading_in_bounds=False` | Q22 | `sensitivity` / `heading_any` | 29.7% | -24.4% |
| 17 | Melhor passo legal | `illegal_step=best_legal` | Q16 | `sens1000` / `step_best_legal` (sementes 1 a 100) | 36.4% | -36.4% |
| 18 | Diagonal: ambas as células | `diag_rule=both` | Q1 | `sensitivity` / `diag_both` | 38.5% | -38.5% |
| 19 | Só Eq. 7 | `uniformity_mode=eq7` | Q10 | `sensitivity` / `eq7` | 46.4% | +13.8% |

Notas:
- As variações "Presa esperta: ..." mudam apenas o desvio lateral da presa linear esperta quando seu caminho reto está bloqueado (Q24). Não têm relação com o número de predadores. A `smart_tie_fewer` desempata a direção escolhendo a célula com menos predadores adjacentes.
- O baseline tem 18.2%, então os ranks 1 a 8 ficam a cerca de 2 pontos dele, o que provavelmente está dentro do ruído de 100 sementes por célula.
- As regras de direção e da presa esperta (ranks 1, 4, 8, 11, 12, 13, 16) deram resultados idênticos aos do baseline para as presas parada e aleatória em todas as células, então só mudam os tipos de presa linear. A `diag_both` muda todos os tipos de presa, o que significa que a regra diagonal também afeta os movimentos dos predadores.
- As cópias antigas `sensitivity` / `expanse_l1` e `sensitivity` / `step_best_legal` (só 4 e 8 predadores) foram substituídas pelas execuções de 1000 sementes e são ignoradas.

## Variações combinadas (todas completas, ordenadas pela diferença)

| Variação | Guardada como | Diferença | Diferença com sinal |
|---|---|---|---|
| Presa esperta: qualquer célula livre + Direção: semiplano | `smart_unoccupied+count_halfplane` | 16.4% | -8.4% |
| Direção: semiplano + Direção: só na parede | `count_halfplane+edge_on_wall` | 23.2% | -4.9% |
| Presa esperta: qualquer célula livre + Direção: só na parede | `smart_unoccupied+edge_on_wall` | 25.4% | +5.0% |
| Presa esperta: qualquer célula livre + semiplano + só na parede | `smart_unoccupied+count_halfplane+edge_on_wall` | 36.4% | +14.2% |
| Direção: semiplano + Diagonal: ambas | `count_halfplane+diag_both` | 38.5% | -38.5% |
| Direção: semiplano + só na parede + Diagonal: ambas | `count_halfplane+edge_on_wall+diag_both` | 38.5% | -38.5% |
| Direção: só na parede + Diagonal: ambas | `edge_on_wall+diag_both` | 38.6% | -38.6% |

Diferença por tipo de presa da combinação mais próxima (Presa esperta: qualquer célula livre + Direção: semiplano): parada 18.1%, aleatória 11.7%, linear 27.8%, linear esperta 8.0%. É a execução mais próxima na presa linear esperta, e pior que o baseline na linear (22.8%). As combinações com `diag_both` se comportam como a `diag_both` sozinha.

## Cronologia

1. 22 nov: baseline, grade completa (`exp1`).
2. 22 nov: primeira análise de sensibilidade, cerca de 25 variantes com 100 sementes, cobertura parcial (4 e 8 predadores, só alguns tipos de presa).
3. 30 nov: `step_best_legal` e `expanse_l1`, grade completa com 1000 sementes (`sens1000`).
4. 30 nov: as 9 variações uniformes do lado dos predadores completadas na grade completa (`eq6`, `eq7`, `std_sample`, `hull_outside`, `vel_random`, `r_axis`, `noise_r2`, `tie_last`, `pbest_inherit`).
5. 30 nov: as outras 8 variações de uma regra completadas na grade completa (`diag_both`, `count_halfplane`, `heading_any`, `edge_on_wall`, `heading_tie_first`, `smart_unoccupied`, `smart_tie_random`, `smart_tie_fewer`).
6. 30 nov: as 7 variações combinadas completadas na grade completa.

## Gráficos

O gráfico de linhas mostra o artigo, o baseline e as 3 execuções mais próximas pela diferença sobre as 20 células: Presa esperta: qualquer célula livre + Direção: semiplano (16.4%), Presa esperta: empate vai à célula menos cercada (16.5%) e Só Eq. 6 (17.0%). Há três gráficos de barras sobrepostas, um para cada uma dessas execuções, com as mesmas cores do gráfico de linhas e o artigo sempre em azul. Uma tabela no notebook dá a diferença por tipo de presa. Todos os gráficos estão no `analysis.ipynb`.

## A decidir

- Decidido: o ranking usa a diferença absoluta média sobre as 20 células (todos os tipos de presa). As execuções do topo diferem do baseline só em alguns tipos de presa, o que a tabela por tipo de presa deixa visível.
- Acrescentar regras ainda não testadas ou combinar as do topo (por exemplo `smart_tie_fewer` com `eq6`); nada na fila.
