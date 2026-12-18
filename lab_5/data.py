import random
from collections import Counter
from config import PROPERTIES, BASE_NAMES, EFFECTS, ROMAN, INGREDIENT_POOL_SIZE, POTION_POOL_SIZE, POOL_SEED

def build_ingredient_pool():
    pool = []
    for prop in PROPERTIES:
        for index, base in enumerate(BASE_NAMES):
            pool.append({
                "name": f"{base} ({prop})",
                "prop": prop,
                "rarity": index // 5 + 1
            })

    if len(pool) < INGREDIENT_POOL_SIZE:
        raise ValueError("Пул інгредієнтів менший за мінімум.")
    return pool


def build_potion_pool():
    rng = random.Random(POOL_SEED)
    used = set()
    pool = []

    for effect in EFFECTS:
        for tier in range(1, 6):
            needed = tier + 1
            combo = None

            for _ in range(1000):
                candidate = tuple(sorted(rng.choices(PROPERTIES, k=needed)))
                if candidate not in used:
                    combo = candidate
                    break

            if combo is None:
                raise ValueError("Не вдалося створити унікальний рецепт.")

            used.add(combo)
            pool.append({
                "name": f"Зілля {effect} {ROMAN[tier - 1]}",
                "tier": tier,
                "recipe": dict(Counter(combo)),
                "base_price": needed * 18 + tier * 12
            })

    if len(pool) < POTION_POOL_SIZE:
        raise ValueError("Пул зіль менший за мінімум.")
    return pool


