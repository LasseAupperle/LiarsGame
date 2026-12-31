import useGame from '../../hooks/useGame';
import PlayerSeat from './PlayerSeat';
import ScoreStrip from './ScoreStrip';
import TableCenter from './TableCenter';
import SelfArea from './SelfArea';
import RoundTransition from './RoundTransition';

/** Seat the opponents in turn order; whoever sits this round out comes last (SPEC §2.5). */
function assignPositions(opponents, turnOrder) {
  const rank = (p) => {
    const i = turnOrder.indexOf(p.id);
    return i === -1 ? turnOrder.length : i;
  };
  const sorted = [...opponents].sort((a, b) => rank(a) - rank(b));
  const spots = { 1: ['top'], 2: ['left', 'right'] }[sorted.length] || ['left', 'top', 'right'];
  return spots.map((pos, i) => ({
    player: sorted[i],
    pos,
    idx: turnOrder.includes(sorted[i].id) ? turnOrder.indexOf(sorted[i].id) : null,
  }));
}

export default function PokerTable() {
  const { players, playerId, turnOrder } = useGame();

  const opponents = (players || []).filter(p => p.id !== playerId && !p.left);
  const self = (players || []).find(p => p.id === playerId);
  const positioned = opponents.length > 0 ? assignPositions(opponents, turnOrder || []) : [];

  const topSeat = positioned.find(s => s.pos === 'top');
  const leftSeat = positioned.find(s => s.pos === 'left');
  const rightSeat = positioned.find(s => s.pos === 'right');

  return (
    <div className="poker-table-wrap">
      <div className="table-grid">
        <div className="tg-top">
          {topSeat
            ? <PlayerSeat player={topSeat.player} position="top" turnIndex={topSeat.idx} />
            : opponents.length === 0 && <p className="waiting-opponents">Waiting for opponents...</p>
          }
        </div>

        <div className="tg-left">
          {leftSeat && <PlayerSeat player={leftSeat.player} position="left" turnIndex={leftSeat.idx} />}
        </div>

        <div className="tg-felt">
          <div className="table-felt">
            <TableCenter />
          </div>
        </div>

        <div className="tg-right">
          {rightSeat && <PlayerSeat player={rightSeat.player} position="right" turnIndex={rightSeat.idx} />}
        </div>

        <div className="tg-score">
          <ScoreStrip />
        </div>

        <div className="tg-self">
          {self && <PlayerSeat player={self} position="top" />}
          <SelfArea />
        </div>
      </div>

      <RoundTransition />
    </div>
  );
}
