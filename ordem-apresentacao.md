# Ordem da apresentação (4 pessoas)

Roteiro baseado em `resumo-simples.md`. Cada bloco leva cerca de 3 a 4 minutos.

| Pessoa | Seções | O que apresenta | Por que esse bloco |
|---|---|---|---|
| **1. Abertura** | §1 problema, §2 ideia | O pega-pega no tabuleiro, a regra de captura, os 4 tipos de presa, a pergunta do artigo e a nota (cerco, distância, uniformidade, repulsão) | É o contexto de que todos precisam e o menos técnico. Também pode abrir e fechar a apresentação. |
| **2. Núcleo do algoritmo** | §3 metaheurística, §4 passos 1 a 5 | O que é uma metaheurística, PSO, coevolução cooperativa, os 20 indivíduos por predador (1 real e 19 virtuais) e o laço passo a passo | É a parte de "como a metaheurística funciona" que o professor pediu, e merece a atenção total de uma pessoa. |
| **3. Detalhes e recorte** | §4 uniformidade (Eq. 6, o problema, Eq. 7), §5 o que o artigo diz e o que ficou em aberto, §6 por que só o Experimento 1 | O exemplo do travamento, o que o artigo não especifica (Q1 a Q24) e a limitação do MAPS | Responde à pergunta sobre o recorte. O travamento é uma história fechada, com a Fig. 6 no slide. |
| **4. Resultados** | §7 o que já foi feito, §8 limitações | As 2000 execuções, a tabela e o gráfico, onde concordamos e divergimos, o erro do desempate, a análise de sensibilidade e as limitações | É o bloco final e o que o professor mais vai questionar. Fica melhor com quem conhece melhor o `analysis.ipynb` e o `runs.csv`. |

## Dicas práticas

- **Passagem de bastão:** cada pessoa termina com uma frase que prepara a próxima, por exemplo: "agora que sabemos qual é a nota, a [2] explica como os predadores procuram boas posições."
- **Perguntas prováveis:**
  - A pessoa 4 vai ouvir "por que o resultado de vocês é diferente?". Deve conhecer a diferença de 20% a 40% com 8 e 12 predadores e o efeito de um passo ilegal (Q16).
  - A pessoa 3 vai ouvir "por que não o MAPS?".
- **Para aliviar a pessoa 4:** a história do erro do desempate pode ir para a pessoa 3, como exemplo de uma regra implícita que fez diferença. Assim a pessoa 4 tem mais tempo para as tabelas.
- **Quem fica com a pessoa 4:** quem escreveu o código com o Claude se encaixa melhor aqui, porque consegue responder às perguntas de implementação no final.
