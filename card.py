from dataclasses import dataclass
from enums import Color, Suit, Rank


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