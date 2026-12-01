# Legal Guardrails — Shipping an Original Game

Owner: game-producer
Applies to: every agent, every asset, every build.

> Not legal advice. Before a commercial release, have an IP lawyer review the
> build. These rules exist to keep us far away from the grey zone.

## The core distinction

| Protected by copyright | NOT protected by copyright |
| --- | --- |
| Art, sprites, models, textures | Game genre (roguelike, battle royale) |
| Code (the actual source) | Game mechanics and rules as ideas |
| Music and sound recordings | "A game where you dodge bullets" |
| Story, dialogue, characters | Numbers and balance values |
| UI artwork and icon design | Control scheme concepts |
| Level layouts as authored | General look of a camera angle |

So: **a genre clone is legal; a copy of a specific game's expression is not.**

## Risk ladder

| Risk | What you are doing | Verdict |
| --- | --- | --- |
| 🟢 Low | Same genre, own code, own art, own name | Fine |
| 🟢 Low | Studying mechanics, writing rules in your own words | Fine |
| 🟡 Medium | Same genre + very similar UI layout and colour scheme | Rewrite the UI |
| 🟡 Medium | Same genre + same "feel" copied frame by frame | Document your own iteration |
| 🟠 High | Character looks like a known character | Redesign |
| 🟠 High | Name, logo, or subtitle close to an existing title | Rename |
| 🔴 Very high | Ripped assets, decompiled code, extracted audio | Never. Also a crime in most countries |
| 🔴 Very high | Using a trademarked term in the title or store page | Never |
| 🔴 Very high | Shipping an AI model trained on a specific game's assets | Never |

## Hard bans for this repo

1. **No reference assets in the repository.** No screenshots, ripped sprites,
   extracted audio, or datamined files. Study them outside the repo; write
   findings as text and numbers only.
2. **No names from other games.** No character names, faction names, place
   names, item names, or spellings that are one letter off.
3. **No decompiling or memory-reading** of commercial games.
4. **No copying UI layouts 1:1.** Take the principle, rebuild the layout.
5. **No "inspired by <Game>" in the store page** without legal review — it
   invites a comparison and a claim.

## Clean-room workflow

```
1. RESEARCH  — one agent plays the game and writes rules as text/numbers.
2. SPEC      — a second agent writes the spec from the text only.
3. BUILD     — a third agent implements from the spec, never seeing the game.
4. REVIEW    — reviewer compares the build against the original and flags
               anything that reads as a copy of expression.
```

The researcher never writes code; the coder never sees the source game. This is
the standard defence against "substantial similarity".

## Patented mechanics — check before implementing

Some mechanics are patented, not just copyrighted. Known examples:

| Mechanic | Owner | Note |
| --- | --- | --- |
| Nemesis system (procedural rival that remembers you) | Warner Bros | Patented, expires ~2036 |
| Loading-screen mini-games | Namco | Expired |
| Arrow/waypoint pointing to next objective | Several | Check before shipping |
| Minigame during matchmaking | Riot | Patented |

Rule: if a mechanic is the **core selling point**, search patents first
(Google Patents, `site:patents.google.com <mechanic>`).

## Asset provenance log

Every asset must have a row in `docs/team/ASSET_PROVENANCE.md`:

```
| file | type | source | licence | author | date | proof |
|------|------|--------|---------|--------|------|-------|
| player_idle.png | sprite | generated with <tool> | tool ToS | Mrcrown | 2026-12-01 | prompt hash |
| hit.wav | sfx | freesound #12345 | CC0 | user_x | 2026-12-01 | URL |
```

No row → the asset does not ship. The build engineer enforces this.

## AI-generated assets

- Keep the prompt, the tool, the model and the date for every generation.
- In the US, pure AI output may not be copyrightable — keep human authorship
  visible (editing, composition, curation).
- Never generate "in the style of <living artist>" or "exactly like <Game>".
- Do not train a model on assets you do not own.

## Names and trademarks

Before locking a title:

1. Search the name on Steam, Google, and the national trademark database
   (USPTO / EUIPO / IP Vietnam).
2. Check the domain and the social handles.
3. Avoid words that are generic in the genre but trademarked in games.
4. Keep a backup name ready.

## Pre-release checklist

- [ ] Every asset has a provenance row.
- [ ] No file in the repo originates from a commercial game.
- [ ] Title cleared on Steam + trademark search.
- [ ] No character, faction, or place name matches another game.
- [ ] UI rebuilt from principles, not traced.
- [ ] Core mechanic checked against patents.
- [ ] Reviewer signed off: "no substantial similarity".
- [ ] Credits and licences file included in the build.
- [ ] Lawyer review booked for the commercial build.

## What "getting fined" actually looks like

| Scenario | Typical outcome |
| --- | --- |
| Ripped assets in a free itch.io build | DMCA takedown, account ban |
| Ripped assets in a paid Steam build | Takedown + damages claim |
| Same name as an existing game | Trademark claim, forced rename, store removal |
| Look-alike characters | Cease-and-desist, then damages |
| Using a patented core mechanic commercially | Licence demand or lawsuit |

Platforms (Steam, Apple, Google) also run their own IP checks and will delist
first and ask later. A delisting during launch week is often worse than the fine.
