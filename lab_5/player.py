from config import START_GOLD, INGREDIENT_SLOTS, INGREDIENT_STACK, POTION_SLOTS, POTION_STACK, DAILY_INGREDIENTS
from inventory import create_inventory, add_item

def create_player():
    return {
        "name": "Алхімік",
        "gold": START_GOLD,
        "day": 1,
        "ingredients": create_inventory(
            INGREDIENT_SLOTS, INGREDIENT_STACK, "Інгредієнти"
        ),
        "potions": create_inventory(
            POTION_SLOTS, POTION_STACK, "Зілля"
        )
    }


def receive_daily_ingredients(player, pool, rng):
    received = []
    lost = []

    weights = [1.0 / ingredient["rarity"] for ingredient in pool]
    drops = rng.choices(pool, weights=weights, k=DAILY_INGREDIENTS)

    for ingredient in drops:
        try:
            add_item(player["ingredients"], ingredient)
            received.append(ingredient)
        except (ValueError, TypeError):
            lost.append(ingredient)

    return received, lost


