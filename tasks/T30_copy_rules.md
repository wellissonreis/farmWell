Task T30 (DOC). Bring the generic workflow rules from the CPlusHub project into farmWell.
Sources (read-only): /home/wellissonreis/repos/CPlusHub/claudeWell/CLAUDE.md (roles, headless workers, commands, end of worker, minimal briefing, shared checkout, orchestration/tickets, acceptance, models, Quality Gate, speed) and /home/wellissonreis/repos/CPlusHub/AGENTS.md + CLAUDE.md sections "Otimização de contexto e AI-Memory", "Fluxo e técnica por risco", "Idioma e forma".
Adapt them to farmWell. Edit only CLAUDE.md and AGENTS.md here.
- Skip everything specific to C#, .NET, Aspire, the database, D1..D14, the domain layers and the PR invariants.
- Map the commands to tools/worker.sh (abrir/esperar/estado) and to the art pipeline already described in farmWell's CLAUDE.md.
- Keep every existing farmWell rule. Add: the Tech Lead (Opus) never edits code or docs, never runs the pipeline and never commits. It writes briefs, delegates, closes workers, and reads ai-memory (memory_briefing) at session start. Workers do the edits and the commits, with the trailer 'Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>'.
- Write it short and in English (the Tech Lead still answers the user in Portuguese). Keep CLAUDE.md under ~120 lines.
When done, git add CLAUDE.md AGENTS.md tasks/T30_copy_rules.md and commit "Docs: adopt CPlusHub workflow rules". Report what you adopted and what you skipped, plus the commit hash.
