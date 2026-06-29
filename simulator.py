# Simulate blackjack with basic strategy
from cards import Deck, Hand, Card
import strategy as st
from tqdm import tqdm
import numpy as np

strategy_paths = [
    'Basic Strategy/H17v2/hardtotals.csv',
    'Basic Strategy/H17v2/softtotals.csv',
    'Basic Strategy/H17v2/pairs.csv',
]

class Simulator:

    def __init__(self, bet=1, num_decks=1, penetration=0.5, strat=None, stack=0):
        self.bet = bet
        self.num_decks = num_decks
        self.deck = Deck(num_decks=num_decks)
        self.penetration = penetration
        self.stack = stack
        self.strat = strat
        if self.strat is None:
            self.strat = st.Strategy(strategy_paths[0], strategy_paths[1], strategy_paths[2])
        self.count = 0
        self.true_count = 0

    def play_hand(self, bet=1, debug=False):

        outcome = ''
        # Initial deal
        player = [Hand([self.deck.draw(), self.deck.draw()])]
        playerbets = [bet]
        candoubles = [True]
        dealer = Hand([self.deck.draw(), self.deck.draw()])
        dealer_upcard = str(dealer.cards[0])
        print('Player hand:', str(player[0]), player[0].value()) if debug else None
        print('Dealer hand:', str(dealer), dealer.value()) if debug else None
        # Check for blackjacks, player is only one hand at this time
        if dealer.is_blackjack() or player[0].is_blackjack():
            if dealer.is_blackjack() and not player[0].is_blackjack():
                playerbets[0] = -playerbets[0]
                print('Dealer blackjack') if debug else None
            elif player[0].is_blackjack() and not dealer.is_blackjack():
                playerbets[0] = 1.5 * playerbets[0]
                # Unreveal dealer hole card from count
                self.deck.count -= self.deck.count_card(dealer.cards[1])
                self.deck.true_count = self.deck.count / (len(self.deck) / 52)
                print('Player blackjack') if debug else None
                outcome = 'blackjack'
            else:
                playerbets[0] = 0
                print('Both blackjack') if debug else None
                outcome = 'push'
            return playerbets[0], outcome
        print('Dealer upcard:', dealer_upcard) if debug else None

        # Play player hand(s) according to strategy
        livehands = len(player)
        i = 0
        while i < len(player):
            handinplay = True
            playeractions = [] if debug else None
            while handinplay:
                if player[i].is_bust(): # Check for bust
                    playerbets[i] *= -1
                    livehands -= 1
                    print('Player actions:', playeractions) if debug else None
                    print(f'Player hand {i+1}:', str(player[i]), player[i].value()) if debug else None
                    outcome = 'bust'
                    break
                # Determine action
                elif player[i].is_pair(): # Check for pair
                    action = self.strat.pair_strategy(player[i], dealer_upcard)
                elif player[i].is_soft(): # Check for soft total
                    action = self.strat.soft_total_strategy(player[i], dealer_upcard)
                else:
                    action = self.strat.hard_total_strategy(player[i], dealer_upcard)
                playeractions.append(action) if debug else None
                # Execute action
                if action == 'H' or (action == 'D' and candoubles[i] == False):
                    player[i].add(self.deck.draw())
                    candoubles[i] = False
                elif action == 'S' or (action == 'DS' and candoubles[i] == False):
                    print('Player actions:', playeractions) if debug else None
                    print(f'Player hand {i+1}:', str(player[i]), player[i].value()) if debug else None
                    break
                elif action in ['D', 'DS'] and candoubles[i]:
                    player[i].add(self.deck.draw())
                    playerbets[i] *= 2
                    print('Player actions:', playeractions) if debug else None
                    print(f'Player hand {i+1}:', str(player[i]), player[i].value()) if debug else None
                    break
                elif action == '/': 
                    thishand = player.pop(i)
                    playerbets.pop(i)
                    candoubles.pop(i)
                    player.insert(i, Hand([thishand.cards[0], self.deck.draw()]))
                    playerbets.insert(i, bet)
                    candoubles.insert(i, True)
                    player.insert(i, Hand([thishand.cards[1], self.deck.draw()]))
                    playerbets.insert(i, bet)
                    candoubles.insert(i, True)
                    print('Player actions:', playeractions) if debug else None
                    # Special case for two aces, no more action
                    if thishand.cards[0].rank == 'A' and thishand.cards[1].rank == 'A':
                        for hand in player:
                            print(f'Player hand:', str(hand), hand.value()) if debug else None
                        i = len(player)
                        break
                    livehands += 1
                    i -= 1
                    break
                else:
                    print('Player actions:', playeractions) if debug else None
                    print(f'Player hand {i+1}:', str(player[i]), player[i].value()) if debug else None
                    break
            i += 1
        print('Player bets:', playerbets) if debug else None

        # Dealer's turn: must hit on 16 or less, hit on soft 17 by H17 rule
        dealerinplay = livehands > 0
        if livehands == 0: # Special case for no player hands in play, dealer hole card is not revealed, does not contribute to count
            self.deck.count -= self.deck.count_card(dealer.cards[1])
            self.deck.true_count = self.deck.count / (len(self.deck) / 52)
        dealeractions = [] if debug else None
        while dealerinplay:
            if dealer.value() < 17 or (dealer.value() == 17 and dealer.is_soft()):
                dealer.add(self.deck.draw())
                dealeractions.append('H') if debug else None
            else: # Dealer stands or busts
                print('Dealer actions:', dealeractions) if debug else None
                print('Dealer:', str(dealer), dealer.value()) if debug else None
                break

        # Bet result
        for i in range(len(player)):
            if playerbets[i] > 0:
                if player[i].value() > dealer.value() or dealer.is_bust():
                    playerbets[i] = playerbets[i]
                    outcome += 'win'
                elif player[i].value() < dealer.value():
                    playerbets[i] *= -1
                    outcome += 'loss'
                else:
                    playerbets[i] = 0
                    outcome += 'push'
        print('Player winnings:', playerbets) if debug else None
        return sum(playerbets), outcome
        
    def shuffle_deck(self):
        self.deck = Deck(num_decks=self.num_decks)
    
    def check_penetration(self, debug=False):
        if len(self.deck) < (1-self.penetration) * self.num_decks * 52:
            self.shuffle_deck()
            print("Shuffled deck") if debug else None
            self.update_count(debug)
    
    def update_player_stack(self, bet, debug=False):
        self.stack += bet
        print("Stack:", self.stack) if debug else None

    def update_count(self, debug=False):
        self.count, self.true_count = self.deck.count, self.deck.true_count
        print("Count, cards left, true count:", self.count, len(self.deck), self.true_count) if debug else None

    # For Hi-Lo count strategy,
    def get_adjusted_bet(self):
        if self.true_count < 1:
            return 0
        elif self.true_count > 2:
            return self.bet * 10
        return self.bet
        if self.true_count <= -1:
            return self.bet
        elif self.true_count >= 1 and self.true_count < 2:
            return self.bet * 2
        elif self.true_count >= 2 and self.true_count < 3:
            return self.bet * 4
        elif self.true_count >= 3 and self.true_count < 4:
            return self.bet * 8
        elif self.true_count >= 4:
            return self.bet * 12
        else:
            return self.bet

    def simulate_session(self, num_hands=100, debug=False):
        # Statistics to keep track of
        blackjacks = []


        all_hands_winnings = np.zeros(num_hands)
        all_hands_truecount_before_playing = np.zeros(num_hands)
        
        adjusted_bet = self.bet
        for i in tqdm(range(num_hands)):
            print('Adjusted bet:', adjusted_bet) if debug else None
            all_hands_truecount_before_playing[i] = self.true_count
            bet, outcome = self.play_hand(adjusted_bet, debug)
            all_hands_winnings[i] = bet
            print('Outcome:', outcome) if debug else None
            self.update_player_stack(bet, debug)
            self.update_count(debug)
            self.check_penetration(debug)
            adjusted_bet = self.get_adjusted_bet()
            print() if debug else None
        return self.stack, all_hands_winnings, all_hands_truecount_before_playing