# STYLE GUIDE — THE NINTH SKY

Owner: art-director · Engine target: UE5-class, 60 fps · Original assets only

## Three visual pillars

1. **Light is a character.** Every layer has a different *kind* of light. The
   player should be able to name the layer with their eyes closed.
2. **Architecture hangs.** Nothing in this world stands on ground. Cities hang
   from the layer above, or grow up from the layer below, or float.
3. **Cloud has weight.** The cloud sea is not a backdrop — it is an ocean. It
   moves, it has waves, it swallows things.

## Shape language

| Layer band | Shapes | Material |
| --- | --- | --- |
| 1–3 (low) | Thick, load-bearing, industrial | Rusted steel, concrete, tarps |
| 4–6 (mid) | Vertical, ribbed, scaffolded | Glass, cable, painted aluminium |
| 7–9 (high) | Thin, floating, ceremonial | White ceramic, gold leaf, light |

Rule: the higher the layer, the **thinner** the structure and the **fewer** the
supports. Layer 9 buildings should look like they are held by habit.

## The nine layers

| # | Name | Look | Palette | Signature moment |
| --- | --- | --- | --- | --- |
| 1 | **Đáy Mây** (Cloudfloor) | Drowned ruins under a permanent fog sea; stilt cities | Grey-green, rust, sodium orange | A cathedral spire breaking the cloud surface |
| 2 | **Mưa** (Rainlayer) | Endless warm rain; markets under tarpaulin | Teal, wet black, neon pink | Rain falling *upward* at the layer edge |
| 3 | **Lò** (The Furnace) | Industrial heat, refineries, orange sky | Ember orange, soot black | A foundry pouring metal into open air |
| 4 | **Cầu** (Bridgespan) | The transport layer; a lattice of bridges and Ladders | Steel blue, warning yellow | 10,000 bridges lit at once at dusk |
| 5 | **Vườn** (The Garden) | Terraced farms, engineered forest, soft sun | Leaf green, pollen gold | A forest growing on the underside of a city |
| 6 | **Kính** (Glassreach) | Corporate towers, mirrored, cold | Ice white, cyan, chrome | A tower reflecting a layer that no longer exists |
| 7 | **Chuông** (The Bell) | Temples, brass, sound; wind chimes the size of buildings | Brass, indigo, incense smoke | A bell struck and the whole layer rings |
| 8 | **Lặng** (The Still) | Near-vacuum, no sound, long shadows | Violet, bone white, black | Total silence when the player stops moving |
| 9 | **Đỉnh** (The Apex) | The Pillar core; a ring of light above everything | Gold, white, void black | Standing on the edge and seeing all nine layers below |

## Lighting per layer

| Layer | Key light | Contrast | Volumetrics |
| --- | --- | --- | --- |
| 1 | Diffuse, no sun | Very low | Heavy fog |
| 2 | Overcast + neon | Low, coloured | Rain shafts |
| 3 | Furnace glow from below | High, orange rim | Smoke |
| 4 | Hard dusk sun | High, long shadows | Thin haze |
| 5 | Soft morning sun | Medium | Pollen motes |
| 6 | Cold sky + bounce | Medium, specular | Almost none |
| 7 | Candle + brass bounce | Medium warm | Incense |
| 8 | Single distant star | Extreme | None — silence |
| 9 | The Pillar itself | Extreme | God rays |

Budget rule: **one** dominant volumetric source per scene. Never two.

## Camera

- Third person, over-shoulder, 1.7 m height, 2.5 m distance, FOV 75.
- Combat: pull back to 3.5 m and raise 0.5 m when 3+ enemies are within 10 m.
- Traversal: widen FOV to 85, add 2% speed-based camera lag.
- Never shake the camera without a gameplay reason. Shake = damage taken only.

## Colour script

```
Act I    cool and wet      (teal, steel, rain)
Act II   warm and crowded  (orange, brass, pollen)
Act III  white and empty   (bone, gold, void)
```

The player should feel the temperature drop as they climb.

## UI

- Diegetic where possible: health on the Warden's forearm, ammo on the weapon.
- HUD hides entirely when no enemy is within 15 m.
- Feed meter is the only always-visible element — it is the story.
- Font: one geometric sans, bilingual VI/EN, minimum 16 px at 1080p.

## Performance budget (reference machine)

| Budget | Target |
| --- | --- |
| Frame time | 16.6 ms |
| Draw calls | < 2,500 |
| Triangles on screen | < 4 M |
| Texture pool | < 3 GB |
| Volumetric lights | 1 per scene |
| Shadow-casting lights | 1 directional + 2 local |
| Particles | < 20k alive |
| Load time per layer | < 8 s |

If a scene breaks the budget, cut the **second** volumetric source first, then
the particle count, then the shadow distance. Never cut the silhouette.

## Asset rules

- All models, textures, and audio are original or licensed with a provenance row.
- Naming: `layer04_bridge_tower_a_lod0.fbx`
- One material per architectural family; use vertex colour for variation.
- Concept art is generated for direction only and never shipped as a texture.

## First three concept pieces to produce

1. **Key art:** the six Wardens on a hanging platform, all nine layers below.
2. **Layer 4 at dusk:** 10,000 bridges lit at once.
3. **Layer 8:** a silent violet plain with one figure walking.
