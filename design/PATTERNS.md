# Kitguide UI patterns

Look: dark gold. All colors, type, spacing and radii come from `design/tokens.json` (generated to `design/dist-tokens/tokens.css`). No raw hex colors in product code. CI fails on new ones in `.css` and `.svg` files; everything else is covered by review (see [README](README.md)). Words come from [COPY.md](COPY.md).

Screenshots: none yet. Each pattern has a placeholder path under `design/patterns/img/`. Add the image when the pattern ships in the App, and link it here.

## Stack decisions (Nov 26, 2026)

| Topic | Decision |
| --- | --- |
| Styling | Keep our dark-gold CSS with the generated variables. **No Tailwind, no shadcn.** |
| Pattern reference | Beautiful UI (beautifului.dev) for ideas only. Restyle every borrowed pattern to our tokens. Do not copy its colors. |
| Headless primitives | Base UI **only when needed** (menus, popovers, dialogs). First test its portals inside WebView2 on the Windows build. |
| Toasts | Sonner **only for transient, successful** feedback ("Copied"). Errors stay as banners. |
| Tables and charts | TanStack Table and Recharts **only when needed** (large guild tables, trend charts). The plain grid table is the default. |
| Counters | NumberFlow **only for Coach counters**. |
| Skipped | Vaul, Magic UI, Aceternity, 21st.dev, RareUI/ShitUI, Radix Themes. Revisit only with a written reason. |

A shared `@kitguide/ui` package waits until a second consumer exists (KITGUIDE §4.1). D-029 rules out a Hub web page, dashboard or browser view; the Hub's only markup (the consent/privacy notice and the OAuth callback) uses the same tokens and fonts. Until a second consumer exists, patterns are documented here and implemented per repo.

## Approval card

Where the player confirms a change (update review, apply core, install recipe).

- Shows exactly what changes before anything moves: item, installed version, proposed version, publisher notes link.
- One primary action (gold gradient, `--gold-gradient`, text `--on-gold`), one secondary. The primary names the verb and count: "Update 3 addons".
- Danger actions use the danger colors and name the object.
- Results are reported per item, not as one summary.
- Never pre-checked for removal. Nothing happens without the click.
- Placeholder: `design/patterns/img/approval-card.png`

## Streaming AI brief

Optional release briefs. Everything works with AI off.

- Labeled "AI brief" with a visible off switch in settings; off by default until the player turns it on.
- Text streams into a fixed-height card with a Stop button. No layout shift as text arrives.
- Every claim links to its source (release notes, commit). Unsourced text is not shown.
- Failure is a banner (see Notices), and the plain publisher notes remain visible.
- Placeholder: `design/patterns/img/ai-brief.png`

## Guild table

Members, versions, drift against the core.

- Plain grid (`display:grid`) with a sticky header on `--surface-raised`, rows on `--surface`, row hover on `--surface-raised`, 1 px `--border` lines.
- Columns: name, what they have, drift from core, last seen. Unknown cells say "Unknown" in `--muted`, never 0.
- Drift is words plus an icon, never color alone. "Match core" is a row action; it never runs on its own.
- Move to TanStack Table only when a guild list needs sorting, filtering or virtualization.
- Placeholder: `design/patterns/img/guild-table.png`

## Empty states

- Dashed `--border` box, centered, serif `K` or glyph in `--gold-text`, heading, one sentence, one action. Wording rules in [COPY.md](COPY.md).
- Placeholder: `design/patterns/img/empty-state.png`

## Notices and toasts

| Kind | Use | Colors | Behavior |
| --- | --- | --- | --- |
| Notice banner | Needs attention, not broken | `--notice-bg`, `--notice-border` | Stays until dismissed or resolved |
| Error banner | Something failed | `--error-bg`, `--error-border`, `--error-text` | Stays until fixed or dismissed. Never auto-dismisses |
| Success banner | A result worth keeping visible | `--success-bg`, `--success-border` | Stays until dismissed |
| Toast (Sonner) | Transient success only | Same as success banner | Auto-dismisses after about 4 s. Never carries an error or an action that matters |

- Banners sit above the content they affect, 4 px radius (`--radius-md`), text 13 px (`--text-md`).
- Every banner has text that works without color, and is reachable by keyboard and announced to screen readers.
- Placeholder: `design/patterns/img/notices.png`

## Brand header

Name "Kitguide" in the serif face, mark "K" in the bordered box. No tagline, no subtitle.
