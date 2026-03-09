import random


FRUIT_NAMES = (
    "carrot",
    "apple",
    "strawberry",
    "cherry",
    "watermelon",
    "radish",
    "cucumber",
    "meatball", #Detta var ju ett roligt skämt David :) Blir en god fruktsallad 
)


class Item:
    category = "item"
    counts_for_exit = False

    def __init__(self, name, symbol, value=0, original=False):
        self.name = name
        self.symbol = symbol
        self.value = value
        self.original = original

    def __str__(self):
        return self.symbol

    def on_land(self, game, player, x, y):
        return None

    def score_value(self, player, required_fruits):
        return self.value


class Fruit(Item):
    category = "fruit"
    counts_for_exit = True

    def __init__(self, name, original=False):
        super().__init__(name=name, symbol="?", value=10, original=original)

    def on_land(self, game, player, x, y):
        player.add_item(self)
        game.grid.clear(x, y)

        messages = [f"You found {self.name}."]
        if player.check_and_activate_fruit_salad(game.required_fruits):
            messages.append("Fruktsallad! All fruits are now worth 20 points.")
        return " ".join(messages)

    def score_value(self, player, required_fruits):
        if player.has_fruit_salad(required_fruits):
            return 20
        return self.value


class Trap(Item):
    category = "trap"

    def __init__(self, original=False):
        super().__init__(name="Trap", symbol="?", value=0, original=original)

    def on_land(self, game, player, x, y):
        player.apply_trap_damage(10)
        return "Trap! -10 points."


class Key(Item):
    category = "key"
    counts_for_exit = True

    def __init__(self, original=False):
        super().__init__(name="Key", symbol="K", value=0, original=original)

    def on_land(self, game, player, x, y):
        player.add_item(self)
        game.grid.clear(x, y)
        return "You found a key."


class Spade(Item):
    category = "spade"
    counts_for_exit = True

    def __init__(self, original=False):
        super().__init__(name="Spade", symbol="S", value=0, original=original)

    def on_land(self, game, player, x, y):
        player.add_item(self)
        game.grid.clear(x, y)
        return "You found a spade."


class Treasure(Item):
    category = "treasure"

    def __init__(self):
        super().__init__(name="Treasure", symbol="$", value=100, original=False)


class Chest(Item):
    category = "chest"
    counts_for_exit = True

    def __init__(self, original=False):
        super().__init__(name="Chest", symbol="C", value=0, original=original)

    def on_land(self, game, player, x, y):
        if player.consume_first_by_category("key") is None:
            return "The chest is locked. You need a key."

        player.add_item(Treasure())
        game.grid.clear(x, y)
        return "You opened the chest and found treasure worth 100 points."


class Exit(Item):
    category = "exit"

    def __init__(self):
        super().__init__(name="Exit", symbol="E", value=0, original=False)

    def on_land(self, game, player, x, y):
        if game.all_original_items_collected():
            game.won = True
            return "You reached the exit. You win!"
        return "The exit is inactive until all original items are collected."


def create_item(kind, original=False):
    item_kind = kind.casefold()

    if item_kind in {"fruit", "pickup"}:
        return Fruit(random.choice(FRUIT_NAMES), original=original)
    if item_kind == "trap":
        return Trap(original=original)
    if item_kind == "spade":
        return Spade(original=original)
    if item_kind == "key":
        return Key(original=original)
    if item_kind == "chest":
        return Chest(original=original)
    if item_kind == "exit":
        return Exit()

    raise ValueError(f"Unknown item type: {kind}")


def place_randomly(grid, kind, number_of_items=1, original=False):
    placed_items = []

    for _ in range(number_of_items):
        position = grid.find_random_empty()
        if position is None:
            break

        item = create_item(kind, original=original)
        grid.set(position[0], position[1], item)
        placed_items.append(item)

    return placed_items


def place_all_fruits(grid, original=False):
    placed_items = []

    for fruit_name in FRUIT_NAMES:
        position = grid.find_random_empty()
        if position is None:
            break

        fruit = Fruit(fruit_name, original=original)
        grid.set(position[0], position[1], fruit)
        placed_items.append(fruit)

    return placed_items
