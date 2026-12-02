# Craft notes (lessons that moved scores from 3 to 4+)

## Camera and perspective
- **One camera for everything.** Floor, walls, table, props and figures must be projected from
  the same eye point; a flat UI oval on a perspective floor is the classic "something is off".
  Horizon = eye height; figures share it.
- **Shift lens for readability.** A pitched-down camera makes verticals lean outward at the edges
  (three-point perspective); props then look like they fall over. Keep the sensor vertical and
  shift the image instead: same viewpoint, vertical lines stay vertical (`Cam(..., vshift=True)`).
- **Longer lens, further away** reduces edge distortion (round tables turning into tilted
  ellipses). Re-frame afterwards so tall background elements still fit.
- **Hide what is hard to draw well.** Seat opponents behind the table so it covers their lower
  bodies; make the table long enough that all of them are hidden the same amount.

## Grounding
- Contact shadows (dark, tight, slightly blurred) where objects meet the floor, plus a softer
  wider shadow. Chairs and stools need visible legs/bases that reach the floor. Pedestals under
  tables. Never let a figure end in mid-air.

## Value, focus, atmosphere
- Push the background down in value and saturation; give the focal area (the table) the most
  contrast, warmth and detail. Squint and check grayscale.
- Avoid the focal colour in the background (a red curtain fights a red felt) – shift it cooler/darker.
- Atmospheric perspective: haze gradient over far layers, softer edges, cooler shadows
  (blue-violet), warm lights.
- Optional depth of field: blur the far layer slightly; ask the user, some prefer sharp detail.

## Lighting
- Every lit surface needs a motivated source the viewer can see or infer (pendant lamps over
  the table, stage spots, candles, back-bar glow). Add the source if the light has none.
- Light pools on the floor/table, beams with soft gradients, rim light on silhouettes on the
  side facing the light. Glows: radial gradients, never flat translucent discs.

## Materials and props
- Wood: base colour + fractal-noise grain + a soft highlight line. Brass: thin bright edges.
  Leather: vertical gradient + stitched dashed line. Glass: transparent body, bright rim
  highlight, liquid with a lighter meniscus, garnish. Marble: low-opacity turbulence veins.
- Props should be "full": drinks with liquid, trays with several glasses, bottles with labels and
  highlights, chairs with seats, legs and backs.
- Build props in true 3D (cylinders, poles, rounded rectangles projected through the camera)
  rather than flat billboards when they sit on the floor; billboards are fine for people and
  far-away items.

## Precision and pitfalls
- Write coordinates with one decimal; rounding small shapes to whole pixels makes ellipses
  lumpy when zoomed.
- Order points along an arc explicitly (angle π→2π for the front half); sorting by index
  produces jagged bands.
- Non-uniform scaling (preserveAspectRatio="none") stretches figures; keep artwork boxes square
  to their viewBox.
- On the design canvas (.dc.html): never put sc-if/sc-for inside `<svg>`; wrap whole svgs.
