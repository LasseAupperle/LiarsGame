import { useEffect } from 'react';
import useGame from '../../hooks/useGame';
import useGameStore from '../../store/gameStore';

export default function RoundTransition() {
  const { roundTransition, clearRoundTransition, clearTableDisplay } = useGame();

  const dismiss = () => {
    clearRoundTransition();
    // Clear the old round, never a play that was already made in the new one (SPEC §2.5)
    if (useGameStore.getState().history.length === 0) clearTableDisplay();
  };

  useEffect(() => {
    if (!roundTransition) return;
    const t = setTimeout(dismiss, 2000);
    return () => clearTimeout(t);
  }, [roundTransition]);

  if (!roundTransition) return null;

  const { roundNumber, lastResult, timeUp } = roundTransition;

  let summary = null;
  if (timeUp) {
    summary = "Time's up! Tiebreak — tied players keep playing";
  } else if (lastResult) {
    if (lastResult.noLiar) {
      summary = 'No liar called — everyone +1';
    } else if (lastResult.isLiarCorrect) {
      summary = `${lastResult.accusedName} was caught bluffing`;
    } else if (lastResult.isLiarCorrect === false) {
      summary = `${lastResult.accusedName} was truthful — ${lastResult.callerName} loses a point`;
    }
  }

  return (
    <div className="round-transition-overlay" onClick={dismiss}>
      <div className="round-transition-card">
        {timeUp ? <h2>Time's Up!</h2> : <h2>Round {roundNumber}</h2>}
        {summary && <p className="rt-summary">{summary}</p>}
        <p className="rt-hint">Tap to continue</p>
      </div>
    </div>
  );
}
