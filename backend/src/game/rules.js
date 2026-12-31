/**
 * rules.js - Core validation and scoring logic
 */

/**
 * Check if played cards are truthful (match winning card or are jokers)
 * @param {number[]} cards - Cards played (1-4)
 * @param {number} winningCard - Winning card for the round (1-3)
 * @returns {boolean}
 */
function isTruthful(cards, winningCard) {
  return cards.every(card => card === winningCard || card === 4); // 4 = Joker
}

/**
 * Calculate score changes after liar resolution (SPEC §1.4)
 * @param {boolean} isLiarCorrect - Was the liar call correct?
 * @param {number} bonusModifier - Current shared bonus pot
 * @returns {{ liarScore: number, callerScore: number, othersScore: number }}
 */
function calculateScoreChange(isLiarCorrect, bonusModifier) {
  if (isLiarCorrect) {
    // Liar was called correctly: caller gains +1 + bonus, liar loses -1
    return {
      liarScore: -1,
      callerScore: 1 + bonusModifier,
      othersScore: 1 // Others gain for truthfully playing
    };
  } else {
    // Liar was called incorrectly: caller loses -1, liar and others gain +1
    return {
      liarScore: 1,
      callerScore: -1,
      othersScore: 1
    };
  }
}

/**
 * Can this player still win? Not when they left or were removed, or were gone when a
 * timed game ran out (SPEC §1.7).
 */
function inContention(player) {
  return !player.left && !player.outOfTiebreak;
}

/**
 * Check if any player has reached tie-break condition
 * @param {Player[]} players
 * @param {number} threshold - score threshold (default 20)
 * @returns {boolean}
 */
function shouldEnterTiebreak(players, threshold = 20) {
  return players.some(p => inContention(p) && p.mainScore >= threshold);
}

/**
 * Get active players for tie-break: only highest-scorers remain
 * @param {Player[]} players
 * @param {number} threshold
 * @returns {Player[]}
 */
function getActivePlayers(players, threshold = 20) {
  if (!shouldEnterTiebreak(players, threshold)) {
    return players.filter(p => inContention(p) && !p.spectator);
  }
  const contenders = players.filter(inContention);
  const maxScore = Math.max(...contenders.map(p => p.mainScore));
  return contenders.filter(p => p.mainScore === maxScore);
}

/**
 * Check if game has a definitive winner
 * @param {Player[]} players
 * @param {number} threshold
 * @returns {Player|null}
 */
function getWinner(players, threshold = 20) {
  const activePlayers = getActivePlayers(players, threshold);
  if (activePlayers.length === 1 && activePlayers[0].mainScore >= threshold) {
    return activePlayers[0];
  }
  return null;
}

module.exports = {
  inContention,
  isTruthful,
  calculateScoreChange,
  shouldEnterTiebreak,
  getActivePlayers,
  getWinner
};
