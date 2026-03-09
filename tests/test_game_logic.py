from src import pickups
from src.game import Game
from src.grid import Grid
from src.player import Player


def make_game(required_fruits=None):
    game_grid = Grid()
    player = Player(2, 2)
    return Game(
        game_grid=game_grid,
        player=player,
        setup=False,
        required_fruits=required_fruits,
    )


def test_fruit_pickup_adds_item_and_clears_tile():
    game = make_game(required_fruits=("apple",))
    fruit = pickups.Fruit("apple", original=True)

    game.grid.set(4, 4, fruit)
    message = fruit.on_land(game, game.player, 4, 4)

    assert fruit in game.player.inventory
    assert game.grid.get(4, 4) == game.grid.empty
    assert "apple" in message
    assert "Fruktsallad" in message
    assert fruit.score_value(game.player, game.required_fruits) == 20


def test_chest_stays_locked_without_key():
    game = make_game()
    chest = pickups.Chest(original=True)

    game.grid.set(3, 2, chest)
    message = chest.on_land(game, game.player, 3, 2)

    assert message == "The chest is locked. You need a key."
    assert game.grid.get(3, 2) is chest
    assert game.player.inventory == []


def test_chest_consumes_key_and_adds_treasure():
    game = make_game()
    chest = pickups.Chest(original=True)
    key = pickups.Key()
    game.player.add_item(key)

    game.grid.set(3, 2, chest)
    message = chest.on_land(game, game.player, 3, 2)

    inventory_categories = [item.category for item in game.player.inventory]
    assert "key" not in inventory_categories
    assert "treasure" in inventory_categories
    assert game.grid.get(3, 2) == game.grid.empty
    assert "100 points" in message


def test_try_move_stops_at_wall_without_spade():
    game = make_game()
    target_x = game.player.pos_x + 1
    target_y = game.player.pos_y
    game.grid.set(target_x, target_y, game.grid.wall)

    did_move, message = game.try_move(1, 0)

    assert did_move is False
    assert message == "Path blocked."
    assert (game.player.pos_x, game.player.pos_y) == (2, 2)


def test_try_move_uses_spade_to_break_wall_and_move():
    game = make_game()
    game.player.add_item(pickups.Spade())
    target_x = game.player.pos_x + 1
    target_y = game.player.pos_y
    game.grid.set(target_x, target_y, game.grid.wall)

    did_move, message = game.try_move(1, 0)

    assert did_move is True
    assert (game.player.pos_x, game.player.pos_y) == (3, 2)
    assert game.grid.get(target_x, target_y) == game.grid.empty
    assert "spade" not in [item.category for item in game.player.inventory]
    assert "spade broke a wall" in message


def test_jump_only_collects_item_on_landing_tile():
    game = make_game(required_fruits=("banana",))
    first_tile_fruit = pickups.Fruit("apple")
    landing_tile_fruit = pickups.Fruit("banana")

    game.grid.set(3, 2, first_tile_fruit)
    game.grid.set(4, 2, landing_tile_fruit)

    did_move, message = game.try_move(2, 0)

    collected_names = [item.name for item in game.player.inventory]
    assert did_move is True
    assert collected_names == ["banana"]
    assert game.grid.get(3, 2) is first_tile_fruit
    assert game.grid.get(4, 2) == game.grid.empty
    assert "banana" in message
