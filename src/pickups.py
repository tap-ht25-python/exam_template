import random

class Item:
    """Representerar saker man kan plocka upp."""
    def __init__(self, name, value=10, symbol="?"):
        self.name = name
        self.value = value
        self.symbol = symbol
        self.originalplaced = False

    def __str__(self):
        return self.symbol

    def name(self):
        return self.name


pickups = [Item("carrot"), Item("apple"), Item("strawberry"), Item("cherry"), Item("watermelon"), Item("radish"), Item("cucumber"), Item("meatball")]
Traps = [Item("Trap",-10, "T")]
Other_Items = [Item("Spade",0,"S")]
Keys = [Item("Key",0,"K")]
Exits = [Item("Exit",0,"E")]

TYPE = {
    "pickup": pickups,
    "trap": Traps,
    "other_item": Other_Items,
    "key": Keys,
    "exit": Exits
}

def get_Pickup ():
    return random.choice(pickups)

def place_randomly (grid, type_name):
    items = TYPE[type_name.casefold()]
    item = random.choice(items)
    while True:
        x = grid.get_random_x()
        y = grid.get_random_y()
        if grid.is_empty(x, y):
            grid.set(x, y, item)
            break

def randomize(grid):
    for i in range(1):
        for item in pickups:
            while True:
                # slumpa en position tills vi hittar en som är ledig
                x = grid.get_random_x()
                y = grid.get_random_y()
                if grid.is_empty(x, y):
                    item.originalplaced = True
                    grid.set(x, y, item)
                    break  # avbryt while-loopen, fortsätt med nästa varv i for-loopen
