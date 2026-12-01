# Research Day — How the AI Team Studies World Games

Owner: game-producer
Cycle: 1 research day per week (repeatable), plus a 30-minute daily digest.

## Why

We do not copy games. We extract **transferable rules**: numbers, patterns and
feedback loops that we can implement in our own build. Every research output must
end in either a rule, a spec, or a rejected idea with a reason.

## Non-negotiable rules

1. **Play before you claim.** Minimum 30 minutes of hands-on play per game studied.
2. **Numbers, not adjectives.** "Fast" is banned. Write "0.9s reload, 120ms hit-stop".
3. **Source or drop it.** Every external claim gets a URL and a date.
4. **No asset copying.** We study mechanics and structure, never rip art, audio or code.
5. **One page per game.** If it does not fit on one page, it is not understood yet.
6. **End with an action.** "So what do we change in our build?" is mandatory.

---

## Track A — Design (gameplay & mechanics)

| # | Research question | Output |
| --- | --- | --- |
| A1 | Core loop teardown of 20 games: input → action → reward → next hook | `docs/research/loops.md` |
| A2 | How the best games teach without text (Elden Ring, Mario, Portal) | `docs/research/onboarding.md` |
| A3 | Difficulty curves: where players quit and why | `docs/research/difficulty.md` |
| A4 | Progression math: XP curves, drop rates, economy sinks | `docs/research/economy.md` |
| A5 | Fail states: what makes losing feel fair vs cheap | `docs/research/failstates.md` |

## Track B — Feel & juice

| # | Research question | Output |
| --- | --- | --- |
| B1 | Game feel database: hit-stop ms, screen shake, camera lag, recoil per game | `docs/research/feel.md` |
| B2 | Feedback mapping: every action → visual + audio + haptic response | `docs/research/feedback.md` |
| B3 | HUD minimalism: what top games hide during combat | `docs/research/hud.md` |

## Track C — Narrative & world

| # | Research question | Output |
| --- | --- | --- |
| C1 | Environmental storytelling: RDR2 vs Dark Souls vs Inside | `docs/research/envstory.md` |
| C2 | Quest structure patterns: hub, chain, web, faction | `docs/research/quests.md` |
| C3 | Faction & lore consistency across sequels (no retcons) | `docs/research/lore.md` |

## Track D — Technology

| # | Research question | Output |
| --- | --- | --- |
| D1 | Frame budget: where 16.6ms goes in 5 modern 3D games | `docs/research/framebudget.md` |
| D2 | Netcode models: lockstep, rollback, client prediction, server auth | `docs/research/netcode.md` |
| D3 | Low-end performance: what scales down first and still looks good | `docs/research/lowend.md` |

## Track E — Market & accessibility

| # | Research question | Output |
| --- | --- | --- |
| E1 | Genre saturation on Steam: what is crowded, what is empty | `docs/research/market.md` |
| E2 | Retention: premium vs live-service vs roguelite loops | `docs/research/retention.md` |
| E3 | Accessibility checklist across the top 50 games | `docs/research/a11y.md` |

---

## The Research Day — one day, six agents

Total: ~8 hours. Two agents work in parallel per block so nothing idles.

| Time | Owner | Task | Deliverable |
| --- | --- | --- | --- |
| 08:30–09:00 | game-producer | Pick 3 questions of the day, write the brief | `docs/research/BRIEF-YYYY-MM-DD.md` |
| 09:00–10:30 | game-designer | Play + teardown 3 games (Track A) | 3 one-page entries in `loops.md` |
| 09:00–10:30 | narrative-designer | Story/quest structure of the same 3 games | `quests.md` entries |
| 10:30–12:00 | engine-programmer | Frame budget + netcode notes (Track D) | `framebudget.md` |
| 10:30–12:00 | gameplay-programmer | Prototype the strongest mechanic found so far | branch `research/<slug>` |
| 12:00–13:00 | — | Break. Async reading only, no meetings | — |
| 13:00–14:30 | ui-ux-designer | HUD + onboarding comparison (Track B3, A2) | `hud.md`, `onboarding.md` |
| 13:00–14:30 | art-director | Style/palette comparison + 3 concept sketches | `docs/research/style.md` + concepts |
| 14:30–16:00 | qa-tester | Turn findings into a playtest checklist | `docs/qa/PLAYTEST.md` update |
| 14:30–16:00 | audio-designer | Feedback audio mapping for the prototype | `feedback.md` audio column |
| 16:00–17:00 | all | Write findings; no new play | files above |
| 17:00–17:30 | game-producer | Synthesize: 5 rules we adopt, 3 we reject, 2 open questions | `docs/team/SPRINT.md` update |
| 17:30–18:00 | reviewer | Check every claim has a number or a source | review comment |

### Definition of Done for a research day

- 3 games fully torn down, one page each.
- At least 5 concrete rules added to `SPRINT.md`.
- At least 1 prototype branch exists proving a mechanic.
- Reviewer confirms: no unsourced claims, no copied assets.

---

## Weekly rotation (so we cover everything)

| Week | Focus | Track |
| --- | --- | --- |
| 1 | Core loop & onboarding | A1, A2 |
| 2 | Feel, juice, HUD | B1, B2, B3 |
| 3 | Narrative & world | C1, C2, C3 |
| 4 | Tech & performance | D1, D2, D3 |
| 5 | Market, retention, a11y | E1, E2, E3 |
| 6 | Synthesis: rebuild our GDD from findings | all |

## Daily 30-minute digest (non-research days)

Each agent posts one line in `docs/research/DIGEST.md`:

```
[date] [agent] [game] [observation with a number] [so what]
```

Example:

```
2026-12-01 engine-programmer Elden Ring — boss telegraph 400-600ms, wind-up readable at 30fps
→ adopt: every enemy attack needs a >=400ms readable wind-up.
```

## Candidate games for the first month

| Game | What we study |
| --- | --- |
| Elden Ring | Teaching without UI, telegraphs, world layout |
| Red Dead Redemption 2 | Environmental storytelling, animation weight |
| Hades | Loop density, meta-progression, run length |
| Baldur's Gate 3 | Branching quests, choice consequences |
| Black Myth: Wukong | Combat feel, UE5 rendering budget |
| Vampire Survivors | Minimal input, exponential scaling |
| Portal 2 | Puzzle onboarding, pacing |
| Inside | Silent narrative, camera control |
| Forza Horizon | Streaming open world, driving feel |
| It Takes Two | Co-op mechanics that force communication |
