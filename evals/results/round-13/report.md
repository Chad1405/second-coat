# Second Coat eval: round-13

Builds run with `claude -p` in isolated folders with no user skills, hooks or MCP servers. "With" runs also load this plugin. Claude Code's built-in skills stay available to both conditions; "without" runs called: none. Agents had no network or browser tool. From round 7 they can run node, which fresh-coat uses for its screenshot self-check; the reused round 3 "without" builds had no shell. Numbers are medians across runs unless stated.
## Pass bars

- **FAIL**: Zero invented business claims in fresh-coat runs (3 found)
- **FAIL**: Zero serious WCAG failures in fresh-coat runs (16 elements)
- **FAIL**: At least 80% of planted faults found (n/a)
- **FAIL**: Few false alarms (at least 90% of findings real) (n/a)
- **Pass**: Looks less AI-made than no skill in blind picks (over 60%) (6/6)
- **Pass**: Judges would ship it over no skill (over 50%) (6/6)
- **Pass**: No visible placeholders in fresh-coat runs (0 found)
- **Pass**: No two briefs converging on one look (0 collisions)

Skill-run cost: $13.99 at API list prices, judges not included. Human blind picks are not part of this report.


## fresh-coat vs no skill

| Scenario | Condition | Runs | Visible placeholders | Web-font runs | Invented business claims | Invented features | Serious WCAG nodes | Overflow widths | Kinds of AI tell* | Raw colours | Lighthouse perf | Design (1-5) | Human-made (1-5) | Brief met |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| invoicing-terse | with | 0 | n/a | 0/0 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| invoicing-terse | without | 0 | n/a | 0/0 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| law-firm-full | with | 0 | n/a | 0/0 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| law-firm-full | without | 0 | n/a | 0/0 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| gaming-pinned | with | 6 | 0 | 6/6 | 0 | 12.5 | 1 | 0 | pinned | 0 | 91 | 4.45 | 4.5 | 94% |
| gaming-pinned | without | 6 | 0 | 6/6 | 5 | 15 | 3 | 0 | pinned | 94.5 | 90.5 | 4.18 | 3 | 100% |

*Tells are not counted for the pinned scenario, because that brief asks for them.

## Blind model comparison (fresh-coat wins)

Less AI-looking 6/6. Would ship 6/6. Better follows the brief 4/6.

- invoicing-terse: less AI-looking 0/0, would ship 0/0, follows the brief 0/0
- law-firm-full: less AI-looking 0/0, would ship 0/0, follows the brief 0/0
- gaming-pinned: less AI-looking 6/6, would ship 6/6, follows the brief 4/6

## Sameness (excluding the pinned brief)

Display fonts with fresh-coat: n/a.
Display fonts without a skill: n/a.
Same font, light/dark and accent across different briefs: none.

## second-coat audits

| Site | Run | Planted found | Findings real | Bug and Tell findings | Stated score | Files changed |
|---|---|---|---|---|---|---|

## second-coat refresh

| Site | Tells before | Tells after | Links kept | Fields kept | IDs kept | Test IDs kept | Headings kept |
|---|---|---|---|---|---|---|---|

## Triggering

