RULE_PROMPT = """Rules:
      Try to get as close to 21 without going over.
      Kings, Queens, and Jacks are worth 10 points.
      Aces are worth 1 or 11 points.
      Cards 2 through 10 are worth their face value.
      (H)it to take another card.
      (S)tand to stop taking cards.
      On your first play, you can (D)ouble down to increase your bet
      but must hit exactly one more time before standing.
      In case of a tie, the bet is returned to the player.
      The dealer stops hitting at 17.
"""
from enum import Enum, StrEnum
from dataclasses import dataclass
import random

class HandState(Enum):
    IN_PLAY = 1
    OUT_OF_PLAY = 2
    BLACKJACK = 21
    
class Color(StrEnum):
    RED   = "red"
    BLACK = "black"

class Action(StrEnum):
    HIT = "hit"
    STAY = "stay"
    DOUBLE_DOWN = "double_down"
    SPLIT = "split"

class Suit(StrEnum):
    HEARTS   = chr(9829) # Character 9829 is '♥'.
    DIAMONDS = chr(9830) # Character 9830 is '♦'.
    SPADES   = chr(9824) # Character 9824 is '♠'.
    CLUBS    = chr(9827) # Character 9827 is '♣'.    

class Rank(StrEnum):
    TWO = "2"
    THREE = "3"
    FOUR = "4"
    FIVE = "5"
    SIX = "6"
    SEVEN = "7"
    EIGHT = "8"
    NINE = "9"
    TEN = "10"
    KING = "K"
    QUEEN = "Q"
    JACK = "J"
    ACE = "A"

@dataclass(frozen=True)
class Card():
    rank: Rank
    suit: Suit

    @property
    def color(self) -> Color:
        """Returns the color of a card given it's suit"""
        return Color.RED if self.suit in (Suit.HEARTS, Suit.DIAMONDS) else Color.BLACK

    @property
    def value(self) -> tuple[int, int | None]:
        """Returns the value of a card given it's rank"""
        # Aces are worth 1 or 11 points.
        if self.rank == Rank.ACE:
            return (1, 10)
            
        # Kings, Queens, and Jacks are worth 10 points.
        if self.rank in [Rank.KING, Rank.QUEEN, Rank.JACK]:
            return (10, None)
            
        # Cards 2 through 10 are worth their face value.
        return (int(self.rank), None)

    def art_lines(self, face_down: bool = False) -> list[str]:
        """Returns the card as a list of equal-width terminal lines."""
        if face_down:
            return [
                "┌───────┐",
                "│░░░░░░░│",
                "│░░░?░░░│",
                "│░░░░░░░│",
                "└───────┘",
            ]
    
        r = self.rank
        s = self.suit
        return [
            "┌───────┐",
            f"│{r.ljust(2)}     │",
            f"│   {s}   │",
            f"│     {r.rjust(2)}│",
            "└───────┘",
        ]

    def render(self, face_down: bool = False) -> str:
        """Returns a multi-line string ready for printing."""
        return "\n".join(self.art_lines(face_down=face_down))

        
class Dealer():
    id: int = 0
    hand: list[Card] = []
    name: str = "Dealer"

class Announcer():
    def make_announcement(self, announcement: str):
        """Prints announcements on the games state"""
        print(f"BlackJack - {announcement}")

class Player():
    hand: list[Card] = []
    
    def __init__(self, id: int, cash: int, name: str):
        self.id = id
        self.cash = cash
        self.name = name
        
    @property
    def cash(self):
        """The getter: runs when you read player.cash"""
        return self._cash

    @cash.setter
    def cash(self, amount):
        """The setter: runs when you assign player.cash = value"""            
        if amount < 0:
            raise ValueError("Balance cannot be negative.")
        self._cash = amount

    def get_action(self) -> Action:
        """Prompts the user to choose an action."""
        while True:
            action = input("Choose your action hit, stay, double_down, or split: ")
            match action:
                case Action.HIT:
                    return Action.HIT
                case Action.STAY:
                    return Action.STAY
                case Action.DOUBLE_DOWN:
                    return Action.DOUBLE_DOWN
                case Action.SPLIT:
                    return Action.SPLIT
                case _:
                    print("Unkown option. Please enter hit, stay, double_down, or split.")
        
    def place_bet(self) -> int:
        """Deducts the bet from users cash. Returns the value of the bet"""
        while True:
            bet = int(input("How much do you want to bet?: "))
            if bet > self.cash:
                print("You don't have enough cash")
            else:
                self.cash = self.cash - bet
                return bet


class Table():
    BLACKJACK = 21
    game_state = {}
    bust_state = {}
    round = 0
    deck: list[Card]
    
    def __init__(self, dealer: Dealer, players: list[Player], announcer: Announcer):
        self.announcer = announcer
        self.players = players
        self.set_bust_state()
        self.dealer = dealer
        self.deck = self.create_deck()
        self.shuffle_deck(self.deck)

    def set_bust_state(self) -> None:
        for player in self.players:
            self.bust_state[player.id] = False

    def bust_player(self, player: Player) -> None:
        """Set a player to bust"""
        self.bust_state[player.id] = True
        
    def deal_cards(self, quantity: int = 1):
        """Deal specified quantity of cards"""
        cards = []
        for i in range(quantity):
            card = self.deck.pop()
            cards.append(card)    
        
        return cards
        
    def sort_hand_by_value(self, hand: list[Card]):
        """Sort hand by value. Aces are at the end"""
        # sort the list in decending order, aces last
        return sorted(hand, key=lambda card: card.value[0])

    def take_bet(self, player):
        """Take bet from a player. Returns a tuple with the values of the palyers current bet and total(bet, total)"""
        bet = player.place_bet()
        
        if str(player.id) not in self.game_state:
            self.game_state[str(player.id)] = bet
        else:
            self.game_state[str(player.id)] += bet
        
        total = self.game_state[str(player.id)]
        return (bet, total)   
        
    def start_game(self):
        """Called once to initiate the game. Takes bets and deals 2 cards to each player and to the dealer"""
        # take bets from players
        for player in self.players:
            bet, total = self.take_bet(player)
            
            self.announcer.make_announcement(f"{player.name} bet ${bet} this round. Total {total}")
        
        # deal cards to dealer and player(s)
        ## dealer
        dealer_cards = self.deal_cards(2)
        self.dealer.hand.extend(dealer_cards)
        ## player(s)
        for player in self.players:
            player_cards = self.deal_cards(2)
            player.hand.extend(player_cards)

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
            for card in player.hand:
                print(card.render())
            
        self.round += 1


    def show_hand(self, player: Player) -> None:
        """Display a players hadn"""
        for card in player.hand:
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

    def is_bust(self, score: int):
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
                    

# Setup
# Each player places an initial bet before cards are dealt.
# Players receive two cards face‑up.
# The dealer receives one card face‑up and one face‑down (the “hole” card).
# Implement game loop:
    # User bets
    # Deal cards
    # Implement Hit
    # Implement Stand
    # Implement Double Down 


def main():    
    announcer = Announcer()
    dealer = Dealer()
    players = [Player(1, 5000, "Player 1")]
    table = Table(dealer, players, announcer)
    table.start_game()
    
    # player needs to decide to hit, stay, double_down, or split
    for player in table.players:
        while not table.bust_state[player.id]:
            action = player.get_action()
            match action:
                case Action.HIT:
                # Hit: Take another card to add to your total
                    card = table.deal_cards()
                    player.hand.extend(card)
                    table.show_hand(player)
                    score = table.score_hand(player.hand)
                    is_bust = table.is_bust(score)
                    if is_bust: 
                        table.bust_player(player)
                        announcer.make_announcement(f"{player.name} went bust")
                        break
                case Action.STAY:
                    # Stand/Stay: Keep your current total. End your turn.
                    announcer.make_announcement(f"{player.name} stayed")
                    break
                case Action.DOUBLE_DOWN:
                    # Double Down: Double your bet, take one final card, then stand.
                    pass
                case Action.SPLIT:
                    # Split: If you have a pair, split into two hands by placing a second bet equal to your first.
                    pass
                case _:
                    print(f"Cannot process action: {action}")

        announcer.make_announcement("All players have finished their turn")
            
if __name__ == "__main__":
    main()