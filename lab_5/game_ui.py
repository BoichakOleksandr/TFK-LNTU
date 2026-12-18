from market import price_of
from inventory import slot_count, free_slots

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


