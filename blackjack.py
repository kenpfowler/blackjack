
from announcer import Announcer
from dealer import Dealer
from enums import Action
from player import Player
from table import Table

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