import streamlit as st

# Hi-Lo verdier
values = {
    "2": 1, "3": 1, "4": 1, "5": 1, "6": 1,
    "7": 0, "8": 0, "9": 0,
    "10": -1, "J": -1, "Q": -1, "K": -1, "A": -1
}

# App state
if "running_count" not in st.session_state:
    st.session_state.running_count = 0
if "cards_seen" not in st.session_state:
    st.session_state.cards_seen = 0

st.title("🃏 Blackjack Trainer med Korttelling")

total_decks = st.sidebar.number_input("Antall kortstokker i skoen", 1, 8, 6)

# Funksjoner
def hand_value(cards):
    total, aces = 0, 0
    for c in cards:
        if c in ["J", "Q", "K", "10"]:
            total += 10
        elif c == "A":
            total += 11
            aces += 1
        else:
            total += int(c)
    while total > 21 and aces:
        total -= 10
        aces -= 1
    return total

def is_soft(cards):
    return "A" in cards and hand_value(cards) <= 21 and hand_value(cards) - 11 < 11

def basic_strategy(player_cards, dealer_card):
    value = hand_value(player_cards)

    # Splits
    if len(player_cards) == 2 and player_cards[0] == player_cards[1]:
        pair = player_cards[0]
        if pair in ["A", "8"]:
            return "Split"
        elif pair in ["10", "J", "Q", "K"]:
            return "Stand"
        elif pair == "9":
            return "Split" if dealer_card not in ["7", "10", "A"] else "Stand"
        elif pair == "7":
            return "Split" if dealer_card in ["2","3","4","5","6","7"] else "Hit"
        elif pair == "6":
            return "Split" if dealer_card in ["2","3","4","5","6"] else "Hit"
        elif pair == "4":
            return "Split" if dealer_card in ["5","6"] else "Hit"
        elif pair in ["2","3"]:
            return "Split" if dealer_card in ["2","3","4","5","6","7"] else "Hit"

    # Soft totals
    if is_soft(player_cards):
        if value >= 19:
            return "Stand" if dealer_card not in ["6"] else "Double Down"
        elif value == 18:
            if dealer_card in ["2","7","8"]:
                return "Stand"
            elif dealer_card in ["3","4","5","6"]:
                return "Double Down"
            else:
                return "Hit"
        elif value in [15,16,17]:
            return "Double Down" if dealer_card in ["4","5","6"] else "Hit"
        elif value in [13,14]:
            return "Double Down" if dealer_card in ["5","6"] else "Hit"

    # Hard totals
    if value >= 17:
        return "Stand"
    elif 13 <= value <= 16:
        return "Stand" if dealer_card in ["2","3","4","5","6"] else "Hit"
    elif value == 12:
        return "Stand" if dealer_card in ["4","5","6"] else "Hit"
    elif value == 11:
        return "Double Down"
    elif value == 10:
        return "Double Down" if dealer_card not in ["10","A"] else "Hit"
    elif value == 9:
        return "Double Down" if dealer_card in ["3","4","5","6"] else "Hit"
    else:
        return "Hit"

# Input
player_input = st.text_input("Dine kort (skriv f.eks. '10 A')", "")
dealer_input = st.text_input("Dealers synlige kort", "")

if st.button("Analyser"):
    if player_input and dealer_input:
        player_cards = player_input.split()
        dealer_card = dealer_input.strip()

        # Oppdater telling
        for card in player_cards + [dealer_card]:
            if card in values:
                st.session_state.running_count += values[card]
                st.session_state.cards_seen += 1

        decks_left = max((total_decks * 52 - st.session_state.cards_seen) / 52, 1)
        true_count = st.session_state.running_count / decks_left

        # Anbefaling
        anbefaling = basic_strategy(player_cards, dealer_card)

        st.subheader("Resultat")
        st.write(f"🃏 Dine kort: {player_cards} (verdi {hand_value(player_cards)})")
        st.write(f"🂠 Dealer viser: {dealer_card}")
        st.write(f"📊 Running Count: {st.session_state.running_count}")
        st.write(f"📊 True Count: {true_count:.2f}")
        st.success(f"👉 Anbefaling: **{anbefaling}**")
