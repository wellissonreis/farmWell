#!/usr/bin/env bash
# Worker headless (modelo do CPlusHub): uma ficha = um processo num painel da janela `worker`.
# O painel só roda o worker e fecha sozinho no fim; o resultado vem do arquivo .fim.
#
# Uso:
#   worker.sh abrir <FICHA> <codex|sonnet|haiku> <texto|@arquivo>
#   worker.sh esperar <FICHA...> [timeout_s]   (bloqueia até o .fim; imprime resumo + report)
#   worker.sh estado
# Papéis pelo prefixo da ficha: ART-* arte (use codex, tem ImageGen), AST-* assets, QA-* revisão.
set -euo pipefail

readonly DIR="${FARMWELL_WORKERS_DIR:-${XDG_STATE_HOME:-$HOME/.local/state}/farmwell/workers}"
readonly SESSAO="${FARMWELL_TMUX_SESSAO:-farmwell}"
readonly RAIZ="$(cd "$(dirname "$(readlink -f "$0")")/.." && pwd)"
SCRIPT="$(readlink -f "$0")"
readonly -a CORES=("#C678DD" "#98C379" "#D19A66" "#56B6C2" "#61AFEF" "#E06C75")

falhar() { echo "worker: $*" >&2; exit 1; }
valor() { sed -n "s/^$2=//p" "$1" 2>/dev/null | head -n1; }
validar() { [[ "${1:-}" =~ ^[A-Za-z0-9._-]+$ ]] || falhar "ficha inválida: '${1:-}'"; }
papel() { case "$1" in ART-*) echo arte ;; AST-*) echo assets ;; QA-*) echo qa ;; *) echo geral ;; esac; }

abrir() {
  local ficha="${1:-}" exec="${2:-}" texto="${3:-}" cmd painel n=1 usados nome
  validar "$ficha"
  case "$exec" in codex | sonnet | haiku) ;; *) falhar "executor: codex, sonnet ou haiku" ;; esac
  [ -n "$texto" ] || falhar "informe o briefing"
  mkdir -p "$DIR"
  if [[ "$texto" == @* ]]; then cp "${texto#@}" "$DIR/$ficha.briefing"; else printf '%s\n' "$texto" >"$DIR/$ficha.briefing"; fi
  rm -f "$DIR/$ficha".{fim,report,err}; : >"$DIR/$ficha.log"
  printf 'ficha=%s\nexec=%s\nstatus=rodando\ninicio=%s\n' "$ficha" "$exec" "$(date +%s)" >"$DIR/$ficha.meta"

  cmd="$(printf '%q ' env "FARMWELL_WORKERS_DIR=$DIR" "CLAUDE_CONFIG_DIR=${CLAUDE_CONFIG_DIR:-$HOME/.claude-conta2}" bash "$SCRIPT" _rodar "$ficha" "$exec")"
  if tmux list-windows -t "$SESSAO" -F '#{window_name}' | grep -qx worker; then
    painel="$(tmux split-window -d -t "$SESSAO:worker" -c "$RAIZ" -P -F '#{pane_id}' "$cmd")"
    tmux select-layout -t "$SESSAO:worker" tiled >/dev/null 2>&1 || true
  else
    painel="$(tmux new-window -d -t "$SESSAO:" -n worker -c "$RAIZ" -P -F '#{pane_id}' "$cmd")"
  fi
  usados=" $(tmux list-panes -s -t "$SESSAO" -F '#{@worker}' | tr '\n' ' ') "
  while [[ "$usados" == *" ${exec^^}-$n "* ]]; do n=$((n + 1)); done
  nome="${exec^^}-$n"
  tmux select-pane -t "$painel" -T "$ficha"
  tmux set -p -t "$painel" @worker "$nome" \; set -p -t "$painel" @worker_color "${CORES[$(((n - 1) % 6))]}" \
    \; set -p -t "$painel" @role "$(papel "$ficha")" \; set -p -t "$painel" @task "$ficha" \
    \; set -p -t "$painel" @model "$exec" \; set -p -t "$painel" @state running 2>/dev/null || true
  echo "worker aberto: $ficha ($nome) no painel $painel; log: $DIR/$ficha.log"
}

rodar() {
  local ficha="$1" exec="$2" inicio codigo fim briefing
  inicio="$(date +%s)"; briefing="$(cat "$DIR/$ficha.briefing")"
  echo "== $ficha ($exec) iniciado $(date +%H:%M:%S)" | tee -a "$DIR/$ficha.log"
  set +e
  if [ "$exec" = codex ]; then
    codex exec --skip-git-repo-check -s workspace-write -o "$DIR/$ficha.report" - <<<"$briefing" \
      2>"$DIR/$ficha.err" | tee -a "$DIR/$ficha.log"
    codigo="${PIPESTATUS[0]}"
  else
    claude -p --model "$exec" --permission-mode acceptEdits --allowedTools "Bash(.venv/bin/python:*)" "Bash(ls:*)" "Bash(git add:*)" "Bash(git commit:*)" "Bash(git status:*)" "Bash(git log:*)" "Bash(git diff:*)" "Bash(cp:*)" "Bash(mkdir:*)" "Bash(git rm:*)" "Bash(curl:*)" "Bash(unzip:*)" "Bash(chmod:*)" "Bash(godot:*)" "Bash(tools/godot/godot:*)" Read Edit Write Glob Grep --output-format stream-json --verbose "$briefing" \
      </dev/null 2>"$DIR/$ficha.err" | tee "$DIR/$ficha.jsonl" |
      jq -R --unbuffered -r 'fromjson? | if .type=="assistant" then (.message.content[]? |
        if .type=="text" then .text elif .type=="tool_use" then "[ferramenta] \(.name)" else empty end)
        elif .type=="result" then "== fim: \(.subtype)" else empty end' | tee -a "$DIR/$ficha.log"
    codigo="${PIPESTATUS[0]}"
    jq -R -r 'fromjson? | select(.type=="result") | .result // ""' "$DIR/$ficha.jsonl" | tail -n1 >"$DIR/$ficha.report"
  fi
  set -e
  fim="$(date +%s)"
  sed -i "s/^status=.*/status=$([ "$codigo" -eq 0 ] && echo terminada || echo parada)/" "$DIR/$ficha.meta"
  printf 'ficha=%s\nexec=%s\ncodigo=%s\nduracao_s=%s\n' "$ficha" "$exec" "$codigo" "$((fim - inicio))" >"$DIR/$ficha.fim.tmp"
  mv -f "$DIR/$ficha.fim.tmp" "$DIR/$ficha.fim"
  tmux set -p -t "${TMUX_PANE:-}" @state "$([ "$codigo" -eq 0 ] && echo success || echo error)" 2>/dev/null || true
  tmux run-shell -b -d 1 "tmux select-layout -t $SESSAO:worker tiled >/dev/null 2>&1 || true" 2>/dev/null || true
}

esperar() {
  local limite=590 f rc=0; local -a fichas=("$@")
  if [ "${#fichas[@]}" -gt 1 ] && [[ "${fichas[-1]}" =~ ^[0-9]+$ ]]; then limite="${fichas[-1]}"; unset 'fichas[-1]'; fi
  local prazo=$((SECONDS + limite))
  for f in "${fichas[@]}"; do
    while [ ! -f "$DIR/$f.fim" ]; do
      [ "$SECONDS" -lt "$prazo" ] || { echo "timeout: $f segue rodando"; rc=2; continue 2; }
      sleep 2
    done
    echo "$f: saída $(valor "$DIR/$f.fim" codigo), $(valor "$DIR/$f.fim" duracao_s)s"
    sed 's/^/  /' "$DIR/$f.report" 2>/dev/null | tail -n 15 || true
    [ "$(valor "$DIR/$f.fim" codigo)" = 0 ] || rc=1
  done
  return "$rc"
}

estado() {
  local m f
  for m in "$DIR"/*.meta; do
    [ -f "$m" ] || continue; f="$(basename "$m" .meta)"
    printf '%-28s %-7s %-10s %s\n' "$f" "$(valor "$m" exec)" "$(valor "$m" status)" "$(valor "$DIR/$f.fim" duracao_s)"
  done
}

c="${1:-}"; [ "$#" -gt 0 ] && shift
case "$c" in
  abrir) abrir "$@" ;; _rodar) rodar "$@" ;; esperar) esperar "$@" ;; estado) estado ;;
  *) falhar "uso: abrir|esperar|estado" ;;
esac
