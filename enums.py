from enum import Enum, StrEnum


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