import useGame from '../../hooks/useGame';

export default function DisconnectBanner() {
  const { disconnectedPlayers, players } = useGame();

  // The game state decides who is away: we may have missed "reconnected" while
  // we were offline ourselves (SPEC §2.1)
  const away = disconnectedPlayers.filter(d =>
    players.some(p => p.id === d.playerId && p.connected === false && !p.left)
  );
  if (away.length === 0) return null;

  return (
    <div className="disconnect-banner">
      {away.map(p => (
        <div key={p.playerId} className="disconnect-banner-item">
          <span className="disconnect-icon">⚠️</span>
          <span>{p.playerName} disconnected — {Math.round((p.timeoutMs ?? 120000) / 1000)}s to rejoin</span>
        </div>
      ))}
    </div>
  );
}
