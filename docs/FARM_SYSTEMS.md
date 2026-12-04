# Mythroot — Farm Systems (design notes)

See also: [CONTROLS_COMBAT.md](CONTROLS_COMBAT.md) (controls, zoom, spells, combos).

A simpler Stardew-like loop. Premise (art/VISION.md): the farm looks ordinary from the road; behind the barn lies a hidden creature sanctuary. All human characters are Black, drawn with dignity (see VISION.md cast rule). Design only, no code.

## Core loop
1. Plant seeds, water, wait.
2. Harvest crops and animal products.
3. Sell via the shipping bin or shop.
4. Buy seeds, animals, tools, buildings, land deeds.
5. Automate chores (sprinklers, feeders, spirits).
6. Expand: more parcels, more buildings, more creatures.

## Shop
- Buy: seeds, animals, tools, buildings, upgrades, land deeds.
- Sell: crops and products (milk, eggs, wool, honey, wine, jam, oil).
- Shipping bin: drop items; paid at day end. Processed goods sell higher.
- Stock rotates by season; exotic animals unlock with sanctuary progress.

## Automation tiers
- T1: sprinklers (water adjacent tiles), storage barrels/chests.
- T2: auto-feeders (fill troughs), hoppers (move items to machines), kegs/jars/presses (process crops and products).
- T3: harvest rune-spirits (harvest and replant a radius), silo-linked storage.
- Each tier is bought, never required; manual play always works.

## Buildings (level 1 / level 2)
- Silo: stores feed; L2 larger capacity, feeds linked buildings.
- Hayloft: hay storage; L2 auto-supplies troughs.
- Coop: chickens, ducks; L2 more slots, auto-feeder.
- Barn / corral: cows, sheep; L2 more slots, auto-feeder.
- Pigsty: pigs; L2 truffle hunting, more slots.
- Goat pen: goats and baby goats; L2 cheese output.
- Stable: horses and mounts; L2 more stalls.
- Greenhouse: year-round crops; L2 larger plot, sprinklers.
- Windmill: grinds grain to flour; L2 faster, bulk batches.
- Beehives: honey; L2 flower-boosted yield.
- Aquarium house: display and breed fish; L2 more tanks, rare species.

## Animals
- Classic: chicken, duck, cow, sheep, pig, goat (with baby goats), horse, bee.
- Exotic fantasy: small dragons, griffin chicks, moss beasts and similar sanctuary creatures; special care, rare products.
- Aquariums: freshwater and magical fish, kept for display and rare drops.
- Babies grow with care and friendship; happy animals yield more.

## Infinite farm
- The farm is its own scene, built from square land parcels.
- New parcels are bought with deeds and attach to any edge; growth is unlimited.
- Parcels can be cleared and built on freely; buildings and crops persist.
- On the world map the farm stays a small fixed icon, regardless of size.

## Farm raids
Creatures sometimes raid the farm at night. Combat uses the spells and attacks in docs/CONTROLS_COMBAT.md.

**Gate:** never days 1-3, and never before magic and combat are unlocked (see EARLY_GAME.md). Peaceful-mode players never get raids.

**Flow**
- Dusk warning: raid icon on the HUD plus a sound cue. The farm bell rings the alarm.
- Raid = a 60-120 s wave of small raiders heading for crops.
- Each raider that reaches a crop and finishes eating destroys ONE seedling/crop tile (lost; "crop lost" popup).
- Losses are capped per raid (e.g. max ~10% of crop tiles) so a raid is never devastating.

**Raiders:** thorn-mole (digs under fences), shadow crow (flies over fences), bramble rat (fast, weak), moss imp (slow, tougher).

**Defenses**
- Fences (block ground raiders) and rune fences (damage and repel).
- Spike traps, torches, scarecrow totem (scares crows, draws raiders away).
- Guard dog/creature; sanctuary creatures can help fight.
- Automation-heavy farms need defenses: more unsupervised tiles means more exposure.

**Frequency:** scales with farm size and story progress. A peaceful mode toggle (settings) disables raids for pure-farmer players and respects the optional story.

**Rewards (full defense, no crops lost):** drops, gold, raider materials.

**Godot notes:** `RaidManager` node schedules and spawns raids. Signals: `raid_started`, `crop_lost`, `raid_ended`. Crop tiles belong to group `crops`; raiders target nodes in that group.

## Art asset index (art/review)
- 83 — farm buildings
- 84 — automation (sprinklers, feeders, hoppers, kegs/jars/presses, rune-spirits, storage)
- 85 — classic animals
- 86 — exotic animals and aquariums
- 87 — shop and expansion UI
- 88 — expanded farm map

Style source of truth: art/STYLE.md.

## Play styles
- The story is fully optional. Players can follow the sanctuary story arcs, or ignore them and just farm forever.
- Farmer mode: no story prompts, sanctuary hints can be dismissed, and all farm/shop/automation/expansion systems are available from day one.
- Story progress never blocks farming; farming never forces the story.
