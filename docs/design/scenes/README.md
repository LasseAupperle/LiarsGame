# Table scenes (backgrounds)

Python generators for the illustrated table backgrounds on the design canvas
(artifact "Liars Game — UI directions", row H · 9).

- `lib/cam.py` – one camera for everything (shift lens), floors, walls, projection helpers.
- `lib/props3d.py` – true-3D props: poker table, stools, café table, bentwood chairs, pendant
  lamps, glassware. Put a drink down with `place_glass(cam, kind, x, y, z)`: it works out how far
  you look into the glass at that spot. Held glasses use `HELD_TILT`.
- `lib/scene.py` – everything shared by every background: seated opponents, your seat, chip
  stacks, rail drinks, plaques, light/shadow helpers, standing people, page builder
  (`page_head.html` / `frame_top.html` are the canvas page chrome).
- `speakeasy.py` etc. – one file per background; run it to write `out/fd-<name>.dc.html`.

Checks: build a scene inventory (see the visual-design-rounds skill) and render contact
sheets with `.claude/skills/visual-design-rounds/scripts/contact_sheet.js`.
The jazz club (board 9d) was made before this folder existed; its final look is the reference.

## Room picker options
`rooms_now.py` draws the four rooms with the current game screen (`out/final-<room>`, `out/ph-<room>`, and `out/pic-<room>` for the small pictures);
`picker_shots.js <port> <out dir>` takes the pictures of the rooms, the game screens and the phone screens from them. `picker.py urls.json` builds the
clickable boards A–D (`out/pick-*.dc.html`). `urls.json` maps `room-<look>` / `game-<look>` to picture addresses.

Chosen: **B**. `picker_final.py urls.json` builds the final screens (`out/room-*.dc.html`): "Your room" in the lobby,
the window with four cards, and switching from the in-game menu. The room is a per-player, on-device
setting; it is never sent to the server. The lobby and the menu in these boards come from `windows.py` and `missing.py`; the class names of the
picker itself get a `k` in front, and each page style works only inside its own frame (`within`).

## Phone rooms

`phone.py` draws the rooms for a tall screen (390 x 700 between the top bar and the buttons) with their own camera, table and
prop positions; the props themselves come from the desktop scenes. It builds three layout options in the Herringbone lounge
(`out/ph-opt-{a,b,c}.dc.html`): long table, whole table in view, from above.

Chosen: **B**, whole table in view. `phone_rooms.py` builds the four rooms (`out/ph-<room>.dc.html`) with one shared camera,
table and seats; it stops when a colour or filter has no definition. `picker_shots.js` also makes the pictures
(`phone-<room>.jpg`) that the room picker shows on phones.

## Background motion

`python3 motion.py urls.json` builds the four moving rooms on a phone, `out/mo-<room>.dc.html` (with buttons for the level), and
`out/mo-setting.dc.html`, the working "Background motion" setting (Off / Lights / Calm / Lively; Calm is the start). One page holds all levels;
a class on `.room` picks one, and "reduce motion" always wins. Lights: only lights and flames move. Calm: also people and scenery, small and slow.
Lively: bigger and faster, with swinging lamps, smoke or sparks.

The still and the moving pictures come from the same drawing. In the scene code `lay(classes, svg, box, origin)` marks a part that may move;
the still pages drop the marks (`unlay`), `motion.py` puts every marked part on a small layer of its own (`moving`) and holds the css that animates
the classes. Joints are made with `turn`, `playing` and `head_on` in `lib/scene.py`. Loops that belong to music share whole beats (`--beat`).
What moves outside the night train comes from `lib/rolling.py`: the track, poles and hills are described once in metres, projected for the still pictures
and put on css 3D planes for the moving ones (`lay('scenery <name>', ...)`, looked up in `rolling.LIVE`), so both show the same view.

`python3 desktop_motion.py` does the same for the desktop rooms: `out/md-<room>.dc.html`. Both motion scripts take the first moment of the current game screen (`scene_svg(..., live=True)`) with the marks,
so with the level Off they equal the approved stills. Marks with a special meaning there: `lamp l0/l1` (lamp, light and swing together), `candles`,
`smoke`, `felt` (places for smoke and table glow, empty in the stills) and `html` (page code around a group of layers). Its own css (class `.desk`)
only sets sizes and speeds. In the jazz club each musician's shadow is one layer that moves as a whole, so its blur is drawn once.

## Complete game screen

`python3 game_screen.py` draws the whole desktop game screen in the jazz club: `out/gs-<number>-<name>.dc.html`, 18 moments of play, and
`out/gs-chat-{a,b,c,d}.dc.html`, the four places for the chat (A, under the turn order, was chosen). `python3 game_screen.py 3 11` draws only those.
One `Moment` (who plays in which order, scores, cards, last play) feeds the seats, name plates, sidebar, cards on the felt and hand, so the numbers always
agree. Seats follow the turn order: the next player sits on your left. In `lib/scene.py`: `SEATED` (who is at the table), `HELD` (cards in hand; empty means
no arms and cards, as in the empty room looks), `OFFLINE` and `SLUMP` (the loser of a Liar call).

`python3 phone_game.py` draws the same moments on the phone (390 px wide): `out/pg-<number>-<name>.dc.html`, plus 19 (chat open) and 20 (standings open), and
`out/pg-cards-{a,b,c}.dc.html`, the three places for the played cards (B, in front of each player, was chosen). It reads `MOMENTS` from `game_screen.py`, so
desktop and phone always show the same scores and cards; only the bar under the table (`BARS`) and the dialogs (`overs`) are written for the phone.

Both scripts take a room as first argument (`speakeasy`, `train` or `herringbone`; without one they draw the jazz club): `python3 phone_game.py train 1 17` writes
`out/pg-train-1-turn.dc.html` and so on. Only the background and the lamps differ; seats, cards, texts and buttons come from the same code in every room.

`python3 missing.py` draws the 55 screens that were still missing (host tools, invite, settings, awards, stats, record, turn timer, events, confirmations, high contrast, larger text, long names,
other screen sizes) into `out/ms-<name>.dc.html`; give name beginnings to draw a part, such as `missing.py a c2`. The table screens reuse `game_screen.py` and `phone_game.py`; the rest is written in this file.

`python3 windows.py` draws the other 101 screens in the current style into `out/wi-<name>.dc.html`: start, lobby, inviting, desktop settings, windows during the game, results, the host tools during a game (`g`) and the notice about a seat at another table (`h`), and the same on small phones (`i`).
They replace the rows D and E and the chosen windows of row H on the canvas page Exploration. It takes its parts from `missing.py` and has its own list of screens.

Every player is drawn by the same three functions of `game_screen.py`: `avatar` (the hat figure), `who` (the figure with the label "bot" or "offline") and `plate` (the name plate, with an icon for a bot
or a lost connection). `fig` in `missing.py` is `who` with this file's example players. The rules are on one board: `python3 players.py` draws `out/pl-rules.dc.html`.
`msg` draws one chat message with the sender's figure beside it (option A; the three options were drawn by `players.py` at commit fb8257d).

`python3 compact_list.py` draws the compact table for phones as chosen (option C, a list with everyone's played cards in their own row): `out/cl-<name>.dc.html`, all 18 moments in all four rooms, chat,
dialogs, the setting, small phones and the reading aids. `WALL` holds the soft wall behind the list for each room. Compact exists on phones only; tablets and computers always show the whole table.

`python3 compact.py` draws the round before that choice: `out/cp-opt-{a,b,c}[-caught].dc.html` (the three options) and option A (not chosen) in all 18 moments, the other rooms, on small phones and with the
reading aids (`out/cp-<name>.dc.html`). Option A shows the desktop drawing from nearer by, with its own rail and felt; people whose head would fall outside the strip are left out (`people`).

`python3 tablet.py` draws the other screens on tablets into `out/tb-<name>.dc.html`: names with `1-` are upright (820 x 1180), names with `2-` on the side (1180 x 820). The windows come from `windows.py`;
`source/pick-<room>.jpg` are the small room pictures in its room window.
