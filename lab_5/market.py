from config import PRICE_FLUCTUATION
from inventory import take_slot, total_items, slot_count

def roll_market(potion_pool, rng):
    low, high = PRICE_FLUCTUATION
    return {
        potion["name"]: round(rng.uniform(low, high), 2)
        for potion in potion_pool
    }


def price_of(potion, market):
    return max(
        1,
        round(potion["base_price"] * market.get(potion["name"], 1.0))
    )


def sell_slot(player, index, market):
    slot = take_slot(player["potions"], index)
    earned = price_of(slot["item"], market) * slot["count"]
    player["gold"] += earned
    return earned


def sell_all(player, market):
    total = 0
    for index in range(slot_count(player["potions"])):
        if player["potions"]["slots"][index] is not None:
            total += sell_slot(player, index, market)
    return total


