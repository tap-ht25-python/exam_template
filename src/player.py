class Player:
    marker = "@"

    def __init__(self, x, y):
        self.pos_x = x
        self.pos_y = y
        self.inventory = []
        self.steps_taken = 0
        self.floor_penalty = 0
        self.trap_penalty = 0
        self.grace_moves_left = 0
        self.fruit_salad_active = False

    def move(self, dx, dy):
        self.pos_x += dx
        self.pos_y += dy

    def record_step(self):
        self.steps_taken += 1
        if self.grace_moves_left > 0:
            self.grace_moves_left -= 1
            return
        self.floor_penalty += 1

    def add_item(self, item):
        self.inventory.append(item)
        self.grace_moves_left = 5

    def apply_trap_damage(self, amount):
        self.trap_penalty += amount

    def consume_first_by_category(self, category):
        for index, item in enumerate(self.inventory):
            if getattr(item, "category", "") == category:
                return self.inventory.pop(index)
        return None

    def collected_fruit_names(self):
        return {
            item.name
            for item in self.inventory
            if getattr(item, "category", "") == "fruit"
        }

    def has_fruit_salad(self, required_fruits):
        return set(required_fruits).issubset(self.collected_fruit_names())

    def check_and_activate_fruit_salad(self, required_fruits):
        is_active = self.has_fruit_salad(required_fruits)
        just_activated = is_active and not self.fruit_salad_active
        self.fruit_salad_active = is_active
        return just_activated

    def get_score(self, required_fruits):
        item_points = sum(
            item.score_value(self, required_fruits)
            for item in self.inventory
        )
        return item_points - self.floor_penalty - self.trap_penalty
