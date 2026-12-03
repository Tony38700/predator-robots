# Ordem da apresentação (4 pessoas)

Roteiro dos 18 slides do arquivo `apresentacao-ccpso-r.pptx`, na ordem em que estão nele. Cerca de 15 minutos no total.

## Divisão

| Pessoa | Slides | O que apresenta | Tempo |
|---|---|---|---|
| **1. Abertura** | 1 a 4 | Título e integrantes; o pega-pega no tabuleiro e a regra de captura; as 4 presas; a ideia da nota em vez de regras | 3 min |
| **2. Algoritmo** | 5 a 9 | A metaheurística (PSO e coevolução cooperativa); os 20 indivíduos por predador e o laço passo a passo; a uniformidade da Eq. 6; o travamento e a correção com a Eq. 7; o passo a passo dos robôs | 4 a 5 min |
| **3. Recorte e replicação** | 10 a 13 | O que o artigo não especifica (Q1 a Q24); por que só o Experimento 1; como replicamos; o erro do desempate que achamos e corrigimos | 3 a 4 min |
| **4. Variações e conclusões** | 14 a 18 | As 26 variações e o ranking; o gráfico de linhas; as 3 variações mais próximas; conclusões e limitações; agradecimento | 4 min |

O slide 9 (passo a passo dos robôs) fica com a pessoa 2 porque mostra o algoritmo em ação logo depois da Eq. 7. A pessoa 3 abre o bloco do recorte no slide 10.

## Slide a slide

| Slide | Pessoa | Título |
|---|---|---|
| 1 | 1 | Replicação do CCPSO-R no domínio de perseguição |
| 2 | 1 | O problema: pega-pega num tabuleiro |
| 3 | 1 | As quatro presas |
| 4 | 1 | A ideia: uma nota em vez de regras |
| 5 | 2 | A metaheurística: PSO + coevolução cooperativa |
| 6 | 2 | O algoritmo passo a passo |
| 7 | 2 | Uniformidade: a versão original (Eq. 6) |
| 8 | 2 | O travamento e a correção (Eq. 7) |
| 9 | 2 | Como os robôs se movem |
| 10 | 3 | O que o artigo não especifica |
| 11 | 3 | Por que só o Experimento 1 |
| 12 | 3 | Como replicamos |
| 13 | 3 | Um erro que achamos e corrigimos |
| 14 | 4 | Variações das regras |
| 15 | 4 | Média de passos por tipo de presa |
| 16 | 4 | As três variações mais próximas |
| 17 | 4 | Conclusões e limitações |
| 18 | 4 | Obrigado! |

## Frases de passagem sugeridas

- **1 para 2:** "Agora que sabemos qual é a nota, a [pessoa 2] explica como os predadores procuram boas posições."
- **2 para 3:** "Vimos como o algoritmo funciona. A [pessoa 3] mostra o que o artigo deixou em aberto e como replicamos."
- **3 para 4:** "Depois de corrigir o erro, nossos resultados ficaram perto do artigo, mas não iguais. A [pessoa 4] explica o que testamos para chegar mais perto."

## Perguntas prováveis

- **Pessoa 1:** "Por que a captura exige cercar a presa?" (definição mais difícil que a usual, Fig. 3 do artigo).
- **Pessoa 2:** "O que é uma metaheurística?" e "por que um robô real e vários virtuais?" (os virtuais testam posições na vizinhança 5x5 do real).
- **Pessoa 3:** "Por que não replicaram o MAPS?" (o código dos autores não está disponível) e "por que o resultado de vocês é diferente?" (cenários iniciais diferentes e decisões que o artigo não especifica; com 8 e 12 predadores os nossos são 20% a 40% mais rápidos).
- **Pessoa 4:** "Alguma variação acertou os números do artigo?" (não: as três mais próximas ficam em 16,4% a 17,0% de diferença média, contra 18,2% do baseline, o que provavelmente é ruído) e "como vocês validaram?" (50 testes automatizados, comparação com a Tabela 1, mesmo protocolo em todas as execuções). Fica melhor com quem conhece o `analysis.ipynb` e o `runs.csv`.

## O que conferir no arquivo `.pptx`

Ao ler os slides encontrei estes pontos:

- **Sem a tabela de resultados:** o slide com a tabela "replicação / artigo" (média de passos por tipo de presa e número de predadores) não está mais no arquivo. O slide 12 só diz como replicamos. Sem ela, a pessoa 3 não mostra o resultado principal, e o slide 13 e o 14 falam em "diferença" sem ter mostrado os números. Também não aparece "1999 capturas de 2000".
- **Sem o slide de declaração de IA e direitos do artigo:** os slides acabam em "Obrigado!". Se a disciplina pede a declaração, ela precisa estar em algum slide, e o notebook já tem o texto.
- **Slide 12 incompleto:** a última frase ("Mantivemos os parâmetros que o artigo deixa explícito") termina sem continuar, parece cortada.
- **Slide 2:** "trés" deveria ser "três", e há um espaço duplo em "compartilha  uma".
- **Slide 17:** a primeira frase ("Chegamos perto do artigo, mas não o reproduzimos exatamente.") aparece duas vezes.
- **Slides 15 e 16:** a legenda "Gerado pelo nosso notebook" aparece no slide 15; no 16 as legendas citam as cores (vermelho, amarelo, verde), então vale conferir se as imagens estão na mesma ordem.
- **Notas do apresentador:** o arquivo não tem notas. Se vocês quiserem as frases de passagem acima, elas precisam ser escritas nas notas de cada slide.
