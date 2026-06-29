import pandas as pd
import os

ranks = ['2', '3', '4', '5', '6', '7', '8', '9', 'T', 'J', 'Q', 'K', 'A']
values = [2, 3, 4, 5, 6, 7, 8, 9, 10, 10, 10, 10, 11]


def handle_tens(dealer_card):
    if dealer_card in ['J', 'Q', 'K']:
        return 'T'
    else:   
        return str(dealer_card)

def pair_lookup_value(hand):
    if len(hand.cards) == 2 and hand.cards[0].rank == 'A' and hand.cards[1].rank == 'A':
        return 22
    return hand.value()

class Strategy:

    def __init__(self, hardtotalsdir, softtotalsdir, pairsdir):
        self.hardtotals = pd.read_csv(hardtotalsdir, index_col = 0)
        self.softtotals = pd.read_csv(softtotalsdir, index_col = 0)
        self.pairs = pd.read_csv(pairsdir, index_col = 0)

    def hard_total_strategy(self, hand, dealer_card):
        return self.hardtotals.loc[hand.value(), handle_tens(dealer_card)]

    def soft_total_strategy(self, hand, dealer_card):
        return self.softtotals.loc[hand.value(), handle_tens(dealer_card)]

    def pair_strategy(self, hand, dealer_card):
        return self.pairs.loc[pair_lookup_value(hand), handle_tens(dealer_card)]
