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
4. **Present** with the scores, what changed, and the honest remaining weaknesses. Ask what to
   change; repeat the loop on their notes until they say it is done.

`references/craft-notes.md` holds the concrete technique lessons (one camera, shift lens,
grounding, value hierarchy, atmospheric perspective, motivated light, materials, precision).
Read it before the first quality pass on any scene or illustration.

## 3. Improvement pass (when asked "find further improvements")

1. Run the rubric again with fresh eyes, plus a research check on how comparable work does it.
2. List candidate improvements grouped by category, each with a one-line why and rough effort.
3. **Ask which ones to apply** (multi-select, "tick every one you WANT"); do not apply
   unasked-for big changes.
4. Apply the chosen ones through the quality loop, re-score, present before/after.

## Bundled scripts

- `scripts/render_check.js` – render an HTML page and save full-frame or zoomed-crop PNGs
  (each with a fresh tag in the file name) for the inspect step.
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
