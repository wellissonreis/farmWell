# farmWell — agent rules

Phase: visual concept only. No gameplay code. Art style source of truth: `art/STYLE.md` (read it before each task). Workflow and roles: `CLAUDE.md`.

## ART (Codex)
- Make all art with the native image generation tool. Never draw art with code (Python/SVG/canvas).
- Sprites: one subject sheet per image, flat magenta `#FF00FF` background, no ground shadow, no text or labels, crisp large pixels on a strict grid, limited palette from STYLE.md, top-left light.
- Save the PNG exactly to the path the task names, under `art/raw/`.
- Reply in at most 3 lines: the file path(s) and one sentence of notes. No essays.

## ASSETS (worker)
- `tools/pixelize.py` turns raw images into true-resolution sprites in `art/processed/`. Do not edit raw files.

## QA (worker)
- `tools/qa_check.py` checks technical rules. Final visual approval belongs to the Tech Lead (Claude Code).

## All workers
- You do the edits and the commits; the Tech Lead does not. Work only on the ticket's allowed files. Do not ask questions or wait for answers.
- Git: `git add` file by file (never `-A` or `.`); never `git stash`, `git reset`, `git checkout .` or switch branches; one ticket = one commit, after QA passes; no `--no-verify`.
- Commit trailer: `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`
- Docs and commit messages in English, short. Never weaken a STYLE or QA rule to pass.
- Final REPORT <= 10 lines: what changed, paths, checks run, risks. No report files.

## Context and memory
- Query ai-memory only when a decision is missing: at most 3 results, no full session histories, no repeated queries.
- The repo is the source of truth. Do not duplicate decisions; update the existing memory when one is superseded.
- Handoffs: only changes, pending items, risks, validations. Skip long logs of successful runs.
