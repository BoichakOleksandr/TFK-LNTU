products = [
    {"id": 1, "name": "Ноутбук", "price": 25000.00, "quantity": 5},
    {"id": 2, "name": "Мишка", "price": 750.50, "quantity": 10},
    {"id": 3, "name": "Клавіатура", "price": 1200.00, "quantity": 8},
    {"id": 4, "name": "Навушники", "price": 1800.99, "quantity": 6},
    {"id": 5, "name": "Монітор", "price": 8500.00, "quantity": 4}
]

# Кошик покупця
cart = []


# Lambda-функція для форматування ціни
format_price = lambda price: f"{price:.2f} грн"


# Функція пошуку товару за ID
def find_product(product_id):
    for product in products:
        if product["id"] == product_id:
            return product
    return None


# Функція виведення каталогу
def show_catalog():
    print("\n========== КАТАЛОГ ТОВАРІВ ==========")

    # Використання lambda для сортування товарів за ціною
    sorted_products = sorted(products, key=lambda product: product["price"])

    for product in sorted_products:
        print(
            f"{product['id']}. {product['name']} - "
            f"{format_price(product['price'])} | "
            f"Залишок: {product['quantity']}"
        )


# Функція додавання товару в кошик
def add_to_cart():
    show_catalog()

    try:
        product_id = int(input("\nВведіть ID товару: "))
        amount = int(input("Введіть кількість: "))

        product = find_product(product_id)

        if product is None:
            print("Товар з таким ID не знайдено.")
            return

        if amount <= 0:
            print("Кількість повинна бути більшою за 0.")
            return

        if amount > product["quantity"]:
            print("Недостатньо товару на складі.")
            return

        # Перевіряємо, чи товар вже є в кошику
        for item in cart:
            if item["id"] == product_id:
                item["quantity"] += amount
                print("Кількість товару в кошику збільшено.")
                return

        cart.append({
            "id": product["id"],
            "name": product["name"],
            "price": product["price"],
            "quantity": amount
        })

        print(f"Товар '{product['name']}' додано до кошика.")

    except ValueError:
        print("Помилка! Введіть правильне число.")


# Функція перегляду кошика
def show_cart():
    print("\n========== КОШИК ==========")

    if not cart:
        print("Кошик порожній.")
        return

    total = 0

    for item in cart:
        item_total = item["price"] * item["quantity"]
        total += item_total

        print(
            f"{item['name']} | "
            f"{item['quantity']} шт. | "
            f"{format_price(item['price'])} за шт. | "
            f"Сума: {format_price(item_total)}"
        )

    print("--------------------------------")
    print(f"Загальна сума: {format_price(total)}")


# Функція видалення товару з кошика
def remove_from_cart():
    if not cart:
        print("\nКошик порожній.")
        return

    show_cart()

    try:
        product_id = int(input("\nВведіть ID товару для видалення: "))

        for item in cart:
            if item["id"] == product_id:
                cart.remove(item)
                print("Товар видалено з кошика.")
                return

        print("Такого товару в кошику немає.")

    except ValueError:
        print("Помилка! Введіть правильний ID.")


# Функція покупки товарів
def buy_products():
    if not cart:
        print("\nКошик порожній. Немає що купувати.")
        return

    show_cart()

    answer = input("\nПідтвердити покупку? (так/ні): ").lower()

    if answer != "так":
        print("Покупку скасовано.")
        return

    # Зменшуємо залишок товарів на складі
    for item in cart:
        product = find_product(item["id"])
        product["quantity"] -= item["quantity"]

    # Lambda-функція для розрахунку загальної суми
    total = sum(
        map(
            lambda item: item["price"] * item["quantity"],
            cart
        )
    )

    print("\nПокупка успішно виконана!")
    print(f"До сплати: {format_price(total)}")

    cart.clear()


# Функція входу адміністратора
def admin_login():
    print("\n========== ВХІД АДМІНІСТРАТОРА ==========")

    login = input("Логін: ")
    password = input("Пароль: ")

    if login == "admin" and password == "1234":
        print("Вхід успішний!")
        admin_menu()
    else:
        print("Неправильний логін або пароль.")


# Функція перегляду залишків для адміністратора
def show_stock():
    print("\n========== ЗАЛИШКИ НА СКЛАДІ ==========")

    # Сортування за кількістю товарів
    sorted_products = sorted(
        products,
        key=lambda product: product["quantity"]
    )

    for product in sorted_products:
        print(
            f"{product['name']} | "
            f"Ціна: {format_price(product['price'])} | "
            f"Залишок: {product['quantity']} шт."
        )


# Меню адміністратора
def admin_menu():
    while True:
        print("\n========== МЕНЮ АДМІНІСТРАТОРА ==========")
        print("1. Переглянути залишки")
        print("2. Переглянути каталог")
        print("0. Вийти")

        choice = input("Ваш вибір: ")

        if choice == "1":
            show_stock()
        elif choice == "2":
            show_catalog()
        elif choice == "0":
            print("Вихід з режиму адміністратора.")
            break
        else:
            print("Невірний пункт меню.")

def pause():
    input("\nНатисніть Enter, щоб повернутися до головного меню...")
# Головне меню магазину
def main():
    while True:
        print("\n================================")
        print("       МІНІ-МАГАЗИН")
        print("================================")
        print("1. Переглянути каталог")
        print("2. Додати товар у кошик")
        print("3. Переглянути кошик")
        print("4. Видалити товар з кошика")
        print("5. Купити товари з кошика")
        print("6. Увійти як адміністратор")
        print("0. Вийти")
        print("================================")

        choice = input("Оберіть дію: ")

        if choice == "1":
            show_catalog()
            pause()

        elif choice == "2":
            add_to_cart()
            pause()

        elif choice == "3":
            show_cart()
            pause()

        elif choice == "4":
            remove_from_cart()
            pause()

        elif choice == "5":
            buy_products()
            pause()

        elif choice == "6":
            admin_login()
            pause()

        elif choice == "0":
            print("Дякую за використання магазину!")
            break

        else:
            print("Невірний пункт меню. Спробуйте ще раз.")


# Запуск програми
if __name__ == "__main__":
    main()