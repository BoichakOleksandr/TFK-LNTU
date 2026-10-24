import random
from collections import Counter

# -------------------- НАЛАШТУВАННЯ --------------------

POTION_SLOTS = 10
POTION_STACK = 10
INGREDIENT_SLOTS = 25
INGREDIENT_STACK = 25

INGREDIENT_POOL_SIZE = 200
POTION_POOL_SIZE = 50
POOL_SEED = 42

DAILY_INGREDIENTS = 5
START_GOLD = 50
DAILY_RENT = 15
MAX_DAYS = 30
WIN_GOLD = 3000
PRICE_FLUCTUATION = (0.8, 1.25)

PROPERTIES = [
    "Вогонь", "Вода", "Земля", "Повітря", "Світло",
    "Темрява", "Життя", "Смерть", "Розум", "Хаос"
]

BASE_NAMES = [
    "Папороть", "Корінь мандрагори", "Мох", "Гриб-дощовик", "Полин",
    "Ромашка", "Лаванда", "Звіробій", "Чортополох", "Живокіст",
    "Кора дуба", "Лист м'яти", "Цвіт липи", "Кропива", "Материнка",
    "Деревій", "Хміль", "Блекота", "Шипшина", "Чебрець"
]

EFFECTS = [
    "Лікування", "Сили", "Швидкості", "Невидимості", "Захисту",
    "Мудрості", "Удачі", "Стійкості", "Нічного бачення",
    "Дихання під водою"
]
ROMAN = ["I", "II", "III", "IV", "V"]


# -------------------- СТВОРЕННЯ ДАНИХ --------------------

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


# -------------------- ІНВЕНТАР --------------------

def create_inventory(slot_count, stack_size, title):
    return {
        "title": title,
        "stack_size": stack_size,
        "slots": [None] * slot_count
    }


def slot_count(inventory):
    return len(inventory["slots"])


def free_slots(inventory):
    return sum(1 for slot in inventory["slots"] if slot is None)


def total_items(inventory):
    return sum(slot["count"] for slot in inventory["slots"] if slot is not None)


def count_item(inventory, name):
    return sum(
        slot["count"] for slot in inventory["slots"]
        if slot is not None and slot["item"]["name"] == name
    )


def aggregate(inventory):
    result = {}
    for slot in inventory["slots"]:
        if slot is None:
            continue
        name = slot["item"]["name"]
        if name not in result:
            result[name] = {"item": slot["item"], "count": 0}
        result[name]["count"] += slot["count"]
    return result


def capacity_for(inventory, item):
    free = 0
    for slot in inventory["slots"]:
        if slot is None:
            free += inventory["stack_size"]
        elif slot["item"]["name"] == item["name"]:
            free += inventory["stack_size"] - slot["count"]
    return free


def add_item(inventory, item, amount=1):
    if amount <= 0:
        raise ValueError("Кількість має бути > 0")

    if capacity_for(inventory, item) < amount:
        raise ValueError(
            f'{inventory["title"]}: немає місця для «{item["name"]}» x{amount}'
        )

    remaining = amount

    for slot in inventory["slots"]:
        if remaining == 0:
            break
        if (slot is not None
                and slot["item"]["name"] == item["name"]
                and slot["count"] < inventory["stack_size"]):
            put = min(inventory["stack_size"] - slot["count"], remaining)
            slot["count"] += put
            remaining -= put

    for index, slot in enumerate(inventory["slots"]):
        if remaining == 0:
            break
        if slot is None:
            put = min(inventory["stack_size"], remaining)
            inventory["slots"][index] = {"item": item, "count": put}
            remaining -= put


def remove_item(inventory, name, amount=1):
    if amount <= 0:
        raise ValueError("Кількість має бути > 0")

    available = count_item(inventory, name)
    if available < amount:
        raise ValueError(f"«{name}»: потрібно {amount}, є {available}")

    remaining = amount
    for index in range(len(inventory["slots"]) - 1, -1, -1):
        slot = inventory["slots"][index]
        if remaining == 0:
            break
        if slot is not None and slot["item"]["name"] == name:
            take = min(slot["count"], remaining)
            slot["count"] -= take
            remaining -= take
            if slot["count"] == 0:
                inventory["slots"][index] = None


def take_slot(inventory, index):
    if index < 0 or index >= len(inventory["slots"]):
        raise ValueError("Такого слота не існує")
    slot = inventory["slots"][index]
    if slot is None:
        raise ValueError("Цей слот порожній")
    inventory["slots"][index] = None
    return slot


# -------------------- ГРАВЕЦЬ --------------------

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


# -------------------- АЛХІМІЯ --------------------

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


# -------------------- МАГАЗИН --------------------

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


# -------------------- ВВІД ТА ВИВІД --------------------

def ask_int(prompt, low, high):
    while True:
        try:
            value = int(input(prompt).strip())
            if not low <= value <= high:
                print(f"Введіть число від {low} до {high}.")
                continue
            return value
        except ValueError:
            print("Потрібно ввести ціле число.")


def print_intro():
    print("=" * 56)
    print("   ГРА «АЛХІМІК»")
    print("=" * 56)
    print(f"Мета: накопичити {WIN_GOLD} золота за {MAX_DAYS} днів.")
    print(f"Щодня ти платиш {DAILY_RENT} золота за оренду лабораторії.")
    print("Щодня видається 5 інгредієнтів. Вари зілля та продавай їх увечері.\n")


def print_status(player):
    print(
        f'\n--- День {player["day"]}/{MAX_DAYS} | '
        f'Золото: {player["gold"]}/{WIN_GOLD} ---'
    )


def print_ingredients(inventory):
    occupied = slot_count(inventory) - free_slots(inventory)
    print(f'\n[Інгредієнти] слотів зайнято: {occupied}/{slot_count(inventory)}')

    any_item = False
    for index, slot in enumerate(inventory["slots"], 1):
        if slot is not None:
            any_item = True
            item = slot["item"]
            print(
                f'  {index:>2}. {item["name"]} '
                f'[{item["prop"]}] x{slot["count"]}'
            )

    if not any_item:
        print("  (порожньо)")


def print_potions(inventory, market=None):
    occupied = slot_count(inventory) - free_slots(inventory)
    print(f'\n[Зілля] слотів зайнято: {occupied}/{slot_count(inventory)}')

    any_item = False
    for index, slot in enumerate(inventory["slots"], 1):
        if slot is not None:
            any_item = True
            potion = slot["item"]
            extra = ""
            if market is not None:
                extra = f' | ціна сьогодні: {price_of(potion, market)} за шт.'
            print(
                f'  {index:>2}. {potion["name"]} '
                f'x{slot["count"]}{extra}'
            )

    if not any_item:
        print("  (порожньо)")


def format_recipe(potion):
    return ", ".join(
        f"{prop} x{amount}"
        for prop, amount in potion["recipe"].items()
    )


def print_recipe_book(potions):
    print("\n[Книга рецептів]")
    for potion in potions:
        print(
            f'  {potion["name"]:<34} | '
            f'{format_recipe(potion):<38} | '
            f'база: {potion["base_price"]}'
        )


# -------------------- КІНЦІВКИ ТА ОРЕНДА --------------------

def check_victory(player):
    if player["gold"] >= WIN_GOLD:
        return {
            "title": "ПЕРЕМОГА: Королівський алхімік",
            "text": (
                f'За {player["day"]} дн. ти накопичив {player["gold"]} золота. '
                "Про твої зілля дізнався сам король і призначив тебе "
                "придворним алхіміком. Лабораторія в палаці - твоя!"
            )
        }
    return None


def pay_rent(player):
    if player["gold"] < DAILY_RENT:
        return False
    player["gold"] -= DAILY_RENT
    return True


def eviction_ending(player):
    return {
        "title": "ПОРАЗКА: Виселення",
        "text": (
            f'На {player["day"]}-й день у тебе не знайшлося '
            f'{DAILY_RENT} золота на оренду. Господар викинув казани '
            "на вулицю, а ти став мандрівним травником."
        )
    }


def timeout_ending(player):
    return {
        "title": "ПОРАЗКА: Забутий алхімік",
        "text": (
            f'Минуло {MAX_DAYS} днів, але з {player["gold"]} золота '
            f'(потрібно {WIN_GOLD}) ти так і не здобув слави. '
            "Король обрав іншого алхіміка."
        )
    }


# -------------------- ІГРОВИЙ ПРОЦЕС --------------------

def start_day(player, ingredient_pool, rng):
    received, lost = receive_daily_ingredients(player, ingredient_pool, rng)

    print(f'\n===== ДЕНЬ {player["day"]} =====')
    print("Сьогодні ти отримав:")
    for ingredient in received:
        print(f'  + {ingredient["name"]}')
    for ingredient in lost:
        print(f'  ! Немає місця, втрачено: {ingredient["name"]}')


def brew_menu(player, potion_pool):
    craftable = [
        potion for potion in potion_pool
        if can_craft(player, potion)
    ]

    if not craftable:
        print(
            "З поточних інгредієнтів нічого зварити не можна "
            "(або інвентар зілля повний)."
        )
        return

    print("\nМожна зварити:")
    for index, potion in enumerate(craftable, 1):
        print(
            f'  {index:>2}. {potion["name"]} '
            f'({format_recipe(potion)})'
        )
    print("   0. Назад")

    index = ask_int("Яке зілля? ", 0, len(craftable))
    if index == 0:
        return

    potion = craftable[index - 1]
    amount = ask_int("Скільки штук (1-10)? ", 1, 10)
    made = 0

    for _ in range(amount):
        try:
            craft_potion(player, potion)
            made += 1
        except ValueError as error:
            print(f"Зупинено: {error}")
            break

    print(f'Зварено: {made} x {potion["name"]}')


def day_menu(player, potion_pool):
    while True:
        print_status(player)
        print(
            "1. Мої інгредієнти\n"
            "2. Мої зілля\n"
            "3. Книга рецептів\n"
            "4. Варити зілля\n"
            "5. Завершити день (продаж + оренда)"
        )
        choice = ask_int("Ваш вибір: ", 1, 5)

        if choice == 1:
            print_ingredients(player["ingredients"])
        elif choice == 2:
            print_potions(player["potions"])
        elif choice == 3:
            print_recipe_book(potion_pool)
        elif choice == 4:
            brew_menu(player, potion_pool)
        else:
            return


def sale_phase(player, potion_pool, rng):
    market = roll_market(potion_pool, rng)
    print("\n--- ВЕЧІР: ринок ---")

    while True:
        if total_items(player["potions"]) == 0:
            print("Зілля для продажу немає.")
            return

        print_potions(player["potions"], market)
        print("1. Продати все\n2. Продати слот\n0. Завершити продаж")
        choice = ask_int("Ваш вибір: ", 0, 2)

        if choice == 0:
            return
        try:
            if choice == 1:
                print(f"Виручка: {sell_all(player, market)} золота")
            else:
                index = ask_int(
                    "Номер слота: ", 1, slot_count(player["potions"])
                )
                print(
                    f"Виручка: "
                    f"{sell_slot(player, index - 1, market)} золота"
                )
        except ValueError as error:
            print(f"Не вдалося продати: {error}")


def end_day(player, potion_pool, rng):
    sale_phase(player, potion_pool, rng)

    victory = check_victory(player)
    if victory is not None:
        return victory

    if not pay_rent(player):
        return eviction_ending(player)

    print(
        f'Оренда сплачена: -{DAILY_RENT} золота. '
        f'Залишилось: {player["gold"]}'
    )

    if player["day"] >= MAX_DAYS:
        return timeout_ending(player)

    player["day"] += 1
    return None


def main():
    rng = random.Random()
    ingredient_pool = build_ingredient_pool()
    potion_pool = build_potion_pool()
    player = create_player()

    print_intro()
    ending = None

    while ending is None:
        start_day(player, ingredient_pool, rng)
        day_menu(player, potion_pool)
        ending = end_day(player, potion_pool, rng)

    print("\n" + "=" * 56)
    print(ending["title"])
    print(ending["text"])
    print("=" * 56)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nГру перервано гравцем.")
    except EOFError:
        print("\nВвід завершено. Вихід із гри.")
    except Exception as error:
        print(f"Непередбачена помилка: {error}")
    finally:
        print("Дякуємо за гру!")
