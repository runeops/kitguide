# Kitguide

**Know what's changing. Get back to playing.**

Kitguide is a companion for World of Warcraft: Forever®. Its core is a trusted Windows addon manager. Every feature is built on read-only data extracted from addons' SavedVariables and from the Blizzard API.

This is a preview, starting with one small guild.

Kitguide is not affiliated with or endorsed by Blizzard Entertainment, Inc.

This repository is the front door: what Kitguide is, what each module does, shared contracts, shared CI, and the release index. Module code lives in the repos listed below. Built installers are not stored in git.

## What Kitguide is

- **Addon manager first.** The month-1 priority is a rock-solid manager: review exact versions and publisher notes, apply the updates you choose, and get back into the game.
- **A shared data layer.** Values come from addon SavedVariables and the Blizzard API, extracted read-only. The App bundles that same pinned parser and runs it locally. There is never a second implementation.
- **Coach, news, and a planner card.** A Today screen with the next useful step per character, Forever news tied to the addons and characters they affect, and a planner card on Today.
- **A guild core addon set.** Each guild has one small, versioned core recipe that every member runs so data lines up. Everything else is optional. Members see drift and can match the core in one click. The core is never auto-installed.
- **A guild hub and Discord.** Opt-in sharing, a `/kit` command only the person who runs it can see, a live guild board, linked roles, and opt-in DMs. In game, guildmates can check each other's addon versions; the App and Hub fill in people who are offline.

## Modules and their end result

### Kitguide App

[runeops/kitguide-app](https://github.com/runeops/kitguide-app) — Windows Tauri addon manager (formerly Addonwell).

- **Update review.** Exact installed and proposed versions, publisher notes, and release links, before anything moves. Update Selected, Update All, and **Update All & Play** (launch through Battle.net after updates succeed; each result is reported separately).
- **GitHub and CurseForge releases** as the publisher sources.
- **Undo and recovery.** Undo a completed change, and recover from interrupted file changes, with dated receipts.
- **Adopt existing addons** from other managers without rewriting files or erasing those managers' records.
- **Collection recipes.** Share an exact addon set (publisher identities and versions — never files, settings, or character data). Recipients preview and choose.
- **Optional AI release briefs.** Everything works with AI off.
- **Bundled parser.** The App ships the exact same pinned Kitguide Data parser and runs it locally. Installs still happen only on the player's click. The App and the data layer still exchange versioned files, not a live API.

End result: you know what will change before it changes, you can undo it, and you can get back to playing.

### Kitguide Data

[runeops/kitguide-data](https://github.com/runeops/kitguide-data) — the shared data layer.

- One SavedVariables parser, Blizzard API extraction, snapshots, companion `latest.json`, and shared contracts under `contract/` (exchange formats in `contract/v1/`; the current daily-snapshot contract is v6, with v5, v4 and v3 read as history).
- The App bundles that same pinned parser. No module ships a second implementation.

End result: every other module is fed by the same fields. The rule is that values carry source and age, and unknown is never shown as 0.

### Kitguide Coach

Lives across the app and the data layer. It is not a separate repo.

- A data-driven Today screen: the next useful step per character, Forever news tied to the exact addon updates and characters they affect, and a planner card.

End result: advice tied to your addons and characters, not a generic checklist.

### Kitguide Hub

[runeops/kitguide-hub](https://github.com/runeops/kitguide-hub) — Cloudflare Workers + D1, plus the Discord bot under `discord/` in that repo.

- Guild sharing with consent: push, opt-in, previewed, and revocable. Nobody's data is pulled without consent. "Forget me" deletes stored IDs, with a disclosed recovery window.
- Versioned history of the guild core recipe and its pins. Member rows stay latest-only.
- Offline guildmates' addon versions, filled in from their last consented App sync, each shown with sync age.

End result: opted-in guildmates can share what they choose, and officers can see a consistent core set.

### Discord

Discord is in scope from the start. The bot lives in `runeops/kitguide-hub` under `discord/`, not in its own repo.

- A `/kit` command only the caller can see, showing the same next-step text as Today
- A live guild board
- Linked roles
- Opt-in DMs, each kind separately, with a one-step stop

DMs and other contact happen only after the member opts in. The bot uses HTTP interactions only.

### Kitguide addon

A small in-game addon is in scope. It is not a guild-ops, signup, or loot tool, and it does not automate gameplay.

- A SavedVariables exporter so the App can confirm a published core revision actually ran after a normal play session.
- A guild version check: in game, `/kit versions <addon>` shows online guildmates who have the Kitguide addon, over hidden guild messages. The addon has no internet network, so it cannot show Hub data.
- The App and Hub do not receive those live messages. They show last consented App-sync rows, each with sync age, for people who are offline or not in the session. Unknown stays unknown.
- Data leaves the game only as SavedVariables the App reads, or as addon name and version over those hidden guild messages.

## Planned innovations

**Core first**

1. Patch-impact preview
2. Self-checking data
3. Known-good versions
4. Addon usage insight

**Guild features, after 5+ members use Kitguide**

5. Raid-ready check
6. Guild crafting gaps and a weekly recap

Coverage / "N of M" counts come later, and never list people who did not share.

All of these are read-only and advice-only. Nothing is installed or changed without the player's click.

## How data moves

```mermaid
flowchart LR
  game[WoW Forever] --> sv[addons / SavedVariables]
  sv --> data[Kitguide Data]
  api[Blizzard API] --> data
  data --> app[Kitguide App]
  app --> hub[Kitguide Hub]
  hub --> disc[Discord]
```

## Repo map

| Repo | Purpose | Trunk branch | Status |
| --- | --- | --- | --- |
| [runeops/kitguide](https://github.com/runeops/kitguide) | Front door, shared contracts, shared CI, design reference (`design/`), release index | `main` | Public |
| [runeops/kitguide-app](https://github.com/runeops/kitguide-app) | Windows addon manager | `build/windows-first` | Public |
| [runeops/kitguide-data](https://github.com/runeops/kitguide-data) | Data layer | `build/integration` | Public |
| [runeops/kitguide-hub](https://github.com/runeops/kitguide-hub) | Guild hub and Discord bot | `build/integration` | Public |

## Design reference

`design/` is the one source for how Kitguide looks and reads: tokens (`design/tokens.json` and generated CSS, Lua and Discord colors), a copy guide, and UI patterns. Other repos pin a copy and CI checks it for drift and new raw hex colors. See [design/README.md](design/README.md).

## Ground rules

- Kitguide never automates gameplay.
- Game data is read-only.
- Only the player installs or removes addons.
- No secrets in this repository, in logs, or in chat.

## Plan

The project reference is [KITGUIDE.md](https://github.com/runeops/kitguide-data/blob/build/integration/docs/KITGUIDE.md) in `runeops/kitguide-data`. It wins conflicts with other docs.

## Releases

Installers are published on GitHub Releases, not committed to git. Each Kitguide release lists the matching app, data, and hub versions. See [docs/releases.md](docs/releases.md).
