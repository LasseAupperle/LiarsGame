# Liars Game — Specification

**This file is the single source of truth for game rules, server behaviour and the
client/server protocol.** Every behavioural change is written here first, then
implemented. If code and this spec disagree, the code is wrong (or the spec must be
amended in the same commit). See `CLAUDE.md` for the workflow.

Status markers:
- **[OPEN]** = decision pending, not yet specified.
- **[PLANNED]** = decided, not built yet (§5). The other sections describe the game as it is now.

---

## 1. Game rules

### 1.1 Players & deck
- 2–4 players per game.
- Deck of 20 cards: 6× Ace (1), 6× King (2), 6× Queen (3), 2× Joker (4).
- A Joker always counts as the table card.

### 1.2 Round setup
1. A fresh deck is shuffled.
2. The **table card** is chosen at random from Ace / King / Queen.
3. Every eligible player is dealt 5 cards: all non-spectators, or only the tied
   leaders during a tiebreak (see 1.7).
4. Turn order is randomised among the dealt players; the first player in it starts.

The players dealt in at round start are that round's **participants**. Only
participants who haven't been removed (§2.1) count as *active players* for that
round's scoring. Players who join, rejoin after removal, or are spectating sit the
round out and score nothing from it (decided 2026-11-08).

### 1.3 Turn
- On their turn the current player must do exactly one of:
  - **Play** 1–3 cards from their hand face-down. The claim is always
    "N × table card"; the player may be bluffing.
  - **Call Liar** on the most recent play of this round (only possible if a play exists).
- Only the current player may act. Everyone else waits.
- After a play, the turn passes to the next player in turn order who still holds
  cards. Players with an empty hand are skipped.

### 1.4 Liar call
- The accused is the player who made the most recent play of the round.
- A player can never call liar on their own play.
- The accused's played cards are revealed. The play is *truthful* when every
  revealed card is the table card or a Joker.

| Outcome | Accused | Caller | Every other active player |
|---|---|---|---|
| Correct (accused bluffed) | −1 | +1 + bonus | +1 |
| Wrong (accused truthful) | +1 | −1 | +1 |

- After a liar call the round ends and a new round starts.
- Scores never go below 0.

### 1.5 Round with no liar call
- When every active player's hand is empty, the round ends without a liar call.
- Every active player gains +1 point and the bonus increases by +1.
- The final play of a round (the one that empties the last hand) **cannot** be
  challenged: the round resolves immediately as a no-liar round. (Decided
  2026-11-08 — deliberate: emptying your hand last is a reward.)

### 1.6 Bonus pot
- There is **one shared bonus pot per game**, starting at 0.
- Each round that ends with no liar call: pot +1.
- A **correct** liar call pays the caller +1 + pot (the pot value before the call).
- After **any** liar call (correct or wrong): pot = max(0, pot − 1).
- The pot is public (part of `gameState`).

### 1.7 Game modes & winning
| Mode | Target | Notes |
|---|---|---|
| standard | 20 points | default |
| short | 10 points | |
| timed | — | `timedMinutes` 1–60; when time runs out the highest score wins |

- A player wins when their score is ≥ target **and** they are the sole top scorer.
- **Tiebreak:** once anyone reaches the target, only the players sharing the top
  score stay active; everyone else becomes a spectator. Rounds continue among the
  active players until one is the sole leader.
- **Timed mode:** when the timer expires, if one player leads they win; otherwise
  the tied leaders play on in tiebreak (target = current top score).
- **Players who are gone don't count.** A player who left or was removed (§2.1) is
  ignored when checking the target, the top score and the leaders, in every mode: they
  can't win and can't keep a tiebreak going. If they were gone when a timed game ran
  out, they can come back to watch, but not to play on.

---

## 2. Lobbies & sessions

- Lobby code: 5 characters `A–Z0–9`, unique among live lobbies. Codes are
  case-insensitive on input.
- Player name: trimmed, 1–20 characters, unique within the lobby (case-insensitive).
  Applies to joining a waiting lobby and joining a running game.
- The creator is the host. The host is always a human. If the host leaves a waiting
  lobby, the next human in join order becomes host. Only the host can start; start
  requires 2–4 players (bots count).
- A lobby with no human players left is deleted (bots alone never keep it alive).
- **Joining a running game:** allowed while fewer than 4 players. The new player
  sits out the current round (no cards) and is dealt in from the next round.
- **One table at a time:** a connection sits at one table. When it creates or joins
  another one, it first gets its new seat and then leaves the old table, exactly like
  `lobby:leave`. If the new table refuses it, the old seat is kept. Joining the table you
  are already at is refused.
- All state is in memory; a server restart ends every game. The server forgets players,
  tokens and results it no longer needs: a player's token goes when their table closes or
  when they are no longer in it after a game, a result after 10 minutes.

### 2.1 Presence, disconnects & rejoin
- Each player has a public `playerId` (visible to everyone in lobby/game state) and a
  secret `token` (UUID returned only to that player on create/join, stored by the
  client). **Rejoining requires the token**; knowing someone's `playerId` is never
  enough to act as them. One player may have several sockets over time; only the
  **most recent** socket counts. A disconnect of an older socket is ignored (mobile
  clients often reconnect before the old socket times out).
- Each player has a `connected` flag, visible to everyone (lobby `players` and
  `gameState.players`).
- **Disconnect in a waiting lobby:** the player stays in the lobby, marked
  disconnected, for a **60 s** grace period, then is removed (host passes on as
  usual). If the game starts during that window, they are dealt in and the in-game
  grace period starts.
- **Disconnect during a game:** **120 s** grace period. While disconnected, whenever
  it is their turn the server **auto-plays one random card** for them after **15 s**,
  announced with `game:autoPlayed`. Connected players have no turn limit.
- **Grace period expires, or the player leaves a running game (`lobby:leave`):** the
  player is removed from turn order and becomes a spectator, keeping their score.
  - If ≤ 1 player remains in turn order, the game ends; that player (if any) wins.
  - If the removed player was the current player, the turn passes to the next
    player in order who holds cards.
  - If no remaining active player holds cards, the round ends without scoring and
    a new round starts.
- **Rejoin** (`game:rejoin` with `lobbyCode, token`) works in both phases:
  - waiting lobby → `phase: 'lobby'`, the lobby's players and settings;
  - running game → `phase: 'game'`, full `gameState`, own hand, settings, `endTime`.
  - A player removed after their grace period may rejoin a still-running game: they
    are dealt back in from the next round (like a mid-game join), keeping their score.
    A player who left on purpose (`lobby:leave`) has given up their session and
    cannot rejoin with it.
  - A tiebreak spectator stays a spectator after rejoining (see also §1.7).
  - If the game finished within the last 10 minutes the response is
    `{ success: false, ended: true, winner }` so the client can show the result.
- **Client behaviour:** reconnect forever (backoff ≤ 5 s); on every (re)connect,
  and on app load when a stored session exists, call `game:rejoin` automatically.
  On failure, clear the stored session and return to the main menu.
  - **On the result screen** the client rejoins too, so the seat and the rematch are kept.
    The result stays on screen; if the rematch has already started the player goes to the
    game. If the seat is gone, the result stays, without the Rematch button.
  - A "disconnected" notice is only shown for players who are still in the game and
    whose `connected` flag is false.
  - Sound and volume are the player's own settings: leaving a table doesn't change them.


### 2.2 Bots
- The host can add bots to a **waiting** lobby (`lobby:addBot`) while it has fewer than
  4 players, and remove them (`lobby:removeBot`). This enables solo play (1 human +
  1–3 bots) and filling up a half-empty table.
- Bots get distinct names from a fixed list (e.g. "Ada (bot)"), have `isBot: true`
  in lobby and game state, are always `connected`, and never time out.
- A human joining a **full waiting** lobby that contains a bot takes the most recently
  added bot's seat. Running games can't be joined when full.
- On its turn a bot acts after a short think delay (1–2.5 s). It plays by the same
  rules as everyone, using only information a human in its seat would have (its own
  hand and plays, the public history and scores). Strategy: play matching cards
  truthfully when it has them, sometimes bluffs, must bluff without them; calls liar
  when the odds, from counting matching cards, make a call worthwhile, weighing in
  the bonus pot.
- If no human remains in a running game (all left or removed), the game ends with no
  winner and the lobby is closed.


### 2.3 Rematch
- When a game ends **with a winner** and at least one human is still in it, the lobby
  is kept: it returns to `waiting` with the same code, settings, bots and every
  player who hadn't left (scores reset when the next game starts). The host stays
  host if still present, otherwise the first human becomes host.
- `game:won` carries `rematch: true` and the final scores. Each client shows the
  result with **Rematch** (go to the lobby room) or **Leave** (`lobby:leave`).
  Players still in the lobby when the host starts are dealt in, even if they are
  still looking at the result screen.
- When the last round ends with a reveal or a no-liar round, clients keep that on the
  table for 3 s before they show the result. Nobody can act in that time.
- Humans who are disconnected when the game ends keep their seat for the lobby
  grace period (§2.1).
- The lobby remembers `lastResult` (winner + final scores), included in its view and
  in rejoin responses.
- A game that ends without a winner (no humans left) closes the lobby as before.

### 2.4 Chat
- Every player in a lobby or game (including spectators) can send chat messages with
  `chat:send`; everyone in that lobby receives `chat:message`.
- Text is trimmed, control characters removed, 1–200 characters. Rate limit: at most
  5 messages per 10 s per player; extra messages are rejected with a message.
- The lobby keeps the last 50 messages. They are returned on join and rejoin (`chat`),
  survive a rematch, and disappear when the lobby closes.
- Messages are `{ id, playerId, playerName, text, ts, isBot }`. Bots occasionally
  comment after a liar call they were part of.
- Chat is plain text; clients must render it as text (never as HTML).

### 2.5 What the table shows
- Players who left or were removed have no seat and no place in the score list.
- Turn numbers follow `turnOrder`. A player who sits the round out has no turn number and
  is seated after the players who take part.
- **Call Liar** is only offered when it is allowed: your turn, and the last play is
  someone else's.
- When a timed game goes into tiebreak, the "Time's up" notice replaces that round's
  normal round notice. Closing a round notice never removes a play of the new round.
- Everyone in a waiting lobby sees the game mode, not only the host.
- Keyboard shortcuts only react to the plain key, never with Ctrl, Cmd or Alt.

---

## 3. Server-side enforcement

The client is untrusted. The server validates every event and rejects (with
`{ success: false, message }`) anything that breaks the rules — the UI hiding a
button is never the only guard.

- Every event payload is type-checked; malformed input is rejected, never thrown.
- `game:play`
  - sender must be in the game, not a spectator, and the current player;
  - card indices: an array of 1–3 **distinct integers**, each a valid index into the
    sender's hand. Validation happens before the hand is touched — a rejected play
    never changes state.
- `game:callLiar`
  - sender must be in the game, not a spectator, and the current player;
  - a play must exist in this round, and it must not be the sender's own.
- Game events act on the lobby the socket joined; a `lobbyCode` argument that
  differs from the socket's lobby is rejected.
- There is no client event to skip or advance a turn.

---

## 4. Socket protocol

All client → server events take an acknowledgement callback as the last argument,
which receives `{ success: boolean, message?: string, ... }`.

### 4.1 Client → server
| Event | Arguments | Success response |
|---|---|---|
| `lobby:create` | `playerName, settings{mode, timedMinutes}` | `lobbyCode, playerId, token, players, host` |
| `lobby:join` | `lobbyCode, playerName` | `lobbyCode, playerId, token, players, host, settings, chat` or `joinedRunning: true` |
| `lobby:leave` | — (in a running game: leave immediately, see §2.1) | — |
| `lobby:start` | — (host only) | `gameState, settings, endTime` |
| `lobby:list` | — | `lobbies[{code, playerCount, maxPlayers, status, roundNumber}]` |
| `lobby:addBot` | — (host only, waiting lobby) | — (`lobby:updated` follows) |
| `lobby:removeBot` | `botId` (host only, waiting lobby) | — (`lobby:updated` follows) |
| `chat:send` | `text` | — (`chat:message` follows) |
| `game:checkRejoin` | `{lobbyCode, token}` | `{canRejoin}` |
| `game:rejoin` | `lobbyCode, token` | `playerId, chat` plus — `phase:'lobby'`: `lobbyCode, players, host, settings` · `phase:'game'`: `gameState, hand, settings, endTime` · finished: `{success:false, ended:true, winner}` |
| `game:play` | `lobbyCode, cardIndices[]` | `gameState` |
| `game:callLiar` | `lobbyCode` | `gameState` |

### 4.2 Server → client
| Event | Payload | Audience |
|---|---|---|
| `lobby:updated` | `{lobbyCode, host, settings, lastResult, players[{id, name, connected, isBot}]}` | lobby |
| `game:started` | `{lobbyCode, gameState, settings, endTime}` | lobby |
| `game:state` | `gameState` (see 4.3) | lobby |
| `game:hand` | `number[]` (own hand only) | single player |
| `game:liar:revealed` | `{truthful, isLiarCorrect, cardsPlayed, accusedName, callerName, scoreDeltas, scores, bonusPaid}` | lobby |
| `game:round:noLiar` | `{scores, scoreDeltas}` | lobby |
| `game:autoPlayed` | `{playerId, playerName}` — server played for a disconnected player | lobby |
| `game:timeUp` | `{tiebreak, gameState}` | lobby |
| `chat:message` | `{id, playerId, playerName, text, ts, isBot}` | lobby |
| `game:won` | `{winnerId, winnerName, finalScore, finalScores[{id, name, mainScore, isBot}], rematch}` | lobby |
| `player:disconnected` | `{playerId, playerName, timeoutMs}` | lobby |
| `player:reconnected` | `{playerId}` | lobby |
| `player:left` | `{playerId, playerName}` | lobby |

`scoreDeltas` maps **every** player whose score changed to the actual change
(after clamping at 0).

### 4.3 `gameState`
```
{
  roundNumber, winningCard, currentPlayerId, turnOrder, settings,
  playHistory: [{ playerId, playerName, cardsPlayed, claim }],
  bonus,                       // shared bonus pot (§1.6)
  players: [{ id, name, isBot, mainScore, spectator, left, connected, cardsLeft, cardsPlayedCount }]
}
```
`left` is true for players who left or were removed. They stay in the list with their score,
because a removed player can come back (§2.1).

Hands are never included in `gameState`; each player receives only their own hand
via `game:hand`.

---

## 5. New design **[PLANNED]**

Everything in this section is decided but **not built yet**. Sections 1–4 describe the game as
it is today and stay valid until a part is built. Whoever builds a part moves its text into
sections 1–4 in the same commit and removes it here, so code and spec never disagree.

The drawings are on the design canvas ("Game screen", "Missing screens", "All other screens",
"Tablets", "Compact table"); the decisions and rules are in `docs/design/REVIEW.md`. This
section holds behaviour only. Lines marked **(filled in)** were not in a decision or drawing
and were chosen to make the rest work; they are easy to change now. Decided 2026-12-31 unless
stated otherwise.

### 5.1 Phases and pauses (replaces the 3 s in §2.3)
The server decides when the game waits, so everybody sees the same moment. `gameState.phase`:

| Phase | What happens | Length |
|---|---|---|
| `reveal` | After a Liar call: spotlight, cards turn over, ribbon | 3.5 s |
| `result` | New scores and "Next round in 3 s" | 3 s |
| `seats` | Dealer's card: new round, new order, table card. Hands are dealt at the start of this phase | 2.5 s |
| `playing` | The current player can act; the turn timer runs | — |

- Liar call: `reveal` → `result` → `seats` → `playing`, about 9 s together.
- Round without a call: `result` → `seats` → `playing`.
- First round of a game: `seats` → `playing`.
- Last round: `reveal` → `result`, then `game:won`. The client no longer waits by itself.
- The dealer's card replaces the round banner; there is only one notice per round.
- Outside `playing`, `game:play` and `game:callLiar` are refused. Chat, leaving, rejoining and the
  host tools always work.
- Bots and the turn timer start at `playing`.
- Someone who joins or rejoins during a pause sees what the others see: `gameState` carries the
  last reveal until the next round is dealt. Someone who joins before the deal is dealt in.
- A player who leaves during a pause is removed at once; the pause is not cut short.
- **Timed game:** the clock keeps running during the pauses. If time runs out during `reveal` or
  `result`, that phase is finished first. If it runs out while playing, the round stops at once
  without points, as today. With a tie, "Time's up" is shown for 3 s, then `seats`.
- Reduce motion changes how a pause looks, not how long it takes.

### 5.2 Turn timer
- Off, 30 s or 60 s per turn. The clock starts with the turn and is part of `gameState`.
- When it runs out the server plays **one random card** for that player, as it does for a
  disconnected player. Everyone sees that it happened. Only the player sees which card it was.
- A disconnected player's turn ends after 15 s offline or when the turn timer runs out,
  whichever comes first. Reconnecting doesn't restart the clock.
- The host can change the timer during a game; it applies from the next turn. (filled in)
- In the last 5 seconds the clock turns red and says that a random card will be played.
- Bots have no turn timer.

### 5.3 Table settings
| Setting | Values | New table |
|---|---|---|
| Game | Standard (20) · Short (10) · Timed (1–60 minutes) | Standard; 15 minutes when Timed is chosen |
| Turn timer | Off · 30 s · 60 s | 30 s |
| Bots | Easy · Normal · Sharp | Normal |
| Who can join | Open · Private · Locked | Private |

- A new table asks for name, look and game. The rest is set in the lobby.
- Only the host changes settings; everyone sees them. In the lobby all four can be changed,
  during a game only the turn timer and who can join.
- Settings stay for a rematch.

### 5.4 Who can join
- **Open:** in the public list. **Private:** only with the table code or the link; never in the
  list. **Locked:** nobody new, also not with the code or the link.
- The table code is the only key; there is no separate password.
- Players who already have a seat can always rejoin, also at a locked table. The host can still
  add bots there.
- The public list shows open tables only, also running and full ones: code, game, players, and
  waiting or round number. Order: waiting with a free seat, running with a free seat, full.
  The client refreshes it every 5 s while it is on screen. (filled in)
- After 10 wrong codes within a minute a connection is refused for a minute, so private codes
  can't be guessed. (filled in)

### 5.5 Host tools
All of these work in the lobby and during a game, unless stated otherwise.
- **Make someone the host:** a connected human at the table.
- **Remove a player:** the seat is free at once, as if they left (§2.1). They are told who
  removed them and can come back after **10 minutes** at the earliest, as a new player. This is
  checked with a random device id that the browser keeps, so it is not watertight. Bots are
  removed without a waiting time, and only in the lobby. The host can't remove themself.
- **Let a bot play** (during a game, only for a human who is offline). The host gets the question
  when someone drops out, and it stays in the menu.
  - The bot plays with that player's cards, name, look and points, at the table's bot level.
  - The seat is then kept until the game ends; the 120 s no longer count.
  - A player who returns gets the seat back at once. If it is their turn, the turn timer starts
    again. (filled in)
  - The seat can win. If the player is still away at the end, the normal seat time of the lobby
    starts (§5.6).
- **End the game for everyone:** the game stops without a winner, awards or record. Everyone goes
  back to the lobby with the same settings, bots and chat.
- **The host changes** when the host leaves, is removed or runs out of seat time, now also during
  a game. The next connected human in join order becomes host and is told so. (filled in: a
  disconnected human only if nobody is connected)
- When no human is connected and the last seat time has run out, the table closes, also when bots
  play for absent players. (filled in)

### 5.6 Seat time
- In the lobby and on the result screen a seat is held for **3 minutes** (today 60 s).
- During a game it stays 120 s, unless a bot plays for that player.
- Everyone sees how much longer an offline player's seat is held.

### 5.7 Looks
- A look is a hat (fedora, bowler, top hat, cloche, flat cap, boater, beret, flapper) and a colour
  (gold, red, teal, blue, green, purple, orange, cream).
- A colour is unique at the table; hats are not. If your colour is taken by a human you get the
  first free one and are told so. A bot gives its colour up and takes a free one.
- You choose your look when you create or join a table, and can change it in the lobby. It is
  remembered on the device. The first time it is random. (filled in)
- Bots get a random hat and a free colour.
- The server checks looks like any other input and sends them with every player.

### 5.8 Invite link
- The link is `<website>/j/<code>`. The Invite window shows it as a QR code and as a link to share,
  with the code below. The QR code is made on the device, not by an outside service.
- Opening the link shows the table without taking a seat: the host's name, the settings, who is
  there and how many seats are free. A bot's seat in a waiting lobby counts as free (§2.2).
- Instead of a seat it can show: **running** (you can still join and start next round with 0
  points), **full**, **locked** (only the host's name is shown), **closed** (also for an unknown
  code), or that you were **removed** and when you can come back.
- If this browser already has a seat at that table, the link goes straight there.
- The website needs a redirect rule so that `/j/…` opens the app.

### 5.9 Returning to a game (changes the client behaviour in §2.1)
- Reloading the page goes straight back to the table, as today.
- Opening the app again shows the start screen with "Your game is still on" and Rejoin, if the
  seat still exists. (filled in: the difference is whether the browser tab is the same)
- If the game ended while you were away you see the result first, then the lobby or the menu.

### 5.10 Seats and turn order (adds to §2.5)
- The next player in turn order sits on your left. From left to right the opponents sit in the
  order in which they play after you. Seats change every round, with the dealer's card.
- Someone who joined during a round or watches a tiebreak has no turn number and shows "next
  round" or "watching".
- The Call Liar button shows what is at stake: right is +1 plus the pot, wrong is −1.
- Cards get a suit, so that a card in your hand looks the same when it is revealed. Suits are
  decoration: they never count. Six cards per rank means two suits occur twice. (filled in)

### 5.11 Bot levels
All levels only use what a human in that seat could know (§2.2).
- **Easy:** plays mostly honestly and calls Liar on a rough guess, without counting cards.
- **Normal:** today's bot.
- **Sharp:** also uses how often each player was caught before, bluffs when it is hard to detect,
  and looks at the scores: it takes more risk when behind, less when close to winning.
- The level belongs to the table and is shown with every bot.

### 5.12 Game stats and awards
The server counts per seat, from the start of the game:
- **Public:** cards played, times caught bluffing, right calls and all calls; for the table: rounds,
  Liar calls, and the biggest pot won with one call.
- **Private:** your own bluffs and how many got away. Nobody else ever receives them, also not
  after the game. A play is a bluff when it was not truthful (§1.4), also when a random card was
  played for you.

Game stats can be opened during the game and on the result screen. The server keeps them until
the next game at that table starts or the table closes.

After a game with a winner four awards are shown. Players who left get none; bots can win them.

| Award | For | At least | Number shown |
|---|---|---|---|
| Liar of the Night | most bluffs nobody called | 2 | no |
| Eagle Eye | highest share of right calls, then most calls | 2 right | yes |
| Trigger Happy | most Liar calls | 3 | yes |
| Choirboy | most honest plays | 3 | no |
| Pot Snatcher | biggest pot won with one call | 2 | yes |
| Red-Handed | caught bluffing most often | 2 | yes |
| Poker Face | bluffed but never caught | 3 bluffs | no |
| Comeback Kid | made up the most points on the leader | 5 | yes |

(the minimums are filled in)
- **Which four:** go through the list in this order and take every award whose winner has none yet.
  If there are fewer than four, go through it again and fill up with the others. If fewer than
  four were earned, fewer are shown.
- **Equal:** the one who has no award yet, then the higher final score, then the earlier seat in
  join order. (filled in)

### 5.13 Your record
- Kept only in the browser: games, wins, share of right calls, longest row of bluffs that were not
  caught, and how often you won each award. The server doesn't store it.
- Every game that ended with a winner while you had a seat counts once, also against bots only.
  Games you left, were removed from, or that the host ended don't count.
- Only the awards that were shown count. (filled in)
- "Erase my record" asks first and can't be undone.

### 5.14 Settings on the device
Each player has their own; they are remembered in the browser and never sent to the server.

| Setting | Values | Start |
|---|---|---|
| Your room | Jazz club · Speakeasy back room · Night train · Herringbone lounge | Jazz club |
| Background motion | Off · Lights · Calm · Lively | Calm |
| Table (phones only) | Whole table · Compact | Whole table |
| All sound / Music / Effects | on or off, 0–100% | on / 40% / 80% |
| Softer music on your turn | on or off | on |
| Text size | Standard · Large · Larger | Standard |
| Reduce motion | As on this device · Off · On | As on this device |
| High contrast, Large card letters, Ask before calling Liar | on or off | off |

- Reduce motion always wins over background motion.
- The room can be changed in the lobby and during a game, and changes at once. Players at one
  table can see different rooms.
- Sound starts after the first tap or click, because browsers require that.
- "Ask before calling Liar" doesn't stop the turn timer; if time runs out the question closes.
- Music is CC0 only.
- Keyboard shortcuts stay as they are today; `?` opens the list.
- Your name is remembered on the device too.

### 5.15 Protocol changes
**Client → server**
| Event | Arguments | Success response |
|---|---|---|
| `lobby:create` | `playerName, {settings, look, deviceId}` | as today, plus `look, settings` |
| `lobby:join` | `lobbyCode, playerName, {look, deviceId}` | as today, plus `look` |
| `lobby:preview` | `lobbyCode, {deviceId}` | `status` (`waiting`, `running`, `full`, `locked`, `closed`, `removed`), `hostName, settings, seatsFree, roundNumber, players[{name, look, isBot}], until` — only what §5.8 allows |
| `lobby:settings` | `{…changed settings}` (host) | — (`lobby:updated` or `game:state` follows) |
| `lobby:look` | `look` (waiting lobby) | `look` |
| `lobby:makeHost` | `playerId` (host) | — |
| `lobby:removePlayer` | `playerId` (host) | — |
| `game:botTakeOver` | `playerId` (host) | — |
| `game:end` | — (host) | — |
| `game:stats` | — | `players[{id, cardsPlayed, caught, callsRight, calls}], rounds, calls, biggestPot, own{bluffs, uncaught}` |

`lobby:list` returns open tables only, and per table also `mode, timedMinutes`.

**Server → client**
| Event | Change |
|---|---|
| `game:state` | adds `phase, phaseEndsAt, turnEndsAt, hostId, reveal, serverNow`; players add `look, botPlaying, seatHeldUntil` |
| `lobby:updated` | `settings` with all four settings; players add `look, seatHeldUntil` |
| `game:hand` | cards are `{id, rank, suit}` instead of numbers |
| `game:liar:revealed` | cards as above; adds `accusedId, callerId, bonusBefore, bonusAfter` |
| `game:round:noLiar` | adds `bonusAfter` |
| `game:autoPlayed` | adds `reason` (`offline`, `timeout`); only the player themself also gets `card` |
| `game:won` | adds `gameId, awards[{award, playerId, value?}]`; `value` only where a number is shown |
| `game:ended` (new) | `{hostName, roundNumber, scores}` — the host ended the game |
| `player:removed` (new) | `{lobbyCode, hostName, until}` — only to the removed player |

- Times are server times in ms. `serverNow` lets a client correct its own clock.
- `deviceId` is never sent to other players and is only used for §5.5.
- Every new event is checked as in §3: type, host rights, and the phase in which it is allowed.
- A refused `lobby:join` also gives a `reason` (`name_taken`, `full`, `locked`, `removed`, `closed`,
  `too_many_tries`), so the client can show the right screen.

### 5.16 Order of building
Each step works on its own. Server and website of a step go live together, because the protocol
changes; restarting the server ends running games (§2).
1. Phases and pauses, turn timer (5.1, 5.2), on the current screens.
2. Settings, who can join, host tools, seat time (5.3–5.6).
3. Looks, seat order, suits, invite link, returning (5.7–5.10).
4. The new screens: start, lobby and windows, then the game screen in the jazz club, then the
   other rooms and the compact table. Test motion on a real mid-range phone first.
5. Bot levels, stats, awards, record (5.11–5.13), sound and the reading aids (5.14).
