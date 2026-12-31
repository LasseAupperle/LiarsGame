/**
 * useGame.js - Combined hook for game logic
 */

import useGameStore from '../store/gameStore';
import useUIStore from '../store/uiStore';
import useSocket from './useSocket';

const useGame = () => {
  const gameStore = useGameStore();
  const uiStore = useUIStore();
  const socketHook = useSocket();

  const isYourTurn = !!gameStore.playerId && gameStore.currentPlayerId === gameStore.playerId;
  const lastPlay = gameStore.history[gameStore.history.length - 1];

  return {
    // Game state
    gameCode: gameStore.gameCode,
    playerId: gameStore.playerId,
    playerName: gameStore.playerName,
    status: gameStore.status,
    players: gameStore.players,
    winningCard: gameStore.winningCard,
    currentPlayerId: gameStore.currentPlayerId,
    history: gameStore.history,
    roundNumber: gameStore.roundNumber,
    isYourTurn,
    // Never on your own play, e.g. when everyone else is out of cards (SPEC §1.4)
    canCallLiar: isYourTurn && !!lastPlay && lastPlay.playerId !== gameStore.playerId,

    // Game actions
    ...gameStore,

    // UI state
    ...uiStore,

    // Socket
    ...socketHook
  };
};

export default useGame;
