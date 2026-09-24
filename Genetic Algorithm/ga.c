#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>

#define CHROMO_LENGTH 22

/* Antes eram #define fixos (POP_SIZE 15 / MAX_GEN 30). Agora sao
 * variaveis, para poder configurar via linha de comando: a Atividade 2
 * exige rodar com POP_SIZE = 15 e 150, e MAX_GEN = 30 e 300, sem
 * precisar recompilar a cada cenario. */
int POP_SIZE = 15;
int MAX_GEN  = 30;

#define CROSSOVER_RATE 0.60
#define MUTATION_RATE 0.01

#define MIN_X -1.0
#define MAX_X 1.0

#define TOURNAMENT_K 3

#define SEL_ROULETTE   1
#define SEL_TOURNAMENT 2

/* Se definido (via -o), cada chamada de run_ga() acrescenta uma linha
 * com o resultado final nesse arquivo CSV. E assim que as 30 rodadas
 * de cada um dos 6 cenarios vao se acumulando para a analise em R. */
static const char *g_out_file = NULL;
static int g_quiet = 0;

typedef struct {
    int genes[CHROMO_LENGTH];
    double x;
    double f;
    double fitness;
} Individual;


/* Protótipos */
double rand_double(void);
void init_population(Individual pop[]);
void decode_and_evaluate(Individual pop[]);
int roulette_selection(Individual pop[]);
int tournament_selection(Individual pop[], int k);
void crossover(Individual p1, Individual p2, Individual *c1, Individual *c2);
void mutate(Individual *ind);
int find_best_index(Individual pop[]);
void print_best(Individual pop[], int generation);
void run_ga(int selection_method);
const char *selection_name(int selection_method);
void append_csv(int selection_method, double best_f);
void print_usage(const char *prog);


int main(int argc, char **argv)
{
    int selection_method = 0; /* 0 = roda roleta e torneio, como na Atividade 1 */

    for (int i = 1; i < argc; i++) {
        if (strcmp(argv[i], "-p") == 0 && i + 1 < argc) {
            POP_SIZE = atoi(argv[++i]);
        } else if (strcmp(argv[i], "-g") == 0 && i + 1 < argc) {
            MAX_GEN = atoi(argv[++i]);
        } else if (strcmp(argv[i], "-s") == 0 && i + 1 < argc) {
            i++;
            if      (strcmp(argv[i], "roulette")   == 0) selection_method = SEL_ROULETTE;
            else if (strcmp(argv[i], "tournament") == 0) selection_method = SEL_TOURNAMENT;
            else { fprintf(stderr, "Selecao invalida: %s (use roulette ou tournament)\n", argv[i]); return 1; }
        } else if (strcmp(argv[i], "-o") == 0 && i + 1 < argc) {
            g_out_file = argv[++i];
        } else if (strcmp(argv[i], "-q") == 0) {
            g_quiet = 1;
        } else if (strcmp(argv[i], "-h") == 0) {
            print_usage(argv[0]);
            return 0;
        } else {
            fprintf(stderr, "Opcao desconhecida: %s\n", argv[i]);
            print_usage(argv[0]);
            return 1;
        }
    }

    if (POP_SIZE < 2) { fprintf(stderr, "-p deve ser >= 2\n"); return 1; }
    if (MAX_GEN  < 1) { fprintf(stderr, "-g deve ser >= 1\n"); return 1; }

    /* XOR com o PID: sem isso, rodadas disparadas em sequencia rapida
     * (como no script de 180 execucoes da Atividade 2) podem cair no
     * mesmo segundo de time(NULL) e sair com a MESMA semente. */
    srand((unsigned)time(NULL) ^ (unsigned)getpid());

    if (!g_quiet) {
        printf("===============================================\n");
        printf("      ALGORITMO GENETICO - FUNCAO SPHERE\n");
        printf("      Minimizar f(x) = x^2\n");
        printf("      POP_SIZE = %d | MAX_GEN = %d\n", POP_SIZE, MAX_GEN);
        printf("===============================================\n\n");
    }

    if (selection_method == 0 || selection_method == SEL_ROULETTE) {
        if (!g_quiet) {
            printf("SELECAO POR ROLETA (METODO 1)\n");
            printf("-----------------------------------------------\n");
        }
        run_ga(SEL_ROULETTE);
        if (!g_quiet) printf("\n");
    }

    if (selection_method == 0 || selection_method == SEL_TOURNAMENT) {
        if (!g_quiet) {
            printf("SELECAO POR TORNEIO (METODO 2)\n");
            printf("-----------------------------------------------\n");
        }
        run_ga(SEL_TOURNAMENT);
    }

    return 0;
}


void print_usage(const char *prog)
{
    printf("Uso: %s [-p POP_SIZE] [-g GERACOES] [-s roulette|tournament] [-o arquivo.csv] [-q]\n\n", prog);
    printf("  -p  tamanho da populacao   (padrao: 15)\n");
    printf("  -g  numero de geracoes     (padrao: 30)\n");
    printf("  -s  metodo de selecao      (padrao: roda roleta e torneio, como na Atividade 1)\n");
    printf("  -o  acrescenta o resultado final em um CSV (selection,pop_size,generations,best_fitness)\n");
    printf("  -q  modo silencioso, imprime so o resultado final (usar em lote, Atividade 2)\n");
    printf("  -h  mostra esta ajuda\n");
}


/* Gera um número aleatório entre 0 e 1 */
double rand_double(void)
{
    return (double)rand() / (double)RAND_MAX;
}


/* Cria a população inicial com cromossomos binários de 22 bits */
void init_population(Individual pop[])
{
    for (int i = 0; i < POP_SIZE; i++) {
        for (int j = 0; j < CHROMO_LENGTH; j++) {
            pop[i].genes[j] = rand() % 2;
        }
    }
}


/* Decodifica o cromossomo, calcula x, f(x) e o fitness */
void decode_and_evaluate(Individual pop[])
{
    long long max_bin = (1LL << CHROMO_LENGTH) - 1;

    for (int i = 0; i < POP_SIZE; i++) {
        long long decimal = 0;

        /* Conversão binário -> decimal */
        for (int j = 0; j < CHROMO_LENGTH; j++) {
            decimal = decimal * 2 + pop[i].genes[j];
        }

        /* Mapeamento de [0, 2^22 - 1] para [-1, +1] */
        pop[i].x = MIN_X +
                   ((double)decimal / max_bin) *
                   (MAX_X - MIN_X);

        /* Função Sphere: f(x) = x² */
        pop[i].f = pop[i].x * pop[i].x;

        /* Para minimização, menor f(x) deve gerar maior fitness */
        pop[i].fitness = 1.0 / (1.0 + pop[i].f);
    }
}


/* Seleção por roleta - Método 1 */
int roulette_selection(Individual pop[])
{
    double total_fitness = 0.0;

    for (int i = 0; i < POP_SIZE; i++) {
        total_fitness += pop[i].fitness;
    }

    double point = rand_double() * total_fitness;
    double accumulated = 0.0;

    for (int i = 0; i < POP_SIZE; i++) {
        accumulated += pop[i].fitness;

        if (accumulated >= point) {
            return i;
        }
    }

    return POP_SIZE - 1;
}


/* Seleção por torneio - Método 2 */
int tournament_selection(Individual pop[], int k)
{
    int best = rand() % POP_SIZE;

    for (int i = 1; i < k; i++) {
        int candidate = rand() % POP_SIZE;

        if (pop[candidate].fitness > pop[best].fitness) {
            best = candidate;
        }
    }

    return best;
}


/* Crossover de um ponto */
void crossover(Individual p1, Individual p2,
               Individual *c1, Individual *c2)
{
    int point = 1 + rand() % (CHROMO_LENGTH - 1);

    for (int i = 0; i < CHROMO_LENGTH; i++) {
        if (i < point) {
            c1->genes[i] = p1.genes[i];
            c2->genes[i] = p2.genes[i];
        } else {
            c1->genes[i] = p2.genes[i];
            c2->genes[i] = p1.genes[i];
        }
    }
}


/* Mutação bit-flip com taxa de 1% */
void mutate(Individual *ind)
{
    for (int i = 0; i < CHROMO_LENGTH; i++) {
        if (rand_double() < MUTATION_RATE) {
            ind->genes[i] = 1 - ind->genes[i];
        }
    }
}


/* Retorna o índice do melhor indivíduo da população */
int find_best_index(Individual pop[])
{
    int best = 0;

    for (int i = 1; i < POP_SIZE; i++) {
        if (pop[i].fitness > pop[best].fitness) {
            best = i;
        }
    }

    return best;
}


/* Exibe o melhor indivíduo da geração */
void print_best(Individual pop[], int generation)
{
    int best = find_best_index(pop);

    printf("Geracao %02d | x = %12.8f | f(x) = %12.8f\n",
           generation,
           pop[best].x,
           pop[best].f);
}


const char *selection_name(int selection_method)
{
    return (selection_method == SEL_ROULETTE) ? "roulette" : "tournament";
}


/* Acrescenta uma linha ao CSV de resultados, escrevendo o cabecalho
 * se o arquivo ainda nao existir. Colunas: selection,pop_size,
 * generations,best_fitness (esses nomes sao usados diretamente no
 * script R da Atividade 2). */
void append_csv(int selection_method, double best_f)
{
    int write_header = 0;
    FILE *check = fopen(g_out_file, "r");
    if (!check) write_header = 1;
    else fclose(check);

    FILE *csv = fopen(g_out_file, "a");
    if (!csv) {
        fprintf(stderr, "Nao foi possivel abrir '%s' para escrita.\n", g_out_file);
        return;
    }

    if (write_header) {
        fprintf(csv, "selection,pop_size,generations,best_fitness\n");
    }
    fprintf(csv, "%s,%d,%d,%.17g\n",
            selection_name(selection_method), POP_SIZE, MAX_GEN, best_f);

    fclose(csv);
}


/* Executa o algoritmo genético */
void run_ga(int selection_method)
{
    Individual pop[POP_SIZE];
    Individual new_pop[POP_SIZE];

    /* População inicial */
    init_population(pop);
    decode_and_evaluate(pop);

    if (!g_quiet) {
        printf("\nPopulacao inicial:\n");
        print_best(pop, 0);
    }

    /* Executa as MAX_GEN gerações */
    for (int generation = 1;
         generation <= MAX_GEN;
         generation++) {

        int count = 0;

        while (count < POP_SIZE) {
            int p1, p2;

            /* Seleção dos pais */
            if (selection_method == SEL_ROULETTE) {
                p1 = roulette_selection(pop);
                p2 = roulette_selection(pop);
            } else {
                p1 = tournament_selection(pop, TOURNAMENT_K);
                p2 = tournament_selection(pop, TOURNAMENT_K);
            }

            Individual child1 = pop[p1];
            Individual child2 = pop[p2];

            /* Crossover com taxa de 60% */
            if (rand_double() < CROSSOVER_RATE) {
                crossover(pop[p1], pop[p2], &child1, &child2);
            }

            /* Mutação com taxa de 1% */
            mutate(&child1);

            new_pop[count++] = child1;

            if (count < POP_SIZE) {
                mutate(&child2);
                new_pop[count++] = child2;
            }
        }

        /* Substituição da população */
        memcpy(pop, new_pop, sizeof(pop));

        /* Avalia a nova população */
        decode_and_evaluate(pop);

        if (!g_quiet) print_best(pop, generation);
    }

    /* Resultado final */
    int best = find_best_index(pop);

    if (!g_quiet) {
        printf("\nMelhor solucao encontrada (%s):\n", selection_name(selection_method));
        printf("x     = %.10f\n", pop[best].x);
        printf("f(x)  = %.10f\n", pop[best].f);
    } else {
        printf("%-10s pop=%-4d gen=%-4d x=%.10f  f(x)=%.10f\n",
               selection_name(selection_method), POP_SIZE, MAX_GEN,
               pop[best].x, pop[best].f);
    }

    if (g_out_file) append_csv(selection_method, pop[best].f);
}
