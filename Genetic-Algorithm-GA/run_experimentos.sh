#!/bin/bash
# Roda os 6 cenarios da Atividade 2 (30 rodadas cada) e grava tudo em
# resultados/results.csv, no formato que analise.R espera.
#
# Uso:
#   gcc -std=c99 -O2 -o ga ga.c
#   ./run_experimentos.sh
set -e

BIN=./ga
OUT=resultados/results.csv
RUNS=30

if [ ! -x "$BIN" ]; then
  echo "Binario '$BIN' nao encontrado/executavel. Compile antes com:"
  echo "  gcc -std=c99 -O2 -o ga ga.c"
  exit 1
fi

mkdir -p resultados
rm -f "$OUT"

# selecao      pop  geracoes    (cenario correspondente na tabela da Atividade 2)
cenarios=(
  "tournament   15   30"    # A1
  "roulette     15   30"    # A2
  "tournament   150  30"    # A3
  "roulette     150  30"    # A4
  "tournament   15   300"   # A5
  "roulette     15   300"   # A6
)

for cenario in "${cenarios[@]}"; do
  read -r sel pop gen <<< "$cenario"
  echo "Rodando: selecao=$sel pop=$pop geracoes=$gen  ($RUNS rodadas)"
  for ((r = 1; r <= RUNS; r++)); do
    "$BIN" -p "$pop" -g "$gen" -s "$sel" -o "$OUT" -q
  done
done

echo ""
echo "Concluido. $((${#cenarios[@]} * RUNS)) execucoes gravadas em $OUT"
