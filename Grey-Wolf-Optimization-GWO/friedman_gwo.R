# =============================================================================
# Friedman POR FUNCAO entre os algoritmos (aba GWO) - mesmo metodo do professor:
#   friedman.test()  +  friedmanmc() (pgirmess)
#
# Modular: le os resultados direto da planilha. Quando os colegas atualizarem
# as abas (ex.: EggHolder com erro <= 0,01), basta rodar de novo:
#     Rscript friedman_gwo.R  [planilha.xlsx]
# (rodar de dentro da pasta Grey-Wolf-Optimization-GWO)
#
# Saidas (na pasta resultados/):
#   friedman_por_funcao.csv  -> estatistica, gl e p-value de cada funcao
#   comparacoes_multiplas.csv -> friedmanmc de cada funcao
#   boxplot_funcoes.png      -> uma imagem com os 7 boxplots (5 algoritmos cada)
# =============================================================================

# ------------------------------ configuracao ---------------------------------
args       <- commandArgs(trailingOnly = TRUE)
RES        <- "resultados"   # pasta com a planilha e as saidas
PLANILHA   <- if (length(args) >= 1) args[1] else file.path(RES, "Algoritmos-TabelaResultados-GWO-corrigido.xlsx")
ALGORITMOS <- c("COA", "HHO", "GWO", "SMA", "CSA")   # WOA fora (nao foi feito)
LINHAS     <- 4:33                                    # 30 rodadas
COLUNAS    <- 2:8                                     # B..H = 7 funcoes
FUNCOES    <- c("Sphere (0,05)", "Rosenbrock (100)", "Rastrigin (100)",
                "Griewank (0,05)", "Schaffer F6 (0,001)", "Ackley (5)",
                "EggHolder")
VALOR_NC   <- 10000                                   # NC conta como 10.000
ALFA       <- 0.05

# ------------------------------ pacotes --------------------------------------
library(readxl)
if (!requireNamespace("pgirmess", quietly = TRUE)) {
  # se o pgirmess nao instalar, usa a copia identica da funcao (pgirmess 2.0.3)
  friedmanmc <- function(y, alpha = 0.05) {
    groups <- factor(c(col(y))); blocks <- factor(c(row(y)))
    N <- length(levels(blocks)); k <- length(levels(groups))
    mat <- t(apply(y, 1, rank)); sumrank <- colSums(mat)
    names(sumrank) <- colnames(y)
    dif <- NULL; noms <- NULL
    for (i in 1:(k - 1)) for (j in (i + 1):k) {
      dif  <- c(dif, abs(sumrank[i] - sumrank[j]))
      noms <- c(noms, paste(names(sumrank)[i], names(sumrank)[j], sep = "-"))
    }
    names(dif) <- noms
    crit <- qnorm(alpha / (k * (k - 1)), lower.tail = FALSE) * sqrt((N * k * (k + 1)) / 6)
    pval <- pmin(pnorm(-abs(dif), sd = sqrt(N * k * (k + 1) / 6)) * k * (k + 1), 1)
    list(dif.com = data.frame(obs.dif = dif, critical.dif = crit,
                              stat.signif = dif > crit, p.value = pval))
  }
} else library(pgirmess)

# ------------------------------ leitura --------------------------------------
le_aba <- function(aba) {
  bruto <- read_excel(PLANILHA, sheet = aba, col_names = FALSE,
                      range = "A1:H33", col_types = "text", .name_repair = "minimal")
  m <- as.matrix(bruto[LINHAS, COLUNAS])
  num <- suppressWarnings(matrix(as.numeric(m), nrow = nrow(m)))
  ruins <- is.na(num) & m != "NC"
  if (any(ruins, na.rm = TRUE))
    message(sprintf("[%s] valores nao numericos tratados como NC: %s", aba,
                    paste(unique(m[which(ruins)]), collapse = ", ")))
  num[is.na(num)] <- VALOR_NC
  num
}
dados <- lapply(ALGORITMOS, le_aba); names(dados) <- ALGORITMOS

# ------------------------------ testes ---------------------------------------
tab_f <- NULL; tab_mc <- NULL
for (f in seq_along(FUNCOES)) {
  testar <- sapply(ALGORITMOS, function(a) dados[[a]][, f])   # 30 x 5
  ft <- friedman.test(testar)
  mc <- friedmanmc(testar, alpha = ALFA)$dif.com
  ranks <- colMeans(t(apply(testar, 1, rank)))

  cat("\n=====", FUNCOES[f], "=====\n"); print(ft); print(mc)

  tab_f <- rbind(tab_f, data.frame(
    Funcao = FUNCOES[f], Qui2 = unname(ft$statistic), gl = unname(ft$parameter),
    p.value = ft$p.value,
    Ranks = paste(sprintf("%s=%.2f", ALGORITMOS, ranks), collapse = "; "),
    Mediana_GWO = median(testar[, "GWO"]),
    NC_GWO = sum(testar[, "GWO"] >= VALOR_NC)))
  tab_mc <- rbind(tab_mc, data.frame(Funcao = FUNCOES[f], Par = rownames(mc),
                                     mc, row.names = NULL))
}
dir.create(RES, showWarnings = FALSE)
write.csv(tab_f,  file.path(RES, "friedman_por_funcao.csv"),   row.names = FALSE)
write.csv(tab_mc, file.path(RES, "comparacoes_multiplas.csv"), row.names = FALSE)

# ------------------------------ boxplot --------------------------------------
library(ggplot2)
TITULOS <- FUNCOES; TITULOS[7] <- "EggHolder (0,01)"
longo <- do.call(rbind, lapply(seq_along(FUNCOES), function(f)
  do.call(rbind, lapply(ALGORITMOS, function(a)
    data.frame(Funcao = TITULOS[f], Algoritmo = a, Iteracoes = dados[[a]][, f])))))
longo <- longo[longo$Iteracoes < VALOR_NC, ]   # NC fica fora do grafico (como na figura da turma)
longo$Algoritmo <- factor(longo$Algoritmo, levels = sort(ALGORITMOS))
g <- ggplot(longo, aes(Algoritmo, Iteracoes)) +
  geom_boxplot() +
  facet_wrap(~ Funcao, scales = "free_y", ncol = 3) +
  labs(title = "Comparação dos tempos de convergência",
       x = "Algoritmo", y = "Número de Iterações",
       caption = "Rodadas NC não exibidas") +
  theme_bw()
ggsave(file.path(RES, "boxplot_funcoes.png"), g, width = 9, height = 6, dpi = 150)
cat("\nArquivos gerados em resultados/: friedman_por_funcao.csv, comparacoes_multiplas.csv, boxplot_funcoes.png\n")
