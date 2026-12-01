# Game Pipeline — Stage Gates

Each stage ends with a gate. Do not start the next stage until the gate passes.

## 1. Concept

- One-page pitch: fantasy, genre, target player, session length, platform.
- 3 pillars that decide every later tradeoff.
- Gate: Mrcrown approves the concept and engine.

## 2. GDD

- Core loop diagram, controls, win/lose, progression, content scope.
- Must/Should/Could/Won't list.
- Gate: producer signs off; programmers confirm feasibility.

## 3. Prototype

- Grey-box, placeholder art, core loop only.
- One 5-minute session playable end to end.
- Gate: no blockers; `pnpm test` and `pnpm build` pass.

## 4. Vertical Slice

- One level at final quality: art, audio, UI, feel.
- 60 fps target on the reference machine.
- Gate: QA sign-off; reviewer approve.

## 5. Content

- Remaining levels, progression, save/load, settings.
- Balance pass with real playtest data.
- Gate: full loop playable; no major bugs.

## 6. Polish

- Juice: hit feedback, transitions, camera, audio mix.
- Accessibility, performance, edge cases.
- Gate: bug count under threshold; build size budget met.

## 7. Release

- Version tag, changelog, packaged build.
- Rollback plan documented.
- Gate: QA + build engineer + reviewer all approve.

## Handoff template

```
Goal:
In scope:
Out of scope:
Acceptance criteria:
Verify with:
Risks:
```
