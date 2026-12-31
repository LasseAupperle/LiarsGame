# Liars Game — Project Plan & Status

> **Rules, server behaviour and the socket protocol live in [docs/SPEC.md](docs/SPEC.md)** —
> the single source of truth. Every change goes **spec → code → this plan** (see `CLAUDE.md`).
> This file tracks status, backlog and history only.

Last updated: 2026-12-31

---

## Overview

Multiplayer bluffing card game for 2–4 players (see SPEC §1).

| Part | Stack | Hosting |
|---|---|---|
| Frontend | React 18 + Vite 5 + Zustand 4, PWA (vite-plugin-pwa) | Netlify — auto-deploys on push to `main` |
| Backend | Node + Express + Socket.IO 4, in-memory state | Render — deployed by GitHub Actions via deploy hook (needs secret, see DEPLOYMENT.md) |
| Tests / CI | `node:test` unit + Socket.IO integration tests | GitHub Actions (backend tests + frontend build) |

---

## Code map

```
backend/src/
  server.js              listener (PORT)
  app.js                 createApp(): Express + Socket.IO, CORS
  config.js              timings: grace periods, auto-play delay (env-overridable)
  game/                  pure game logic — Deck, Player, rules, GameEngine
  events/lobbyEvents.js  create/join/leave/start/list, presence, rejoin
  events/gameEvents.js   game:play, game:callLiar
  events/chatEvents.js   chat:send, rate limit, bot banter
  events/gameFlow.js     shared progression: liar resolution, round end, victory, turn timer
                         (bots + disconnected auto-play), removal, timed mode
  game/BotBrain.js       bot decisions (pure, unit-tested)
  store/                 lobbyStore, sessionStore (GameEngine per lobby), presenceStore
  utils/                 validate, logger, generateLobbyCode
backend/test/            rules/engine unit tests, socket + presence integration tests

frontend/src/
  App.jsx                routes by status: lobby | playing | won
  store/                 gameStore (game state + stored session), uiStore, socketStore (connection + auto-rejoin)
  hooks/                 useGame (combined), useGlobalGameEvents (game:started, hands, chat),
                         useSocket, useSound, useKeyboardShortcuts, useHapticFeedback
  pages/                 LobbyPage, GamePage
  components/Lobby/      LobbyCreate, LobbyJoin, LobbyBrowse, LobbyRoom
  components/Game/       GameBoard → PokerTable (PlayerSeat, TableCenter, DiscardPile, ScoreStrip,
                         SelfArea → PlayerHand + ActionButtons + RulesModal), RoundTransition,
                         GameTimer, GameWon, DisconnectBanner
  components/Shared/     Header, NetworkStatus, VolumeControl, KeyboardShortcutsHelp, Toasts, ChatPanel
  features.css           styles for toasts, chat, bots, rematch (kept apart from AppStyles.css)
frontend/src/store/__tests__/, components/__tests__/  Vitest unit and component tests
frontend/e2e/            Playwright end-to-end tests (playwright.config.js starts both servers)
frontend/public/         manifest.json, icons/, assets/cards, assets/sounds
```

---

## Status — what works

- Lobby: create (standard / short / timed), join by code, browse, leave; host transfer.
- Game: private hands, play 1–3 cards, liar call by the next player, reveal animation,
  no-liar round resolution, shared bonus pot, tiebreak, timed mode with countdown.
- Server enforces all turn rules and validates every payload (SPEC §3).
- Reconnection: auto-rejoin on reconnect and page reload, grace periods in lobby and game,
  auto-play for a disconnected current player, late-rejoin sees the result (SPEC §2.1).
- Poker-table UI with card art, sounds + volume, keyboard shortcuts, card hiding, rules modal.
- PWA installable (manifest + icons + service worker).
- Bots for solo play / filling a table; rematch in the same lobby; lobby/game chat.
- Tests: backend (unit, socket integration, presence, bots, chat), frontend unit (Vitest) and
  e2e (Playwright); CI on every push.

---

## Backlog

### New design (SPEC §5, drawings on the design canvas)
- [x] Drawings: host tools during a game, and the notice "You still have a seat at another table".
- [ ] 1. Stages and pauses, turn timer, new host after 30 s offline, waiting players count, no
      double names (SPEC §5.16).
- [ ] 2. Table settings (without bot levels), who can join, host tools, seat time.
- [ ] 3. Looks, seat order, suits, invite link, returning to a game.
- [ ] 4. New screens: start, lobby and windows, game screen in the jazz club, other rooms, compact.
- [ ] 5. Bot levels, stats, awards, record, sound, reading aids.

### UI pass (owner: Lasse)
- [ ] Show the bonus pot (`gameState.bonus` → `useGame().bonus`).
- [ ] Spectator view (`players[].spectator`; status `spectating` is never set — decide if needed).
- [ ] Remove CSS left over from deleted components in `AppStyles.css`.
- [ ] Bonus/score reveal: `game:liar:revealed.bonusPaid` is available.

### Gameplay / backend
- [ ] Play-test tiebreak and timed-mode tiebreak end to end with real players.
- [ ] Pause the game during a reveal: step 1 of the new design. Until then the round notice covers
      every reveal except the last.

### Infra
- [ ] Major updates of the frontend build and test tools (vite 8, vitest 5, jsdom 31). The
      remaining `npm audit` warnings are only in those tools, not in the app players load.
- [ ] Add the `RENDER_DEPLOY_HOOK_URL` secret in GitHub (workflow is ready, see DEPLOYMENT.md)
      and turn Render's own Auto-Deploy off.
- [ ] Free Render instances sleep → first connect can take ~30–60 s. Consider a keep-alive
      ping or a paid instance before play-tests.

---

## Infra notes

- **Netlify** auto-deploys on every push to `main`.
- **Render**: its own "On Commit" never triggered. `.github/workflows/deploy-backend.yml` runs
  the tests and calls a Render Deploy Hook on pushes to `main` touching `backend/` — once the
  `RENDER_DEPLOY_HOOK_URL` secret is set. Until then: Render dashboard → *Manual Deploy*.
- In-memory store: restarting/redeploying Render ends all active games and lobbies.

---

## Changelog

### 2026-12-31 (9)
- **All drawings of the new design are approved**, now also the host tools, small phones and phones on
  their side. Next: step 1 of the backlog (SPEC §5.17).

### 2026-12-31 (8)
- **4 more mistakes in the new drawings fixed**, all for phones on their side. On a small phone on its side
  the game now uses the compact list beside your cards. The lobby and the result keep their main button
  in view on small phones, upright and on the side. 17 new screens. Rules in SPEC §5.14. Drawings and
  text only, no code changed.

### 2026-12-31 (7)
- **8 more mistakes in the new drawings fixed**, mostly for phones on their side and larger text. 12 new
  screens: small phones on their side, "Join a table", "The game has started", messages and windows on
  their side, larger text, and "You are the host now" on the compact table. Rules in SPEC §5.14.
  Drawings and text only, no code changed.

### 2026-12-31 (6)
- **9 more mistakes in the new drawings fixed**, for larger text, long names, the smallest phone and a
  phone on its side. Rules in SPEC §5.14. Drawings and text only, no code changed.

### 2026-12-31 (5)
- **9 mistakes in the new drawings fixed**: the host menu and the "seat at another table" notice now
  work on small phones, long names fit, and messages no longer cover the table card on the compact
  table. New rules for small screens in SPEC §5.14. Drawings and text only, no code changed.

### 2026-12-31 (4)
- **The last missing screens are drawn**: host tools during a game (menu, tapping a player, removing,
  handing over) and the notice about a seat at another table. The spec says where to find them.

### 2026-12-31 (3)
- **18 mistakes and gaps in the new spec fixed** (SPEC §5). Among others: removing players can't
  make the host win, a new host after 30 s offline, waiting players keep the game going, clear
  rules for a timed game in a pause and for coming back. Text only, no code changed.

### 2026-12-31 (2)
- **Spec for the new design** (SPEC §5, new marker **[PLANNED]**): pauses, turn timer, table
  settings, who can join, host tools, looks, invite link, bot levels, stats, awards, record,
  device settings, protocol changes and the order of building. Text only, no code changed.

### 2026-12-31
Bugs found in the design review (`docs/design/REVIEW.md`, part E), each with a test.
- **Players who left no longer count** (SPEC §1.7): they can't win a timed game or keep a
  tiebreak going. `players[].left` is part of `gameState`.
- **One table at a time** (SPEC §2): creating or joining another table gives up the old seat;
  it is kept when the new table refuses you.
- **Result screen** (SPEC §2.1, §2.3): a dropped connection there takes the seat back, so the
  rematch still works. The last reveal stays on the table for 3 s before the result.
- **Table** (SPEC §2.5): the first play of a round is no longer wiped; "Time's up" is shown in a
  tiebreak; players who left have no seat or score line; turn numbers follow the turn order;
  Call Liar is not offered on your own play; the offline notice can't stick.
- **Shortcuts** ignore Ctrl, Cmd and Alt. **Guests** see the game mode (`lobby:join` returns
  `settings`). **Leaving** a table keeps your sound settings.
- **Server memory:** tokens, results and chat limits are cleaned up when no longer needed.
- **Packages:** backend `npm audit` is at 0 (was 13); `uuid` and the unused `react-router-dom`
  are removed; safe updates in the frontend.

### 2026-11-08 (2)
- **Toasts** replace every `alert()` (`uiStore.showToast` / `toast()`, `components/Shared/Toasts.jsx`);
  `game:autoPlayed` and `player:left` now show a toast. New feature styles live in
  `frontend/src/features.css`, separate from `AppStyles.css`.
- **Round participants** (SPEC §1.2): only players dealt into a round score from it — mid-game
  joiners and restored players no longer get "+1 for others" while sitting out. Turn order now
  uses an unbiased Fisher-Yates shuffle (was `sort(() => Math.random() - 0.5)`).
- **Security: secret rejoin token** (SPEC §2.1). `playerId` is broadcast to everyone, yet it
  was also the only credential for `game:rejoin` — any player could take over another's seat
  and see their hand. Create/join now return a separate secret `token`; rejoin and
  checkRejoin take the token. Leaving on purpose invalidates it. Old stored sessions (without
  a token) simply go back to the menu.
- **Bots** (SPEC §2.2): host adds/removes bots in a waiting lobby (🤖 slot / × in the lobby
  room) for solo play or to fill a table; a human joining a full lobby takes a bot's seat.
  `game/BotBrain.js` decides moves from what the bot's seat can know (card counting odds,
  bonus-weighted liar calls, occasional bluffs); bots act after 1–2.5 s. Host is always a
  human (UI now uses the server's `host`, not `players[0]`); a game with no humans left ends.
  `events/gameFlow.js` now owns liar resolution and the unified turn timer (`scheduleTurn`).
- **Rematch** (SPEC §2.3): a won game sends the lobby back to `waiting` (same code, settings,
  bots, players who stayed) with `lastResult`; `game:won` carries `finalScores` + `rematch`.
  Result screen offers Rematch / Leave; `game:started` is now handled app-wide
  (`hooks/useGlobalGameEvents.js`) so players still on the result screen are dealt in.
- **Chat** (SPEC §2.4): `chat:send` / `chat:message` in lobby and game (spectators too),
  1–200 chars, 5 msgs / 10 s per player, last 50 kept per lobby and returned on join/rejoin,
  survives rematch. Bots occasionally comment after liar calls. UI: floating 💬 button with
  unread badge, panel with quick-reaction emoji (`components/Shared/ChatPanel.jsx`).
- **Frontend tests:** Vitest (`npm test`) for gameStore/uiStore and socketStore auto-rejoin
  (mocked socket); Playwright e2e (`npm run test:e2e`) — two-player game with chat and a
  mid-game reload, and a full solo game vs 3 bots ending in a rematch. CI runs both.

### 2026-11-08
- Added `docs/SPEC.md` (source of truth) and `CLAUDE.md` (spec-first workflow).
- **Server-side rule enforcement** (SPEC §3):
  - Removed the unauthenticated `game:nextTurn` event (let anyone skip anyone's turn).
  - `game:callLiar`: only the current player may call; spectators can't.
  - `game:play`: card indices must be 1–3 distinct valid integers, checked before the hand
    is touched (bad requests used to silently delete cards); spectators can't play.
  - Game events must target the socket's own lobby.
  - Validation of names (trimmed, 1–20 chars), lobby codes, game settings, rejoin payloads.
  - Lobby codes are guaranteed unique.
  - Rejoin restores `socket.data.playerName` (disconnect notices showed `undefined`).
- **Rules decisions** (SPEC §1.5, §1.6, §2):
  - Bonus is now **one shared pot**: +1 per no-liar round, a correct call pays +1 + pot,
    pot −1 (min 0) after any call. Replaces the old per-player bonus (which paid the caller
    the *accused's* bonus). Exposed as `gameState.bonus`; `players[].bonusModifier` removed.
  - Final play of a round stays unchallengeable (documented, deliberate).
  - Duplicate names in a lobby are rejected (case-insensitive).
  - `scoreDeltas` now lists every changed player with the real (clamped) change.
  - In-game rules modal text updated to match.
- **Tests & CI:** `cd backend && npm test` (node:test, no extra framework) — unit tests for
  rules/Deck/Player/GameEngine plus Socket.IO integration tests against a real server.
  `server.js` split into `app.js` (`createApp()`) so tests can start it on a random port.
  GitHub Actions runs backend tests + frontend build on every push/PR.
- **Reconnection overhaul + disconnected-player timer** (SPEC §2.1):
  - Server tracks each player's *latest* socket; a stale socket's late disconnect no longer
    starts a grace timer (this kicked actively-playing mobile players after ~2 min).
  - Waiting-lobby disconnects get a 60 s grace period instead of instant removal
    (switching apps to share the code used to silently drop you from the lobby).
  - Disconnected current player: server auto-plays 1 random card after 15 s (`game:autoPlayed`).
  - `lobby:leave` in a running game removes the player immediately (was a ghost that stalled the game).
  - Removal no longer shifts the turn to the wrong player; turn passes to next player with cards.
  - Rejoin works for lobby and game (`phase`), returns settings + `endTime`; removed players
    can come back (dealt in next round); tiebreak spectators stay spectators; finished games
    return `ended + winner` for 10 min. Repeated disconnects no longer stack timers.
  - `connected` flag on players in `lobby:updated` and `gameState`; `lobby:updated` includes `host`.
  - Client: reconnects forever, auto-rejoins on every reconnect **and on page load**, reconnects
    when the tab becomes visible, stays on the game screen while reconnecting (banner instead of
    full-screen "Connecting…"), ack callbacks fail fast while offline, stored session cleared when
    a game ends.
  - Backend refactor: `events/gameFlow.js` (round/turn progression shared by all events),
    `store/presenceStore.js`, `config.js` (timings, overridable via env).
- **PWA & cleanup:**
  - Added PWA icons (`frontend/public/icons/`, source `icon.svg`; 192/512 + maskable,
    apple-touch, favicon). The app was not installable before: every icon was a 404.
  - Removed the missing screenshot entries from the manifest and the duplicate inline
    service-worker registration (the Vite PWA plugin injects `registerSW.js`).
  - Deleted unused components (CardDisplay, CardVisibilityToggle, Modal, PlayHistory,
    PlayerPanel, ScoreBoard, SoundToggle), the no-op swipe hook, `ICON_SETUP.html`, and the
    unused `axios` / `redis` dependencies. Their CSS in `AppStyles.css` is left for the UI pass.
  - Bonus pot, spectator and connection state are available to the UI via the store
    (`bonus`, `players[].spectator`, `players[].connected`) — display is part of the UI pass.
- **Docs rewrite:** README, DEPLOYMENT, PRODUCTION_CHECKLIST, sub-READMEs and env examples now
  match the code; this plan is status/backlog/changelog only, rules live in SPEC.
  `CORS_ORIGIN` now really accepts a comma-separated list (and also applies to Express).
- **Backend auto-deploy:** `deploy-backend.yml` (tests → Render Deploy Hook) on push to `main`.
