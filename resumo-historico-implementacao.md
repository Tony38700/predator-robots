# Resumo histórico da implementação

Como o CCPSO-R foi implementado a primeira vez, o que mudou da primeira versão (v1) para a segunda (v2) e por quê. Escopo: apenas o Experimento 1.

---

## 1. Ponto de partida

Antes de escrever código, lemos o artigo inteiro e montamos:

- `article-data/paper-summary.md`: resumo do artigo, com um digest de **todas** as figuras e tabelas.
- `article-data/tasks.md`: lista de tarefas por fases e um **log de decisões** (Q1 a Q20 no início, Q21 a Q24 depois) com tudo que o artigo não especifica. Cada decisão tem a origem registrada (artigo, inferido do artigo ou assumido por nós).

Escolhas de projeto desde o início:

- Linguagem: **Python**; escopo: **só o Experimento 1** (o MAPS ficou fora).
- **Toda decisão ambígua vira uma opção no `Config`** (`pursuit/config.py`), para poder trocá-la depois sem reescrever o código.
- Código sem comentários nem docstrings, a pedido do grupo.

---

## 2. Primeira implementação

Módulos criados em `pursuit/`:

| Módulo | Responsabilidade |
|---|---|
| `geometry.py` | 8 direções, direção mais próxima (`nnd`), fecho convexo, teste "dentro / na borda / fora" |
| `world.py` | Grade limitada, legalidade dos movimentos (sem sobreposição, sem cortar quina), teste de captura |
| `prey.py` | As quatro presas: parada, aleatória, linear, linear inteligente |
| `fitness.py` | Os termos da nota (repulsão, cerco, distância, uniformidade Eq. 6 e Eq. 7) e a nota completa. Uma versão de referência, lenta e legível, e uma versão rápida com cache para as execuções |
| `ccpsor.py` | O Algoritmo 1: subpopulações, passo de PSO, aceitação gulosa, diversidade, passo do robô real, ruído |
| `episode.py` | Cenário (presa no centro, predadores sorteados por semente) e laço de um episódio |
| `exp1.py` | Executa a grade completa em paralelo |

Decisões iniciais que depois se mostraram importantes: desempate do melhor global, o que fazer com um passo ilegal, quando passar da Eq. 6 para a Eq. 7, o ruído aleatório e as regras da presa linear.

### Testes

43 testes automatizados (pytest). Alguns casos vêm direto das figuras do artigo: o exemplo da Fig. 5b (todos os quadrantes com contagem 1), o travamento da Fig. 6a (a Eq. 6 dá 0, a Eq. 7 não) e a presa da Fig. 12.

Dois ajustes nos testes ainda na fase inicial:

- Um teste da presa linear bloqueada falhou porque, com um predador bem à frente, as duas diagonais também ficam bloqueadas pela regra "qualquer um". Corrigimos o resultado esperado e acrescentamos o caso da Fig. 12 (diagonal bloqueada por um predador ortogonal), que também **apoia** essa regra (Q1).
- Limpeza de restos de teste antes da primeira execução.

---

## 3. Primeira execução (v1)

2000 episódios (5 tamanhos × 4 presas × 100 sementes). Resultado: **2000 de 2000 capturas**, o episódio mais longo com 429 passos, e 9 das 20 médias a menos de 2 erros padrão do artigo.

O problema estava na presa linear inteligente. Média de movimentos:

| Predadores | 4 | 8 | 12 | 16 | 24 |
|---|---|---|---|---|---|
| v1 | 59,1 | 57,1 | 48,9 | 41,4 | 33,0 |
| Artigo | 204,1 | 121,8 | 76,8 | 49,9 | 35,4 |

Com 4 predadores a presa estava **3,5 vezes mais fácil** que no artigo. A presa linear também estava mais fácil (36 contra 47).

---

## 4. Análise de sensibilidade sobre a v1

Mudamos uma escolha não especificada por vez, sempre contra a configuração-base, **sem usar isso para ajustar a base aos números do artigo**. Fizemos em etapas: primeiro as regras da presa, depois as dos predadores, depois o restante, e por fim o comportamento da presa inteligente quando bloqueada. Os resultados foram registrados no log de decisões.

O achado principal da v1: a regra "a presa linear só recalcula a direção quando a casa à frente está fora do mapa" parecia o maior fator do lado da presa (linear inteligente com 4 predadores: 59 passava para 216, o artigo tem 204). Isso levou a uma hipótese que, como veremos, estava errada.

---

## 5. Investigação da diferença com 4 predadores

Em vez de aceitar a explicação acima, olhamos **onde a presa estava sendo capturada**:

- Com 4 predadores, de 4 a 6 dos 8 setores ao redor da presa estão sempre vazios.
- Nosso desempate escolhia **o primeiro setor vazio em uma ordem fixa** (N, NE, L, SE, ...). Resultado: a presa ia para o **norte em 70 das 100 execuções**, nordeste em 17, leste em 11 e sudeste em 2.
- Ela era empurrada para um **canto**, onde bastam 2 predadores para capturar: **63 das 100 capturas foram em cantos**, 47 só no canto superior direito.

A ordem fixa era uma suposição arbitrária nossa, que o artigo não sustenta.

---

## 6. A mudança: v1 para v2

Alteração (com a aprovação do grupo): o desempate entre direções igualmente vazias passou a ser **aleatório**. A opção `heading_tie` entrou no `Config`, com a regra antiga disponível como variante (`heading_tie_first`) para poder reproduzi-la.

Também foi preciso:

- acrescentar testes para os dois modos de desempate;
- **refazer todas as execuções**, e também **toda a análise de sensibilidade**, porque ela havia sido feita sobre a base viciada;
- arquivar os resultados antigos em `results/v1/`.

### O que mudou nos números

Capturas em canto: de 63 para 22, distribuídas pelos quatro cantos; 47 capturas em campo aberto.

Linear inteligente, média de movimentos:

| Predadores | 4 | 8 | 12 | 16 | 24 |
|---|---|---|---|---|---|
| v1 (primeiro na ordem) | 59,1 | 57,1 | 48,9 | 41,4 | 33,0 |
| **v2 (desempate aleatório)** | **163,0** | **86,1** | **58,9** | **42,4** | **30,3** |
| Artigo | 204,1 | 121,8 | 76,8 | 49,9 | 35,4 |

Linear: de 36, 27, 22, 21, 18 (v1) para 43, 26, 20, 20, 17 (v2); artigo: 47, 42, 30, 26, 20. As presas parada e aleatória não foram afetadas.

Outras mudanças de resultado:

- 1999 de 2000 capturas (antes 2000 de 2000): uma execução com 4 predadores e presa linear inteligente atingiu o limite de 1000 passos.
- O episódio mais longo capturado passou de 429 para 846 passos, e a cauda longa da Fig. 10 do artigo apareceu.
- 11 de 20 médias a menos de 2 erros padrão do artigo (antes 9). Com 4 predadores, as quatro presas ficam todas dentro desse limite.

### Conclusão que foi retirada

Na v1, a regra de recálculo da direção parecia o maior efeito (59 contra 216). Na v2 o efeito quase some (198 contra 163 com 4 predadores, cerca de 1,4 erro padrão). Era uma **interação com o viés do desempate**, e não um efeito real. Isso foi corrigido no log de decisões (Q21), no relatório e no resumo de sensibilidade, para que a afirmação antiga não sobreviva em nenhum lugar.

### O que continua diferente

Com 8 e 12 predadores nossos predadores ainda são 20% a 40% mais rápidos para as presas parada, linear e linear inteligente. Nenhuma variação isolada da sensibilidade remove essa diferença. O maior efeito restante entre as escolhas dos predadores é o que o robô real faz quando o passo desejado é ilegal (Q16), algo que o artigo não diz.

---

## 7. Mudanças de organização no projeto

| Antes | Depois | Motivo |
|---|---|---|
| Comentários e docstrings em parte do código | Nenhum comentário, só o algoritmo | Pedido do grupo |
| Um CSV por variante e por pasta (`sens_*`, `exp1_runs.csv`), gráficos feitos por `figures.py` | **Um único arquivo**, `results/runs.csv`, com todas as execuções de todos os experimentos; gráficos no notebook `analysis.ipynb` | Resultados independentes dos gráficos, e todo experimento grava no mesmo lugar |
| Relatório da v1 | `results/experiment1-report.md` (v2), com nota de versão, seção sobre o desempate e uma limitação explícita | Registrar o que mudou e por quê |
| Listas de tarefas sem estado | Caixas marcadas em `tasks.md`: feito, adiado (Experimento 2 e MAPS) | Acompanhar o andamento |
| Sem `.gitignore` | `.gitignore` para caches, `draft.txt`, o PDF e as imagens do artigo e os gráficos gerados | Manter no repositório só o código, os dados e a documentação |

---

## 8. Lições

- **Um resultado muito melhor ou pior que o do artigo merece investigação**, e não só uma explicação plausível. O viés só apareceu ao olhar *onde* as capturas aconteciam.
- **Uma decisão arbitrária, como a ordem de um desempate, pode dominar o resultado.** Por isso toda decisão fica no `Config` e documentada.
- **Resultados antigos não se "consertam" em silêncio**: arquivamos a v1 e retiramos explicitamente a conclusão que dependia dela.
- Ainda pode haver vieses parecidos em regras que não examinamos. Isso consta como limitação no relatório.
