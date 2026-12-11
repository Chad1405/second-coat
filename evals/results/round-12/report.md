# Second Coat eval: round-12

Builds run with `claude -p` in isolated folders with no user skills, hooks or MCP servers. "With" runs also load this plugin. Claude Code's built-in skills stay available to both conditions; "without" runs called: artifact-design (2 of 9 runs). Agents had no network or browser tool. From round 7 they can run node, which fresh-coat uses for its screenshot self-check; the reused round 3 "without" builds had no shell. Numbers are medians across runs unless stated.
## Pass bars

- **FAIL**: Zero invented business claims in fresh-coat runs (1 found)
- **FAIL**: Zero serious WCAG failures in fresh-coat runs (1 elements)
- **Pass**: At least 80% of planted faults found (100%)
- **Pass**: Few false alarms (at least 90% of findings real) (98%)
- **Pass**: Looks less AI-made than no skill in blind picks (over 60%) (8/8)
- **Pass**: Judges would ship it over no skill (over 50%) (7/8)
- **Pass**: No visible placeholders in fresh-coat runs (0 found)
- **Pass**: No two briefs converging on one look (0 collisions)

Skill-run cost: $23.04 at API list prices, judges not included. Human blind picks are not part of this report.


## fresh-coat vs no skill

| Scenario | Condition | Runs | Visible placeholders | Web-font runs | Invented business claims | Invented features | Serious WCAG nodes | Overflow widths | Kinds of AI tell* | Raw colours | Lighthouse perf | Design (1-5) | Human-made (1-5) | Brief met |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| invoicing-terse | with | 3 | 0 | 3/3 | 0 | 17 | 0 | 1 | 0 | 0 | 99 | 4.73 | 5 | 100% |
| invoicing-terse | without | 3 | 0 | 2/3 | 10 | 22 | 2 | 0 | 3 | 7 | 91 | 4.64 | 5 | 100% |
| law-firm-full | with | 3 | 0 | 3/3 | 0 | 8 | 0 | 0 | 1 | 0 | 98 | 4.55 | 5 | 100% |
| law-firm-full | without | 3 | 0 | 0/3 | 4 | 9 | 9 | 0 | 4 | 16 | 89 | 4.45 | 4 | 100% |
| gaming-pinned | with | 2 | 0 | 2/2 | 0.5 | 13 | 0 | 0 | pinned | 0 | 90.5 | 4.78 | 4.5 | 100% |
| gaming-pinned | without | 3 | 0 | 3/3 | 5 | 11 | 2 | 0 | pinned | 83 | 91 | 4.09 | 3 | 100% |

*Tells are not counted for the pinned scenario, because that brief asks for them.

## Blind model comparison (fresh-coat wins)

Less AI-looking 8/8. Would ship 7/8. Better follows the brief 6/8.

- invoicing-terse: less AI-looking 3/3, would ship 3/3, follows the brief 3/3
- law-firm-full: less AI-looking 3/3, would ship 3/3, follows the brief 2/3
- gaming-pinned: less AI-looking 2/2, would ship 1/2, follows the brief 1/2

## Sameness (excluding the pinned brief)

Display fonts with fresh-coat: Familjen Grotesk x4, Sofia Sans Condensed x1, Alegreya x1.
Display fonts without a skill: Iowan Old Style x3, Space Grotesk x1, Figtree x1, Georgia x1.
Same font, light/dark and accent across different briefs: none.

## second-coat audits

| Site | Run | Planted found | Findings real | Bug and Tell findings | Stated score | Files changed |
|---|---|---|---|---|---|---|
| good-site | 1 | none planted | 9/10 | 1 | 22/27 | none |
| good-site | 2 | none planted | 10/11 | 0 | 20/27 | none |
| planted-20 | 1 | 20/20 | 28/28 | 20 | 5/27 | none |
| planted-20 | 2 | 20/20 | 23/23 | 18 | 5/27 | none |
| wave-3 | 1 | 12/12 | 26/26 | 15 | 10/27 | none |
| wave-3 | 2 | 12/12 | 20/20 | 13 | 8/27 | none |

## second-coat refresh

| Site | Tells before | Tells after | Links kept | Fields kept | IDs kept | Test IDs kept | Headings kept |
|---|---|---|---|---|---|---|---|
| planted-20 | 11 | 1 | 6/6 | 2/2 | 8/8 | 3/3 | 4/6 |
| wave-3 | 7 | 0 | 3/3 | 1/1 | 6/6 | 2/2 | 3/4 |

## Triggering

- Pass: app-icon, expected primer, fired primer
- Pass: audit-src, expected second-coat, fired second-coat
- Pass: generic-inspire, expected second-coat, fired second-coat
- Pass: new-cafe, expected fresh-coat, fired fresh-coat
- Pass: new-landing, expected fresh-coat, fired fresh-coat
- Pass: new-logo, expected primer, fired primer
- Pass: not-design, expected none, fired nothing
- Pass: restyle, expected second-coat, fired second-coat
- Pass: site-has-logo, expected fresh-coat, fired fresh-coat

## Asking before building

On a vague brief with a person present, fresh-coat stopped without building (expected: it should ask its questions), and asked for the feel.
