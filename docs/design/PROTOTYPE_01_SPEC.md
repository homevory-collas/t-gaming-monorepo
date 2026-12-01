# PROTOTYPE 01 — Scope Spec

Status: decided · Owner: game-producer · Engine: Unity 6.3 LTS (URP) · Budget: 2 days, 1 developer + AI

> Written by the main agent after the research subagent hit a usage limit.
> Every engine claim below is for Unity 6 / URP. Where a package needs a
> download, it says so.

## The decision in one line

Build **one scene: Layer 4 "Cầu" (Bridgespan) at dusk**, with **three swappable
Wardens** whose traversal is different. Nothing else.

## Why this scene

| Candidate | Verdict |
| --- | --- |
| Layer 1 Cloudfloor | Beautiful but fog hides everything — weak first impression |
| Layer 8 The Still | Needs audio design we cannot do yet |
| Layer 9 The Apex | Reads as "empty" without a full city below it |
| **Layer 4 Bridgespan** | **Wins**: skyline is geometry we can generate, dusk gives free contrast, bridges give verticality, and it matches the concept board already approved |

Layer 4 also proves the game's core promise in one screenshot: *a city hanging
in the sky, and you can go anywhere in it.*

## The mechanic to prove

**Tag-switching with different traversal**, not just different damage.

| Warden | Traversal | Why it matters |
| --- | --- | --- |
| SƯƠNG | Phase through a bridge deck (walk through geometry) | Opens routes nobody else can take |
| CHỚP | Air dash ×2, long horizontal burst | Crosses gaps |
| NÚI | Gravity slam down, heavy landing shockwave | Descends fast, breaks a platform |

If the player can look at a gap and think *"I need CHỚP for this"*, the mechanic
works. That is the only question this prototype answers.

## In scope

- 1 scene, ~400 × 400 m, 3 bridge tiers + 6 hanging towers.
- 3 Warden capsules with distinct colours, silhouettes and traversal.
- Swap with `1/2/3`, 150 ms crossfade, camera keeps position.
- 1 enemy type (a floating drone) that patrols and shoots.
- 1 objective: reach the far tower and activate a beacon.
- Dusk lighting, fog, bloom, skyline, god-ray cone.
- On-screen HUD: 3 swap slots + health.

## Out of scope (explicitly)

- Story, dialogue, cutscenes, menus beyond a restart key.
- Animations (use capsule squash/tilt for feedback).
- Any art asset that is not generated in-engine.
- Save system, audio, UI polish, controller support.
- The "power feeds the enemy" cost system — it needs the full combat loop.

## Build order

| # | Step | Time | Visible result |
| --- | --- | --- | --- |
| 1 | Create URP project, set colour space to Linear, install Input System | 30 m | Empty scene |
| 2 | Gradient skybox shader + dusk lighting + fog + post volume (Bloom, ACES, Vignette) | 1 h | The scene already looks like a sky |
| 3 | Procedural skyline: one C# generator, `Graphics.DrawMeshInstanced`, 2 depth rows | 2 h | A city appears |
| 4 | Bridge tiers: 3 stacked planes + towers, all primitives | 1 h | Playable geometry |
| 5 | Player controller: `CharacterController`, run, jump, double jump, dash | 2 h | You can move |
| 6 | Warden swap: 3 profiles (speed, jump, dash, colour), 150 ms crossfade | 1.5 h | The core mechanic |
| 7 | SƯƠNG phase + NÚI slam | 1.5 h | Routes open up |
| 8 | Drone enemy + beacon objective + HUD | 2 h | A 3-minute playable loop |

Total: ~11.5 h of work, spread over 2 days.

## Asset plan with no 3D artist

| Need | Technique |
| --- | --- |
| Sky | Custom `Skybox/Gradient` shader, 3-colour vertical ramp + sun disc |
| City | C# generator emitting boxes, drawn with `Graphics.DrawMeshInstanced` (one draw call per material) |
| Bridges | Cubes scaled thin; cable = `LineRenderer` |
| Light shafts | Cone mesh, additive unlit shader, `ZWrite Off`, alpha falloff |
| Atmosphere | URP fog (Lighting → Environment) + a full-screen height-fog pass is optional; do not promise true volumetric fog |
| Glow | Bloom in a `Volume` (URP), threshold ~1.1, intensity ~0.6 |
| Character | Capsule + a child "visor" quad; squash on land, tilt on turn |
| Materials | 4 URP Lit materials total: steel, warm light, dark silhouette, emissive |

Rule: **no downloaded art in this build.** If it cannot be made in-engine, it is
cut. This keeps provenance clean.

## Acceptance criteria

- [ ] Holds 60 fps at 1080p on the reference MacBook.
- [ ] Swap completes in ≤ 200 ms and the camera does not jump.
- [ ] Each of the 3 Wardens can reach a platform the other two cannot.
- [ ] A stranger looking at one screenshot says "city in the sky", not "grey boxes".
- [ ] Scene contains zero imported art assets.
- [ ] Playable start → beacon in under 3 minutes.

## Risks and cuts

| Risk | Cut first |
| --- | --- |
| Skyline generation is slow to look good | Reduce to 2 depth rows, 300 boxes |
| Phase mechanic breaks collision | Cut SƯƠNG, keep CHỚP + NÚI |
| 60 fps fails | Disable bloom, halve instanced count, drop shadow distance |
| Time runs out | Ship steps 1–6 only; that is still a playable demo |

## Reading list

1. Unity URP docs — *Lighting, Fog, Volumes, Bloom*.
2. Unity docs — `Graphics.DrawMeshInstanced` and GPU instancing limits.
3. Unity docs — `CharacterController` vs Rigidbody for platformers.
4. Catlike Coding — *Procedural Grid* and *Skybox* tutorials.
5. GDC — "The Art of Dust: Skybox and Silhouette" (environment readability).
6. GDC — "Juice it or lose it" (feedback without animation).

## What "done" buys us

A 3-minute demo that answers three questions with evidence:

1. Does the layer-4 look read as beautiful at 60 fps?
2. Does tag-switching feel like a skill, not a menu?
3. Can one person plus AI produce this in 2 days?

If all three are yes, the next prototype adds combat. If any is no, we change the
design before writing more code.
