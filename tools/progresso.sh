#!/usr/bin/env bash
# Painel de progresso (à direita do Tech Lead). Só lê estado; sem IA.
# Uso: progresso.sh [--vivo [s]]
set -uo pipefail
readonly DIR="${FARMWELL_WORKERS_DIR:-${XDG_STATE_HOME:-$HOME/.local/state}/farmwell/workers}"
readonly RAIZ="$(cd "$(dirname "$(readlink -f "$0")")/.." && pwd)"
V=$'\033[38;2;152;195;121m' R=$'\033[38;2;224;108;117m' A=$'\033[38;2;97;175;239m'
C=$'\033[38;2;92;99;112m' O=$'\033[38;2;229;192;123m' B=$'\033[1m' Z=$'\033[0m'
valor() { sed -n "s/^$2=//p" "$1" 2>/dev/null | head -n1; }

quadro() {
  local agora m f st ini dur cor ic linha n_r=0 n_t=0 n_p=0
  agora="$(date +%s)"
  echo "${B}${O}farmWell · progresso${Z}  ${C}$(date +%H:%M:%S)${Z}"
  echo
  echo "${B}Fichas${Z}"
  for m in $(ls -t "$DIR"/*.meta 2>/dev/null | head -n 12); do
    f="$(basename "$m" .meta)"; st="$(valor "$m" status)"; ini="$(valor "$m" inicio)"
    case "$st" in
      rodando) cor=$A ic="▶"; dur=$((agora - ini)); n_r=$((n_r + 1)) ;;
      terminada) cor=$V ic="✔"; dur="$(valor "$DIR/$f.fim" duracao_s)"; n_t=$((n_t + 1)) ;;
      *) cor=$R ic="✖"; dur="$(valor "$DIR/$f.fim" duracao_s)"; n_p=$((n_p + 1)) ;;
    esac
    printf ' %s%s %-24s%s %-6s %4ss\n' "$cor" "$ic" "$f" "$Z" "$(valor "$m" exec)" "${dur:-0}"
    if [ "$st" = rodando ]; then
      linha="$(grep -v '^\s*$' "$DIR/$f.log" 2>/dev/null | tail -n1 | cut -c1-60)"
      [ -z "$linha" ] || echo "   ${C}${linha}${Z}"
    fi
  done
  [ -n "$(ls "$DIR"/*.meta 2>/dev/null)" ] || echo " ${C}nenhuma ficha ainda${Z}"
  echo
  echo " ${A}rodando $n_r${Z} · ${V}ok $n_t${Z} · ${R}parada $n_p${Z}"
  echo
  echo "${B}Assets${Z}"
  printf ' raw %s · processed %s · gallery %s\n' \
    "$(ls "$RAIZ"/art/raw/*.png 2>/dev/null | wc -l)" \
    "$(ls "$RAIZ"/art/processed/*.png 2>/dev/null | grep -vc _x8)" \
    "$(ls "$RAIZ"/art/gallery/*.png 2>/dev/null | wc -l)"
  echo
  echo "${B}Últimos arquivos${Z}"
  ls -t "$RAIZ"/art/raw "$RAIZ"/art/processed 2>/dev/null | grep png | head -n 5 | sed "s/^/ ${C}/;s/$/${Z}/"
}

if [ "${1:-}" = --vivo ]; then
  while true; do f="$(quadro)"; clear; printf '%s\n' "$f"; sleep "${2:-3}"; done
else
  quadro
fi
