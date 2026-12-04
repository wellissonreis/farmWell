# Mythroot — Early-Game Pacing

Design notes only. Ticket DOC-NPCSTORY. NPC names and roles: [NPCS_DIALOGUE.md](NPCS_DIALOGUE.md). Systems: [FARM_SYSTEMS.md](FARM_SYSTEMS.md), [CONTROLS_COMBAT.md](CONTROLS_COMBAT.md).

## Principles
- Day 1-3 are a pure farm life: farming, selling, meeting the town, saving money. No combat, no magic, no story trouble, no enemies spawn, no UI for spells or combos.
- The story is gated by money AND days, never by a surprise. The player sees the price and the reason before paying.
- Order of unlocks: money and days -> barn gate -> first creature -> first magic -> first combat.
- Farmer mode (see FARM_SYSTEMS.md): all shops and upgrades are available from day 1; story prompts are muted. Gold targets below are still the reference economy.
- All numbers are tuning targets, not final. Start gold 300. One day is about 12 real minutes.

## Day-by-day

| Day | Player does | NPCs met | Gold at day end (target) | Buys |
|---|---|---|---|---|
| 1 | Clear 4 starter plots, plant 8 corn seeds, water, sell first forage | Tia Conceição (seeds), Pipoca | ~250 (after seeds) | 8 corn seeds (160g); keeps ~140g |
| 2 | Water, replant, visit village, sell crops from the bin | Tonhão, Seu Genivaldo | ~300 | 4 more seeds (80g), simple food |
| 3 | First corn harvest (day 4 for slow crops), sell, tidy farm | Vô Anacleto, Seu Zé Raimundo (passing by, small talk only) | ~420 | Fishing rod (free gift) |
| 4 | Harvest, sell, replant, buy first animals | Jurema, Dandara (passing) | ~600 | Coop (400g), 2 chickens (100g) |
| 5 | Routine, collect eggs, **letter arrives** | Cléber | ~750 | Watering can L2 (200g, Tonhão) |
| 6 | Save for the crowbar, sell eggs and crops | Dona Benedita (library, optional) | ~1000 | Seeds for the next crop |
| 7 | Seu Otávio's first cart visit, rare seeds offered | Seu Otávio | ~1300 | Optional rare seeds |
| 7-8 | **Barn gate**: buy crowbar (800g), open the cellar, find the egg | Tonhão, Seu Zé Raimundo | ~500 after purchase | Crowbar (800g) |

### Day 1-3 detail (locked: no combat, no magic, no trouble)
- No enemies in any scene; the road and forest edge are blocked by a simple fence and Seu Osvaldo's friendly warning ("a mata é de quem sabe andar").
- No spells, mana bar or combo UI. Tools only (hoe, can, axe, scythe, fishing rod).
- Tutorial is the farm loop: plant, water, harvest, ship, buy. Shipping bin pays at day end.
- Strange hints are limited to art-only ambience (a rune on the barn door, glimmers) and never prompt a quest. Day 3 is the first optional line from Seu Zé Raimundo.
- Goal for the player: end day 3 with ~400g and a feel for the town.

## Story and magic gate (money + days)

1. **Letter (day 5+)**: Cléber delivers a letter from the late relative. It names the barn cellar and says the key is "in the iron". Fires only on day 5 or later, and only after the first harvest has been sold.
2. **Barn gate (day 5+ AND 800g)**: Tonhão forges a crowbar (cost 800g, takes 2 days). Opening the sealed cellar reveals the egg. Gate = day >= 5 AND crowbar owned.
3. **First creature (day 7-9)**: the egg hatches after 2 days in the barn nest. Feed cost: ~50g of hay and berries. Jurema explains care. This is the reveal that the farm was a sanctuary.
4. **First magic (creature bond heart 1, ~day 9-11)**: Dona Benedita gives the grimoire and the first spell, vine whip (Q). Requires: hatchling alive, bond heart 1, and 300g for the study fee (ink, runes). No combat yet; the spell works on weeds and overgrowth.
5. **First combat (after the first spell, ~day 11-13)**: Seu Osvaldo trains the player. First enemies are weak (slimes, crows) at the road and forest edge. Combos unlock after the second spell. Potion kit from Mãe Zulmira (100g).
6. **Farm raids (gate)**: raids NEVER occur on days 1-3 or before magic and combat are unlocked (step 5). Peaceful mode disables them entirely. See FARM_SYSTEMS.md "Farm raids".

## Gold targets summary

| Milestone | Cumulative gold needed (spent) | Earliest day |
|---|---|---|
| Starter seeds and rotation | 300 | 1-2 |
| Coop and chickens | 500 | 4 |
| Watering can L2 | 200 | 5 |
| Crowbar (barn gate) | 800 | 7 |
| Hatchling feed and care | 50 | 8-9 |
| Grimoire study fee (first magic) | 300 | 9-11 |
| Potion kit (combat prep) | 100 | 11-13 |

Rough income: ~100g/day on day 1-3, ~200g/day by day 5, ~300g/day by day 7. Skipping the story is always fine; the player can keep growing the farm with the same income.

## Risks and tuning notes
- If players hit 800g before day 5, the letter still gates the barn; cash simply waits.
- If players are slow, no timer fails: the crowbar order stays open indefinitely.
- Seu Otávio's offer to buy the egg is optional and never required.
- Check against FARM_SYSTEMS.md automation tiers: nothing here requires T2+ before day 10.
