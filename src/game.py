from . import grid, pickups
from .player import Player

# Starta spelet genom att köra `python -m src.game` i terminalen.

MOVE = {
    "w": (0, -1),
    "a": (-1, 0),
    "s": (0, 1),
    "d": (1, 0),
}

QUIT = {"q", "x"}
HELP_TEXT = "Commands: WASD move, J+WASD jump, I inventory, H help, Q quit"


class Game:
    def __init__(self, game_grid=None, player=None, setup=True, required_fruits=None):
        self.grid = game_grid if game_grid is not None else grid.Grid()
        self.required_fruits = required_fruits if required_fruits is not None else pickups.FRUIT_NAMES
        self.player = player
        self.won = False

        if setup:
            self.setup_world()
        elif self.player is not None:
            self.grid.set_player(self.player)

    def setup_world(self):
        self.grid.make_walls()
        self.grid.random_walls(0.20, 400)

        start_x, start_y = self.grid.get_mid()
        start_position = self.grid.find_empty_near(start_x, start_y)
        if start_position is None:
            raise RuntimeError("Could not find a valid starting position.")

        self.player = Player(start_position[0], start_position[1])
        self.grid.set_player(self.player)

        pickups.place_randomly(self.grid, "exit", 1)
        pickups.place_randomly(self.grid, "key", 5, original=True)
        pickups.place_randomly(self.grid, "chest", 5, original=True)
        pickups.place_randomly(self.grid, "spade", 1, original=True)
        pickups.place_randomly(self.grid, "trap", 3)
        pickups.place_all_fruits(self.grid, original=True)

    def score(self):
        return self.player.get_score(self.required_fruits)

    def print_status(self):
        print("--------------------------------------")
        print(f"Round {self.player.steps_taken + 1}")
        print(f"You have {self.score()} points.")
        print(f"Grace moves left: {self.player.grace_moves_left}")
        print(self.grid)

    def show_inventory(self):
        if not self.player.inventory:
            print("Inventory is empty.")
            return

        item_names = ", ".join(item.name for item in self.player.inventory)
        print(f"Inventory: {item_names}")
        if self.player.has_fruit_salad(self.required_fruits):
            print("Fruktsallad is active.")

    def all_original_items_collected(self):
        for _, _, tile in self.grid.iter_tiles():
            if isinstance(tile, pickups.Item) and tile.original and tile.counts_for_exit:
                return False
        return True

    def try_move(self, dx, dy):
        steps = max(abs(dx), abs(dy))
        if steps == 0:
            return False, "Path blocked."

        step_x = dx // steps
        step_y = dy // steps
        messages = []
        moved = False
        interrupted = False

        for _ in range(steps):
            target_x = self.player.pos_x + step_x
            target_y = self.player.pos_y + step_y

            if not self.grid.is_inside(target_x, target_y):
                interrupted = True
                break

            target_tile = self.grid.get(target_x, target_y)
            if target_tile == self.grid.wall:
                if self.player.consume_first_by_category("spade") is None:
                    interrupted = True
                    break
                self.grid.clear(target_x, target_y)
                messages.append("Your spade broke a wall.")

            self.player.move(step_x, step_y)
            self.player.record_step()
            moved = True

        if not moved:
            return False, "Path blocked."

        if interrupted:
            messages.append("Movement stopped by a wall.")

        final_x = self.player.pos_x
        final_y = self.player.pos_y
        final_tile = self.grid.get(final_x, final_y)

        if isinstance(final_tile, pickups.Item):
            item_message = final_tile.on_land(self, self.player, final_x, final_y)
            if item_message:
                messages.append(item_message)

        if not self.won and self.player.steps_taken % 25 == 0:
            if pickups.place_randomly(self.grid, "fruit", 1):
                messages.append("Fertile soil spawned a new fruit.")

        if not self.won and self.player.steps_taken % 5 == 0:
            if pickups.place_randomly(self.grid, "spade", 1):
                messages.append("A new spade appeared.")

        return True, " ".join(messages) if messages else None

    def handle_command(self, cmd):
        if cmd in QUIT:
            return True, None, False

        if len(cmd) == 2 and cmd[0] == "j" and cmd[1] in MOVE:
            dx, dy = MOVE[cmd[1]]
            did_move, message = self.try_move(dx * 2, dy * 2)
            return False, message, did_move

        if cmd in MOVE:
            dx, dy = MOVE[cmd]
            did_move, message = self.try_move(dx, dy)
            return False, message, did_move

        if cmd == "i":
            self.show_inventory()
            return False, None, False

        if cmd == "h":
            print(HELP_TEXT)
            return False, None, False

        return False, "Unknown command.", False

    def run(self):
        self.print_status()

        while True:
            cmd = input(f"Command ({HELP_TEXT}): ").strip().casefold()
            should_quit, message, did_move = self.handle_command(cmd)

            if message:
                print(message)

            if did_move:
                self.print_status()

            if should_quit or self.won:
                break

        if self.won:
            print("Thank you for playing. You escaped Fruit Loop!")
        else:
            print("Thank you for playing!")


def main():
    Game().run()


if __name__ == "__main__":
    main()
