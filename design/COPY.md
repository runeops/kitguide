# Kitguide copy guide

Every surface (App, Today, Hub, Discord, addon) uses these words. If a string is not covered here, copy the closest example.

## Voice

- Calm, plain, second person. "You", not "the user".
- Say what will happen before it happens. Say what did happen after.
- Short sentences. Sentence case everywhere, including buttons and headings.
- No hype, no exclamation points, no emoji in the product, no "Oops".
- No tagline in the product (app header, splash, Hub, Discord). The header shows the name **Kitguide** and the mark **K**, nothing else. The one-line description at the top of the front-door README is not a tagline and is not repeated in the UI.
- Unknown is **Unknown**. Never show a missing value as 0, blank, or "N/A".

## Names

| Say | Not |
| --- | --- |
| Kitguide | Addonwell (old name; only in changelogs and migration notes), KG |
| Kitguide App, Kitguide Data, Kitguide Hub | "the desktop", "the backend" |
| Today (the screen), Coach (the idea) | "Dashboard", "Assistant" |
| core (a guild's required addon set), recipe (an exact addon set you can share) | "preset", "pack", "profile" |
| WoW Forever (short), World of Warcraft: Forever (first mention) | "Classic+", "WoW" alone |
| addon | "mod", "plugin" |
| `/kit` (Discord command) | any other command name |

Footer disclaimer wherever the product is introduced: "Kitguide is not affiliated with or endorsed by Blizzard Entertainment, Inc."

## The next-step line

One sentence per character, identical in Today and in Discord `/kit`. Build it from data; never hand-write variants.

```
Next: {Verb} {object}. {Why, from data}. ({Source}, {age})
```

- Verb is one of: Update, Review, Install, Match, Log in, Check. Object is concrete: "Plater and Details", not "some addons".
- Why is one clause tied to a real value. "Both are behind the Raid core."
- The source and age are always last, in parentheses: "(Your addons, 3 h old)". Ages: "just now", "12 min old", "3 h old", "2 days old".
- Maximum 140 characters before the parenthetical. If it does not fit, name the first item and add "and 3 more".
- Nothing to do: `You're set. Nothing needs doing. ({Source}, {age})`
- Not enough data: `Next: Check your data. {What is missing} is Unknown. ({Source}, {age})`

Example: `Next: Update Plater and Details. Both are behind the Raid core. (Your addons, 3 h old)`

## Errors

Banner, not toast. Three parts, in this order: what happened, what it affects, what to do.

> **Exception: guild sharing read error.** When Kitguide can't read the guild sharing status, the banner says what happened and what to do, and skips what it affects: "Couldn't read the guild sharing status. Try again later, or reopen Kitguide." The panel is a status line, so the missing part is obvious from the place it appears. Raw text stays behind Details. Other errors keep all three parts.

- "Couldn't reach GitHub. Updates for 3 addons weren't checked. Try again, or check your connection."
- Never blame the player. Never show raw exception text in the sentence; put codes and details behind a "Details" disclosure.
- Name the exact thing: addon name and version, character, file name.
- An error stays until it is fixed or dismissed. It is never auto-dismissed.
- Destructive buttons say the verb and the object: "Remove Details", not "OK".

## Empty states

Name what is missing, why, and offer one action. Never just "No data".

- "No addons found. Kitguide looks in your Interface\AddOns folder. Choose the folder."
- "No characters yet. Log in to WoW Forever once, then reopen Kitguide."
- "No core set for this guild. Ask an officer to publish one."
