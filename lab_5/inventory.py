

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


