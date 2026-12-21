from enums import Action
from card import Card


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