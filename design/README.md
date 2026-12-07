# Kitguide design reference

One source of truth for how Kitguide looks and reads, shared by the App, Hub, Discord and the future addon.

| File | What it is |
| --- | --- |
| [tokens.json](tokens.json) | Colors, type, spacing, radii and the brand (name "Kitguide", mark "K", no tagline). **Edit this.** |
| [dist-tokens/](dist-tokens/) | Generated, committed outputs. Never edit by hand. |
| [COPY.md](COPY.md) | Voice, names, the shared "next step" line, error and empty-state wording. |
| [PATTERNS.md](PATTERNS.md) | UI patterns and the Nov 26 stack decisions. |
| [scripts/](scripts/) | `build-tokens`, `sync-design`, `check-consumer`. Python 3, standard library only. |

Generated outputs in `dist-tokens/`:

- `tokens.css`: CSS variables for the App and Hub. Color names match the App's existing variables (`--bg`, `--surface`, `--border`, `--text`, `--muted`, `--gold`), so it is a drop-in for `tokens.css`.
- `kitguide-colors.lua`: color constants for the future addon.
- `discord-embed-colors.json`: embed colors as integers.
- `MANIFEST.json`, `self-lock.json`: hashes used by the checks.

## Change a token

1. Edit `design/tokens.json`.
2. `python3 design/scripts/build-tokens`
3. Commit `tokens.json` and `dist-tokens/` together. CI runs `build-tokens --check` and fails if they disagree.
4. Merge, then bump the pin in each consumer (below).

## How a repo adopts it

Consumers never edit design files. They vendor a pinned copy and CI proves it has not drifted.

1. From a clean, committed front-door checkout:
   `python3 design/scripts/sync-design --to ../kitguide-app --css-dir tools/desktop/src`
   This writes `design/vendor/` (tokens and the checker), replaces `tools/desktop/src/tokens.css` with the generated file, and writes `design.lock.json` (front-door commit SHA and per-file sha256).
   Hub: `--to ../kitguide-hub --css-dir <hub css dir>`. Add `--lua`, `--discord` or `--json` for the other outputs.
2. Add the workflow `.github/workflows/design.yml` to the consumer:

   ```yaml
   name: design
   on: [pull_request]
   permissions:
     contents: read
   jobs:
     design:
       uses: runeops/kitguide/.github/workflows/design-check.yml@<front-door-sha>
       with:
         base-ref: ${{ github.event.pull_request.base.sha }}
         runs-on: windows-latest   # app only; default is ubuntu-latest
   ```

   Replace `<front-door-sha>` with a commit SHA of `runeops/kitguide`. The front door is private, so its Settings > Actions > General > Access must allow repositories in the organization to use its workflows. That is a one-time setting for Nathan.
3. Optional hardening: pass a read-only token for `runeops/kitguide` as the `front_door_token` secret. The check then also confirms the pinned hashes match the real front-door files at the locked SHA.
4. Run the same check locally: `python3 design/vendor/check-consumer --base origin/<trunk>`.

### What the check does

- **Pin:** fails if any vendored file differs from the hash in `design.lock.json`. (Line endings are normalised, so Windows checkouts pass.)
- **Raw hex:** fails on **new** raw hex colors (`#abc`, `#aabbcc`, `#aabbccdd`) in `.css` and `.svg` files since `base-ref`. "New" means more occurrences of a color in a file than the same file had at the merge-base (renames followed), so editing a line that already holds a color is fine and uncommenting one is not. Existing colors are reported as a baseline count and never fail. Fix a failure with `var(--token)`, or add the token here first. A deliberate exception takes a `kitguide-allow-hex` comment on the same line (a CSS or SVG comment; the text inside a string or attribute does not count; in SVG an attribute color is exempt when its opening tag starts on the marker's line). A changed `.svg` that is not well-formed XML fails the check (exit 2) instead of passing unscanned; the baseline count skips malformed SVGs. Selectors (`#id`), `url(...#frag)`, strings (`content: "Issue #1"`), SVG text, ids and labels are not colors.
- **Scope is deliberate:** stylesheets (`.css`) and SVG only. SCSS/LESS, `<style>` blocks in html/vue/svelte, inline `style=""` in markup and colors written in TS, JS or Lua code are out of scope; a regex cannot read them reliably (private `#fields`, Lua's `#t`, templates, interpolation), and review covers them. If the app adopts SCSS or a framework with embedded styles, extend the check with a real parser then. Files named `*.test.*` or `*.spec.*`, anything under a directory named `__tests__`, `__snapshots__`, `tests`, `test`, `node_modules`, `dist`, `build` or `target` (at any depth), and the vendored files are never scanned. `hexIgnore` in the lock excludes more paths (for example legacy folders); the check warns when it changes in a PR.
- **Base ref:** pass the PR base SHA. A branch name that is not in the clone, or any other unreachable ref, fails with exit 2; only push runs may skip the diff, and only when the base is the all-zero SHA of a new branch or a full SHA that vanished in a force-push (the workflow passes `--allow-missing-base` on push events only), and the all-zero SHA of a new branch push is skipped with a warning (also only with `--allow-missing-base`).
- **Checker pin:** the workflow first verifies the vendored `check-consumer` against its hash in the lock, so editing the checker alone fails. With the optional `front_door_token`, it runs the front door's own checker instead. The workflow's Python runs isolated (`-I`), and the checker finds `git` on absolute PATH entries only, never in the checkout.
- **Lock must be real:** a lock that does not pin a copy of `tokens.css` fails, entries must be plain relative paths, and sources must be known front-door outputs. The pinned ref must be a full 40-character SHA.
- **Limits:** this catches drift and mistakes, not a deliberate bypass. Someone who edits the vendored checker, the lock or the workflow can switch the check off (for example `hexIgnore: ["**"]`), and is stopped only by review, so protect `design.lock.json`, `design/vendor/` and `.github/workflows/` with CODEOWNERS or required review. The line reported for a duplicated color may be the neighbouring occurrence; the verdict is still right.

### Baseline for the App (trunk `build/windows-first`, Dec 2, 2026)

`tools/desktop/src/style.css` has 86 raw hex occurrences (74 distinct). A whole-repo scan with the current scope (`.css` and `.svg`) finds 295 in 4 files, mostly the legacy `tools/gui/` folder; add `"hexIgnore": ["tools/gui/**"]` to the app lock if that folder is not meant to follow the design system. These are reported by the check and never fail it. Moving them onto tokens is a separate, gradual cleanup.

### Updating a pin

Merge the front-door change, then in the consumer run `sync-design` again from the new front-door commit, with the same options as before, and open a normal PR. If the existing lock pins files the new run would drop, `sync-design` refuses and writes nothing; change the options or remove those entries by hand. The lock diff shows exactly which hashes moved.
