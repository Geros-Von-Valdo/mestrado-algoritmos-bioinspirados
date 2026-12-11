"""Reescreve a aba GWO a partir dos CSVs gerados por friedman_gwo.R.
Uso: python3 monta_aba_gwo.py  (rodar de dentro da pasta Grey-Wolf-Optimization-GWO;
     entrada/saida: resultados/Algoritmos-TabelaResultados-GWO-corrigido.xlsx)
"""
import csv, math, os
import openpyxl
from openpyxl.drawing.image import Image
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

RES = "resultados"
ARQ = os.path.join(RES, "Algoritmos-TabelaResultados-GWO-corrigido.xlsx")

wb = openpyxl.load_workbook(ARQ)
ws = wb["GWO"]

# limpa tudo abaixo dos dados (analise antiga)
for mr in list(ws.merged_cells.ranges):
    if mr.min_row >= 35: ws.unmerge_cells(str(mr))
for row in ws.iter_rows(min_row=35, max_row=ws.max_row):
    for c in row:
        c.value = None; c.style = "Normal"
for r in range(35, ws.max_row + 1):
    ws.row_dimensions[r].height = None
ws._images = []

# dados centralizados (inclui EggHolder)
for r in range(4, 34):
    for col in range(1, 9):
        ws.cell(r, col).alignment = Alignment(horizontal="center")
for col in range(1, 9):
    ws.cell(3, col).alignment = Alignment(horizontal="center", wrap_text=True)

TIT = Font(name="Arial", bold=True, size=12, color="FFFFFF")
FT_TIT = PatternFill("solid", fgColor="434343")
CAB = Font(name="Arial", bold=True, size=10)
FT_CAB = PatternFill("solid", fgColor="D9D9D9")
NORM = Font(name="Arial", size=10)
MONO = Font(name="Consolas", size=10)
fina = Side(style="thin", color="999999")
BORDA = Border(left=fina, right=fina, top=fina, bottom=fina)

larg = {"A": 24, "B": 16, "C": 16, "D": 16, "E": 16, "F": 18, "G": 16, "H": 18}
for k, v in larg.items():
    ws.column_dimensions[k].width = v
CHARS_LINHA = sum(larg.values()) * 1.0

linha = [36]


def titulo(txt):
    r = linha[0]
    ws.merge_cells(f"A{r}:H{r}")
    c = ws[f"A{r}"]; c.value = txt; c.font = TIT; c.fill = FT_TIT
    c.alignment = Alignment(vertical="center")
    ws.row_dimensions[r].height = 24
    linha[0] = r + 2


def paragrafo(txt, fonte=NORM, extra=1):
    r = linha[0]
    ws.merge_cells(f"A{r}:H{r}")
    c = ws[f"A{r}"]; c.value = txt; c.font = fonte
    c.alignment = Alignment(wrap_text=True, vertical="top")
    n = math.ceil(len(txt) / CHARS_LINHA)
    ws.row_dimensions[r].height = 16 * n + 10
    linha[0] = r + 1 + extra


def tabela(cabecalho, linhas):
    r = linha[0]
    for j, h in enumerate(cabecalho):
        c = ws.cell(r, 1 + j, h); c.font = CAB; c.fill = FT_CAB; c.border = BORDA
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    for i, lin in enumerate(linhas):
        for j, v in enumerate(lin):
            c = ws.cell(r + 1 + i, 1 + j, v); c.font = NORM; c.border = BORDA
            c.alignment = Alignment(horizontal="center", vertical="center")
    linha[0] = r + len(linhas) + 3


fried = list(csv.DictReader(open(os.path.join(RES, "friedman_por_funcao.csv"), encoding="utf-8")))
mc = list(csv.DictReader(open(os.path.join(RES, "comparacoes_multiplas.csv"), encoding="utf-8")))
nova_egg = [r[1] for r in list(csv.reader(open(os.path.join(RES, "gwo_resultados.csv"))))[1:]]
ws["H34"] = ",".join("10000" if v == "NC" else v for v in nova_egg)
nome = lambda f: "EggHolder (0,01)" if f == "EggHolder" else f

# 1. Friedman
titulo("1. TESTE DE FRIEDMAN POR FUNÇÃO (COA, CSA, GWO, HHO, SMA | α = 0,05 | NC = 10.000)")
tabela(["Função", "χ²", "gl", "p-value", "Diferença significativa?"],
       [[nome(f["Funcao"]), round(float(f["Qui2"]), 3), int(float(f["gl"])),
         f"{float(f['p.value']):.3e}", "Sim" if float(f["p.value"]) < 0.05 else "Não"] for f in fried])

# 2. Comparacoes multiplas
titulo("2. COMPARAÇÕES MÚLTIPLAS (friedmanmc)")
tabela(["Função", "Par", "obs.dif", "critical.dif", "stat.signif", "p.value"],
       [[nome(m["Funcao"]), m["Par"], float(m["obs.dif"]), round(float(m["critical.dif"]), 3),
         m["stat.signif"], f"{float(m['p.value']):.3e}"] for m in mc])

# Boxplot (ao lado da tabela de Friedman)
img = Image(os.path.join(RES, "boxplot_funcoes.png"))
img.width, img.height = 900, 600
ws.add_image(img, "J36")

# ================= 5. CONCEITO =================
titulo("3. CONCEITO DO ALGORITMO: GREY WOLF OPTIMIZER (GWO)")
for t in [
    "O Grey Wolf Optimizer (GWO), proposto por Mirjalili, Mirjalili e Lewis (2014), é uma meta-heurística "
    "populacional inspirada na hierarquia social e na estratégia de caça do lobo-cinzento (Canis lupus). "
    "Esses lobos vivem em alcateias com uma hierarquia rígida de quatro níveis: alfa (α), o líder que toma as "
    "decisões; beta (β), que auxilia o alfa; delta (δ), subordinado aos dois primeiros; e ômega (ω), o restante "
    "do grupo. No algoritmo, cada lobo é uma solução candidata. As três melhores soluções encontradas até o "
    "momento são α, β e δ, e todas as demais (ω) seguem esses três líderes.",

    "A caça tem três etapas: cercar a presa, perseguir e atacar. Como a posição do ótimo (a presa) é "
    "desconhecida, supõe-se que α, β e δ sabem melhor onde ela está. O cerco é modelado por "
    "D = |C·Xp − X| e X(t+1) = Xp − A·D, em que Xp é a posição de um líder. Os coeficientes são "
    "A = 2a·r1 − a e C = 2·r2, com r1 e r2 aleatórios em [0, 1]. A nova posição de cada lobo é a média de "
    "três movimentos, um em direção a cada líder: X(t+1) = (X1 + X2 + X3) / 3.",

    "O parâmetro a decresce linearmente de 2 até 0 ao longo das iterações e controla o equilíbrio entre "
    "exploração e intensificação. Quando |A| > 1, o lobo se afasta do líder e explora o espaço de busca. "
    "Quando |A| < 1, ele se aproxima e ataca a presa (intensificação). O coeficiente C dá um peso aleatório "
    "à atração do líder em todas as iterações, o que ajuda a escapar de ótimos locais. O GWO tem poucos "
    "parâmetros: além do tamanho da população e do número de iterações, só o esquema de a.",

]:
    paragrafo(t, extra=1)

# ================= 6. PSEUDOCODIGO =================
titulo("4. PSEUDOCÓDIGO DO GWO")
pseudo = [
    "Algoritmo: Grey Wolf Optimizer (GWO)",
    "Entrada: função f, N = 30 lobos, dimensão D, T = 10.000 iterações, limiar ε, ótimo f*",
    "Saída: número de iterações para convergir (ou NC)",
    "",
    " 1: Inicializar aleatoriamente as posições X_i (i = 1, ..., N) na faixa de inicialização",
    " 2: α, β, δ ← soluções vazias com erro = +∞",
    " 3: para t ← 0 até T − 1 faça",
    " 4:     para cada lobo i faça",
    " 5:         e_i ← |f(X_i) − f*|                        ▷ erro da solução",
    " 6:         Atualizar α, β e δ (os três menores erros já encontrados)",
    " 7:     fim para",
    " 8:     se erro(α) ≤ ε então",
    " 9:         retornar t + 1                             ▷ convergiu",
    "10:     fim se",
    "11:     a ← 2 · (1 − t / T)                            ▷ decresce linearmente de 2 a 0",
    "12:     para cada lobo i faça",
    "13:         para cada dimensão j faça",
    "14:             para cada líder L ∈ {α, β, δ} faça",
    "15:                 r1, r2 ← números aleatórios em [0, 1]",
    "16:                 A ← 2 · a · r1 − a;   C ← 2 · r2",
    "17:                 D_L ← |C · X_L,j − X_i,j|            ▷ distância ao líder",
    "18:                 X'_L ← X_L,j − A · D_L                ▷ movimento guiado pelo líder",
    "19:             fim para",
    "20:             X_i,j ← (X'_α + X'_β + X'_δ) / 3         ▷ sem truncar em xmin/xmax",
    "21:         fim para",
    "22:     fim para",
    "23: fim para",
    "24: retornar NC                                         ▷ não convergiu em T iterações",
]
for p in pseudo:
    r = linha[0]
    ws.merge_cells(f"A{r}:H{r}")
    c = ws[f"A{r}"]; c.value = p; c.font = MONO
    c.fill = PatternFill("solid", fgColor="F7F7F7")
    linha[0] += 1
linha[0] += 1

# ================= 5. ANALISE =================
titulo("5. ANÁLISE E DISCUSSÃO DOS RESULTADOS")
for t in [
    "O teste de Friedman indicou diferença significativa entre os algoritmos nas sete funções "
    "(p-value < 0,001 em todas). O GWO não teve o melhor desempenho em nenhuma delas: ficou em 4º lugar "
    "em Sphere, Rosenbrock, Rastrigin, Schaffer F6 e Ackley e em 3º em Griewank e EggHolder. Em geral, "
    "ficou atrás do HHO e do SMA, próximo do COA e à frente do CSA.",

    "O ponto forte do GWO é a consistência. Ele convergiu em todas as rodadas de Sphere, Rosenbrock, "
    "Rastrigin e Griewank, com pouca variação entre as rodadas (em Sphere, sempre entre 58 e 74 iterações). "
    "O ponto fraco é a velocidade: o HHO foi significativamente mais rápido que o GWO em Sphere, Rosenbrock, "
    "Rastrigin, Griewank e Ackley, e o SMA em Rosenbrock, Rastrigin, Schaffer F6 e Ackley.",

    "Nas funções multimodais mais difíceis, o GWO perdeu estabilidade. Em Schaffer F6, variou de 18 a "
    "1.180 iterações, com 1 NC, mas ainda foi significativamente melhor que o CSA. Em Ackley, teve 2 NC. "
    "No EggHolder com erro ≤ 0,01, convergiu em 26 das 30 rodadas, com grande variação (60 a 8.619 "
    "iterações). Foi melhor que o COA e o HHO, que não convergiram, e pior que o CSA.",

    "Uma explicação para a lentidão é o parâmetro a, que decresce de 2 a 0 ao longo de 10.000 iterações. "
    "Como o GWO converge em cerca de 50 a 150 iterações nas funções 1 a 6, ele termina ainda na fase de "
    "exploração (a ≈ 1,98) e quase não chega à fase de intensificação. Assim, o GWO é um algoritmo simples, "
    "com poucos parâmetros e confiável, mas, nesse experimento, mais lento que o HHO e o SMA.",
]:
    paragrafo(t, extra=1)

wb.save(ARQ)
print("ok, ultima linha:", linha[0])
