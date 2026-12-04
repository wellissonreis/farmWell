#!/usr/bin/env python3
"""Export final 1x assets referenced by art/gallery/index.html to game/assets/.

Processing only (copy + manifest). Run: .venv/bin/python tools/build_export.py
Output: game/assets/<category>/<snake_name>.png and game/assets/manifest.json

Sheets whose size is not an exact multiple of a standard frame size are marked
"freeform": true (frame null, columns/rows 1): treat them as atlases/single images.
Animation rows come from the matching tasks/*.md brief; fps values are suggestions.
"""
import json
import re
import shutil
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
GALLERY = ROOT / "art/gallery/index.html"
REVIEW = ROOT / "art/review"
OUT = ROOT / "game/assets"

# (name, frames_per_anim, fps, start_col) helper
def A(name, fps, frames=4, start=0):
    return (name, fps, frames, start)

WALK, RUN, TOOL, IDLE, SLOW = 8, 10, 8, 3, 2

PLAYER_ROWS = [A("walk_down", WALK), A("walk_up", WALK), A("walk_right", WALK),
               A("run_right", RUN), A("hoe", TOOL), A("watering", TOOL),
               A("axe", TOOL), A("fishing", 6), A("pickup", 6), A("hurt_faint", 4)]

# folder -> (category, type, frame, row animation list or None, row labels or None)
# Row animations: list with one entry per sheet row (a list means several anims in that row).
SPEC = {
    "40_tela_titulo": ("scenes", "scene", None, None),
    "67_cuidadores": ("characters", "spritesheet", 48, None),
    "72_feras_grandes": ("creatures", "spritesheet", None, None),
    "73_vale_santuario": ("maps", "map", None, None),
    "78_anim_dragoes": ("creatures", "spritesheet", 128, [
        A("ember_wyrm_walk", WALK), A("ember_wyrm_fly", 8), A("ember_wyrm_fire_breath", 8),
        A("ember_wyrm_eat", 4), A("ember_wyrm_sleep", SLOW), A("moss_drake_walk", WALK),
        A("moss_drake_glide", 6), A("moss_drake_pollen_breath", 8), A("moss_drake_sleep", SLOW)]),
    "80_vale_santuario_noite": ("maps", "map", None, None),
    "79_cenas_historia": ("scenes", "scene", None, None),
    "68_personagens_novos": ("characters", "spritesheet", 48, None),
    "70_npcs_negros": ("characters", "spritesheet", 48, None),
    "75_anim_protagonista_negra": ("characters", "spritesheet", 48, PLAYER_ROWS),
    "76_anim_protagonista_negro": ("characters", "spritesheet", 48, PLAYER_ROWS),
    "77_retratos_principais": ("portraits", "portrait", None, None),
    "71_retratos_npcs_negros": ("portraits", "portrait", None, None),
    "69_retratos_novos": ("portraits", "portrait", None, None),
    "25_npcs_2": ("characters", "spritesheet", 48, None),
    "38_npcs_caminhada": ("characters", "spritesheet", 48, [
        [A("blacksmith_walk_down", WALK, 4, 0), A("blacksmith_walk_right", WALK, 4, 4)],
        [A("archivist_walk_down", WALK, 4, 0), A("archivist_walk_right", WALK, 4, 4)],
        [A("vendor_walk_down", WALK, 4, 0), A("vendor_walk_right", WALK, 4, 4)],
        [A("tavern_keeper_walk_down", WALK, 4, 0), A("tavern_keeper_walk_right", WALK, 4, 4)],
        [A("fisherman_walk_down", WALK, 4, 0), A("fisherman_walk_right", WALK, 4, 4)],
        [A("alchemist_walk_down", WALK, 4, 0), A("alchemist_walk_right", WALK, 4, 4)]]),
    "64_anim_npcs_rotina": ("characters", "spritesheet", 48, [
        A("blacksmith_hammer", 6), A("vendor_arrange", 4), A("tavern_keeper_wipe_mug", 4),
        A("fisherman_cast", 5), A("archivist_read", 3), A("child_play_sword", 6)]),
    "7_primeira_criatura": ("creatures", "spritesheet", 48, None),
    "21_criaturas": ("creatures", "spritesheet", 48, None),
    "22_monstros_sombrios_chefes": ("creatures", "spritesheet", 64, None),
    "22_monstros_sombrios_pequenos": ("creatures", "spritesheet", None, None),
    "35_criaturas_3": ("creatures", "spritesheet", 48, None),
    "36_crescimento_filhote": ("creatures", "spritesheet", None, None),
    "61_anim_monstros": ("creatures", "spritesheet", 48, [
        A("lantern_wisp_float", 6), A("lantern_wisp_attack", 8), A("bramble_stalker_walk", WALK),
        A("bramble_stalker_lunge", 8), A("bog_mimic_idle", 3), A("bog_mimic_bite", 8),
        A("hurt_defeat", 8)]),
    "62_anim_chefes": ("creatures", "spritesheet", 64, [
        A("rootwarden_walk", 6), A("rootwarden_slam", 8), A("drowned_knight_walk", 6),
        A("drowned_knight_sweep", 8), A("hurt", 8)]),
    "63_anim_criaturas": ("creatures", "spritesheet", 48, [
        A("moss_hatchling_walk", WALK), A("moss_hatchling_idle_happy", 4), A("water_otter_walk", WALK),
        A("stone_golem_sprout_walk", 6), A("firefly_moth_flutter", 10), A("cloud_ram_lamb_walk", WALK),
        A("lantern_koi_swim", 6), A("mirror_stag_fawn_walk", WALK)]),
    "27_mapa_fazenda": ("maps", "map", None, None),
    "28_mapa_vila": ("maps", "map", None, None),
    "33_fazenda_noite": ("maps", "map", None, None),
    "34_fazenda_inverno": ("maps", "map", None, None),
    "43_fazenda_outono": ("maps", "map", None, None),
    "44_mapa_estrada": ("maps", "map", None, None),
    "45_mapa_floresta": ("maps", "map", None, None),
    "46_mapa_lago": ("maps", "map", None, None),
    "47_mapa_templo": ("maps", "map", None, None),
    "48_mapa_mata_profunda": ("maps", "map", None, None),
    "49_mapa_bosque": ("maps", "map", None, None),
    "50_mapa_cavernas": ("maps", "map", None, None),
    "51_mapa_serra": ("maps", "map", None, None),
    "52_mapa_ilha": ("maps", "map", None, None),
    "57_fazenda_chuva": ("maps", "map", None, None),
    "58_fazenda_amanhecer": ("maps", "map", None, None),
    "53_interior_casa": ("maps", "map", None, None),
    "54_interior_taverna": ("maps", "map", None, None),
    "55_interior_loja": ("maps", "map", None, None),
    "56_interior_ferraria": ("maps", "map", None, None),
    "23_construcoes": ("buildings", "spritesheet", None, None),
    "26_itens": ("items", "spritesheet", None, None),
    "82_tileset": ("tiles", "tileset", 16, None),
    "83_construcoes_fazenda": ("buildings", "spritesheet", None, None),
    "84_automacao": ("buildings", "spritesheet", None, None),
    "85_animais_fazenda": ("creatures", "spritesheet", None, None),
    "86_animais_exoticos_aquario": ("creatures", "spritesheet", None, None),
    "87_ui_loja_expansao": ("ui", "ui", None, None),
    "88_fazenda_expandida": ("maps", "map", None, None),
    "89_santuario_primavera": ("maps", "map", None, None),
    "90_santuario_outono": ("maps", "map", None, None),
    "91_santuario_inverno": ("maps", "map", None, None),
    "92_anim_feras": ("creatures", "spritesheet", 128, None),
    "93_visao_em_jogo": ("scenes", "scene", None, None),
    "94_mapa_fazenda_grande": ("maps", "map", None, None),
    "95_mapa_vila_grande": ("maps", "map", None, None),
    "96_mapa_santuario_grande": ("maps", "map", None, None),
    "97_ui_combate_controles": ("ui", "ui", None, None),
    "98_efeitos_magias": ("fx", "ui", None, None),
    "99_icones_magias": ("ui", "ui", None, None),
    "100_visao_neblina": ("scenes", "scene", None, None),
    "101_culturas": ("items", "spritesheet", None, None),
    "102_ferramentas": ("items", "spritesheet", None, None),
    "103_cuidados_animais": ("items", "spritesheet", None, None),
    "104_caixas_dialogo": ("ui", "ui", None, None),
    "105_fazenda_grande_estacoes": ("maps", "map", None, None),
    "106_ataque_fazenda": ("creatures", "spritesheet", None, None),
    "107_cena_defesa_fazenda": ("scenes", "scene", None, None),
    "31_ui_inventario": ("ui", "ui", None, None),
    "32_ui_diario": ("ui", "ui", None, None),
    "74_ui_criacao_2": ("ui", "ui", None, None),
    "42_ui_loja": ("ui", "ui", None, None),
    "81_ui_dialogo_pausa": ("ui", "ui", None, None),
    "37_efeitos": ("fx", "spritesheet", 48, [
        A("tool_hit_dust", 10), A("harvest_sparkle", 10), A("sword_slash", 14),
        A("nature_burst", 10), A("arcane_orb", 8), A("heal_glow", 8),
        A("water_splash", 10), A("affection_hearts", 6)]),
    "39_mapa_mundi": ("maps", "map", None, None),
}


def snake(folder, suffix):
    name = re.sub(r"^\d+_", "", folder)
    if suffix:
        name += "_" + suffix
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")


def anim_entries(spec, cols, rows):
    out = []
    for r, item in enumerate(spec[:rows]):
        for name, fps, frames, start in (item if isinstance(item, list) else [item]):
            out.append({"name": name, "row": r, "start_col": start,
                        "frames": min(frames, cols - start), "fps": fps, "loop": True})
    return out


def main():
    html = GALLERY.read_text()
    folders = []
    for f in re.findall(r"\.\./review/([^/\"]+)/", html):
        if f not in folders:
            folders.append(f)
    manifest = {"version": 1, "pixel_filter": "nearest", "assets": {}}
    for folder in folders:
        for src in sorted((REVIEW / folder).glob("c_final*.png")):
            suffix = src.stem[len("c_final_"):] if src.stem != "c_final" else ""
            key = f"{folder}_{suffix}" if suffix else folder
            if key not in SPEC:
                print(f"SKIP (no spec): {key}")
                continue
            category, atype, frame, anims = SPEC[key]
            name = snake(folder, suffix)
            dest = OUT / category / f"{name}.png"
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dest)
            w, h = Image.open(src).size
            entry = {"path": f"res://assets/{category}/{name}.png", "type": atype,
                     "size": [w, h], "source": f"art/review/{folder}/{src.name}"}
            if frame and w % frame == 0 and h % frame == 0:
                cols, rows = w // frame, h // frame
                entry.update(frame=frame, columns=cols, rows=rows)
                if anims:
                    entry["animations"] = anim_entries(anims, cols, rows)
            else:
                entry.update(frame=None, columns=1, rows=1, freeform=True)
            manifest["assets"][name] = entry
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"exported {len(manifest['assets'])} assets")


if __name__ == "__main__":
    main()
