import { useEffect } from 'react';
import useGameStore from '../../store/gameStore';
import useGame from '../../hooks/useGame';
import useKeyboardShortcuts from '../../hooks/useKeyboardShortcuts';
import Header from '../Shared/Header';
import NetworkStatus from '../Shared/NetworkStatus';
import DisconnectBanner from './DisconnectBanner';
import PokerTable from './PokerTable';
import { toast } from '../../store/uiStore';

/** How long the last reveal stays on the table before the result (SPEC §2.3). */
export const LAST_REVEAL_MS = 3000;

export default function GameBoard() {
  const {
    gameCode,
    on,
    off,
    acceptGameState,
    setMyHand,
    setWinner,
    setCurrentPlayerId,
    setStatus,
    clearSelection,
    addDisconnectedPlayer,
    removeDisconnectedPlayer,
    setTableDisplay,
    clearTableDisplay,
    setRoundTransition,
  } = useGame();

  useKeyboardShortcuts();

  useEffect(() => {
    if (!gameCode) return;

    const handleGameState = (data) => acceptGameState(data);
    const handleHand = (hand) => { setMyHand(hand); clearSelection(); };
    let revealedAt = 0;
    const handleGameWon = (data) => {
      setWinner(data);
      setCurrentPlayerId(null); // nobody can act any more
      const wait = revealedAt + LAST_REVEAL_MS - Date.now();
      if (wait <= 0) { setStatus('won'); return; }
      setTimeout(() => {
        // Unless we left, or are already in the next game
        if (useGameStore.getState().winner?.winnerId === data.winnerId
          && useGameStore.getState().status === 'playing') setStatus('won');
      }, wait);
    };
    const handleLiarRevealed = (data) => {
      revealedAt = Date.now();
      clearSelection();
      setTableDisplay({
        revealed: true,
        noLiar: false,
        cards: data.cardsPlayed,
        accusedName: data.accusedName,
        callerName: data.callerName,
        isLiarCorrect: data.isLiarCorrect,
        scoreDeltas: data.scoreDeltas,
        scores: data.scores,
      });
    };
    const handleRoundNoLiar = (data) => {
      revealedAt = Date.now();
      setTableDisplay({
        revealed: true,
        noLiar: true,
        cards: null,
        accusedName: null,
        callerName: null,
        isLiarCorrect: null,
        scoreDeltas: data.scoreDeltas,
        scores: data.scores,
      });
    };
    const handlePlayerDisconnected = (data) => addDisconnectedPlayer(data);
    const handlePlayerReconnected = (data) => removeDisconnectedPlayer(data.playerId);
    const handlePlayerLeft = (data) => {
      removeDisconnectedPlayer(data.playerId);
      toast(`${data.playerName} left the game`, 'info');
    };
    const handleAutoPlayed = (data) => toast(`${data.playerName} is offline — a card was played for them`, 'info');
    const handleTimeUp = (data) => {
      if (data.tiebreak) {
        acceptGameState(data.gameState);
        setRoundTransition({ roundNumber: data.gameState.roundNumber, timeUp: true });
      }
    };

    on('game:state', handleGameState);
    on('game:hand', handleHand);
    on('game:won', handleGameWon);
    on('game:liar:revealed', handleLiarRevealed);
    on('game:round:noLiar', handleRoundNoLiar);
    on('player:disconnected', handlePlayerDisconnected);
    on('player:reconnected', handlePlayerReconnected);
    on('player:left', handlePlayerLeft);
    on('game:timeUp', handleTimeUp);
    on('game:autoPlayed', handleAutoPlayed);

    return () => {
      off('game:state', handleGameState);
      off('game:hand', handleHand);
      off('game:won', handleGameWon);
      off('game:liar:revealed', handleLiarRevealed);
      off('game:round:noLiar', handleRoundNoLiar);
      off('player:disconnected', handlePlayerDisconnected);
      off('player:reconnected', handlePlayerReconnected);
      off('player:left', handlePlayerLeft);
      off('game:timeUp', handleTimeUp);
      off('game:autoPlayed', handleAutoPlayed);
    };
  }, [gameCode, acceptGameState, setMyHand, setWinner, setCurrentPlayerId, setStatus, clearSelection, addDisconnectedPlayer, removeDisconnectedPlayer, setTableDisplay, clearTableDisplay, on, off]);

  return (
    <div className="game-board">
      <NetworkStatus />
      <DisconnectBanner />
      <Header />
      <PokerTable />
    </div>
  );
}
