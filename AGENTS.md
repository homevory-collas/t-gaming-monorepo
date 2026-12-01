# T-Gaming — Game Team

This project uses a dedicated OpenCode agent team. The default primary agent is
`game-producer`, configured in `opencode.jsonc`.

## Roster

| Agent | Mode | Owns |
| --- | --- | --- |
| `game-producer` | primary | Roadmap, sprint, task split, delegation |
| `game-designer` | subagent | GDD, core loop, mechanics, balance, levels |
| `narrative-designer` | subagent | Story bible, quests, dialogue, lore |
| `gameplay-programmer` | subagent | Gameplay systems in `apps/game-server`, `packages` |
| `engine-programmer` | subagent | Rendering, physics, netcode, performance |
| `ui-ux-designer` | subagent | HUD, menus, onboarding, accessibility |
| `art-director` | subagent | Style guide, asset list, concept art |
| `audio-designer` | subagent | SFX, music, mix specs |
| `qa-tester` | subagent | Test plans, bug reports, playtests |
| `build-engineer` | subagent | Turbo/CI, packaging, releases |
| `reviewer` | subagent | Read-only code review |

## How to use

Open OpenCode in this directory and talk to `game-producer` (the default):

```bash
cd /Users/crown/t-gaming-monorepo
opencode
```

Examples:

- “Plan the first playable prototype for a 2D arena shooter.”
- “Have the designer write the GDD, then the gameplay programmer build the core loop.”
- “Run QA on the current build and fix the blockers.”
- “Review the netcode changes before we tag v0.1.”

The producer launches subagents itself; you can also ask for one directly
(“use the qa-tester subagent…”).

## Pipeline

```
Concept → GDD → Prototype → Vertical Slice → Content → Polish → Release
```

Each gate needs: acceptance criteria met, tests passing, reviewer approval,
docs updated.

## Handoff protocol

Every handoff includes:

1. Goal in one sentence.
2. Files/directories in scope (and out of scope).
3. Acceptance criteria.
4. How to verify (command, test, or playtest steps).
5. Known risks or open questions.

## Definition of Done

- Feature matches the design doc.
- `pnpm test` and `pnpm build` pass.
- Reviewer verdict: approve.
- Docs updated (`docs/design/`, `docs/qa/`, `docs/team/`).
- No secrets committed; no out-of-scope edits.

## Rules

- One owner per file at a time.
- Gameplay logic stays out of UI components.
- No real-world harmful content; this is a game studio, not an attack lab.
- Ask Mrcrown before scope changes, engine choices, or paid assets.

## Legal rules (see `docs/team/LEGAL_GUARDRAILS.md`)

- Genre and mechanics may be studied; **expression may not be copied**.
- No ripped assets, decompiled code, or datamined files in this repo — ever.
- No names, characters, factions or places taken from another game.
- Every asset needs a row in `docs/team/ASSET_PROVENANCE.md` or it does not ship.
- UI is rebuilt from principles, never traced from a screenshot.
- Check patents before making a mechanic the core selling point.
- Reviewer must sign off "no substantial similarity" before any release.
