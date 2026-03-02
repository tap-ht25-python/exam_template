from sqlalchemy import false
import pickups

class Player:
    marker = "@"

    def __init__(self, x, y):
        self.pos_x = x
        self.pos_y = y
        self.inventory =[]
        self.spades = 0
        self.movement = 0
        self.rounds = 1
        self.graceperiod = 0
        self.fruktsallad = False

    # Flyttar spelaren. "dx" och "dy" är skillnaden
    def move(self, dx, dy):
        """Flyttar spelaren.\n
        dx = horisontell förflyttning, från vänster till höger\n
        dy = vertikal förflyttning, uppifrån och ned"""
        self.movement += 1
        self.pos_x += dx
        self.pos_y += dy

    def can_move(self, dx, dy, grid):
        #TODO: returnera True om det inte står något i vägen
        new_x = self.pos_x + dx
        new_y = self.pos_y + dy
        return (0 <= new_x < grid.width and 0 <= new_y < grid.height and grid.get(new_x, new_y) != grid.wall)

    def has_fruktsallad(self):
        old_fruktsallad = self.fruktsallad
        all_items = {i.name for i in pickups.pickups}
        inventory_items = {i.name for i in self.inventory}
        self.fruktsallad = all_items.issubset(inventory_items)
        if self.fruktsallad != old_fruktsallad:
            print("You just made Fruktsallad. Your Inventory is now Fruktsallad and your fruits are TWICE as juicy")
        return self.fruktsallad

    def get_score(self):
        score = sum(item.value for item in self.inventory)
        if self.has_fruktsallad():
            score *= 2
        score -= self.movement
        return score

    def add_pickup(self, pickup):
        self.inventory.append(pickup)
        self.graceperiod = 5


