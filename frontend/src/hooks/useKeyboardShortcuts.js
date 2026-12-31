/**
 * useKeyboardShortcuts.js - Keyboard shortcuts for PC gaming
 * 1-9: Select card by position
 * Enter: Play selected cards
 * L: Call Liar
 * R: Ready/Next round (if applicable)
 */

import { useEffect } from 'react';
import useGame from './useGame';
import useSound from './useSound';
import { toast } from '../store/uiStore';

const useKeyboardShortcuts = () => {
  const {
    selectedCards,
    toggleCard,
    clearSelection,
    isYourTurn,
    emit,
    gameCode,
    myHand,
    toggleSound,
    toggleCardsHidden,
    canCallLiar
  } = useGame();
  const { playSound } = useSound();

  useEffect(() => {
    const handleKeyPress = (e) => {
      // Only on game view, not in inputs
      if (
        document.activeElement.tagName === 'INPUT' ||
        document.activeElement.tagName === 'TEXTAREA'
      ) {
        return;
      }

      // Ctrl+L, Cmd+C and so on belong to the browser (SPEC §2.5)
      if (e.ctrlKey || e.metaKey || e.altKey) return;

      // Number keys 1-9: Select card by position
      if (e.key >= '1' && e.key <= '9') {
        const cardIndex = parseInt(e.key) - 1;
        if (cardIndex < myHand.length) {
          toggleCard(cardIndex);
          e.preventDefault();
        }
      }

      // Enter: Play selected cards
      if (e.key === 'Enter' && isYourTurn && selectedCards.length > 0) {
        playSound('card-place');
        emit('game:play', gameCode, selectedCards, (response) => {
          if (response.success) {
            clearSelection();
          } else {
            toast(response.message, 'error');
          }
        });
        e.preventDefault();
      }

      // L: Call Liar (only when it's allowed: your turn, on someone else's play)
      if ((e.key === 'l' || e.key === 'L') && canCallLiar) {
        playSound('liar-call');
        emit('game:callLiar', gameCode, (response) => {
          if (!response.success) {
            toast(response.message, 'error');
          }
        });
        e.preventDefault();
      }

      // C: Copy lobby code
      if (e.key === 'c' || e.key === 'C') {
        if (gameCode) {
          navigator.clipboard?.writeText(gameCode)
            .then(() => toast('Lobby code copied', 'success', 2000))
            .catch(() => toast(`Lobby code: ${gameCode}`, 'info'));
        }
        e.preventDefault();
      }

      // H: Hide/show cards
      if (e.key === 'h' || e.key === 'H') {
        toggleCardsHidden();
        e.preventDefault();
      }

      // S: Toggle sound
      if (e.key === 's' || e.key === 'S') {
        toggleSound();
        e.preventDefault();
      }
    };

    window.addEventListener('keydown', handleKeyPress);
    return () => window.removeEventListener('keydown', handleKeyPress);
  }, [
    selectedCards,
    toggleCard,
    clearSelection,
    isYourTurn,
    emit,
    gameCode,
    myHand,
    toggleSound,
    toggleCardsHidden,
    canCallLiar,
    playSound
  ]);
};

export default useKeyboardShortcuts;
