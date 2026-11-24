"""Reescreve a aba GWO a partir dos CSVs gerados por friedman_gwo.R.
Uso: python3 monta_aba_gwo.py  (entrada/saida: Algoritmos-TabelaResultados-GWO-corrigido.xlsx)
"""
import csv, math, statistics as st
import openpyxl
from openpyxl.drawing.image import Image
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

ARQ = "Algoritmos-TabelaResultados-GWO-corrigido.xlsx"
ALGS = ["COA", "HHO", "GWO", "SMA", "CSA"]
SEMENTE = 20261124

wb = openpyxl.load_workbook(ARQ)
ws = wb["GWO"]

# ---------------- limpa a analise antiga (Friedman entre funcoes) ----------------
for row in ws.iter_rows(min_row=35, max_row=ws.max_row):
    for c in row:
        c.value = None
        c.style = "Normal"
ws._images = []  # boxplot antigo (7 funcoes do GWO) sai

# ---------------- estilos ----------------
TIT = Font(name="Arial", bold=True, size=12, color="FFFFFF")
FT_TIT = PatternFill("solid", fgColor="434343")
CAB = Font(name="Arial", bold=True, size=10)
FT_CAB = PatternFill("solid", fgColor="D9D9D9")
FT_GWO = PatternFill("solid", fgColor="EFEFEF")
NORM = Font(name="Arial", size=10)
NEG = Font(name="Arial", size=10, bold=True)
MONO = Font(name="Consolas", size=10)
fina = Side(style="thin", color="999999")
BORDA = Border(left=fina, right=fina, top=fina, bottom=fina)
WRAP = Alignment(wrap_text=True, vertical="top")
CENTRO = Alignment(horizontal="center", vertical="center", wrap_text=True)

larg = {"A": 24, "B": 18, "C": 18, "D": 16, "E": 18, "F": 18, "G": 18, "H": 30}
for k, v in larg.items():
    ws.column_dimensions[k].width = v
CHARS_LINHA = sum(larg.values()) * 1.05

linha = [35]


def titulo(txt):
    r = linha[0] + 1
    ws.merge_cells(f"A{r}:H{r}")
    c = ws[f"A{r}"]; c.value = txt; c.font = TIT; c.fill = FT_TIT
    c.alignment = Alignment(vertical="center")
    ws.row_dimensions[r].height = 22
    linha[0] = r + 1


def paragrafo(txt, fonte=NORM, extra=0):
    r = linha[0]
    ws.merge_cells(f"A{r}:H{r}")
    c = ws[f"A{r}"]; c.value = txt; c.font = fonte; c.alignment = WRAP
    n = sum(max(1, math.ceil(len(p) / CHARS_LINHA)) for p in txt.split("\n"))
    ws.row_dimensions[r].height = 14 * n + 4
    linha[0] = r + 1 + extra


def tabela(cabecalho, linhas, destaca=None, fontes=None, alt=None):
    r = linha[0]
    for j, h in enumerate(cabecalho):
        c = ws.cell(r, 1 + j, h); c.font = CAB; c.fill = FT_CAB; c.border = BORDA; c.alignment = CENTRO
    ws.row_dimensions[r].height = 30
    for i, lin in enumerate(linhas):
        rr = r + 1 + i
        for j, v in enumerate(lin):
            c = ws.cell(rr, 1 + j, v); c.font = NORM; c.border = BORDA
            c.alignment = Alignment(horizontal="left" if j == 0 else "center", vertical="center", wrap_text=True)
            if alt: ws.row_dimensions[rr].height = alt
            if destaca and destaca(lin):
                c.fill = FT_GWO; c.font = NEG
    linha[0] = r + len(linhas) + 2
    return r


# ---------------- dados ----------------
fried = list(csv.DictReader(open("friedman_por_funcao.csv", encoding="utf-8")))
mc = list(csv.DictReader(open("comparacoes_multiplas.csv", encoding="utf-8")))
nova_egg = [r[1] for r in list(csv.reader(open("gwo_resultados.csv")))[1:]]
ws["H34"] = ",".join("10000" if v == "NC" else v for v in nova_egg)

# estatisticas descritivas do GWO (direto das colunas B..H)
desc = []
nomes = ["Sphere (0,05)", "Rosenbrock (100)", "Rastrigin (100)", "Griewank (0,05)",
         "Schaffer F6 (0,001)", "Ackley (5)", "EggHolder (0,01)"]
for j, nome in enumerate(nomes):
    vals = [ws.cell(r, 2 + j).value for r in range(4, 34)]
    conv = [v for v in vals if isinstance(v, (int, float))]
    desc.append([nome, f"{len(conv)}/30", round(st.mean(conv), 1), st.median(conv),
                 min(conv), max(conv), round(st.stdev(conv), 1)])

# ================= 0. NOTA =================
titulo("OBSERVAÇÕES SOBRE OS DADOS")
paragrafo(
    "• EggHolder do GWO refeito com erro ≤ 0,01 (Post 3), 30 rodadas, semente "
    f"{SEMENTE}. As colunas das funções 1 a 6 não foram alteradas.\n"
    "• Na comparação, as abas COA, HHO, SMA e CSA foram usadas como estão. Até o momento, elas ainda trazem "
    "EggHolder com erro ≤ 0,001, então o teste do EggHolder mistura critérios e deve ser refeito quando todos "
    "atualizarem. Para isso, basta rodar de novo friedman_gwo.R e monta_aba_gwo.py.\n"
    "• NC foi contado como 10.000 iterações. Na aba HHO, a célula H7 contém \"d\" e foi tratada como NC. "
    "O WOA ficou fora porque não foi executado.")

# ================= 1. GWO descritivo =================
titulo("1. RESUMO DO GWO (iterações para convergir, apenas rodadas convergentes)")
tabela(["Função", "Convergiu", "Média", "Mediana", "Mínimo", "Máximo", "Desvio padrão"], desc)

# ================= 2. FRIEDMAN =================
titulo("2. TESTE DE FRIEDMAN POR FUNÇÃO (COA, HHO, GWO, SMA, CSA | 30 rodadas pareadas | α = 0,05)")
lins = []
for f in fried:
    ranks = dict(x.split("=") for x in f["Ranks"].split("; "))
    ordem = sorted(ALGS, key=lambda a: float(ranks[a]))
    p = float(f["p.value"])
    nome = "EggHolder (GWO 0,01 | demais 0,001)" if f["Funcao"] == "EggHolder" else f["Funcao"]
    lins.append([nome, round(float(f["Qui2"]), 3), int(float(f["gl"])), f"{p:.3e}",
                 "Rejeita H0" if p < 0.05 else "Não rejeita H0",
                 float(ranks["GWO"]), f"{ordem.index('GWO') + 1}º de 5",
                 " | ".join(f"{a} {float(ranks[a]):.2f}" for a in ordem)])
tabela(["Função", "χ² de Friedman", "gl", "p-value", "Decisão", "Rank médio GWO",
        "Posição GWO", "Ranks médios (melhor → pior)"], lins, alt=42)
paragrafo("H0: os cinco algoritmos têm o mesmo desempenho (mesma distribuição de iterações). "
          "Menor rank significa menos iterações, ou seja, melhor desempenho.")
linha[0] += 1

# ================= 3. BOXPLOT =================
titulo("3. BOXPLOT POR FUNÇÃO (eixo y em escala log, NC = 10.000, GWO em cinza)")
img = Image("boxplot_funcoes.png")
img.width, img.height = 1100, int(1100 * 900 / 1600)
ws.add_image(img, f"A{linha[0]}")
linha[0] += 33

# ================= 4. COMPARACOES MULTIPLAS =================
titulo("4. COMPARAÇÕES MÚLTIPLAS APÓS FRIEDMAN (friedmanmc, pacote pgirmess | α = 0,05)")
paragrafo("Diferença significativa quando obs.dif (diferença das somas de ranks) > critical.dif. "
          "A coluna p.value é a que o próprio friedmanmc fornece. Em dois pares próximos do limite "
          "(Sphere COA-GWO e Ackley COA-HHO), a decisão pela diferença crítica e o p.value divergem; "
          "vale a decisão por obs.dif > critical.dif. Linhas em destaque envolvem o GWO.")
lins = []
for m in mc:
    a, b = m["Par"].split("-")
    sig = m["stat.signif"] == "TRUE"
    melhor = ""
    if sig:
        ra = dict(x.split("=") for x in next(f for f in fried if f["Funcao"] == m["Funcao"])["Ranks"].split("; "))
        melhor = a if float(ra[a]) < float(ra[b]) else b
    nome = "EggHolder" if m["Funcao"] == "EggHolder" else m["Funcao"]
    lins.append([nome, f"{a} × {b}", float(m["obs.dif"]), round(float(m["critical.dif"]), 3),
                 "Sim" if sig else "Não", f"{float(m['p.value']):.3e}", melhor or "—"])
tabela(["Função", "Par", "obs.dif", "critical.dif", "Significativo?", "p.value", "Melhor (se signif.)"],
       lins, destaca=lambda l: "GWO" in l[1])

# ================= 5. CONCEITO =================
titulo("5. CONCEITO DO ALGORITMO: GREY WOLF OPTIMIZER (GWO)")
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

    "Detalhes desta implementação (gwo.c): POP = 30; DIM = 30 (2D em Schaffer F6 e EggHolder); a decresce "
    "de 2 a 0 ao longo de 10.000 iterações; não há limites xmin/xmax durante a busca (as faixas assimétricas "
    "de Eberhart/Shi servem só para sortear a população inicial); a parada ocorre quando o erro do alfa, "
    "|f(α) − f*|, fica abaixo do limiar da função. O GWO minimiza diretamente o erro |f − f*|. No EggHolder "
    "isso é necessário porque, sem limites, a função não tem mínimo global (f → −∞ fora do domínio usual).",
]:
    paragrafo(t)
linha[0] += 1

# ================= 6. PSEUDOCODIGO =================
titulo("6. PSEUDOCÓDIGO DO GWO")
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

# ================= 7. ANALISE =================
titulo("7. ANÁLISE E DISCUSSÃO DOS RESULTADOS")
d = {x[0]: [str(v).replace(".", ",") for v in x] for x in desc}
for t in [
    "Visão geral. O teste de Friedman rejeitou H0 nas sete funções (p-value < 1e-13 em todas). Portanto, "
    "em cada função há diferença significativa entre os cinco algoritmos no número de iterações para "
    "convergir. Quanto ao GWO, ele não obteve o melhor rank médio em nenhuma função: ficou em 4º lugar em "
    "Sphere, Rosenbrock, Rastrigin, Schaffer F6 e Ackley e em 3º em Griewank e EggHolder. No geral, ficou "
    "atrás do HHO e do SMA, perto do COA e à frente do CSA.",

    f"Funções unimodais (Sphere e Rosenbrock). O GWO convergiu nas 30 rodadas das duas funções, com "
    f"dispersão muito baixa: em Sphere, de {d['Sphere (0,05)'][4]} a {d['Sphere (0,05)'][5]} iterações "
    f"(desvio padrão {d['Sphere (0,05)'][6]}), e em Rosenbrock, mediana de {d['Rosenbrock (100)'][3]} "
    "iterações, com um único valor atípico (552). Esse comportamento é estável e previsível, mas mais lento "
    "do que o do HHO (cerca de 5 a 20 iterações). Pelas comparações múltiplas, o HHO é significativamente "
    "melhor que o GWO nas duas funções e o SMA também é melhor em Rosenbrock. Contra o CSA, não houve "
    "diferença significativa. Contra o COA, a diferença só foi significativa em Sphere.",

    f"Multimodais em 30D (Rastrigin, Griewank e Ackley). O GWO convergiu em todas as rodadas de Rastrigin "
    f"(mediana de {d['Rastrigin (100)'][3]} iterações) e de Griewank (mediana de {d['Griewank (0,05)'][3]}), "
    f"e em {d['Ackley (5)'][1]} rodadas de Ackley. Os valores atípicos (por exemplo, 773 e 432 em Rastrigin) e as 2 rodadas "
    "NC de Ackley indicam que às vezes os líderes ficam presos em mínimos locais antes de escapar (ou não escapam). O HHO foi significativamente melhor que o GWO "
    "nas três funções e o SMA, em Rastrigin e Ackley. Em Griewank, o GWO (3º) não diferiu significativamente "
    "do SMA, do COA nem do CSA, porque o SMA teve muita variância nessa função.",

    "Schaffer F6 (2D). Foi a função mais difícil entre as de limiar fixo: o GWO variou de 18 a 1.180 "
    "iterações e teve 1 NC, efeito dos anéis concêntricos de mínimos locais. O SMA foi significativamente "
    "melhor que o GWO, e o GWO foi significativamente melhor que o CSA. Em relação ao COA e ao HHO, não "
    "houve diferença significativa.",

    f"EggHolder (2D). Com o novo critério (erro ≤ 0,01), o GWO convergiu em {d['EggHolder (0,01)'][1]} rodadas, "
    f"contra 6/30 com 0,001. A mediana ficou em {d['EggHolder (0,01)'][3]} iterações e a dispersão foi muito "
    f"alta ({d['EggHolder (0,01)'][4]} a {d['EggHolder (0,01)'][5]}). Sem limites de busca, a função é "
    "ilimitada inferiormente, e o GWO precisa achar um ponto com f ≈ f* numa superfície muito irregular. Isso "
    "explica a lentidão. Pelo teste, o GWO foi significativamente melhor que o COA e o HHO (que não "
    "convergiram em nenhuma rodada) e pior que o CSA. Ressalva importante: essa comparação ainda mistura "
    "critérios (GWO com 0,01, demais com 0,001), o que favorece o GWO, e deve ser refeita quando todas as "
    "abas forem atualizadas.",

    "Por que o GWO é consistente, mas lento? Dois fatores explicam boa parte do resultado. (1) O parâmetro a "
    "decresce ao longo de T = 10.000 iterações. Como o GWO converge em cerca de 50 a 150 iterações nas "
    "funções 1 a 6, ele para com a ≈ 1,98, ainda na fase de exploração (|A| pode chegar a 2). Ou seja, o esquema linear nunca chega "
    "à fase de intensificação (a < 1): só cerca de metade dos movimentos tem |A| < 1, e isso ocorre por acaso. "
    "Isso ajuda a explicar a baixa variância e também a lentidão. Um T menor, ou outro esquema para a, deve acelerar o "
    "algoritmo. (2) A literatura aponta um viés do GWO em direção à origem: a média dos três movimentos tende a contrair a população para x = 0. "
    "Isso ajuda nas funções 1 a 6, cujo ótimo está em x = 0, e explica a convergência mesmo com a "
    "inicialização assimétrica longe do ótimo, mas não ajuda no EggHolder, cujo ótimo está em (512; 404,23).",

    "Limitações da comparação. (1) A métrica é o número de iterações, não o de avaliações da função. Com "
    "POP = 30 para todos, as duas coincidem para o GWO (30 avaliações por iteração), mas algoritmos como o "
    "HHO podem fazer avaliações extras por iteração (mergulhos rápidos), o que favorece esses algoritmos "
    "nessa métrica. (2) Os detalhes de implementação podem variar entre as abas (por exemplo, como cada um "
    "tratou o EggHolder sem limites). (3) Considerar NC = 10.000 é uma censura à direita e pode subestimar "
    "o custo real das rodadas que não convergiram.",

    "Conclusão. O GWO é um algoritmo simples, com poucos parâmetros e muito confiável nas funções "
    "clássicas: convergiu em 100% das rodadas de Sphere, Rosenbrock, Rastrigin e Griewank, com baixa "
    "dispersão. Em velocidade de convergência, porém, ficou estatisticamente atrás do HHO na maioria das "
    "funções e do SMA em quatro delas, e, nas funções 1 a 6, só superou o CSA com significância em Schaffer F6. No EggHolder, "
    "a vantagem sobre o COA e o HHO precisa ser confirmada com o mesmo critério para todos.",
]:
    paragrafo(t, extra=0)

wb.save(ARQ)
print("ok, ultima linha:", linha[0])
