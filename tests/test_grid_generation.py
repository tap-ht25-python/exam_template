import random

from src.grid import Grid


def count_inner_walls(game_grid):
    return sum(
        1
        for y in range(1, game_grid.height - 1)
        for x in range(1, game_grid.width - 1)
        if game_grid.get(x, y) == game_grid.wall
    )


def test_random_walls_keep_grid_connected_for_multiple_seeds():
    for seed in (1, 2, 3, 4, 5):
        random.seed(seed)
        game_grid = Grid()
        game_grid.make_walls()
        game_grid.random_walls(fill_ratio=0.20, max_tries=400)

        assert game_grid.all_open_connected()
        assert count_inner_walls(game_grid) > 0
