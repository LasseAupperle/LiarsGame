# Design and app review, 30 December 2026

Four control agents looked at everything: completeness, interface, room pictures, and readiness to build.
Nothing has been changed yet. **✓** = checked again afterwards in the picture or the code. The rest comes from the agents' reports.

## A · Biggest gap: one complete game screen in the rooms

| # | Finding | |
|---|---|---|
| A1 | The desktop rooms are not playable: no Play or Call Liar button, claim, played cards, turn text, card counts, clock or chat. These exist only on the old plain table. | ✓ |
| A2 | The phone rooms show one moment only: your turn with two cards selected. Waiting, first play, hand hidden, sitting out, offline, clock and time's up are missing. | ✓ |
| A3 | Seating is wrong in every room. The next player should sit on your left. From left to right: Ada, Max, Sanne. | ✓ |
| A4 | The Liar reveal, honest reveal, round without a call and dealer's card are not drawn in the rooms. On the phone they are still in the old look. | |
| A5 | Tables with 2 and 3 players are not drawn in the rooms. | |
| A6 | It is undecided where the chat goes on desktop. The room now fills the space of the old chat column. | ✓ |
| A7 | Opponents have no hands and hold no cards, though that was decided. Your own figure stops at the shoulder and has no arms. | ✓ |
| A8 | Turn numbers are missing from the name plates. The decided play zone in front of each player is one shared pile on the phone. | |

## B · Mistakes in the drawings

**Rooms**

| # | Finding | |
|---|---|---|
| B1 | Jazz, desktop: the lamp cords fade into nothing, so the lamps float. | ✓ |
| B2 | All rooms: whisky glasses are drawn flat from the side; everything else is seen from above. | ✓ |
| B3 | Desktop: "Pot · 3" is too faint. | |
| B4 | Speakeasy, phone: messy bottle shelf in the top left corner, with a bracket across the jug. | ✓ |
| B5 | Phone: the outer chair arms end in a cut-off block beside the table. | ✓ |
| B6 | Some curves are built from short straight pieces: table corners, and the gold ring of the rug. | ✓ |
| B7 | Overlaps on desktop: glass on the bar stool (jazz), waiter's shoe on Max's glass (train), decanter over the butler's shoes (herringbone). | ✓ |
| B8 | Herringbone: the mantel clock has one hand. | |

**Interface**

| # | Finding | |
|---|---|---|
| B9 | Phone: nothing says that it is your turn, and your seat glows during other players' turns. | ✓ |
| B10 | Numbers do not add up: you play 2 cards and still hold 5; the first play shows opponents with 3 and 4 cards; "1 Queen" shows two cards. | ✓ |
| B11 | Tiebreak "on 14" shows scores of 8 and 11, and Ada still holds cards. | ✓ |
| B12 | "You claims" should be "You claim". | ✓ |
| B13 | A designer's note is still in the "game ended" screen. | ✓ |
| B14 | The Choirboy award shows "92% honest plays", which reveals private bluffing. | ✓ |
| B15 | The game stats contain numbers that are impossible under the rules. | |
| B16 | Offline message: the toast covers the status line or the hand, and the name plate runs off the phone screen. | |
| B17 | The "Table is full" advice contradicts the rules (a new player takes a bot's seat). "2 seats free" should be 1. | |
| B18 | Reveal: the ribbon hides cards and a score, and the crown stays with the wrong player. | |
| B19 | Text that is too faint: hats and colours already taken, "Select 1–3 cards", "Sitting out", two chat names. | |
| B20 | "Music while waiting only" is the wrong name: the music only gets quieter on your turn. | ✓ |

Update: B1–B8 are fixed in all four rooms, on desktop and phone (30 December 2026). B3 was already solved by the bordered pot plate of the game screen.
Update: the screens of B9–B20 have been drawn again (canvas pages “Game screen”, “Missing screens” and “All other screens”).
The old boards on the page “Exploration” still show the mistakes; they stay as history and are labelled “earlier version”.

## C · Missing screens

**Drawn on 30 December 2026** (canvas page "Missing screens", made by `scenes/missing.py`), approved on 31 December 2026. 
Second check on 31 December 2026: 16 mistakes found on that page and fixed, also where the same parts are used on "All other screens" and "Tablets". Rules from it: the safe choice left and the red button right; a question covers no player or name plate; the crown beside the name; long names on two lines; finger targets of at least 44 px; all examples show a game to 20 points.
Page "All other screens", check on 31 December 2026: 14 mistakes found and fixed (`scenes/windows.py`), also where the same parts are used on "Missing screens" and "Tablets"; approved on 31 December 2026. Rules from it: every window has its title and cross in the same place; one gold button per window; short messages are one line and cover no button or text; an open menu marks its button.
Pages "Game screen" and "Game in the other rooms", check on 31 December 2026: 15 mistakes found and fixed (`scenes/game_screen.py`, `scenes/phone_game.py`), also where the same table is used on approved pages. Rules from it: the button that hides your cards is always there while you hold cards; in a Liar call a name plate is lit or dark as a whole; played cards lie free of the name plate and claims stay on the felt; every panel that slides up on a phone has a cross; the chat in the examples fits the moment of play, and a bot only speaks after a Liar call it was part of (SPEC 2.4).
Same pages, second check on 31 December 2026: 11 more mistakes found and fixed, also on the approved pages with the same table. The button that hides your cards was still missing during a Liar call, on the result screens and offline. Rules from it: in a Liar call the table card is lit or dark as a whole too; cards, frames and claims lie on the felt, never on the wooden rim, a glass or a name plate; on the computer whose turn it is always stands on the left, and the headings beside your cards are on one line; the "Time's up" window hangs above the players on the computer; on a phone the table card moves aside when Liar is called, before the cards turn over.

The last two sets were drawn on 31 December 2026: the compact table on phones (page "Compact table (phone)", option C chosen: a list with the played cards, on phones only, in all four rooms) and the other screens on tablets (page "Tablets", approved on 31 December 2026). The pages "Game screen" and "Game in the other rooms" were approved on 31 December 2026, after both checks.

The host tools during a game, the notice about a seat at another table, and the screens for small phones and phones on their side (bottom of "All other screens" and "Compact table") were drawn on 31 December 2026, checked in five rounds, and approved the same day. The rules from it are in `docs/SPEC.md` §5.14, "On every screen size". With this all pages are approved.

| # | Missing |
|---|---|
| C1 | Phone versions of: host settings and tools, invite window and pages, accessibility, sound, awards, game stats, your record |
| C2 | Turn timer running, and "time ran out, a card was played for you" |
| C3 | Removed by the host, host ended the game, you are now the host, a bot takes over, unknown table code, empty table list, empty record |
| C4 | Confirmation for "End game for everyone" and "Reset my record" |
| C5 | High contrast and larger text in the rooms; names of 20 letters |
| C6 | Small phones, phone on its side, tablets, large screens |

## D · Improvements

| # | Improvement | Work | Done |
|---|---|---|---|
| D1 | One look per player everywhere: hat figures instead of letters and dots. In the chat the figure stands beside the message | medium | ✓ |
| D2 | One name plate (the phone one), one ⋯ menu, one lobby. Now there are three or four versions of each | medium | ✓ |
| D3 | One word: "table code" everywhere, not also "password" | small | ✓ |
| D4 | Show the risk beside Call Liar: "Right +4 · Wrong −1" | small | ✓ |
| D5 | "Rematch" instead of "Another round", which sounds like one more round | small | ✓ |
| D6 | Invite button in the desktop lobby; a visible way to change your hat and colour | small | ✓ |
| D7 | Start screen: links to Settings, Your look and Your record | small | ✓ |
| D8 | How to play: add the two missing rules (last play cannot be challenged; time-out plays a card) | small | ✓ |
| D9 | Phone buttons under 44 px: wardrobe colours, How to play, Copy and Invite | small | ✓ |
| D10 | Night train, desktop: more depth, such as a curved ceiling and an end wall. The agent's weakest room. Now the short last carriage with a round glass end | large | ✓ |
| D11 | Herringbone: calmer floor beside the table; a better gramophone horn | small | ✓ |
| D12 | Phone lamps should throw light on the table | small | ✓ |
| D13 | Jazz, desktop: less crowding on the right | small | ✓ |

## E · Bugs in the current app

At the time of the review all tests passed; these bugs were not covered by them.

**All fixed on 31 December 2026**, spec first, each with a test that fails on the old code (E11 is
checked with `npm audit`). Still open from E4: the round notice covers every reveal except the last.
That needs a pause on the server during the reveal, see F.

| # | Bug | |
|---|---|---|
| E1 | A player who left still counts. They can win a timed game, and a tiebreak with them stalls for good. | ✓ |
| E2 | Creating or joining a second table leaves a ghost player at the first one. | ✓ |
| E3 | Connection lost on the result screen: no rejoin, so you lose your seat and the rematch. A locked phone is enough. | ✓ |
| E4 | The last reveal is never seen, because the result replaces it at once. | ✓ |
| E5 | The first play of a round is wiped from the table when the round banner closes. | ✓ |
| E6 | After one player leaves and another joins, the wrong seats are shown. | |
| E7 | Ctrl/Cmd+L calls Liar; Ctrl/Cmd+C copies the table code. | ✓ |
| E8 | "Time's up" never appears, because the round banner covers it. | |
| E9 | Guests do not see the game mode in the lobby. | |
| E10 | Smaller: Call Liar offered on your own last play; "disconnected" banner can stick; leaving resets the sound; slow memory growth on the server. | |
| E11 | Backend packages have known security warnings (8, of which 1 critical; 13 on 31 December). Now 0 on the server. In the frontend only build and test tools are left. | |

## F · Before building

- **Server work:** pause during the reveal, turn timer, looks and colours, host tools, open/private/locked, bot levels, invite preview, awards and stats. Described in `docs/SPEC.md` §5 since 31 December 2026; not built yet.
- **The rooms must be split** into room, players, table and live text. This is the largest job.
- **Motion on phones:** in a slowed-down test, jazz on Calm kept the main thread busy 63% of the time, against 24–40% for the other rooms. Test on a real mid-range phone first.
- **Invite links** need a redirect rule on the website, or a first visit gives an error page. ✓
- **Decided on 31 December 2026:** the table code is the only key, there is no password. The dealer's card replaces the round banner. The host tools also work during a game; drawn on the pages "All other screens", "Missing screens" and "Compact table".

## Suggested order

1. The complete game screen in the jazz club, desktop and phone (A), then all game moments in it.
2. The mistakes in the drawings (B), and one version of plate, menu and lobby (D1, D2).
3. The missing screens (C).
4. The app bugs (E); these can also go first, as they do not depend on the design.
5. Spec, server work, and building step by step (F).

## Good as it is

- No event sends another player's cards; chat and moves are checked on the server.
- The table is the brightest part in every room, also in grey. The four rooms feel like one family.
- Room picker, motion setting, invite window, and leave and remove confirmations are clear.
- Scores and pot at the end of a round are right.
