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

## Lessons from the jazz-club fix pass
- Keep a list of lights (position, colour) and derive every cast shadow from it with a
  point-light projection; draw floor shadows before the objects that cast them.
- Sort everything that stands on the floor in the same area (stools, guests, chairs) by camera
  depth and draw far-to-near; separate helper functions break this order silently.
- Objects that stand on other objects must be placed relative to their support, so moving the
  support moves them too (candelabra on a piano, glasses on a rail).
- A dark shadow on a dark surface is invisible: an effect only reads when the surface it falls
  on is lit (footlights must light the curtain before shadows show on it).
- Hanging-lamp cords: fade them into the darkness above so they never slice through figures.
- Silhouettes of the same class need the same treatment (lit gradient + rim); one flat-black
  figure among lit ones reads as a mistake, and flat black figures merge with each other.
- Labels belong to the scene (plaques on the table rail) or to the UI layer, never floating
  over faces; check the UI layer (sidebar width, padding) for overlap with the artwork.
- Completeness check per figure: count arms and legs on every person. Visible limbs are drawn,
  hidden ones must be hidden by something in front (counter, table), never just missing. A bust
  icon used behind a counter floats; use a full standing figure and let the counter hide the legs.
- When the user's remark is ambiguous about *which* figures ("arms", "lower body"), confirm the
  target before changing; fixing the wrong group costs a round.

## Lessons from the final-looks rounds
- **Short cloths show what's underneath.** A tablecloth that stops above the floor exposes all four
  table legs, the chair legs and the sitter's shins and shoes. Check the space under every table.
- **Held objects: hand in front.** Draw the hand after the glass so it wraps the stem or glass; a
  hand drawn first shows as a ring or a blob through the glass.
- **Rim light belongs to one side.** Every rim stroke on a figure (head, body, arms) faces the same
  nearest light. Shared figure art must not bake in a rim on both sides; mirror the figure instead.
- **Reused art carries its parts along.** A figure reused in a new pose (seated, arms on a table)
  still has its own arms and held glass; strip them, or it grows a third arm.
- **Labels fit their surface.** Text on a crate, door or sign must stay inside that face at 4×.
- **No copy-paste tells.** The same label or number twice in one scene reads as duplication.
- **A gradient paints nothing on a perfectly vertical or horizontal `<line>`** (its bounding box has no width or height). Lamp cords vanished that way in every look and the lamps floated. Use a thin `<rect>`, and check that every hanging thing visibly hangs from something. The same thin box clips blur filters: layer a few translucent strokes instead.
- **Arms are jointed and tapered:** shoulder inside the torso, elbow, wrist, then cuff and a hand with fingers. Thumb on the body side when the palm is down. No outline ring around the shoulder.
- **Props follow curved edges:** compute the middle of the rail at that x instead of reusing the straight part's depth.
- **One outline is one path.** Two strokes that meet (shoulder curve + side line) will step apart by a pixel.
- **Repeated windows share one sky** through a clip path; vary the reflections per pane.
- **Rim light lies on the edge it lights:** reuse a piece of the outline path itself, never a separate arc beside the head.
- **Round things off-centre:** the visible half of a cylinder runs between its two silhouette edges *as seen from the camera*, not simply its front half. Otherwise hoops and planks stick out past the body.
- **Stock needs a visible shelf** with depth, brackets and contact shadows; walls built from bricks are cut exactly at the corner.
- **Someone behind a counter needs a gap to stand in.** If the counter runs up to the wall it slices through the body.
- **Boxes need every side the camera sees.** Left of centre you see a box's right side, right of centre its left side; front plus lid alone leaves the wall showing underneath.
- **Cut patterns, never clamp them.** Clamping plank corners to a wall squashes them into fans; clip the polygon.
- **An opening is a recess:** draw the inner side, back and floor, and put the fire in the middle of the depth.
- **Figures end in feet and hands.** Give everyone shoes; a hand holds what it carries (palm under a tray, fist round a stem); a hand in a pocket shows cuff, wrist and pocket edge.
- **Sitting lowers the shoulders.** A seated figure keeps its leg and torso lengths: drop the head and shoulders by the standing hip height minus the seat height.
- **Big props belong in the scene's own camera** (piano, register, shelves), built from world coordinates; flat side views look pasted on.
- **Everything on a stand has feet, everything mounted has a mount** (cymbals, drums, candles in cups, scroll joined to its neck).
- **Shadow and rim must agree:** if shadows fall to the right, the rim is on the left. Derive the shadow from the same drawing so it always matches the pose.
