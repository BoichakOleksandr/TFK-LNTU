from inventory import aggregate, capacity_for, remove_item, add_item

def plan_ingredients(inventory, potion):
    available = aggregate(inventory)
    plan = []

    for prop, need in potion["recipe"].items():
        candidates = [
            (data["item"], data["count"])
            for data in available.values()
            if data["item"]["prop"] == prop
        ]
        candidates.sort(key=lambda pair: (
            pair[0]["rarity"], pair[0]["name"]
        ))

        for item, amount in candidates:
            if need == 0:
                break
            take = min(amount, need)
            plan.append((item["name"], take))
            need -= take

        if need > 0:
            raise ValueError(f"Бракує {need} x «{prop}»")

    return plan


def can_craft(player, potion):
    try:
        if capacity_for(player["potions"], potion) < 1:
            return False
        plan_ingredients(player["ingredients"], potion)
        return True
    except (ValueError, TypeError, KeyError):
        return False


def craft_potion(player, potion):
    if capacity_for(player["potions"], potion) < 1:
        raise ValueError("Інвентар зілля заповнений")

    plan = plan_ingredients(player["ingredients"], potion)

    for name, amount in plan:
        remove_item(player["ingredients"], name, amount)

    add_item(player["potions"], potion, 1)


