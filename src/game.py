import grid
from player import Player
import pickups

MOVE = {
    "w": (0, -1),
    "a": (-1, 0),
    "s": (0, 1),
    "d": (1, 0),
}

QUIT = {"q", "x"}

Print_Info = {"i"}

# TODO: flytta denna till en annan fil
def print_status(game_grid, player, score):
    """Visa spelvärlden och antal poäng."""
    print("--------------------------------------")
    print ("Round " + str(player.rounds))
    print(f"You have {score} points.")
    print(str(player.graceperiod))
    print(game_grid)

def spawn_exit():
    print ("TODO: Spawn exit")

def show_inventory(player):
    if not player.inventory:
        print("Inventory is empty.")
    elif player.fruktsallad:
        print("You made frukstallad with:", ", ".join(item.name for item in player.inventory))
    else:
        print("Inventory:", ", ".join(item.name for item in player.inventory))
        print(player.fruktsallad)

def try_move(player, g, dx, dy):
    """Attempts to move player; returns a message string (or None)."""

    steps = max(abs(dx),abs(dy))
    step_x = dx // steps
    step_y = dy // steps

    moved = False

    for _ in range(steps):
        if not player.can_move(step_x, step_y, g):
            break
        # move
        player.move(step_x, step_y)
        moved = True

    if not moved:
        return False, "Path Blocked"

    # pick up ONLY on final position
    final_x, final_y = player.pos_x, player.pos_y
    maybe_item = g.get(final_x, final_y)

    # pickup
    if isinstance(maybe_item, pickups.Item):
        player.inventory.append(maybe_item)
        """if maybe_item.originalplaced:
            originalpickups -= 1
            if originalpickups == 0:
                print("Spawn_Exit()")"""
        g.clear(final_x, final_y)
        return True, f"You found a {maybe_item.name}, +{maybe_item.value} points."

    return True, None

def handle_command(cmd, player, g):
    """
    Handles one command.
    Returns (should_quit: bool, message: str|None)
    """
    if cmd in QUIT:
        return True, None, False

    """Jump"""
    if len(cmd)==2 and cmd[0]=="j" and cmd[1] in MOVE:
        dx,dy = MOVE[cmd[1]]
        dx *= 2
        dy *= 2
        did_move, msg = try_move(player, g, dx, dy)
        return False, msg, did_move

    """Normal move"""
    if cmd in MOVE:
        dx, dy = MOVE[cmd]
        did_move, msg = try_move(player, g, dx, dy)
        return False, msg, did_move

    # other commands (examples)
    if cmd == "i":
        show_inventory(player)
        return False, None, False

    if cmd == "h":
        print("Commands: WASD move, I inventory, Q/X quit")
        return False, None, False

    return False, "Unknown command", False


""" Setup """
g = grid.Grid()
g.make_walls()

g.random_walls(0.20, 400)

x, y = g.get_mid()
x, y = g.find_empty_near(x, y)
player = Player(x, y)
g.set_player(player)
score = player.get_score()

pickups.randomize(g)
originalpickups = len(pickups.pickups)

""" --- main loop ---"""
print_status(g, player, score)

while True:

    cmd = input("Command (WASD move, J+WASD Jump, I inventory, H help, Q quit): ").casefold()

    should_quit, msg, did_move = handle_command(cmd, player, g)
    if msg:
        print(msg)

    if did_move:
        player.rounds += 1
        score = player.get_score()
        print_status(g, player, score)
        """add new fruit after 25 rounds: Bördig Jord"""
        if player.rounds % 25 == 0:
            pickups.place_randomly(g, "pickup")

    if should_quit:
        break

# Hit kommer vi när while-loopen slutar
print("Thank you for playing!")
