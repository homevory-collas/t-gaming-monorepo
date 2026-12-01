# GDD v0.1 — THE NINTH SKY

Owner: game-designer · Genre: third-person superhero action-adventure
Platform: PC first · Session: 20–30 min per mission · Target: 60 fps

## Pitch

You are one of six Wardens. You pick two companions, drop into a layer of a
broken sky, fight through a vertical city, and come back with a piece of the
truth. The better you fight, the stronger the thing you are fighting gets.

## Pillars

1. **Verticality is the level design.** Every fight can be won from above,
   below, or through a wall.
2. **Switching is the skill.** You control three heroes at once; mastery is
   knowing when to swap, not how fast you mash.
3. **Power has a price.** Using abilities feeds the enemy. Efficiency is moral.

## Core loop

```
HUB (choose mission, talk, upgrade)
  → DEPLOY (traversal through the layer)
    → ENCOUNTER (combat arena / set piece)
      → BOSS or ESCAPE
        → RETURN (loot, story beat, city reacts)
```

Mission length: 20–30 min. Campaign: 12 missions + 6 side operations.

## Controls

| Input | Action |
| --- | --- |
| LMB / R2 | Light attack (3-hit chain) |
| RMB / R1 | Heavy attack (breaks guard) |
| Space / A | Jump · double jump · air dash |
| Shift / L2 | Sprint · wall-run |
| Q / Triangle | Swap to next Warden |
| 1–4 / D-pad | Abilities |
| E / Circle | Interact · revive |
| F / L3 | Traversal power (flight, grapple, phase) |
| R / R3 | Ultimate (once per mission) |

## Combat

- **Stagger meter** on enemies; heavy attacks fill it, filled = executable.
- **Tag system:** you bring 3 Wardens; the two you are not controlling fight as
  AI with a simple behaviour tree (aggressive / defensive / support).
- **Swap cancel:** swapping during the last 200 ms of an attack cancels recovery.
  This is the skill ceiling.
- **Ability economy:** each ability has a cooldown *and* a "feed" cost — every
  cast visibly charges the enemy's meter. HUD shows it. Players will hate it.
  That is intended.

## Progression

| Track | What it unlocks |
| --- | --- |
| Warden level | Base stats, new ability variants |
| Shard tree | Per-hero branching: 3 branches, 12 nodes each |
| Layer reputation | City vendors, side missions, cosmetics |
| Pillar fragments | Story unlocks, ending eligibility |

No paid power. Cosmetics only.

## Mission types

| Type | Description | Example |
| --- | --- | --- |
| Assault | Push through a district to a target | Take the Ladder control room |
| Defense | Hold a point for N waves | Protect a Ladder during evacuation |
| Rescue | Escort civilians out | Get 200 people off layer 4 |
| Sabotage | Destroy 3 targets without raising alarm | Cut EQUILIBRIUM's sensor net |
| Boss | Multi-phase, layer-specific arena | The Ladder Warden |

## Difficulty

- Four levels. Difficulty changes enemy aggression and the **feed rate**, not
  enemy HP. Higher difficulty = your power helps the enemy more.
- Assist mode: adjustable damage, no-fail traversal, aim assist. Always available.

## Scope

| Priority | Feature |
| --- | --- |
| **Must** | 3 playable Wardens at launch, 6 missions, 1 hub, tag combat, 1 boss |
| **Should** | All 6 Wardens, 12 missions, shard tree, 3 endings |
| **Could** | Co-op 3 players, photo mode, layer weather events |
| **Won't** | Open world, PvP, battle pass, procedural planets |

## Vertical slice (first build target)

Layer 2, one district, one Warden (SƯƠNG) + one AI companion, 15 minutes:
traverse → 3 encounters → 1 mini-boss → escape. Must hold 60 fps.

## Definition of done for a mission

- Playable start to finish without a blocker.
- 60 fps on the reference machine.
- All three Warden swap paths tested.
- No unsourced asset (see `docs/team/ASSET_PROVENANCE.md`).
- QA checklist passed.
