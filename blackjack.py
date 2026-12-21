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

class Payout(Enum):
    WIN = 1
    PUSH = 2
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

@dataclass
class PlayerState:
    bet: int = 0
    busted: bool = False
    stayed: bool = False

        
class Dealer():

    def __init__(self):
        self.id: int = 0
        self.hand: list[Card] = []
        self.name: str = "Dealer"

class Announcer():

    def __init__(self, name = "Announcer"):
        self.name = name

    def make_announcement(self, announcement: str):
        """Prints announcements on the games state"""
        print(f"{self.name} - {announcement}")


class Player():
    
    def __init__(self, id: int, cash: int, name: str):
        self.id = id
        self.cash = cash
        self.name = name
        self.hand: list[Card] = []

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
            action = input(f"Choose your action {self.name} hit, stay, double_down, or split: ")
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
                print(f"You don't have enough cash. Cash remaining: ${self.cash}")
            else:
                self.cash = self.cash - bet
                return bet

    def can_double_down(self, current_bet) -> bool:
        """Returns true if the player has enough cash to double down"""
        if current_bet > self.cash:
            return False
        else:
            return True    

    def double_down(self, current_bet) -> int:
         self.cash -= current_bet
         return current_bet 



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

                    
def main():    
    announcer = Announcer()
    dealer = Dealer()
    players = [Player(1, 5000, "Player 1")]
    table = Table(dealer, players, announcer)
    table.start_game()
    
    # player needs to decide to hit, stay, double_down, or split
    for player in table.players:
        while not table.player_states[player.id].busted and not table.player_states[player.id].stayed:
            action = player.get_action()
            match action:
                case Action.HIT:
                # Hit: Take another card to add to your total
                    card = table.deal_cards()
                    player.hand.extend(card)
                    table.show_hand(player.hand)
                    score = table.score_hand(player.hand)
                    is_bust = table.is_bust(score)
                    if is_bust: 
                        table.bust_player(player)
                        announcer.make_announcement(f"{player.name} went bust")
                case Action.STAY:
                    # Stand/Stay: Keep your current total. End your turn.
                    table.stay_player(player.id)
                    announcer.make_announcement(f"{player.name} stayed")
                case Action.DOUBLE_DOWN:
                    # Double Down: Double your bet, take one final card, then stand.
                    if player.can_double_down(table.player_states[player.id].bet):
                        bet = player.double_down(table.player_states[player.id].bet)
                        bet, total = table.take_bet(player_id=player.id, player_bet=bet)
                        card = table.deal_cards()
                        player.hand.extend(card)
                        table.show_hand(player.hand)
                        score = table.score_hand(player.hand)
                        is_bust = table.is_bust(score)
                        if is_bust:
                            table.bust_player(player)
                            announcer.make_announcement(f"{player.name} went bust")
                        else:
                            table.stay_player(player.id)
                            announcer.make_announcement(f"{player.name} doubled down. Total bet it ${total}")
                    else:
                        announcer.make_announcement(f"{player.name} doesn't have enough cash to double down")
                case Action.SPLIT:
                    # Split: If you have a pair, split into two hands by placing a second bet equal to your first.
                    pass
                case _:
                    print(f"Cannot process action: {action}")

    announcer.make_announcement("All players have finished their turn")
    announcer.make_announcement("Dealers turn")

    # Dealer reveals face down card
    table.show_hand(table.dealer.hand)
    # Dealer draws to 17. No choices. Dealer must hit until at least 17
            # dealer stays and payouts are made. Round ends
            ## compare player hands to dealer hand
    for player in table.players:
        if not table.player_states[player.id].busted:
            payout_type = table.compare_hands(player.hand, table.dealer.hand)
            table.payout_player(player, payout_type)


            # Standard win	1:1 (even money)	$10	$20	Your total beats the dealer or the dealer busts
            # Natural blackjack	3:2	$15	$25	Ace + 10-value card on your first two cards
            # Reduced blackjack	6:5	$12	$22	Common at lower-minimum or altered tables; raises house edge
            # Push (tie)	—	$0	$10	Equal totals (including both having blackjack)
            # Insurance	2:1	$10 (on $5 bet)	$15 (on $5 bet)	Side bet up to half your wager when dealer shows an Ace; wins if dealer has blackjack


if __name__ == "__main__":
    main()