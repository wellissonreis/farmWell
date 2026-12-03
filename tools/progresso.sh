#!/usr/bin/env bash
# Painel de progresso (à direita do Tech Lead). Só lê estado; sem IA.
# Uma linha por ficha: ID, modelo, barra da etapa, tempo.
# Etapas: na fila -> analisando -> implementando -> finalizado.
# Uso: progresso.sh [--vivo [s]]   (sem argumento: imprime uma vez; --vivo atualiza a cada 2 s)
set -uo pipefail
readonly DIR="${FARMWELL_WORKERS_DIR:-${XDG_STATE_HOME:-$HOME/.local/state}/farmwell/workers}"
readonly MAX=20 TTL=30
V=$'\033[38;2;152;195;121m' R=$'\033[38;2;224;108;117m' A=$'\033[38;2;97;175;239m'
C=$'\033[38;2;92;99;112m' O=$'\033[38;2;229;192;123m' B=$'\033[1m' Z=$'\033[0m'
valor() { sed -n "s/^$2=//p" "$1" 2>/dev/null | head -n1; }
mmss() { printf '%02d:%02d' $(($1 / 60)) $(($1 % 60)); }

# Etapa de uma ficha em andamento: fila | analisando | implementando
etapa() {
  local f="$1" exec="$2"
  [ -s "$DIR/$f.log" ] || { echo fila; return; }
  if [ "$exec" = codex ]; then
    # codex registra cada execução/ferramenta como linha "exec" no stderr
    grep -qE '^(exec|apply_patch|tool|image)' "$DIR/$f.err" 2>/dev/null && echo implementando || echo analisando
  else
    # claude: o .log traz "[ferramenta] Nome"; leitura/busca ainda é análise
    grep -qE '^\[ferramenta\] (Edit|Write|Bash|NotebookEdit)' "$DIR/$f.log" 2>/dev/null && echo implementando || echo analisando
  fi
}

quadro() {
  local agora m f st ini exec dur fim et barra cor n=0 l
  local -a ativos=() prontos=()
  agora="$(date +%s)"
  for m in $(ls -t "$DIR"/*.meta 2>/dev/null); do
    f="$(basename "$m" .meta)"; st="$(valor "$m" status)"
    if [ "$st" = rodando ]; then ativos+=("$f")
    elif [ -f "$DIR/$f.fim" ] && [ $((agora - $(stat -c %Y "$DIR/$f.fim" 2>/dev/null || echo 0))) -lt "$TTL" ]; then prontos+=("$f"); fi
  done
  echo "${B}${O}farmWell · progresso${Z}  ${C}$(date +%H:%M:%S) · ${#ativos[@]} ativas${Z}"
  for f in "${ativos[@]}" "${prontos[@]}"; do
    [ -n "$f" ] || continue
    [ "$n" -lt "$MAX" ] || break
    n=$((n + 1)); m="$DIR/$f.meta"; st="$(valor "$m" status)"; exec="$(valor "$m" exec)"
    if [ "$st" = rodando ]; then
      ini="$(valor "$m" inicio)"; dur=$((agora - ${ini:-$agora})); et="$(etapa "$f" "$exec")"
      case "$et" in
        fila) barra="□□□□"; cor=$C; et="na fila"; dur=0 ;;
        analisando) barra="■□□□"; cor=$O ;;
        *) barra="■■■□"; cor=$A ;;
      esac
    else
      dur="$(valor "$DIR/$f.fim" duracao_s)"; et=finalizado; barra="■■■■"
      [ "$st" = terminada ] && cor=$V || { cor=$R; et="finalizado ✖"; }
    fi
    printf '%s%-22.22s %-6s [%s] %-13s %s%s\n' "$cor" "$f" "$exec" "$barra" "$et" "$(mmss "${dur:-0}")" "$Z"
  done
  [ "$n" -gt 0 ] || echo " ${C}nenhuma ficha ativa${Z}"
}

if [ "${1:-}" = --vivo ]; then
  while true; do l="$(quadro)"; clear; printf '%s\n' "$l"; sleep "${2:-2}"; done
else
  quadro
fi
