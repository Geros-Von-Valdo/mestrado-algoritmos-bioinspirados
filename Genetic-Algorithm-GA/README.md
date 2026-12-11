# Algoritmo Genético (GA): roleta × torneio

## A atividade

Minimizar a função **Sphere em 1D**, f(x) = x², com x ∈ [−1, 1], usando um Algoritmo Genético
com codificação binária e comparando dois métodos de seleção: **roleta** e **torneio**.

- **Atividade 1:** implementar o GA e rodar as duas seleções.
- **Atividade 2:** rodar 6 cenários, com 30 rodadas cada, variando seleção, tamanho da população e
  número de gerações, e compará-los com o teste de Friedman.

| Cenário | Seleção | População | Gerações |
|---|---|---|---|
| A1 | Torneio | 15 | 30 |
| A2 | Roleta | 15 | 30 |
| A3 | Torneio | 150 | 30 |
| A4 | Roleta | 150 | 30 |
| A5 | Torneio | 15 | 300 |
| A6 | Roleta | 15 | 300 |

## O algoritmo

| Componente | Escolha |
|---|---|
| Cromossomo | 22 bits, decodificado de [0, 2²² − 1] para x ∈ [−1, 1] (resolução ≈ 4,8 × 10⁻⁷) |
| Fitness | 1 / (1 + f(x)): quanto menor f(x), maior o fitness |
| Seleção | Roleta (proporcional ao fitness) ou torneio (k = 3) |
| Cruzamento | Um ponto, taxa 60% |
| Mutação | Bit-flip, 1% por bit |

Ciclo de uma geração: decodificar e avaliar → selecionar pais → cruzar → mutar → nova população.
O resultado de cada rodada é o melhor f(x) ao final das gerações.

## Arquivos

| Arquivo | O que é |
|---|---|
| `ga.c` | Implementação do GA, com parâmetros por linha de comando |
| `run_experimentos.sh` | Roda os 6 cenários × 30 rodadas e grava `resultados/results.csv` |
| `analise.R` | Estatística descritiva, Friedman, `friedmanmc` e boxplot |
| `script.ipynb` | Notebook que executa tudo em sequência (feito para o Colab) |
| `resultados/results.csv` | 180 execuções (selection, pop_size, generations, best_fitness = melhor f(x)) |
| `resultados/resumo_cenarios.csv` | Média, mediana, desvio, mínimo e máximo por cenário |
| `resultados/boxplot_cenarios.png` | Boxplot dos 6 cenários |

Tudo o que é gerado vai para a pasta `resultados/`.

## Como rodar

```bash
gcc -std=c99 -O2 -o ga ga.c
./ga -p 15 -g 30 -s tournament      # uma execução avulsa
./run_experimentos.sh               # os 6 cenários (gera resultados/results.csv)
Rscript analise.R                   # resumo, Friedman e boxplot
```

Opções do `ga`: `-p` população, `-g` gerações, `-s roulette|tournament`, `-o arquivo.csv`
(acrescenta o resultado) e `-q` (modo silencioso).

## Resultados

![Boxplot dos cenários](resultados/boxplot_cenarios.png)

| Cenário | Mediana de f(x) | Máximo de f(x) |
|---|---|---|
| A1 Torneio 15/30 | 1,4 × 10⁻¹² | 2,4 × 10⁻⁴ |
| A2 Roleta 15/30 | 2,2 × 10⁻³ | 1,8 × 10⁻¹ |
| A3 Torneio 150/30 | 5,7 × 10⁻¹⁴ | 5,7 × 10⁻¹⁴ |
| A4 Roleta 150/30 | 1,3 × 10⁻⁵ | 1,3 × 10⁻³ |
| A5 Torneio 15/300 | 5,7 × 10⁻¹⁴ | 5,7 × 10⁻¹⁴ |
| A6 Roleta 15/300 | 2,4 × 10⁻³ | 8,4 × 10⁻² |

**Friedman:** χ² = 135,48, gl = 5, p < 2,2 × 10⁻¹⁶. Existe diferença entre os cenários.

**Como ler o resultado:**
- **O torneio é muito melhor que a roleta.** Com 150 indivíduos ou 300 gerações (A3 e A5), o torneio
  chega em todas as rodadas ao melhor valor que o cromossomo consegue representar (5,7 × 10⁻¹⁴,
  o ponto da grade mais próximo de x = 0).
- **A roleta perde pressão seletiva perto do ótimo.** Com fitness = 1/(1 + x²), todos os
  indivíduos próximos de 0 têm fitness ≈ 1, então a roleta escolhe quase ao acaso entre eles.
  Mais gerações não ajudam: A2 e A6 não diferem (p = 1). A população maior (A4) melhora a mediana, mas não difere significativamente de A2 (p = 0,12).
- **No pós-teste,** A3 e A5 diferem de todos os cenários com roleta. A1 difere de A2 e A6, mas não
  de A3, A4 e A5.
