# scene3d – one camera for SVG scenes

Small Python helpers that project world coordinates (metres; x right, y up, z away from the
viewer) to screen pixels, so floor, walls, tables, props and figures all share one camera.

- `cam.py`
  - `Cam(pitch_deg, dist, f, cx, cy, vshift=True)`: camera looking at the table centre.
    `vshift=True` keeps verticals vertical (shift lens). `cam.pt(x, y, z)` gives the screen
    point; `cam.scale(x, y, z)` gives pixels per metre at that point.
  - Floors: `planks`, `herringbone`, `checker`, `floor_rect`.
  - Walls: `wall_quad`, `side_quad`. Utilities: `poly`, `P`, `defs(rid)` (blur, grain, wood
    grain, glow and vignette filters), `lamp_pool`.
- `props3d.py`
  - `cylinder`, `pole`, `shadow` (contact shadow), `rrect` / `rrect_front_band` (rounded
    rectangle tables).
  - Props: `poker_table`, `bar_stool`, `cafe_table3d`, `bentwood_chair`, `pendant`.
  - Glassware: `glass_coupe`, `glass_martini`, `glass_highball`.

Typical scene order: background (walls, far props) → floor → contact shadows → seated figures
(billboards) → table → foreground figure → colour grade and vignette.
Write coordinates with one decimal (already done in `P`).
These files came from a specific game (Liars Game); constants such as `TA/TB/TY`
(table size) and `SEATS` are examples – change them per scene.
