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
| `game:rejoin` | `lobbyCode, token` | `playerId, chat` plus — `phase:'lobby'`: `lobbyCode, players, host, settings, lastResult` · `phase:'game'`: `gameState, hand, settings, endTime` · finished: `{success:false, ended:true, winner}` |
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

### 5.1 Stages and pauses (replaces the 3 s in §2.3)
The server decides when the game waits, so everybody sees the same moment. `gameState.stage`:

| Stage | What happens | Length |
|---|---|---|
| `reveal` | After a Liar call: spotlight, cards turn over, ribbon | 3.5 s |
| `result` | New scores and pot, and "Next round in 3 s" | 3 s |
| `seats` | Dealer's card: new round, new order, table card. Hands are dealt at the start of this stage | 2.5 s |
| `playing` | The current player can act; the turn timer runs | — |
| `timeup` | Timed game with a tie: "Time's up" | 3 s |

- Liar call: `reveal` → `result` → `seats` → `playing`, about 9 s together.
- Round without a call: `result` → `seats` → `playing`.
- First round of a game: `seats` → `playing`.
- Last round: `reveal` → `result`, then `game:won`. The client no longer waits by itself. In that
  `result` the text is "The result follows" instead of "Next round in 3 s".
- Scores and pot in `gameState` change at the start of `result`, not of `reveal`, so nobody sees
  the outcome before the cards turn over. The reveal event does carry the new scores; clients
  show them from `result` on.
- The dealer's card replaces the round banner; there is only one notice per round.
- Only in `playing` can someone play or call Liar; in every other stage `game:play` and
  `game:callLiar` are refused. Chat, leaving, rejoining and the host tools always work.
- Bots and the turn timer start at `playing`.
- Someone who joins or rejoins during a pause sees what the others see: `gameState` carries the
  last reveal until the next round is dealt. Someone who joins before the deal is dealt in.
- A player who leaves during a pause is removed at once; the pause is not cut short.
  If that ends the game, a `reveal` or `result` that is showing is finished first.
- **Timed game:** the clock keeps running during the pauses.
  - Time runs out during `reveal` or `result`: the stage is finished, no new round is dealt.
  - Time runs out during `seats`: the stage is finished, but the round is not played.
  - Time runs out during `playing`: the round stops at once, without points, as today.
  - Then a sole leader wins at once. With a tie: `timeup` → `seats` → `playing` among the leaders.
- Reduce motion changes how a pause looks, not how long it takes.

### 5.2 Turn timer
- Off, 30 s or 60 s per turn. The clock starts with the turn and is part of `gameState`.
- When it runs out the server plays **one random card** for that player, as it does for a
  disconnected player. Everyone sees that it happened. Only the player sees which card it was.
- A disconnected player always gets 15 s **within their turn**: counted from the start of the turn,
  or from the moment the connection drops if that happens during the turn. If the turn timer
  runs out earlier, that counts. Reconnecting doesn't restart the turn timer.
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

- The Bots setting is only shown once the bot levels exist (step 5 in §5.17). Until then every bot
  plays as today.
- A new table asks for name, look and game. The rest is set in the lobby.
- Only the host changes settings; everyone sees them. In the lobby all four can be changed,
  during a game only the turn timer and who can join.
- Settings stay for a rematch.

### 5.4 Who can join
- **Open:** in the public list. **Private:** only with the table code or the link; never in the
  list. **Locked:** nobody new, also not with the code or the link.
- The table code is the only key; there is no separate password.
- Whoever still has a seat, or whose seat is still held (§5.6), can always rejoin, also at a locked
  table. Coming back later is covered in §5.9. The host can still add bots at a locked table.
- The public list shows open tables only, also running and full ones: code, game, players, and
  waiting or round number. Order: waiting with a free seat, running with a free seat, full.
  The client refreshes it every 5 s while it is on screen. (filled in)
- Limit on wrong codes: 10 per minute per connection and 60 per minute per network address, then
  a minute's wait. Joining, the invite page and rejoining all count. This makes guessing a private
  code much harder, not impossible. (filled in)

### 5.5 Host tools
All of these work in the lobby and during a game, unless stated otherwise. During a game the turn
timer, who can join, "Let a bot play" and "End the game" are in the ⋯ menu. The host taps or
clicks a player for the rest: at the table, in the turn order or in the compact list. Bots and
the host themself have no options.
- **Make someone the host:** a connected human at the table. The new host is told who made them the
  host; the old host sees that they no longer have the tools.
- **Remove a player:** the seat is free at once, as if they left (§2.1). They are told who
  removed them and can come back after **10 minutes** at the earliest, as a new player. This is
  checked with a random device id that the browser keeps, so it is not watertight. Bots are
  removed without a waiting time, and only in the lobby. The host can't remove themself.
  - The app asks first, and says that the player loses their points and can come back in 10 minutes
    at the earliest. Afterwards everyone at the table sees that the player was removed.
  - If removing someone during a game leaves fewer than two players, the game ends **without a
    winner**, as with "End the game for everyone". The host can't win by removing the others. The
    question says this too.
- **Let a bot play** (during a game, only for a human who is offline). The host gets the question
  when someone drops out, and it stays in the menu and in that player's options.
  - The bot plays with that player's cards, name, look and points, at the table's bot level.
  - The seat is then kept until the game ends; the 120 s no longer count.
  - A player who returns gets the seat back at once. If it is their turn, the turn timer starts
    again. (filled in)
  - The seat can win. If the player is still away at the end, the normal seat time of the lobby
    starts (§5.6).
- **End the game for everyone:** the game stops without a winner, awards or record. Everyone goes
  back to the lobby with the same settings, bots and chat.
- **The host changes** when the host leaves, is removed, or has been offline for **30 s**, in the
  lobby, on the result screen and during a game. The first connected human in join order becomes
  host and is told so.
  - The old host keeps the seat, but doesn't become host again by coming back. The new host can
    hand the role over.
  - If no other human is connected, the host stays host until one is.
- **Nobody connected:** the table stays for 120 s during a game, or 3 minutes in the lobby, counted
  from the moment the last human is gone; also when a bot plays for someone. Then it closes.
  (filled in)

### 5.6 Seat time
- In the lobby and on the result screen a seat is held for **3 minutes** (today 60 s).
- During a game it stays 120 s, unless a bot plays for that player.
- Everyone sees how much longer an offline player's seat is held.
- An offline host loses the host role sooner than the seat (§5.5), so others can start.

### 5.7 Looks
- A look is a hat (fedora, bowler, top hat, cloche, flat cap, boater, beret, flapper) and a colour
  (gold, red, teal, blue, green, purple, orange, cream).
- A colour is unique at the table; hats are not. If your colour is taken by a human you get the
  first free one and are told so. In the lobby a bot gives its colour up and takes a free one.
- During a game nobody's colour changes: someone who joins then gets a free colour, also if a bot
  has theirs.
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
- **A seat somewhere else:** if this browser still has a seat at another table, the page says so
  ("You still have a seat at table K7Q2X. If you sit down here, you lose that seat and your
  points.") and offers Rejoin. When that table is still in the lobby, the points are left out.
  New table and Join with a code do the same. Whoever goes on gives up the old seat, also when that
  seat belonged to an earlier connection (`giveUp` in §5.15; adds to §2).
- The website needs a redirect rule so that `/j/…` opens the app.

### 5.9 Returning to a game (changes the client behaviour in §2.1)
- Reloading the page goes straight back to the table, as today.
- Opening the app again shows the start screen with "Your game is still on" and Rejoin, as long as
  you can come back. (filled in: the difference is whether the browser tab is the same)
- **When you can come back to a running game:**
  - your seat is still held, or a bot plays for you: always, with your cards;
  - your seat time ran out: only while there is a free seat and the table isn't locked. You keep
    your points and get cards from the next round (as in §2.1);
  - you left, or the host removed you: only as a new player (§5.5).
- If the game ended while you were away you see the result first, then the lobby or the menu.

### 5.10 Seats and turn order (adds to §2.5)
- The next player in turn order sits on your left. From left to right the opponents sit in the
  order in which they play after you. Seats change every round, with the dealer's card.
- If you have no turn number yourself, the opponents sit from left to right by turn number.
- Players without a turn number always come after the others, on the right.
- Someone who joined during a round or watches a tiebreak has no turn number and shows "next
  round" or "watching".
- The Call Liar button shows what is at stake: right is +1 plus the pot, wrong is −1.
  With 0 points it says "Wrong 0", because scores never go below 0. The question before a call
  (§5.14) says the same.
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
- **Private:** your own bluffs, how many got away, and the rows of bluffs that were not caught
  (§5.13). Other players never receive these numbers, also not after the game. A play is a bluff
  when it was not truthful (§1.4), also when a random card or a bot played for you.
- Three awards do say something about bluffing, but without a number: Liar of the Night, Choirboy
  and Poker Face. The app never shows their minimums, because those would give a number away.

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
- After a game the client reads its own numbers with `game:stats`. For the longest row it needs the
  row at the start, the row at the end and the longest one in that game, because a row can go on
  in the next game.
- A game is added when you see the result. If you only come back after your seat is gone, the game,
  the win and the awards still count, but not the calls and bluffs. `gameId` prevents counting
  twice. (filled in)
- Every game that ended with a winner while you had a seat counts once, also against bots only.
  Games you left, were removed from, or that the host ended don't count.
- Only the awards that were shown count. (filled in)
- "Erase my record" asks first and can't be undone.

### 5.14 Settings on the device
Each player has their own; they are remembered in the browser. The server doesn't get them.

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
- Your name and look are remembered on the device too; those are sent when you create or join a
  table.

**On every screen size** (drawn at 375 × 667 and 320 × 568; on its side at 844 × 390,
667 × 375 and 568 × 320)
- A menu or window is never taller than the screen. Its title and close button stay in view and the
  rest scrolls. If there is more below, a small arrow at the bottom shows it.
- In the lobby, on the result screen, and on "New table", "Join a table" and the invite page the main
  button stays in view at the bottom. The rest scrolls, with the same small arrow. The notice about a
  seat at another table (§5.8) stands right above the button.
- If the notice and the buttons (with the arrow) would take more than 40 % of the height, the notice
  moves to the top of the page and scrolls along. It is still the first thing you see, and only the
  buttons stay at the bottom. This is so on the smallest phone and with larger text.
- On a phone on its side these pages, "The game has started" and the menu use the width: two columns,
  and the buttons in one row. The notice stands beside the buttons if the screen is at least 740 px
  wide and the text size is Standard; otherwise it stands at the top of the page.
- During a game on its side the table is on the left, with the code, your cards and the buttons on the
  right. On a screen less than 740 px wide the compact list takes the place of the table, also if
  "Whole table" is chosen, because names and points would be too small. Messages, a new chat message
  too, then stand above your cards and show only their first line.
- On a phone on its side other windows are at most 440 px wide and stand at the bottom in the middle.
  Beside the whole table, messages stand at the bottom of it. Neither covers another player there.
- With larger text the choices in the menu go under their label when they no longer fit beside it, and
  boxes with text grow with it.
- Names can have 20 characters. A menu with a name in it gets wider without covering the table
  settings, or uses two lines on a phone.
- On the compact table a message ("Max was removed", "Sanne is the host now") stands between the
  list and your cards, so it never covers the table card or your cards. The name is only in its
  first line, except in "You are the host now", which says who made you the host. On a small phone it
  shows only the first line. When the host tools are new to you, the ⋯ button is lit. If a chat
  message is there, the other message goes first.

### 5.15 Protocol changes
**Client → server**
| Event | Arguments | Success response |
|---|---|---|
| `lobby:create` | `playerName, {settings, look, deviceId, giveUp?}` | as today, plus `look, settings` |
| `lobby:join` | `lobbyCode, playerName, {look, deviceId, giveUp?}` | as today, plus `look` |
| `lobby:preview` | `lobbyCode, {deviceId}` | `status` (`waiting`, `running`, `full`, `locked`, `closed`, `removed`), `hostName, settings, seatsFree, roundNumber, players[{name, look, isBot}], until, serverNow` — only what §5.8 allows |
| `lobby:settings` | `{…changed settings}` (host) | — (`lobby:updated` or `game:state` follows) |
| `lobby:look` | `look` (waiting lobby) | `look` |
| `lobby:makeHost` | `playerId` (host) | — |
| `lobby:removePlayer` | `playerId` (host) | — |
| `game:botTakeOver` | `playerId` (host) | — |
| `game:end` | — (host) | — |
| `game:stats` | — | `players[{id, cardsPlayed, caught, callsRight, calls}], rounds, calls, biggestPot{playerId, points}, own{bluffs, uncaught, rowStart, rowEnd, rowLongest}` |

`lobby:list` returns open tables only, and per table also `mode, timedMinutes`.

**Server → client**
| Event | Change |
|---|---|
| `game:state` | adds `stage, stageEndsAt, turnEndsAt, hostId, reveal, serverNow`; players add `look, botPlaying, seatHeldUntil`. Also in `game:started`, `game:timeUp` and `game:rejoin` |
| `lobby:updated` | `settings` with all four settings, `serverNow`; players add `look, seatHeldUntil`. `lastResult` adds `gameId, awards` |
| `game:hand` | cards are `{id, rank, suit}` instead of numbers |
| `game:liar:revealed` | cards as above; adds `accusedId, callerId, bonusBefore, bonusAfter, lastRound` |
| `game:round:noLiar` | adds `bonusAfter, lastRound` |
| `game:autoPlayed` | adds `reason` (`offline`, `timeout`); only the player themself also gets `card` |
| `game:won` | adds `gameId, awards[{award, playerId, value?}]`; `value` only where a number is shown. `finalScores` adds `look` |
| `game:rejoin`, game finished | `winner` becomes the full `game:won` payload |
| `game:timeUp` | sent at the start of `timeup` |
| `player:left` | adds `reason` (`left`, `removed`, `expired`) |
| `game:ended` (new) | `{reason, hostName, roundNumber, scores}` — no winner; `reason` is `host_ended` or `player_removed` (too few players left) |
| `player:removed` (new) | `{lobbyCode, hostName, until}` — only to the removed player |

- `giveUp` is `{lobbyCode, token}` of a seat this browser still has at another table. The server frees
  that seat after the new one is taken.
- `lastRound` is true when the result comes next.
- `gameState.stage` is something else than the `phase` in the answer to `game:rejoin` (`lobby` or
  `game`), which stays.
- Times are server times in ms. `serverNow` lets a client correct its own clock.
- `deviceId` is never sent to other players and is only used for §5.5.
- Every new event is checked as in §3: type, host rights, and the stage in which it is allowed.
- A refused `lobby:join` also gives a `reason` (`name_taken`, `full`, `locked`, `removed`, `closed`,
  `too_many_tries`), so the client can show the right screen.

### 5.16 Changes to today's rules
- **Waiting players count** (§2.1, "≤ 1 player remains"): the game only ends when fewer than two
  players are left at the table, including those who wait for the next round. If one player is
  left in the round and others wait, the round stops without points and a new round starts with
  everyone. In a tiebreak only the tied players count, as today.
- **Names stay taken** (§2): the name of a player whose seat time ran out stays taken as long as
  that player can still come back (§5.9), so a table never has the same name twice.

### 5.17 Order of building
Each step works on its own. Server and website of a step go live together, because the protocol
changes; restarting the server ends running games (§2).
1. Stages and pauses, turn timer, the changed rules, and the new host after 30 s (5.1, 5.2, 5.16,
   part of 5.5), on the current screens.
2. Settings without the bot levels, who can join, host tools, seat time (5.3–5.6), on the current
   screens.
3. Looks, seat order, suits, invite link, returning (5.7–5.10).
4. The new screens: start, lobby and windows, then the game screen in the jazz club, then the
   other rooms and the compact table. Test motion on a real mid-range phone first.
5. Bot levels with their setting, stats, awards, record (5.11–5.13), sound and the reading aids
   (5.14).
