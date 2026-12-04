# Continuation handoff — 2026-12-04

## Current state

- Mythroot (`farmWell`) is in the visual-concept phase. Do not implement gameplay until the project direction changes. Read `AGENTS.md`, `CLAUDE.md`, `art/STYLE.md` and `art/VISION.md` before deciding the next task.
- At this handoff the checkout was clean on `main`, tracking `origin/main`, at `d9e7c78` (`T1 - dialog dias`). This document is committed after that snapshot. Fetch and inspect the remote and local status when resuming on another machine; local files or ai-memory do not transfer automatically.
- The ai-memory startup handoff requested ticket `DOC-DIALOGUE-CX`: seven original Brazilian Portuguese dialogue scenes and an index in `docs/dialogue/`. The repository already contains all eight files in `d9e7c78`, so do not recreate them based solely on that older handoff.
- The latest commit also includes three processed art previews and a change to `tools/worker.sh`. The original dialogue ticket explicitly said not to add that script; review its committed diff and intent before making further changes. Do not revert it without understanding it.

## Dialogue status and review

Start with [the scene index](dialogue/00_indice.md), then compare the scenes against `docs/NPCS_DIALOGUE.md`, `docs/EARLY_GAME.md`, `docs/FARM_SYSTEMS.md` and `art/VISION.md`. The seven scene files contain 47–65 lines each; their index records character links, unlocks and choices. Their existence and line counts were checked, but a full narrative and rules review has not been performed in this handoff.

Check the day/gold/flag gates, player choice consequences, original writing and the instruction that combat and magic do not appear before scene 04. In particular, distinguish the 500g narrative milestone from the 800g crowbar purchase and the later 300g lesson. Follow the index's explicit sequencing and verify it against the source documents rather than assuming calendar days alone unlock events.

## Art and engine context

- Pixel art source of truth: `art/STYLE.md`: 480×270 viewport, 16px tiles, 48px character frames, limited palette and top-left lighting. Raw sprites belong under `art/raw/`; processing and QA are separate worker responsibilities.
- Art reviews are in `art/review/`; the gallery is `art/gallery/index.html`. Consult the actual files and review status before producing or approving more assets.
- [Godot handoff](GODOT_HANDOFF.md) describes the prepared project and assets as **unverified**, including editor and Android export limitations. Its suggested prototype tickets do not override the current visual-concept-only phase.

## Resume at home

1. Obtain this repository and the latest committed changes on the home machine; check `git status --short --branch` and `git log -1 --oneline`. Confirm the commit containing this document is available remotely before leaving the current machine.
2. Open this file and the project rules, then review the dialogue and the unrelated `tools/worker.sh` change noted above. Ask the user for the next priority if no new ticket is given.
3. If ai-memory is installed at home, select the correct project and check its available context. This document incorporates the pending startup handoff; the ai-memory database itself is separate from Git and may require its own transfer or server access.

## Install ai-memory and bring memory home

These steps use a local Linux or macOS installation. For native Windows, use the [official installation guide](https://aimemory.sh/install/). Install the Codex CLI and/or Claude Code on the home machine before configuring ai-memory so setup can detect them.

1. On this machine, create a private backup outside the repository:

   ```sh
   ai-memory backup --to "$HOME/ai-memory-backup.tar.gz"
   ```

   Transfer that file securely to the home machine. It contains memory across projects and may contain sensitive material; do not commit it to Git. The backup includes the wiki and database, but excludes credentials, external configuration, raw workstream ledgers, logs and models; it is not a complete machine migration.

2. On the home machine, install ai-memory using the [official installer](https://github.com/akitaonrails/ai-memory/blob/main/INSTALL_FOR_AGENTS.md):

   ```sh
   curl -fsSL https://github.com/akitaonrails/ai-memory/releases/latest/download/install.sh | sh
   ```

   Open a new terminal if `ai-memory` is not yet on `PATH`. Before setup, restore the backup to the default data directory:

   ```sh
   ai-memory restore --from "$HOME/ai-memory-backup.tar.gz"
   ```

   This assumes the transferred file is in the home directory and the destination data directory is empty. If it already contains data, stop and review `ai-memory restore --help`; `--force` overwrites existing data. Restore keeps an existing configuration by default; review any restored configuration before adopting it.

3. Configure the service, hooks, MCP and skills for the agents installed on the home machine:

   ```sh
   ai-memory setup --plan
   ai-memory setup
   ai-memory status
   ```

   Follow setup's prompt, restart the agent, and run `ai-memory list-projects` and `ai-memory recent` from the cloned `farmWell` directory to verify that the intended project and its memories are visible. If project routing differs on the new machine, inspect `ai-memory recent --help` and specify the correct workspace and project. The consumed startup handoff is already summarized in this file; a restored database does not guarantee that single-use handoff will be delivered again.

## Sources and limits

The pending ai-memory handoff identified the dialogue ticket; a project-scoped ai-memory search for `farmWell OR Mythroot` returned one historical session. The repository and Git snapshot above supply the current state. No full session history was loaded, and no visual or automated QA was performed for this documentation-only handoff.
