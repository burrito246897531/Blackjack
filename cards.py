import random

ranks = ['2', '3', '4', '5', '6', '7', '8', '9', 'T', 'J', 'Q', 'K', 'A']
values = [2, 3, 4, 5, 6, 7, 8, 9, 10, 10, 10, 10, 11]

class Card:
    """
    Standard playing card, values for blackjack assigned automatically
    """
    def __init__(self, rank):
        self.rank = rank
        self.value = values[ranks.index(rank)]

    def __str__(self):
        return self.rank


class Deck:
    """
    Standard 52 card deck, shuffled by default
    """
    # Standard Hi-Lo count strategy

    
    def __init__(self, shuffle=True, num_decks=1):
        self.cards = [Card(rank) for rank in ranks * num_decks * 4]
        if shuffle:
            self.shuffle()
        self.count = 0
        self.true_count = 0

    def count_card(self, card):
        if card.value in [2, 3, 4, 5, 6]:
            return 1
        elif card.value in [10, 11]:
            return -1
        else:
            return 0

    def draw(self):
        card = self.cards.pop()
        self.count += self.count_card(card)
        self.true_count = self.count / (len(self.cards) / 52)
        return card

    def shuffle(self):
        random.shuffle(self.cards)

    def __str__(self):
        return ", ".join(str(card) for card in self.cards)
    
    def __len__(self):
        return len(self.cards)


class Hand:
    """
    Single hand of Card objects
    """
    def __init__(self, cards=[]):
        self.cards = cards
        self.aces = sum(1 for card in self.cards if card.rank == 'A') # Count aces

    def add(self, card):
        self.cards.append(card)
        self.aces = sum(1 for card in self.cards if card.rank == 'A') # Recount aces

    def value(self):
        value = 0
        for card in self.cards:
            value += card.value
        numaces = self.aces
        while numaces > 0:
            if value > 21: # If bust, subtract 10 for each ace
                value -= 10
                numaces -= 1
            else: # If not bust, break loop
                break
        return value
    
    def is_blackjack(self):
        """
        Return True for two card blackjack
        """
        return self.value() == 21 and len(self.cards) == 2
    
    def is_soft(self):
        value = 0
        for card in self.cards:
            value += card.value if card.rank != 'A' else 1 # Treats aces as 1
        return value <= 11 and self.aces > 0 # Check if total is <= 11, which means an ace can be counted as either 1 or 11

    def is_pair(self):
        return len(self.cards) == 2 and self.cards[0].value == self.cards[1].value
    
    def is_bust(self):
        return self.value() > 21 

    def __str__(self):
        return str([str(card) for card in self.cards])

    def upcard(self):
        return self.cards[0]