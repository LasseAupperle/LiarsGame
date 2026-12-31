/**
 * Player.js - Player class for game state tracking
 */

class Player {
  constructor(id, name, { isBot = false } = {}) {
    this.id = id;
    this.name = name;
    this.isBot = isBot;          // Server-controlled player (SPEC §2.2)
    this.hand = [];              // Cards in hand
    this.mainScore = 0;          // Primary score (round wins)
    this.spectator = false;      // True if in tie-break and not top scorer
    this.cardsPlayedCount = 0;   // Cards played in current turn
    this.connected = true;       // Has a live socket (SPEC §2.1)
    this.left = false;           // Removed after grace period / left the game
    this.outOfTiebreak = false;  // Was gone when a timed game ran out (SPEC §1.7)
  }

  addCard(card) {
    this.hand.push(card);
  }

  addCards(cards) {
    this.hand.push(...cards);
  }

  removeCard(cardIndex) {
    if (cardIndex < 0 || cardIndex >= this.hand.length) {
      throw new Error('Invalid card index');
    }
    return this.hand.splice(cardIndex, 1)[0];
  }

  removeCards(cardIndices) {
    // Validate everything first so a bad request never leaves the hand half-modified
    const valid = cardIndices.every(i => Number.isInteger(i) && i >= 0 && i < this.hand.length);
    if (!valid || new Set(cardIndices).size !== cardIndices.length) {
      throw new Error('Invalid card index');
    }
    // Remove in descending order to avoid index shifting; don't mutate the caller's array
    const sorted = [...cardIndices].sort((a, b) => b - a);
    return sorted.map(idx => this.removeCard(idx));
  }

  clearHand() {
    this.hand = [];
  }

  updateScore(delta) {
    this.mainScore = Math.max(0, this.mainScore + delta);
  }

  getState() {
    return {
      id: this.id,
      name: this.name,
      isBot: this.isBot,
      mainScore: this.mainScore,
      spectator: this.spectator,
      left: this.left,
      connected: this.connected,
      cardsLeft: this.hand.length,
      cardsPlayedCount: this.cardsPlayedCount
    };
  }
}

module.exports = Player;
