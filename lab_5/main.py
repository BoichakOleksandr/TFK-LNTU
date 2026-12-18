import random
from config import WIN_GOLD, DAILY_RENT, MAX_DAYS
from data import build_ingredient_pool, build_potion_pool
from player import create_player, receive_daily_ingredients
from alchemy import can_craft, craft_potion
from market import roll_market, sell_all, sell_slot
from inventory import total_items, slot_count
from game_ui import (ask_int, print_intro, print_status, print_ingredients,
                     print_potions, print_recipe_book, format_recipe)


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
