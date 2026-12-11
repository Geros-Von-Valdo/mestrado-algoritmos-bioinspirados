# Atividade 2 - Analise comparativa dos 6 cenarios do Algoritmo Genetico
# Teste de Friedman + pos-teste par-a-par (friedmanmc), igual ao script
# de exemplo do professor, so que lendo os dados de resultados/results.csv em vez
# de vetores digitados na mao.

if (!require(pgirmess)) install.packages("pgirmess")
library(pgirmess)

RES <- "resultados"   # pasta com os dados e as saidas
dir.create(RES, showWarnings = FALSE)

dados <- read.csv(file.path(RES, "results.csv"))

# Rotulo de cada cenario (A1..A6), na ordem da tabela do enunciado
dados$cenario <- paste0(
  ifelse(dados$selection == "tournament", "T", "R"), "_",
  dados$pop_size, "_", dados$generations
)

cenarios  <- unique(dados$cenario)
n_rodadas <- min(table(dados$cenario))

mat <- matrix(NA, nrow = n_rodadas, ncol = length(cenarios),
              dimnames = list(NULL, cenarios))

for (c in cenarios) {
  valores  <- dados$best_fitness[dados$cenario == c]
  mat[, c] <- valores[seq_len(n_rodadas)]
}

# --- Estatisticas descritivas por cenario (vai na tabela do relatorio) ---
resumo <- data.frame(
  cenario = colnames(mat),
  media   = apply(mat, 2, mean),
  mediana = apply(mat, 2, median),
  dp      = apply(mat, 2, sd),
  minimo  = apply(mat, 2, min),
  maximo  = apply(mat, 2, max)
)
print(resumo)
write.csv(resumo, file.path(RES, "resumo_cenarios.csv"), row.names = FALSE)

# --- Teste de Friedman (compara os 6 cenarios simultaneamente) ---
ft <- friedman.test(mat)
print(ft)

# --- Pos-teste par-a-par (qual cenario difere de qual) ---
pos_teste <- friedmanmc(mat)
print(pos_teste)

# --- Boxplot Melhorado ---
png(file.path(RES, "boxplot_cenarios.png"), width = 900, height = 650)

# 1. Ajusta as margens do gráfico: c(embaixo, esquerda, cima, direita)
# Aumentamos a margem de baixo (para 10) para caber o texto na vertical sem cortar
par(mar = c(10, 5, 4, 2) + 0.1) 

# 2. Cria rótulos bonitos mapeando os cenários da sua atividade
nomes_cenarios <- c("A1: Torneio (15/30)", "A2: Roleta (15/30)", 
                    "A3: Torneio (150/30)", "A4: Roleta (150/30)", 
                    "A5: Torneio (15/300)", "A6: Roleta (15/300)")

# 3. Plota o gráfico com cores alternadas e títulos exatos
boxplot(mat,
        main = "Desempenho do Algoritmo Genético: Minimização da Função Sphere",
        names = nomes_cenarios,
        ylab = "Fitness Final f(x) (Quanto mais perto de 0, melhor)",
        col = c("steelblue", "tomato", "steelblue", "tomato", "steelblue", "tomato"),
        las = 2,       # Rotaciona os nomes do eixo X para a vertical
        cex.axis = 1.1 # Aumenta levemente a fonte dos textos dos eixos
)

# 4. Adiciona uma legenda visual no canto superior para indicar as cores
legend("topright", 
       legend = c("Seleção por Torneio", "Seleção por Roleta"), 
       fill = c("steelblue", "tomato"),
       bty = "n",      # Remove a borda da caixa da legenda
       cex = 1.1)

dev.off()

cat("\nResumo salvo em resultados/resumo_cenarios.csv\n")
cat("Boxplot salvo em resultados/boxplot_cenarios.png\n")
