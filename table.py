import random
from dataclasses import dataclass

from announcer import Announcer
from dealer import Dealer
from enums import Payout, Suit
from player import Player
from card import Card
from enums import Rank


@dataclass
class PlayerState:
    bet: int = 0
    busted: bool = False
    stayed: bool = False


class Table():
    """Orchestrates the game by managing changes in state between the player(s) and the table."""
    BLACKJACK = 21

    def __init__(self, dealer: Dealer, players: list[Player], announcer: Announcer):
        self.is_first_round = True
        self.deck: list[Card] = []
        self.player_states: dict[int, PlayerState] = {}
        self.announcer = announcer
        self.players = players
        self.dealer = dealer
        self.initialize_player_state()
        self.deck = self.create_deck()
        self.shuffle_deck(self.deck)

    def initialize_player_state(self) -> None:
        for player in self.players:
            self.player_states.setdefault(player.id, PlayerState())

    def stay_player(self, player_id) -> None:
        """Stays a players hand"""
        self.player_states[player_id].busted = True

    def bust_player(self, player: Player):
        """Set a player to bust"""
        self.player_states[player.id].busted = True

    def deal_cards(self, quantity: int = 1) -> list[Card]:
        """Deal specified quantity of cards"""
        cards = []
        for _ in range(quantity):
            card = self.deck.pop()
            cards.append(card)

        return cards

    def sort_hand_by_value(self, hand: list[Card]):
        """Sort hand by value. Aces are at the end"""
        # sort the list in decending order, aces last
        return sorted(hand, key=lambda card: card.value[0])

    def take_bet(self, player_id: int, player_bet: int):
        """Take bet from a player. Returns a tuple with the values of the players current bet and total(bet, total)"""
        self.player_states[player_id].bet += player_bet
        total = self.player_states[player_id].bet
        return (player_bet, total)

    def take_inital_bets(self):
        for player in self.players:
            self.announcer.make_announcement(f"Place your bet {player.name}")
            bet = player.place_bet()
            bet, total = self.take_bet(player_id=player.id, player_bet=bet)
            self.announcer.make_announcement(f"{player.name} bet ${bet} this round. Total {total}")

    def deal_inital_dealer_hand(self):
        dealer_cards = self.deal_cards(2)
        self.dealer.hand.extend(dealer_cards)

    def deal_inital_player_hands(self):
        for player in self.players:
            player_cards = self.deal_cards(2)
            player.hand.extend(player_cards)

    def start_game(self):
        """Called once to initiate the game. Takes bets and deals 2 cards to each player and to the dealer"""
        # take bets from players
        self.take_inital_bets()
        self.deal_inital_dealer_hand()
        self.deal_inital_player_hands()

        # reveal inital hand for player and dealer
        ## reveal dealers hand
        self.announcer.make_announcement("Dealers hand:")
        for index, card in enumerate(self.dealer.hand):
            # if first card and first round then dealers first card is played face down
            if index == 0:
                print(card.render(face_down=True))
                continue

            print(card.render())

        ## reveal players hand
        for player in self.players:
            self.announcer.make_announcement(f"{player.name}'s' hand:")
            self.show_hand(player.hand)

        self.is_first_round = False

    def show_hand(self, hand: list[Card]) -> None:
        """Display a hand"""
        for card in hand:
            print(card.render())

    def shuffle_deck(self, deck: list[Card]) -> None:
        """Shuffles deck in place"""
        random.shuffle(deck)

    def is_ace(self, card: Card) -> bool:
        """Determines if a card is an ace. Returns a boolean"""
        if card.rank is Rank.ACE:
            return True
        else:
            return False

    def is_bust(self, score: int) -> bool:
        if score > self.BLACKJACK:
            return True
        else:
            return False

    def score_hand(self, hand: list[Card]) -> int:
        """Determines the value of a players hand."""
        score = 0
        # sort cards so that aces are evaulated last
        sorted_hand = self.sort_hand_by_value(hand)

        for card in sorted_hand:
            if self.is_ace(card):
                if score <= 11:
                    score += card.value[1]
                else:
                    score += card.value[0]
                continue

            score += card.value[0]

        return score

    def is_push(self, player_score: int, dealer_score: int):
        if player_score == dealer_score:
            return True
        else:
            return False

    def is_blackjack(self, ):
        """Returns True if players cards are an Ace and a face card"""
        raise Exception("Method not implemented")

    def compare_hands(self, player_hand: list[Card], dealer_hand: list[Card]):
        """Compares player hand to dealer hand"""
        player_score = self.score_hand(player_hand)
        dealer_score = self.score_hand(dealer_hand)

        if self.is_push(player_score, dealer_score):
            return Payout.PUSH

        if self.is_blackjack():
                return Payout.BLACKJACK

        return Payout.WIN


    def payout_player(self, player: Player, payout_type: Payout) -> None:
        match payout_type:
            case Payout.PUSH:
                player.cash += self.player_states[player.id].bet
            case Payout.WIN:
                win_payout = self.player_states[player.id].bet * 2
                player.cash += win_payout
            case Payout.BLACKJACK:
                blackjack_payout = self.player_states[player.id].bet * 2.5
                player.cash += blackjack_payout
            case _:
                raise Exception("Unrecognized condition")


    def create_deck(self) -> list[Card]:
        """Returns a standard deck of playing cards. 52 cards total"""
        deck = list()
        # for each rank, assign each suit
        ranks = [member.value for member in Rank]
        suits = [member.value for member in Suit]
        for rank in ranks:
            for suit in suits:
                card = Card(rank=rank, suit=suit)
                deck.append(card)

        return deck