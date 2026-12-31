---
name: visual-design-rounds
description: Run an options-first, user-decides visual design process and then polish the chosen direction to a professional finish with a self-scoring rubric. Use this whenever the user wants to redesign or design a UI, screen set, theme, game scene, background, illustration, icon set or any visual artwork and wants to choose between options ("give me options", "let me pick", "make it look professional", "keep improving until I say it's done", "score your own work", "improve the art"), or asks to iterate on a design canvas / artifact. Also use it for follow-up "find further improvements" passes on an existing design.
---

# Visual design rounds

A way of working that the user shapes every decision of, while you carry the craft.
Two halves:

1. **Explore and decide** – the user chooses between real, drawn options, round by round.
2. **Converge and finish** – once a direction is chosen, you pick a scoring rubric that fits
   the kind of art, and iterate render → inspect → score → fix until every category is
   good enough, then show it. Repeat until the user says it is done.

Why this shape: people judge visuals far better by looking than by reading descriptions, and
they trust a result they steered. But they should not have to point out every crooked line –
finishing quality is your job, and a rubric keeps you honest about it.

## 0. Before drawing anything

- **Inventory first.** List every screen / state / artboard the design must cover (e.g. desktop
  *and* phone, empty/loading/error states, every dialog). Show the list and get it confirmed.
  Missing screens discovered late are the most expensive mistake.
- **Questions first, then draw.** Ask the preference questions that change what you draw
  (theme, mood, density, platform, constraints). Keep each question self-contained.
- **Keep a decision log** visible next to the work (a sticky note on the canvas, or a section
  in the doc). Every user pick goes in it the moment it is made. Re-read it before each round.
- If the project has a spec-first rule (e.g. `docs/SPEC.md`), designs that change behaviour
  must be reflected in the spec when they are implemented – note those items in the log.

## 1. Explore and decide (repeat per decision)

1. **Draw 3–4 genuinely different options**, side by side, in context (full screen with real
   content, not isolated swatches). Different ideas, not tints of one idea. Label each
   (A/B/C…) with a one-line rationale and put your recommendation first.
2. **Research when it matters.** If the user asks "how do others do this", or you are unsure,
   look it up (games, apps, art-direction principles) and cite sources. Bring ideas back as
   options, not as conclusions.
3. **Ask with clear wording.** Use the question tool with previews where possible.
   - Multi-select must say which way to tick: *"Tick every one you WANT"* (or *"Tick only the
     ones to REMOVE; ticking nothing keeps all"*). Never make the user guess the polarity.
   - Put the recommended option first and mark it "(Recommended)".
   - Expect combinations ("A, but with B's seating") – the next round should test that merge.
   - If an answer is ambiguous (e.g. only "Other" ticked with no text), ask once, plainly.
4. **Record the pick** in the decision log, then move to the next decision. Go one item at a
   time; do not rush ahead to later items while one is open.

Read `references/process-notes.md` for how real art teams structure this funnel
(thumbnails → value → colour → final) and how to adapt it.

## Plan before you change anything

Every change pass – a new round, a fix list, an improvement pass – starts with a written plan,
shown to the user, and only then is executed. Ad-hoc edits are where regressions come from:
when the piano moved, the candelabra that stood on it was left floating, because nobody had
written down that it depended on the piano.

The plan is a short table, one row per change:

| # | Change | What it touches / depends on | How it will be verified |

- "Touches" lists every object, layer or UI element that relies on the thing being changed
  (things standing on it, its shadow, its draw order, labels placed relative to it).
- "Verified" names the concrete check (which crop, what must be true).
- Compute positions first when geometry is involved (project the numbers, find the gaps)
  instead of guessing and re-rendering.
- After executing, walk the plan row by row and tick each check; anything that fails goes
  back into the plan, not into a quick patch.
- Put each new round next to the previous one ("what was" / "fixes") instead of overwriting
  it, so the user can compare and nothing approved is silently lost.

## 2. Converge and finish (the quality loop)

When a direction is chosen and the user wants it finished:

1. **Pick a rubric that fits the art type** from `references/rubrics.md` (scene/background
   illustration, UI screen, icon/character, motion). Tell the user which one you use and why,
   in two lines. Adapt categories if the art type needs it, but keep 8–10 categories, scored
   1–5 with the anchors given.
2. **Set the bar:** every category ≥ 4 before showing the user; anything ≤ 3 is fixed first.
3. **Loop:**
   - Render the real thing (see `scripts/`), look at the full frame *and* zoomed crops of
     every prop/area – most defects only show at 2× (jagged edges, floating objects,
     off-centre parts, stretched figures).
   - Score each category with one line of evidence ("stools float: seat ellipse not over
     pole"). Be strict – score what is on screen, not what you intended.
   - Fix the lowest categories first; geometry and grounding before polish, value/focal
     point before detail, detail last.
   - Re-render and re-score. Keep a short changelog of what changed per pass.
4. **Pass the done gate** (below) before presenting anything as finished.
5. **Present** with the scores, what changed, and the honest remaining weaknesses. Ask what to
   change; repeat the loop on their notes until they say it is done.

### Scene inventory (before every check)

Before looking for problems, write down what is (or should be) in the picture. Build it fresh
for each final picture from its own context – a jazz club, a train, a UI screen each have
different contents – rather than reusing a fixed checklist:

1. **List every visible thing, grouped into classes**: people (split by role: players, staff,
   performers, guests), furniture, props, drinks, lights, labels/UI, architecture.
   Also list what *should* be there for the setting and is missing (a bar needs a
   bartender, stools need floors under them, a light needs a source).
2. **Write the required attributes per class**, derived from the scene's own rules: the style
   decisions in the decision log, the light list, the camera, how members of that class are
   built (e.g. people: head size, neck, shoulders, arms/hands, legs or what hides them, contact
   shadow, rim light from the nearest light, fill style).
3. **Locate every member** (a box per item) and save it as an inventory file
   (`references/example-inventory-jazz.json` shows the format).
4. **Render a contact sheet per class** with `scripts/contact_sheet.js` – all members side by
   side, the required attributes printed on top.
5. **Check each member against each attribute**, then **compare members across the class**
   (same build, same size at the same distance, same lighting treatment). Every miss is a
   finding.
6. Keep the inventory with the scene and update it whenever things are added, moved or
   removed, so the next check starts from it.

### The done gate (never skip)

Self-review fails when you look at the whole frame, check only what you just changed, and score
what you intended rather than what is on screen. The gate prevents that:

1. **Zone sweep.** Split the frame into a fixed grid (about 3×3) and render every zone at 2×.
   Look at every zone, not only the ones you edited.
2. **Write the findings list first**, then score. For each object/area ask:
   - *Support*: does it rest on something (floor, table, stand)? Did what it rests on move?
   - *Draw order*: is everything nearer to the camera drawn in front of what is behind it?
   - *Light & shadow*: does every shadow point away from a light that exists? Is every claimed
     effect (shadow, glow, reflection) actually visible at 2×?
   - *Style consistency*: do all members of a class (people, props, lights) get the same
     treatment (lighting, rim, detail level)? No leftovers from an older style.
   - *Part-by-part comparison*: for every class with several members (people, chairs, glasses),
     make a small table – one row per member, one column per part (for people: head size, neck,
     shoulders, arms, hands, legs/feet, rim light) – and fill it in from the zoomed crops.
     Counting limbs is not enough: a head without a neck, or one head 30 % larger than the
     rest, only shows up when members are compared side by side.
   - *Scaled groups*: when part of a drawing is rescaled, every detail that belongs to it
     (collar, buttons, hands) must move with it.
   - *Readability*: do dark silhouettes merge? Do labels collide with art or each other?
   - *Layout*: does any UI (sidebar, header, labels) overlap or crop the artwork?
   - *Scale & camera*: is every element placed by the same camera, at a believable size?
   - *Regression*: compare with the previous round – did anything that was fine get worse?
3. **Grayscale check**: the focal area must win in values.
4. **Score with the cap rule**: a category with an open finding scores at most 3. Only when the
   findings list is empty (or the user accepted the leftovers) is the work "done".
5. Tell the user what you checked, not just the result.

`references/craft-notes.md` holds the concrete technique lessons (one camera, shift lens,
grounding, value hierarchy, atmospheric perspective, motivated light, materials, precision).
Read it before the first quality pass on any scene or illustration.

## 3. Improvement pass (when asked "find further improvements")

1. Run the done gate and the rubric again with fresh eyes, plus a research check on how
   comparable work does it. If the user asks you to find mistakes, report the findings list
   first and fix nothing until they confirm.
2. List candidate improvements grouped by category, each with a one-line why and rough effort.
3. **Ask which ones to apply** (multi-select, "tick every one you WANT"); do not apply
   unasked-for big changes.
4. Apply the chosen ones through the quality loop, re-score, present before/after.

## Bundled scripts

- `scripts/render_check.js` – render an HTML page and save full-frame or zoomed-crop PNGs
  (each with a fresh tag in the file name) for the inspect step.
- `scripts/contact_sheet.js` – one labelled sheet per class from a scene inventory, for
  checking and comparing every member side by side.
- `scripts/dc_to_html.py` – turn a static design-canvas board into a plain page for rendering.
- `scripts/scene3d/` – one-camera projection helpers and true-3D props for SVG scenes;
  see its README.

## Practical rules that saved time before

- Render and look before claiming something is fixed. When an image viewer caches by path,
  write each new screenshot to a new filename.
- Generate complex art with a small script (projection maths, repeated props) instead of
  hand-typing coordinates; keep reusable pieces in one library so every scene shares them.
- Publish to the shared canvas only after the local check passes; keep the canvas layout
  (rows per topic, decision sticky) tidy so the user can find each round.
- Write to the user in short plain sentences: what changed, scores, what you need from them.
