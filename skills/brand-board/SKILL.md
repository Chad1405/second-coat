---
name: brand-board
description: Design a whole brand at once and show it as one board - custom-lettered logo, logo versions, mascot or marks, palette, type, pattern, product mockups and real screens - then lock the chosen board into DESIGN.md and brand/ so nothing made later drifts. Use when someone wants a brand board, mood board, brand kit, brand identity or visual identity, says a product needs a full brand, or starts a new product with no look yet. For only a logo or favicon use primer; for the website use fresh-coat.
argument-hint: "<the product name, what it does and who for>"
---

# Brand Board

A brand made in pieces drifts: a palette picked on Monday, a logo on Tuesday, a site that quietly invents a third thing. This skill designs all of it together, shows it on one board so it's judged as a whole, then writes the choice down where every later step reads it.

A mood board collects other people's pictures to find a feeling. A brand board shows the finished identity in use. The mood board is step 1 here; the brand board is what the user chooses from.

Shared references live in `../../references/`: `logo.md`, `color.md`, `typography.md` and `ai-tells.md`. The tools are beside this file.

## The floor

1. **One idea per board, and everything carries it.** Say it in a sentence before drawing: "you fall asleep in one country and wake up in another". The lettering, the character, the mockups and the words all come from it. Three palettes on one idea is one board.
2. **One source.** Colours and fonts live in `tokens.json`, drawings in their own SVG files. The board only points at them. A swatch is never labelled by hand: that's how a published board ends up with a red circle called "Vanilla".
3. **Never invent facts.** No made-up addresses, opening hours, prices, reviews, awards or story. Slogans are yours to draft, and the handoff says they're drafts.
4. **Show it where it will live.** An app gets its real screens, an app icon and a social post. A bakery gets bags and cups. Nothing on the board that the business wouldn't make.
5. **Say what's missing.** No generated or stock photos passed off as the product's. If the brand needs photography, leave it off the board and say so.

## Flow

### 1. Ask
Look first for what exists: `BRIEF.md`, `DESIGN.md`, `brand/`, the running product. Anything they own is kept, or kept on one board while the others explore.

In one message, ask only what isn't answered:
1. **Who it's for**, and what they'd be doing when they meet it.
2. **The feel**, two or three words with an edge ("clean and modern" doesn't count).
3. **Brands they admire**, from any trade. Look at each and note what they share: that's what to keep, and what the category all does is what to avoid.
4. **A character, or no character?** "Show me both" is a good answer.
5. **Where it will live:** screens, packaging, clothing, print.

Infer only when they say **go ahead**, and say what you inferred.

### 2. Three ideas
Write six to eight ideas from the subject's own material: what the name says, the thing in the customer's hand, the moment it works, a habit or object of the trade. Discard any that a competitor could use. Keep the three that differ most in **idea, lettering and colour**, not three moods of one. When they already own colours or fonts, one board keeps them.

For each, fix before drawing: the one-sentence idea; a palette of four to six colours, each with a job (`color.md`); a display and a body face (`typography.md`); character or symbol; two or three objects to put it on.

### 3. Draw
Work in `brand/variations/a`, `b` and `c`.

**Lettering.** It leads the board, so it can't be a typed font. `lettering.py` starts from a real font's outlines and reshapes them:

```bash
uv run --with fonttools --with shapely python <this skill>/lettering.py stack <font.ttf> "night ferry" wordmark.svg --fill "#F3F1E7" --edge "#0A2233"
```

`slope`, `stack` and `round` are starting points. When the idea wants its own shape, import the file and write that warp. Fonts come from `github.com/google/fonts` (under `ofl/<family>/`), whose licence allows this. Look at every letter: fix one that covers its neighbour, pinches to a sliver or closes up.

**Character or symbol.** Write a small script that draws it from parts (body, limb, hand, face) and assembles poses, so pose five has the same hands as pose one. Decide the outline (one weight, or none), the eyes and how limbs bend, once. Give it four poses that tell the product's story, plus a one-colour version and a face or mark that works small. No character: a symbol, and a set of six to eight icons at one line weight.

**Then** the logo (lettering and character as one shape: overlapping, sitting on, leaning out, never side by side with a gap), a light and a dark version, one flat colour, and a repeat pattern.

Screenshot the drawings together with `../fresh-coat/shot.mjs` and fix them before going on: clipped hands, props over faces, a character that reads as the wrong thing, a symbol that looks like an eye or a target.

### 4. Put it on things
- **Objects:** `mockups.py` puts the real artwork on a bag, tins, enamelware or business cards with Blender, so the logo stays exact. Turn the artwork into a see-through PNG with `node <this skill>/board.mjs png logo.svg 1400x620 logo.png`, test small, then render. Usage is at the top of the file. For another object, add it there with `lathe`, `plane` and `mesh`. Look at every render: things that float, poke through or run off the edge are the usual faults. Without Blender, draw flat items (posters, stickers, tags) instead and say so.
- **Screens:** the real product where one exists. Override its colour and font variables with this board's, and screenshot it. Where none exists, one honest mock screen of the core moment.
- **Posters and posts:** two or three, each with a line only this product could say.

### 5. Lay out the board
For each folder write `tokens.json`:

```json
{ "name": "Night Ferry", "fonts": "family=Bagel+Fat+One&family=Rethink+Sans:wght@400..800",
  "display": "'Bagel Fat One', sans-serif", "body": "'Rethink Sans', sans-serif",
  "colors": [{ "token": "sea", "name": "Sea", "hex": "#0B4F6C", "job": "Ground, big shapes", "share": 2 }] }
```

and `layout.html`, rows of tiles 1200 wide in all:

```html
<div class="row" style="height:590px"><div class="t c" style="flex:1;background:var(--sea)"><img src="@logo.svg" alt="..." style="width:540px"></div></div>
<div class="row" style="height:240px">@bars</div>
```

`@file` is a picture in the folder; `@bars` or `@dots` draws the palette. Ready classes: `t` tile, `c` centred, `l` corner label, `d` display face, `s` small text, `idea`, `cover`, `poses` (with `figure` and `figcaption`), `phone`, `icon`, `sticker`.

Every board shows: the logo large with its idea in one line, logo versions, palette with jobs, both typefaces saying something real, the character's poses or the icon set, pattern, mockup, screens or posters, and the app icon at two sizes if there's an app. Give each board its own arrangement. Big flat areas and few words: too much on a board and nobody can judge it.

```bash
node <this skill>/board.mjs build brand/variations/a
```

It refuses a colour typed by hand. Then `node <this skill>/../fresh-coat/shot.mjs brand/variations/a/board.html shots-a 1200` and look:
- Cover the name. Is it still this product's?
- Does any character or logo vanish on its background?
- Is anything clipped, overlapping, or wrapping badly?
- Do the three boards look like three companies?
- Walk `ai-tells.md`.

Fix the three worst problems on each, look once more, and stop.

### 6. Choose
Show all three side by side, never one at a time. Where a Design canvas is available, upload each board's pictures, write their addresses to a `urls.json`, and make the artboards with `node <this skill>/board.mjs canvas <folder> urls.json <Name>.dc.html`. Say which you'd pick and why, then ask for one, or a mix ("B's character in A's colours"). For a mix, rebuild that board whole and show it before locking it: parts that work apart can clash together.

### 7. Lock it
The board is a picture. What stops drift is what later work reads:

1. **`brand/`:** the chosen files under primer's names, so every other tool finds them: `logo.svg`, `logo-light.svg`, `wordmark.svg`, `mark.svg`, `mark-mono.svg` and `favicon.svg`, plus the poses, icons and pattern. The favicon is redrawn for 16px, not shrunk. Export with `../primer/export.mjs`, and check at 16px on a light and a dark tab.
2. **`DESIGN.md`:** a `Chosen:` line (date, who, which board), the look lines (Feel, References, Colour, Type, Layout, Surface, Icons, Imagery, Illustration, Motion, Signature, Voice), a **Brand** section (each file and its use, clear space, minimum size, never), then `Tokens:` with one `:root` block in a css code block, using the names in `../../references/tokens.md`. If a file is already there, keep its Rules.
3. **Contrast:** work out every text and background pair. Bright brand colours often fail as button or small-text colours: add a deeper one for those and write the rule down. If the brand colour is red or green, move error or success to a hue nobody will confuse with it.
4. **`Chosen:` is not an approval.** Leave any `Approved:` line empty for the people who sign off.

Keep the other two folders until the user says to delete them.

### 8. Hand back
- The idea in one line, and the files in `brand/`
- **Drafts:** the slogans and anything inferred, motion included if nobody was asked
- **Missing:** photography, or an object that couldn't be made
- **Yours to do:** check the name and mark for trademark conflicts before launch. This skill can't
- What reads it next: fresh-coat for the site, and every later page, deck or video, from `DESIGN.md`
