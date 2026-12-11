# Grey Wolf Optimizer (GWO): experimento de Eberhart & Shi

## A atividade

Cada aluno implementou uma meta-heurística (seminário) e replicou o experimento de Eberhart & Shi.
Depois, os resultados de todos foram reunidos numa planilha e comparados por função com o teste de
Friedman. Esta pasta é a parte do **GWO**.

| Parâmetro | Valor |
|---|---|
| População | 30 |
| Dimensão | 30 (2D em Schaffer F6 e EggHolder) |
| Rodadas | 30 por função |
| Critério de parada | Erro mínimo (limiar por função) |
| Máximo de iterações | 10.000; se não convergir, a rodada é **NC** |
| Saída por rodada | Número de iterações para convergir |
| Limites xmin/xmax | Nenhum durante a busca (as faixas servem só para a população inicial) |

| # | Função | Limiar de erro |
|---|---|---|
| 1 | Sphere | 0,05 |
| 2 | Rosenbrock | 100 |
| 3 | Rastrigin | 100 |
| 4 | Griewank | 0,05 |
| 5 | Schaffer F6 (2D) | 0,001 |
| 6 | Ackley | 5 |
| 7 | EggHolder (2D) | 0,01 |

Na comparação, o GWO foi testado contra **COA, HHO, SMA e CSA**, implementados pelos colegas.

## O algoritmo

O GWO (Mirjalili, Mirjalili & Lewis, 2014) imita a **hierarquia social** e a **caça** do
lobo-cinzento. As três melhores soluções encontradas até o momento são os líderes **α, β e δ**, e o
resto da alcateia (ω) se move guiado por eles.

Para cada lobo, dimensão *j* e líder L ∈ {α, β, δ}:

```
A = 2·a·r1 − a        C = 2·r2           (r1, r2 ~ U(0,1))
D_L = |C · X_L − X|                       distância ao líder
X'_L = X_L − A · D_L                      movimento guiado pelo líder
X(t+1) = (X'_α + X'_β + X'_δ) / 3         nova posição
```

- `a` decresce linearmente de 2 a 0 ao longo das iterações.
- |A| > 1 → exploração (o lobo se afasta do líder); |A| < 1 → intensificação (ataque à presa).
- `C` dá um peso aleatório à atração do líder, o que ajuda a escapar de mínimos locais.

### Pseudocódigo

```
Entrada: f, N = 30 lobos, dimensão D, T = 10.000, limiar ε, ótimo f*
Saída: iterações para convergir (ou NC)

 1: Inicializar X_i aleatoriamente na faixa de inicialização
 2: para t ← 0 até T − 1 faça
 3:     para cada lobo i: e_i ← |f(X_i) − f*|; atualizar α, β, δ
 4:     se erro(α) ≤ ε então retornar t + 1
 5:     a ← 2 · (1 − t / T)
 6:     para cada lobo i e dimensão j faça
 7:         para cada líder L ∈ {α, β, δ}:
 8:             A ← 2·a·r1 − a;  C ← 2·r2
 9:             X'_L ← X_L,j − A · |C · X_L,j − X_i,j|
10:         X_i,j ← (X'_α + X'_β + X'_δ) / 3       ▷ sem truncar em xmin/xmax
11: retornar NC
```

**Detalhe de implementação:** o GWO minimiza o erro |f − f*|. No EggHolder isso é necessário porque,
sem limites, a função não tem mínimo global (f → −∞ fora do domínio usual).

## Arquivos

| Arquivo | O que é |
|---|---|
| `gwo.c` | GWO + as 7 funções; gera `resultados/gwo_resultados.csv` |
| `friedman_gwo.R` | Lê a planilha, roda Friedman + `friedmanmc` por função e gera o boxplot |
| `monta_aba_gwo.py` | Reescreve a aba GWO da planilha a partir dos CSVs |
| `resultados/Algoritmos-TabelaResultados-GWO-corrigido.xlsx` | Planilha da turma com a aba GWO final |
| `resultados/friedman_por_funcao.csv` | χ², gl, p-value e ranks médios por função |
| `resultados/comparacoes_multiplas.csv` | Saída do `friedmanmc` para cada função |
| `resultados/gwo_resultados.csv` | Última execução do `gwo.c` (EggHolder com erro ≤ 0,01) |
| `resultados/boxplot_funcoes.png` | Boxplot dos 5 algoritmos em cada função |

Tudo o que é gerado vai para a pasta `resultados/`. Rode os comandos de dentro desta pasta.

## Como rodar

```bash
gcc -O2 -o gwo gwo.c -lm
./gwo                     # as 7 funções (semente = hora atual)
./gwo 20261124 7          # semente fixa, só o EggHolder

Rscript friedman_gwo.R    # lê resultados/Algoritmos-TabelaResultados-GWO-corrigido.xlsx
python3 monta_aba_gwo.py  # opcional: remonta a aba GWO da planilha
```

## Resultados

![Boxplot por função](resultados/boxplot_funcoes.png)

| Função | GWO convergiu | Mediana (iterações) | Posição do GWO (rank médio) | Friedman p-value |
|---|---|---|---|---|
| Sphere | 30/30 | 64 | 4º de 5 | 5,5 × 10⁻¹⁴ |
| Rosenbrock | 30/30 | 59,5 | 4º | 2,0 × 10⁻¹⁹ |
| Rastrigin | 30/30 | 90,5 | 4º | 1,8 × 10⁻²⁰ |
| Griewank | 30/30 | 71,5 | 3º | 2,1 × 10⁻¹⁷ |
| Schaffer F6 | 29/30 | 74 | 4º | 6,2 × 10⁻¹⁸ |
| Ackley | 28/30 | 51,5 | 4º | 3,8 × 10⁻²⁴ |
| EggHolder | 26/30 | 2.229,5 | 3º | 6,0 × 10⁻²⁴ |

*(mediana só das rodadas que convergiram; nos testes, NC conta como 10.000)*

**Como ler o resultado:**
- **O GWO é consistente, mas lento.** Convergiu em 100% das rodadas de Sphere, Rosenbrock,
  Rastrigin e Griewank, com pouca variação, mas ficou atrás do HHO e do SMA na maioria das funções.
- **Por que é lento:** com T = 10.000, o parâmetro `a` ainda vale ≈ 1,98 quando o GWO converge
  (cerca de 50 a 150 iterações), ou seja, ele termina na fase de exploração. Um T menor, ou outro
  esquema para `a`, tende a acelerar a convergência.
- **EggHolder:** os colegas rodaram com limiar 0,001 e o GWO com 0,01, então essa comparação
  favorece o GWO e deve ser lida com cuidado.
