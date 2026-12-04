# Controls, Zoom, Spells and Combos

Design notes only. No gameplay code yet. Ticket DOC-COMBAT.

## Camera zoom
- Mouse wheel (desktop) or pinch (touch) changes zoom.
- 3 integer levels only, so every art pixel stays a crisp square block.
- Min zoom: shows ~30x17 tiles (close, combat/farm work).
- Max zoom: shows ~60x34 tiles (wide, exploration/overview).
- Middle level sits between them; default is the close level.
- Zoom changes smoothly in the UI but snaps to an integer scale.

## Movement modes
Selectable in Settings and switchable at any time (also mid-fight).

### Mode A: Keyboard + mouse aim
- WASD moves the hero, 8 directions.
- Mouse cursor aims; the hero faces the cursor.
- Left click = basic attack toward the cursor.
- Spells aim at the cursor (skillshots) or at the cursor position (ground).

### Mode B: MOBA-style click-to-move
- Right click on ground = move there (path-finding on the tile grid, avoids
  walls, water, fences).
- Right click on enemy = attack-move: walk into range, then auto-attack.
- A + left click on ground = attack-move: walk, attack anything met on the way.
- Left click selects/targets; Stop = S.
- Spells still cast with the keys below, aimed at the cursor.

## Spells and resources
- Slots: Q, W, E, R (4 main spells), 2 utility slots (1, 2: dash, shield,
  tool-like skills), 1 potion slot (3 or F).
- Each spell has a cooldown shown as a radial sweep on its icon.
- Mana pool regenerates slowly; spells cost mana, potions restore it or HP.
- Not enough mana or on cooldown: icon shakes, no cast.
- Spells are learned/upgraded through the creature and sanctuary systems.

## Combos
- Casting spells in a chain within a short window (~1.5 s between casts)
  raises a combo counter shown near the hero.
- The window refreshes with every successful cast; it expires if unused.
- Specific sequences unlock a finisher on the next free slot press.
- Example: vine whip -> firebolt -> ground slam = Dragon Burst (big AoE).
- Higher counters add small bonuses (damage, mana refund) but never required.
- Finisher list is data-driven so new combos can be added without code.

## Touch scheme (Android / tablet)
- Tap ground = move (same grid path-finding as Mode B).
- Tap enemy = attack-move.
- On-screen buttons bottom-right: Q W E R in an arc, utilities and potion
  smaller beside them.
- Drag from a spell button = aim and release to cast; quick tap = auto-aim at
  nearest enemy.
- Pinch = zoom (same 3 integer levels). Buttons scale with UI scale setting.
- Mode A (WASD) maps to a left virtual joystick when enabled.

## Asset mapping
- UI/combat assets live in `art/review/94-99` once added (spell icons, combat
  UI, VFX, hit effects). Folder layout follows the usual a/b/c review structure.
- Spell icons -> slot buttons and cooldown sweep.
- VFX sheets -> one animation per spell and per finisher.
- Combo counter and mana/HP bars -> combat UI sheet.
- Sizes follow `art/STYLE.md` (16px tiles, 48px sprites).

## Godot mapping
- InputMap actions: `move_up/down/left/right`, `attack`, `move_to` (right
  click), `attack_move` (A+click), `spell_q/w/e/r`, `util_1/2`, `potion`,
  `zoom_in/out`. Touch uses `InputEventScreenTouch` mapped to the same actions.
- Click-to-move: `NavigationAgent2D` on the hero with a `TileMap` navigation
  layer built from walkable tiles.
- Animations: `AnimationTree` with state machine (idle, run, attack, cast,
  hurt) and blend by facing direction; cast animations triggered per spell.
- Zoom: `Camera2D.zoom` set to integer values only, pixel snap enabled.
- Cooldowns/mana in a small `Resource` per spell; combos as a data table.

## See also
- `docs/GODOT_HANDOFF.md`
- `docs/FARM_SYSTEMS.md`

## World feel (MOBA-like)
- Each region is a large STATIC hand-built map (no procedural generation),
  seen through a moving camera.
- Fast traversal: tune walk speed so crossing a full region takes ~30-45 s;
  sprint, mount and dash spells make it shorter. Fast-travel waystones link
  regions.
- Fog of war like LoL: vision radius around the player, allies, tamed
  creatures and placed lanterns/totems.
  - Explored-but-unseen areas are dimmed and show only terrain/buildings (no
    live monsters or NPC positions).
  - Unexplored areas are dark fog.
  - Bushes/tall grass hide units.
- Minimap with fog: click it to move the camera, right-click to path there.
- Camera: lock toggle (Y); edge-pan when unlocked; spacebar re-centers.
- Farm: fog is off (safe home).
- Godot: fog as a low-res visibility texture updated per tick and drawn with
  a shader.
