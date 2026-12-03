# farmWell — agent rules

Phase: visual concept only. No gameplay code. Art style source of truth: `art/STYLE.md` (read it before each task).

## ART (Codex)
- Make all art with the native image generation tool. Never draw art with code (Python/SVG/canvas).
- Sprites: one subject sheet per image, flat magenta `#FF00FF` background, no ground shadow, no text or labels, crisp large pixels on a strict grid, limited palette from STYLE.md, top-left light.
- Save the PNG exactly to the path the task names, under `art/raw/`.
- Reply in at most 3 lines: the file path(s) and one sentence of notes. No essays.

## ASSETS (worker)
- `tools/pixelize.py` turns raw images into true-resolution sprites in `art/processed/`. Do not edit raw files.

## QA (worker)
- `tools/qa_check.py` checks technical rules. Final visual approval belongs to the Tech Lead (Claude Code).
