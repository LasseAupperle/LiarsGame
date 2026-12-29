# Table scenes (backgrounds)

Python generators for the illustrated table backgrounds on the design canvas
(artifact "Liars Game — UI directions", row H · 9).

- `lib/cam.py` – one camera for everything (shift lens), floors, walls, projection helpers.
- `lib/props3d.py` – true-3D props: poker table, stools, café table, bentwood chairs, pendant
  lamps, glassware.
- `lib/scene.py` – everything shared by every background: seated opponents, your seat, chip
  stacks, rail drinks, plaques, light/shadow helpers, standing people, page builder
  (`page_head.html` / `frame_top.html` are the canvas page chrome).
- `speakeasy.py` etc. – one file per background; run it to write `out/fd-<name>.dc.html`.

Checks: build a scene inventory (see the visual-design-rounds skill) and render contact
sheets with `.claude/skills/visual-design-rounds/scripts/contact_sheet.js`.
The jazz club (board 9d) was made before this folder existed; its final look is the reference.

## Room picker options
`picker_shots.js` renders the clean room pictures and full game screens, `picker.py urls.json` builds the
clickable boards A–D (`out/pick-*.dc.html`). `urls.json` maps `room-<look>` / `game-<look>` to picture addresses.

Chosen: **B**. `picker_final.py urls.json` builds the final screens (`out/room-*.dc.html`): "Your room" in the lobby,
the window with four cards, and switching from the in-game menu. The room is a per-player, on-device
setting; it is never sent to the server.

## Phone rooms

`phone.py` draws the rooms for a tall screen (390 x 700 between the top bar and the buttons) with their own camera, table and
prop positions; the props themselves come from the desktop scenes. It builds three layout options in the Herringbone lounge
(`out/ph-opt-{a,b,c}.dc.html`): long table, whole table in view, from above.

Chosen: **B**, whole table in view. `phone_rooms.py` builds the four rooms (`out/ph-<room>.dc.html`) with one shared camera,
table and seats; it stops when a colour or filter has no definition. `phone_shots.js` makes the pictures
(`phone-<room>.jpg`) that the room picker shows on phones.

## Background motion

`python3 motion.py urls.json` builds the moving jazz club on a phone: `out/mo-jazz-{light,calm,lively}.dc.html`, one level each, and
`out/mo-setting.dc.html`, the working "Background motion" setting (Off / Lights / Calm / Lively). One page holds all levels; a class on
`.room` picks one, and "reduce motion" always wins. Every moving thing sits on its own small layer. The band is the same art as on desktop,
cut at its joints (`mv=True` in `lib/jazzband.py`); its loops share whole beats (`--beat`). Not yet in the still pictures: the neck behind
the chin, the snare in front of the drummer, the table candles, the ashtray and the fading chair sides.
