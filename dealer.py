from card import Card

class Dealer():

    def __init__(self):
        self.id: int = 0
        self.hand: list[Card] = []
        self.name: str = "Dealer"