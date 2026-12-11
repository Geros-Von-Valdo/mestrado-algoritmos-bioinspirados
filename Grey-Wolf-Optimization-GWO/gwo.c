/*
 * GWO (Grey Wolf Optimizer) - Replicacao do experimento de Eberhart/Shi
 *
 *  POP = 30 | DIM = 30 (Schaffer F6 e EggHolder em 2D) | 30 rodadas por funcao
 *  Criterio de parada : erro minimo (|f_best - f*| <= limiar) ou 10.000 iteracoes
 *  Saida por rodada   : no. de iteracoes para convergir  (nao convergiu = "NC")
 *  Sem limites de busca (xmin/xmax) durante a otimizacao: as posicoes NAO sao
 *  truncadas. Os intervalos abaixo sao usados SO para sortear a populacao inicial.
 *
 * Compilar:  gcc -O2 -o gwo gwo.c -lm
 * Executar:  ./gwo [semente] [funcoes]      (gera resultados/gwo_resultados.csv)
 *   funcoes = lista de 1 a 7 separada por virgula (padrao: todas)
 *   ex.: ./gwo 20261124 7     -> roda so o EggHolder
 *
 * Historico: EggHolder refeito com erro <= 0,01 (antes 0,001), conforme Post 3.
 */
#include <stdio.h>
#ifdef _WIN32
#include <direct.h>
#define MKDIR(p) _mkdir(p)
#else
#include <sys/stat.h>
#define MKDIR(p) mkdir(p, 0755)
#endif
#include <stdlib.h>
#include <math.h>
#include <stdint.h>
#include <string.h>
#include <time.h>

#define POP       30
#define DIM_MAX   30
#define RODADAS   30
#define MAX_IT    10000
#define NFUNC     7
#define PI        3.14159265358979323846

/* ---------------- gerador pseudoaleatorio (xoshiro256**) ---------------- */
static uint64_t s[4];
static uint64_t rotl(uint64_t x, int k) { return (x << k) | (x >> (64 - k)); }
static uint64_t next_u64(void) {
    uint64_t r = rotl(s[1] * 5, 7) * 9, t = s[1] << 17;
    s[2] ^= s[0]; s[3] ^= s[1]; s[1] ^= s[2]; s[0] ^= s[3];
    s[2] ^= t; s[3] = rotl(s[3], 45);
    return r;
}
static void seed_rng(uint64_t seed) {           /* splitmix64 para espalhar a semente */
    for (int i = 0; i < 4; i++) {
        uint64_t z = (seed += 0x9E3779B97F4A7C15ULL);
        z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL;
        z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL;
        s[i] = z ^ (z >> 31);
    }
}
static double rnd01(void) { return (next_u64() >> 11) * (1.0 / 9007199254740992.0); }

/* ---------------------------- funcoes teste ----------------------------- */
static double sphere(const double *x, int n) {
    double r = 0; for (int i = 0; i < n; i++) r += x[i] * x[i]; return r;
}
static double rosenbrock(const double *x, int n) {
    double r = 0;
    for (int i = 0; i < n - 1; i++) {
        double a = x[i + 1] - x[i] * x[i], b = x[i] - 1.0;
        r += 100.0 * a * a + b * b;
    }
    return r;
}
static double rastrigin(const double *x, int n) {
    double r = 0;
    for (int i = 0; i < n; i++) r += x[i] * x[i] - 10.0 * cos(2.0 * PI * x[i]) + 10.0;
    return r;
}
static double griewank(const double *x, int n) {
    double soma = 0, prod = 1;
    for (int i = 0; i < n; i++) { soma += x[i] * x[i]; prod *= cos(x[i] / sqrt(i + 1.0)); }
    return 1.0 + soma / 4000.0 - prod;
}
static double schaffer_f6(const double *x, int n) {   /* 2D */
    (void)n;
    double q = x[0] * x[0] + x[1] * x[1];
    double d = 1.0 + 0.001 * q;
    double sn = sin(sqrt(q));
    return 0.5 + (sn * sn - 0.5) / (d * d);
}
static double ackley(const double *x, int n) {
    double s1 = 0, s2 = 0;
    for (int i = 0; i < n; i++) { s1 += x[i] * x[i]; s2 += cos(2.0 * PI * x[i]); }
    return -20.0 * exp(-0.2 * sqrt(s1 / n)) - exp(s2 / n) + 20.0 + exp(1.0);
}
static double eggholder(const double *x, int n) {     /* 2D */
    (void)n;
    double y47 = x[1] + 47.0;
    return -y47 * sin(sqrt(fabs(x[0] / 2.0 + y47))) - x[0] * sin(sqrt(fabs(x[0] - y47)));
}

typedef struct {
    const char *nome;
    double (*f)(const double *, int);
    int    dim;
    double lo, hi;     /* faixa ASSIMETRICA de inicializacao (Eberhart/Shi), longe do otimo */
    double limiar;     /* erro minimo aceito  (criterio de parada)         */
    double fopt;       /* valor do otimo global conhecido                  */
} Problema;

static const Problema PROB[NFUNC] = {
    { "Sphere (0.05)",          sphere,      30,   50.0,  100.0, 0.05,   0.0 },
    { "Rosenbrock (100)",       rosenbrock,  30,   15.0,   30.0, 100.0,  0.0 },
    { "Rastrigin (100)",        rastrigin,   30,    2.56,   5.12, 100.0, 0.0 },
    { "Griewank (0.05)",        griewank,    30,  300.0,  600.0, 0.05,   0.0 },
    { "Schaffer`s F6 (0.001)",  schaffer_f6,  2,   15.0,   30.0, 0.001,  0.0 },
    { "Ackley (5)",             ackley,      30,   16.0,   32.0, 5.0,    0.0 },
    { "EggHolder (0.01)",       eggholder,    2,  256.0,  512.0, 0.01,  -959.6406627106155 }
};

/* ------------------------------- GWO ------------------------------------ */
/* Retorna o no. de iteracoes (>=1) ate erro_alfa = |f - f*| <= limiar, ou -1 (NC).
 * O GWO minimiza diretamente o erro |f - f*|; isso e necessario no EggHolder, que
 * sem limites de busca nao tem minimo (f -> -inf fora do dominio usual). */
static int gwo(const Problema *p) {
    double X[POP][DIM_MAX];
    double Xa[DIM_MAX], Xb[DIM_MAX], Xd[DIM_MAX];
    double fa, fb, fd;
    int n = p->dim;

    for (int i = 0; i < POP; i++)
        for (int j = 0; j < n; j++)
            X[i][j] = p->lo + (p->hi - p->lo) * rnd01();

    fa = fb = fd = INFINITY;

    for (int it = 0; it < MAX_IT; it++) {
        /* avalia a populacao e atualiza alfa, beta e delta */
        for (int i = 0; i < POP; i++) {
            double f = fabs(p->f(X[i], n) - p->fopt);   /* erro = |f - f*| (minimiza-se o erro) */
            if (f < fa)      { fd = fb; memcpy(Xd, Xb, sizeof(double) * n);
                               fb = fa; memcpy(Xb, Xa, sizeof(double) * n);
                               fa = f;  memcpy(Xa, X[i], sizeof(double) * n); }
            else if (f < fb) { fd = fb; memcpy(Xd, Xb, sizeof(double) * n);
                               fb = f;  memcpy(Xb, X[i], sizeof(double) * n); }
            else if (f < fd) { fd = f;  memcpy(Xd, X[i], sizeof(double) * n); }
        }

        /* criterio de parada: erro minimo atingido */
        if (fa <= p->limiar) return it + 1;

        /* a decresce linearmente de 2 ate 0 */
        double a = 2.0 * (1.0 - (double)it / MAX_IT);

        for (int i = 0; i < POP; i++) {
            for (int j = 0; j < n; j++) {
                double A1 = 2.0 * a * rnd01() - a, C1 = 2.0 * rnd01();
                double X1 = Xa[j] - A1 * fabs(C1 * Xa[j] - X[i][j]);
                double A2 = 2.0 * a * rnd01() - a, C2 = 2.0 * rnd01();
                double X2 = Xb[j] - A2 * fabs(C2 * Xb[j] - X[i][j]);
                double A3 = 2.0 * a * rnd01() - a, C3 = 2.0 * rnd01();
                double X3 = Xd[j] - A3 * fabs(C3 * Xd[j] - X[i][j]);
                X[i][j] = (X1 + X2 + X3) / 3.0;       /* sem truncar em xmin/xmax */
            }
        }
    }
    return -1; /* NC */
}

/* ------------------------------- main ----------------------------------- */
int main(int argc, char **argv) {
    uint64_t semente = (argc > 1) ? strtoull(argv[1], NULL, 10) : (uint64_t)time(NULL);
    seed_rng(semente);

    /* funcoes a executar (padrao: todas) */
    int usar[NFUNC];
    for (int f = 0; f < NFUNC; f++) usar[f] = (argc <= 2);
    if (argc > 2) {
        char buf[64]; strncpy(buf, argv[2], sizeof(buf) - 1); buf[sizeof(buf) - 1] = 0;
        for (char *t = strtok(buf, ","); t; t = strtok(NULL, ",")) {
            int k = atoi(t);
            if (k >= 1 && k <= NFUNC) usar[k - 1] = 1;
        }
    }

    static int res[RODADAS][NFUNC];
    printf("GWO | POP=%d RODADAS=%d MAX_IT=%d | semente=%llu\n\n",
           POP, RODADAS, MAX_IT, (unsigned long long)semente);

    for (int f = 0; f < NFUNC; f++) {
        if (!usar[f]) continue;
        for (int r = 0; r < RODADAS; r++) res[r][f] = gwo(&PROB[f]);
        int ok = 0; double soma = 0;
        for (int r = 0; r < RODADAS; r++) if (res[r][f] > 0) { ok++; soma += res[r][f]; }
        printf("%-24s DIM=%2d  convergiu %2d/%d  media(it, convergentes)=%s",
               PROB[f].nome, PROB[f].dim, ok, RODADAS, ok ? "" : "NC\n");
        if (ok) printf("%.2f\n", soma / ok);
    }

    MKDIR("resultados");   /* ignora erro se a pasta ja existe */
    FILE *fp = fopen("resultados/gwo_resultados.csv", "w");
    if (!fp) { perror("resultados/gwo_resultados.csv"); return 1; }
    fprintf(fp, "Rodada");
    for (int f = 0; f < NFUNC; f++) if (usar[f]) fprintf(fp, ",%s", PROB[f].nome);
    fprintf(fp, "\n");
    for (int r = 0; r < RODADAS; r++) {
        fprintf(fp, "%d", r + 1);
        for (int f = 0; f < NFUNC; f++) {
            if (!usar[f]) continue;
            if (res[r][f] > 0) fprintf(fp, ",%d", res[r][f]); else fprintf(fp, ",NC");
        }
        fprintf(fp, "\n");
    }
    fclose(fp);
    printf("\nResultados por rodada salvos em resultados/gwo_resultados.csv\n");
    return 0;
}
