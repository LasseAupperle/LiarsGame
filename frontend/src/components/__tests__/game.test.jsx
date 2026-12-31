/**
 * What the table shows (SPEC §2.1, §2.3, §2.5): the real components on the real stores,
 * with a fake socket that replays server events.
 */
import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest';
import { act } from 'react';
import { createRoot } from 'react-dom/client';

const fake = vi.hoisted(() => ({ socket: null }));

vi.mock('socket.io-client', () => ({
  default: () => {
    const handlers = {};
    fake.socket = {
      connected: true,
      emitted: [],
      on(ev, fn) { (handlers[ev] ||= []).push(fn); },
      off(ev, fn) { handlers[ev] = (handlers[ev] || []).filter(h => h !== fn); },
      connect() {},
      disconnect() {},
      emit(ev, ...args) { this.emitted.push([ev, ...args]); },
      fire(ev, ...args) { (handlers[ev] || []).forEach(h => h(...args)); },
    };
    return fake.socket;
  },
}));

const { default: App } = await import('../../App');
const { default: useSocketStore } = await import('../../store/socketStore');
const { default: useGameStore } = await import('../../store/gameStore');
const { default: useUIStore } = await import('../../store/uiStore');

globalThis.IS_REACT_ACT_ENVIRONMENT = true;

let root, box;
const $ = (sel) => box.querySelector(sel);
const $$ = (sel) => [...box.querySelectorAll(sel)];
const server = (ev, data) => act(async () => { fake.socket.fire(ev, data); });
const wait = (ms) => act(async () => { vi.advanceTimersByTime(ms); });
const press = (key, extra = {}) => act(async () => {
  window.dispatchEvent(new KeyboardEvent('keydown', { key, bubbles: true, ...extra }));
});
const sent = (ev) => fake.socket.emitted.filter(e => e[0] === ev);

const player = (id, more = {}) => ({
  id, name: id.toUpperCase(), mainScore: 3, spectator: false, left: false, connected: true, cardsLeft: 5, ...more,
});
const state = (more = {}) => ({
  roundNumber: 1, winningCard: 1, currentPlayerId: 'me', turnOrder: ['me', 'ann', 'bob'], bonus: 0,
  playHistory: [], players: [player('me'), player('ann'), player('bob')], ...more,
});
const play = (id, n = 1) => ({ playerId: id, playerName: id.toUpperCase(), cardsPlayed: n, claim: '' });
const reveal = {
  truthful: false, isLiarCorrect: true, cardsPlayed: [2], accusedName: 'ANN', callerName: 'ME',
  scoreDeltas: { me: 1 }, scores: [{ id: 'me', name: 'ME', mainScore: 20 }], bonusPaid: 0,
};
const won = { winnerId: 'me', winnerName: 'ME', finalScore: 20, finalScores: [player('me')], rematch: true };

beforeEach(async () => {
  vi.useFakeTimers();
  window.matchMedia ||= () => ({ matches: false, addEventListener() {}, removeEventListener() {} });
  vi.stubGlobal('Audio', class { play() { return Promise.resolve(); } });
  localStorage.clear();
  useSocketStore.setState({ socket: null, connected: false });
  useUIStore.setState({ soundEnabled: true, volume: 1 });
  useUIStore.getState().reset();
  useGameStore.getState().reset();
  box = document.body.appendChild(document.createElement('div'));
  root = createRoot(box);
  await act(async () => { root.render(<App />); });
  await server('connect');
  const g = useGameStore.getState();
  await act(async () => {
    g.setGameCode('ABCDE'); g.setPlayerId('me'); g.setSessionToken('tok'); g.setPlayerName('ME');
    g.acceptGameState(state()); g.setMyHand([1, 2, 3, 1, 2]); g.setStatus('playing');
  });
});

afterEach(async () => {
  await act(async () => { root.unmount(); });
  box.remove();
  vi.useRealTimers();
});

describe('end of the game', () => {
  it('shows the last reveal for 3 seconds, then the result', async () => {
    await server('game:state', state({ playHistory: [play('ann')] }));
    await server('game:liar:revealed', reveal);
    await server('game:won', won);
    expect($('.liar-result-banner')?.textContent).toContain('BLUFFING');
    expect($('.game-won-overlay')).toBeNull();
    expect($$('.action-buttons button')).toHaveLength(0);
    await press('l');
    expect(sent('game:callLiar')).toHaveLength(0);
    await wait(2900);
    expect($('.game-won-overlay')).toBeNull();
    await wait(200);
    expect($('.game-won-overlay')).not.toBeNull();
  });

  it('shows the result at once when there was no reveal', async () => {
    await server('game:won', won);
    expect($('.game-won-overlay')).not.toBeNull();
  });

  it('does not pull you out of a rematch that started during the reveal', async () => {
    await server('game:state', state({ playHistory: [play('ann')] }));
    await server('game:liar:revealed', reveal);
    await server('game:won', won);
    await server('game:started', { lobbyCode: 'ABCDE', gameState: state(), settings: { mode: 'short' }, endTime: null });
    await wait(4000);
    expect($('.game-won-overlay')).toBeNull();
    expect($('.game-board')).not.toBeNull();
  });
});

describe('new round', () => {
  it('keeps a play that was made while the round notice was up', async () => {
    await server('game:state', state({ playHistory: [play('ann')] }));
    await server('game:liar:revealed', reveal);
    await server('game:state', state({ roundNumber: 2, currentPlayerId: 'bob' }));
    expect($('.round-transition-card').textContent).toContain('Round 2');
    await server('game:state', state({ roundNumber: 2, playHistory: [play('bob', 2)] }));
    await wait(2100);
    expect($('.round-transition-card')).toBeNull();
    expect($('.table-player-label').textContent).toBe('BOB played 2');
  });

  it('clears the old round when nobody has played yet', async () => {
    await server('game:state', state({ playHistory: [play('ann')] }));
    await server('game:liar:revealed', reveal);
    await server('game:state', state({ roundNumber: 2 }));
    await wait(2100);
    expect($('.waiting-first-play')).not.toBeNull();
  });

  it("shows Time's up instead of the round notice in a timed tiebreak", async () => {
    await server('game:state', state({ playHistory: [play('ann')] }));
    const next = state({ roundNumber: 2 });
    await server('game:timeUp', { tiebreak: true, gameState: next });
    await server('game:state', next);
    expect($('.round-transition-card').textContent).toContain("Time's Up!");
    await wait(2100);
    expect($('.waiting-first-play')).not.toBeNull();
  });
});

describe('seats', () => {
  it('gives no seat or score line to someone who left', async () => {
    await server('game:state', state({
      turnOrder: ['bob', 'me', 'ann'],
      players: [player('me'), player('gone', { left: true, spectator: true }), player('ann'), player('bob'), player('new', { cardsLeft: 0 })],
    }));
    const seat = (pos) => $(`.tg-${pos} .seat-name`)?.textContent.trim();
    expect([seat('left'), seat('top'), seat('right')]).toEqual(['BOB', 'ANN', 'NEW']);
    expect($$('.tg-left .turn-badge, .tg-top .turn-badge, .tg-right .turn-badge').map(e => e.textContent)).toEqual(['#3', '#1']);
    expect($('.score-strip').textContent).not.toContain('GONE');
  });

  it('drops the offline notice when the game state says the player is back', async () => {
    await server('player:disconnected', { playerId: 'ann', playerName: 'ANN', timeoutMs: 120000 });
    await server('game:state', state({ players: [player('me'), player('ann', { connected: false }), player('bob')] }));
    expect($('.disconnect-banner').textContent).toContain('ANN');
    // "player:reconnected" was missed
    await server('game:state', state());
    expect($('.disconnect-banner')).toBeNull();
  });
});

describe('Call Liar and shortcuts', () => {
  const callButton = () => $$('.action-buttons button').find(b => b.textContent.trim() === 'Call Liar');

  it('is offered on the play of someone else, not on your own', async () => {
    await server('game:state', state({ playHistory: [play('ann')] }));
    expect(callButton()).toBeTruthy();
    await server('game:state', state({ playHistory: [play('ann'), play('me')] }));
    expect(callButton()).toBeUndefined();
    await press('l');
    expect(sent('game:callLiar')).toHaveLength(0);
  });

  it('ignores shortcuts with Ctrl, Cmd or Alt', async () => {
    await server('game:state', state({ playHistory: [play('ann')] }));
    const copied = vi.fn(() => Promise.resolve());
    vi.stubGlobal('navigator', { onLine: true, clipboard: { writeText: copied } });
    await press('l', { ctrlKey: true });
    await press('l', { metaKey: true });
    await press('c', { ctrlKey: true });
    await press('c', { metaKey: true });
    expect(sent('game:callLiar')).toHaveLength(0);
    expect(copied).not.toHaveBeenCalled();
    await press('c');
    await press('l');
    expect(copied).toHaveBeenCalledWith('ABCDE');
    expect(sent('game:callLiar')).toHaveLength(1);
    vi.unstubAllGlobals();
  });
});

describe('lobby', () => {
  it('shows the game mode to a guest, and leaving keeps the sound off', async () => {
    await act(async () => {
      useGameStore.getState().setGameSettings(null);
      useGameStore.getState().setStatus('lobby');
      useUIStore.getState().toggleSound();
      useUIStore.getState().setVolume(0.4);
    });
    await server('lobby:updated', {
      lobbyCode: 'ABCDE', host: 'ann', players: [player('ann'), player('me')], settings: { mode: 'timed', timedMinutes: 7 },
    });
    expect($('.lobby-mode-badge').textContent).toContain('7 min');

    await act(async () => { $$('.lobby-actions button').find(b => b.textContent.includes('Leave')).click(); });
    await act(async () => { sent('lobby:leave')[0].at(-1)({ success: true }); });
    expect($('.mode-buttons')).not.toBeNull();
    expect(localStorage.getItem('lg_session')).toBeNull();
    expect(useUIStore.getState()).toMatchObject({ soundEnabled: false, volume: 0.4 });
  });
});
