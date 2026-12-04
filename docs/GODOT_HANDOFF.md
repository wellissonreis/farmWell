# Godot 4 Handoff (Mythroot)

See also: [CONTROLS_COMBAT.md](CONTROLS_COMBAT.md) (controls, zoom, spells, combos).

Status: UNVERIFIED. Project and assets were prepared as text without Godot installed. Open `game/` in Godot 4.3+ and fix warnings first.

## Layout
- `game/project.godot`: 480x270 viewport, stretch `viewport`, integer scale, nearest filter, `gl_compatibility` (Android-safe).
- `game/scenes/main.tscn`: empty Node2D, main scene.
- `game/assets/<category>/<name>.png`: 1x finals (characters, creatures, portraits, maps, scenes, ui, tiles, items, buildings, fx).
- `game/assets/manifest.json`: generated; never edit by hand.
- `game/export_presets.cfg`: Windows, Linux, Android placeholders (no keystore, no templates yet).
- Regenerate assets + manifest: `.venv/bin/python tools/build_export.py` (source: `art/review/*/c_final*.png` listed in the gallery).

## Manifest format
`assets.<name>`: `path` (res://), `type` (spritesheet|tileset|map|ui|portrait|scene), `size` [w,h], `source`,
`frame` (16/48/64/128 px square, or null), `columns`, `rows`, optional `animations`.
- `freeform: true` (frame null, 1x1): irregular atlas or single image; slice by hand with `Rect2` or AtlasTexture.
- Animation: `{name, row, start_col, frames, fps, loop}`. Row meanings come from `tasks/*.md` briefs.
- Names are `<subject>_<action>[_<dir>]`, e.g. `walk_down`, `hoe`, `blacksmith_walk_right`, `ember_wyrm_fire_breath`.
  Create one `SpriteFrames` animation per manifest animation with the same name; use `walk_left` = `walk_right` with `flip_h`.

## Import settings
- Project default filter is nearest; also set per texture: Filter = Nearest, Mipmaps = off, Compress = Lossless (VRAM compressed blurs pixel art).
- Use `Sprite2D`/`AnimatedSprite2D` with `hframes`/`vframes` = columns/rows, or build `SpriteFrames` from the manifest in an editor script.
- Keep camera and sprite positions on whole pixels (snap is on in project settings).

## Tileset (`tiles/tileset.png`, 256x256, 16x16 atlas)
- TileSet tile size 16x16; atlas separation 0. Layout (tasks/T108): rows 0-2 grass/dirt, 3-5 grass/water, 6-8 grass/tilled soil, 9-10 fences and walls, 11-12 decor, 13-15 crops (4 stages).
- Autotile = terrain sets in Godot (match corners and sides): 3x3 edges + 4 inner corners + center per set. Verify cell order visually; the art is not a perfect 47-blob.
- Water has 3 animation frames: use TileSetAtlasSource animation columns.
- Maps (`maps/*.png`) are full-scene 477x268 backdrops, not tile data: use as reference or background until real tilemaps exist.

## First prototype tickets (map to docs/FARM_SYSTEMS.md)
1. Player move: `CharacterBody2D`, 4-dir walk and run using `walk_*`/`run_right` animations (Core loop).
2. Till/plant/water/harvest: tool use on a farm `TileMapLayer` (soil, wet soil, crop stages, `hoe`/`watering`/`pickup` anims), inventory stub (Core loop 1-2).
3. Shipping bin sell: drop items, pay at day end (Shop: shipping bin).
4. Shop buy: seeds, tools, animals via UI from `ui/` (Shop: Buy; stock by season).
5. Parcel expansion: buy land deeds, attach square parcels to any edge (Infinite farm).
Later: sprinklers/feeders (Automation T1), animals and buildings, creatures in the sanctuary.

## Not done
- No Godot executable, export templates, Android SDK or signing key. Android export untested.
- Art is concept-level for tiles; no tilemaps or collision data exist.

## World scale and camera
- The painted maps in `art/review` are layout references of about 1 screen only, not final world size.
- In Godot every region is rebuilt with the 16px tileset (`art/review/82_tileset`) as a `TileMapLayer` several screens large.
- Target sizes (tiles):
  - Farm start: 80x60, growing per bought parcel of 20x20.
  - Village: 120x80.
  - Each wild region: 100x100+.
  - Sanctuary valley: 90x70.
- `Camera2D` follows the player with position smoothing and limits set to the region bounds.
- View is 480x270 (~30x17 tiles), so the world scrolls instead of fitting one screen.
- Buildings and props are separate sprites placed on the tile grid, not painted into the tilemap.
- Regions connect by edge transitions (walk off the edge to load the neighbor region).
