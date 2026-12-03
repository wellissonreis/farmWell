# Mythroot (repo farmWell) — Visual Identity v0.2

Reference: user moodboards (detailed warm pixel art, Eastward/Stardew-like). See `art/VISION.md`.

**Pillars:** cozy farm by day, gentle fantasy at dusk. Warm, hand-crafted, readable. Magic shows up as soft teal/violet spirit light, never as neon.

## Technical specs
| Item | Spec |
|---|---|
| Native resolution | 480×270 (×4 = 1920×1080) |
| Tile | 16×16, top-down 3/4 view |
| Player/NPC frame | 48×48 cell, chibi ~2.5 heads, body ~44px tall (~3 tiles) |
| Creature frame | 48×48 cell (small, ~38px tall), 64×64 (large) |
| Light | top-left; shadows hue-shift toward violet, highlights toward warm cream |
| Outline | 1px selective, dark hue of the local color (never pure black); exterior outline darkest |
| Shading | 3–4 tone ramps, flat clusters, no gradients, no anti-alias halos, no dithering except on sky/magic |
| Palette | the 48 colors below only |
| Buildings | stone + timber, orange-red clay or violet slate roofs, warm lit windows, ivy/flowers |
| UI | parchment + dark wood frames, rounded corners, mobile-first (touch joystick, hotbar) |

## Palette (48)
- Outline/dark: `#1b1424` `#2e2238` `#4a3449`
- Skin: `#f4d3b5` `#e0a882` `#b8705a` `#7a4538`
- Earth/wood: `#5c3a2e` `#8a5a3c` `#b88452` `#d9b27c`
- Foliage: `#1f3d2f` `#2f6b3f` `#4f9a48` `#8cc85a` `#c8e27a`
- Water/sky: `#1e3a5f` `#2f6fa3` `#5ab0d6` `#a8e0ec`
- Magic: `#3b2a6b` `#6a4bb0` `#a37de0` `#2a9e8f` `#5fe0c0`
- Accents: `#e8c547` `#f08a3e` `#d0463c` `#f2a0b0`
- Neutral: `#f6efe0` `#b8ad9c` `#6e6670`
- Roofs: `#a8402e` `#c8613a` `#3a3360` `#5a4f8a`
- Stone: `#3e3a42` `#5e5a63` `#8c8790` `#c2bdb8`
- Foliage+: `#143024` `#6aa83a` `#e2b84a` `#a86a2a`
- Light/glow: `#fff3c4` `#ffd27a` `#c9f7ff` `#e6c8ff`
