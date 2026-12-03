# Variações: o que cada uma muda

Cada variação altera uma regra que o artigo não especifica e mantém todo o resto igual ao baseline (veja `experiment-protocol.md`). Este arquivo explica o que cada variação faz. Os resultados de cada uma estão no `variations-log.md` e nos gráficos do `analysis.ipynb`. As questões (Q1 a Q24) estão detalhadas no `questions.md`.

**Baseline:** a execução de referência, com todas as regras não especificadas na nossa escolha padrão. Não é uma variação.

**Quem é afetado:** algumas regras mudam o comportamento dos **predadores** (o algoritmo CCPSO-R), outras o da **presa**. As regras da presa só afetam os tipos de presa que as usam: a direção da presa linear só existe nas presas linear e linear esperta, e o desvio da presa esperta só na linear esperta. Nas outras presas essas variações dão resultado idêntico ao do baseline, como se confirmou nas execuções.

**Diferença:** a diferença absoluta média em relação ao artigo, sobre as 20 células (o baseline tem 18.2%). Quanto menor, mais perto do artigo.

## Variações de uma regra

### Regras dos predadores

| Variação | Questão | O que o baseline faz | O que a variação muda | Diferença |
|---|---|---|---|---|
| Só Eq. 6 | Q10 | Usa a Eq. 6 (uniformidade em 2×2 setores) e troca para a Eq. 7 (3×3 setores) quando a Eq. 6 vale 0 | Usa sempre a Eq. 6, nunca troca | 17.0% |
| Só Eq. 7 | Q10 | Idem | Usa sempre a Eq. 7 | 46.4% |
| Expansão L1 | Q8 | A distância na parcela de expansão (`f_expanse`) é a euclidiana (L2) | Usa a distância L1 (Manhattan: soma dos módulos das diferenças em x e y) | 26.8% |
| Desvio padrão amostral | Q9 | O desvio padrão da uniformidade divide por N (populacional) | Divide por N−1 (amostral, padrão do MATLAB) | 17.4% |
| Casco: ponto fora | Q7 | Quando o casco convexo dos predadores é degenerado (menos de 3 pontos ou todos alinhados), a presa conta como "na borda" (0.5) se estiver sobre o segmento ou sobre um ponto do casco | A presa conta sempre como "fora" (1) num casco degenerado | 18.1% |
| Melhor passo legal | Q16 | Se o passo do robô real em direção ao melhor global é ilegal (ocupado ou bloqueado), ele fica parado | Dá o passo legal que mais se aproxima do alvo, se algum se aproximar | 36.4% |
| Velocidade aleatória | Q14 | Os robôs virtuais começam com velocidade zero | Começam com uma velocidade inicial de uma direção aleatória | 20.1% |
| r1, r2 por eixo | Q15 | Cada robô sorteia um par escalar r1, r2 por atualização do PSO | Sorteia um par por coordenada (x e y separados) | 20.4% |
| Empate: último índice | Q20 | Quando vários indivíduos têm a mesma aptidão, o de menor índice vence (o robô real é o índice 1) | O de maior índice vence | 22.6% |
| Ruído de raio 2 | Q17 | O ruído (impasse ou ótimo local) é um passo legal aleatório em uma das 8 direções | O ruído é um salto para uma célula livre aleatória a até 2 células de distância | 18.5% |
| Herdar pbest | Q23 | Os melhores pessoais não passam de uma iteração para a outra | Os melhores pessoais são herdados entre iterações | 17.2% |
| Diagonal: ambas as células | Q1 | Um passo diagonal é bloqueado se **qualquer uma** das duas células ortogonais adjacentes estiver ocupada (não corta o canto) | Só é bloqueado se **as duas** estiverem ocupadas. Afeta presa e predadores | 38.5% |

### Regras da presa linear (presas linear e linear esperta)

A presa linear escolhe uma direção, a que tem o menor número de predadores, e anda nela até chegar à borda do mapa.

| Variação | Questão | O que o baseline faz | O que a variação muda | Diferença |
|---|---|---|---|---|
| Direção: semiplano | Q5 | Conta os predadores no setor de 45° centrado em cada uma das 8 direções (cada predador cai em um só setor) | Conta os predadores no semiplano à frente de cada direção (um predador pode contar para várias direções) | 21.0% |
| Direção: só na parede | Q21 | Recalcula a direção a cada passo em que a presa está numa célula da borda do mapa | Só recalcula quando a próxima célula na direção atual está fora do mapa | 17.3% |
| Empate de direção: primeira da ordem | Q5 | Entre direções igualmente vazias, escolhe ao acaso | Escolhe a primeira na ordem N, NE, E, SE, S, SO, O, NO. Foi o comportamento da primeira versão, que empurrava a presa para os cantos | 22.3% |
| Direções fora do mapa | Q22 | Só considera direções cuja próxima célula está dentro do mapa | Considera as 8 direções, mesmo as que apontam para fora do mapa | 29.7% |

### Regras da presa linear esperta (só a presa linear esperta)

Quando o caminho reto da presa esperta está bloqueado por um predador, ela desvia para o vizinho livre com o menor ângulo em relação à direção atual.

| Variação | Questão | O que o baseline faz | O que a variação muda | Diferença |
|---|---|---|---|---|
| Presa esperta: empate vai à célula menos cercada | Q24 | Se vários vizinhos têm o mesmo ângulo, escolhe o primeiro na ordem fixa das direções | Escolhe o vizinho com menos predadores ao redor (a até 1 célula de distância) | 16.5% |
| Presa esperta: empates aleatórios | Q24 | Idem | Escolhe ao acaso entre os vizinhos empatados | 18.5% |
| Presa esperta: qualquer célula livre | Q24 | Os candidatos ao desvio são os movimentos legais (célula livre, dentro do mapa, respeitando a regra diagonal) | Os candidatos são todos os vizinhos livres dentro do mapa, ignorando a regra diagonal | 21.8% |

## Exemplos de duas variações

### Direção: semiplano

A presa linear foge na direção das 8 com menos predadores. Exemplo: um predador a leste e outro a nordeste da presa.

| Direção | N | NE | L | SE | S | SO | O | NO |
|---|---|---|---|---|---|---|---|---|
| Contagem no setor (baseline) | 0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 |
| Contagem no semiplano | 1 | 2 | 2 | 1 | 0 | 0 | 0 | 0 |

No baseline, norte e sudeste empatam em 0 com as direções afastadas, e a presa pode sortear uma delas, que passa colada nos predadores. No semiplano, só as direções com nenhum predador à frente ficam com 0 (sul, sudoeste, oeste e noroeste), então a presa foge para o lado oposto ao grupo.

### Presa esperta: qualquer célula livre

A presa esperta anda para leste e há um predador na célula da frente. Ela precisa desviar para o vizinho de menor ângulo em relação ao leste.

- **Baseline:** o nordeste e o sudeste são os mais próximos do leste (cos 0,71), mas estão bloqueados pela regra da diagonal, porque a célula a leste está ocupada. Sobram norte e sul (cos 0), e ela vai para o norte.
- **Qualquer célula livre:** a regra da diagonal é ignorada, então o nordeste e o sudeste estão livres. Ela vai para o nordeste, que continua avançando para leste e passa pelo predador.

## Variações combinadas

Cada uma aplica ao mesmo tempo as mudanças de duas ou três variações acima. Só combinamos regras da presa.

| Variação | Combina | Diferença |
|---|---|---|
| Presa esperta: qualquer célula livre + Direção: semiplano | `smart_unoccupied` + `count_halfplane` | 16.4% |
| Direção: semiplano + Direção: só na parede | `count_halfplane` + `edge_on_wall` | 23.2% |
| Presa esperta: qualquer célula livre + Direção: só na parede | `smart_unoccupied` + `edge_on_wall` | 25.4% |
| Presa esperta: qualquer célula livre + semiplano + só na parede | `smart_unoccupied` + `count_halfplane` + `edge_on_wall` | 36.4% |
| Direção: semiplano + Diagonal: ambas | `count_halfplane` + `diag_both` | 38.5% |
| Direção: semiplano + só na parede + Diagonal: ambas | `count_halfplane` + `edge_on_wall` + `diag_both` | 38.5% |
| Direção: só na parede + Diagonal: ambas | `edge_on_wall` + `diag_both` | 38.6% |

As combinações com a diagonal ficam iguais à diagonal sozinha, porque essa regra domina o resultado.

## Como ler os números

- **Mais fácil que o artigo:** as variações que facilitam a captura (diagonal "ambas", melhor passo legal, direções fora do mapa) deixam nossos predadores ainda mais rápidos que os do artigo, e por isso ficam mais longe dele. O baseline já é mais rápido que o artigo na maioria das células.
- **Diferenças pequenas:** os ranks 1 a 8 ficam a cerca de 2 pontos do baseline, o que provavelmente está dentro do ruído de 100 sementes por célula.
