import random
import math
from collections import deque

#from numpy.random.c_distributions import random_uniform


class Grid:
    """Representerar spelplanen. Du kan ändra standardstorleken och tecknen för olika rutor. """
    width = 36
    height = 12
    empty = " "  # Tecken för en tom ruta
    wall = "■"   # Tecken för en ogenomtränglig vägg
    items =[]

    def __init__(self):
        """Skapa ett objekt av klassen Grid"""
        # Spelplanen lagras i en lista av listor. Vi använder "list comprehension" för att sätta tecknet för "empty" på varje plats på spelplanen.
        self.data = [[self.empty for y in range(self.width)] for z in range(
            self.height)]


    def get(self, x, y):
        """Hämta det som finns på en viss position"""
        return self.data[y][x]

    def set(self, x, y, value):
        """Ändra vad som finns på en viss position"""
        self.data[y][x] = value

    def set_player(self, player):
        self.player = player

    def clear(self, x, y):
        """Ta bort item från position"""
        self.set(x, y, self.empty)

    def __str__(self):
        """Gör så att vi kan skriva ut spelplanen med print(grid)"""
        xs = ""
        for y in range(len(self.data)):
            row = self.data[y]
            for x in range(len(row)):
                if x == self.player.pos_x and y == self.player.pos_y:
                    xs += "@"
                else:
                    xs += str(row[x])
            xs += "\n"
        return xs

    def all_open_connected(self):
        """True if all non-wall tiles form one connected area."""

        start = None
        total_open = 0

        # find any open tile
        for y in range(self.height):
            for x in range(self.width):
                if self.get(x, y) != self.wall:
                    total_open += 1
                    if start is None:
                        start = (x, y)

        if start is None:
            return False  # grid is all walls

        # BFS
        queue = deque([start])
        visited = {start}

        while queue:
            x, y = queue.popleft()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < self.width and 0 <= ny < self.height:
                    if (nx, ny) not in visited and self.get(nx, ny) != self.wall:
                        visited.add((nx, ny))
                        queue.append((nx, ny))

        return len(visited) == total_open

    def make_walls(self):
        """Skapa väggar runt hela spelplanen"""
        for i in range(self.height):
            self.set(0, i, self.wall)
            self.set(self.width - 1, i, self.wall)

        for j in range(1, self.width - 1):
            self.set(j, 0, self.wall)
            self.set(j, self.height - 1, self.wall)

    def random_walls(self, fill_ratio=0.20, max_tries=200):
        max_tiles = int(fill_ratio * self.height * self.width)
        placed = 0
        tries = 0

        min_x, max_x = 1, self.width - 2
        min_y, max_y = 1, self.height - 2

        while placed < max_tiles and tries < max_tries:
            tries += 1
            tiles = random.randint(1, max(1, max_tiles // 10))

            x = random.randint(min_x, max_x)
            y = random.randint(min_y, max_y)

            new_walls = set()

            dx, dy = random.choice([(1, 0), (-1, 0), (0, 1), (0, -1)])

            for _ in range(tiles):
                if placed + len(new_walls) >= max_tiles:
                    break

                # place wall only on empty tiles
                if self.is_empty(x, y):
                    new_walls.add((x, y))

                # 30% chance to turn
                if random.random() < 0.30:
                    dx, dy = random.choice([(1, 0), (-1, 0), (0, 1), (0, -1)])

                nx, ny = x + dx, y + dy

                if not (min_x <= nx <= max_x and min_y <= ny <= max_y):
                    dx, dy = random.choice([(1, 0), (-1, 0), (0, 1), (0, -1)])
                    continue

                x, y = nx, ny

            if not new_walls:
                continue

            # place temporarily
            for wx, wy in new_walls:
                self.set(wx, wy, self.wall)

            # keep only if open area is still one connected component
            if self.all_open_connected():
                placed += len(new_walls)
            else:
                for wx, wy in new_walls:
                    self.set(wx, wy, self.empty)


    # Används i filen pickups.py
    def get_random_x(self):
        """Slumpa en x-position på spelplanen"""
        return random.randint(0, self.width-1)

    def get_random_y(self):
        """Slumpa en y-position på spelplanen"""
        return random.randint(0, self.height-1)


    def is_empty(self, x, y):
        """Returnerar True om det inte finns något på aktuell ruta"""
        return self.get(x, y) == self.empty

        """
        Returns (x,y) of close to the middle of the grid).
        """
    def get_mid(self):
        x = self.width // 2
        y = self.height // 2
        if self.width % 2 == 0:
            x += random.choice([-1, 0])
        if self.height % 2 == 0:
            y += random.choice([-1, 0])
        return x, y

    def find_empty_near(grid, tx, ty, max_radius=None):
        """
        Returns (x,y) of an empty tile.
        First tries (tx,ty). If occupied, searches randomly within radius 1,2,3...
        Uses Chebyshev distance (square area).
        """
        # clamp max_radius to something sensible if not provided
        if max_radius is None:
            max_radius = max(grid.width, grid.height)

        # 0) try the target tile first
        if 0 <= tx < grid.width and 0 <= ty < grid.height and grid.is_empty(tx, ty):
            return tx, ty

        # 1) expand radius
        for r in range(1, max_radius + 1):
            candidates = []

            x0 = max(0, tx - r)
            x1 = min(grid.width - 1, tx + r)
            y0 = max(0, ty - r)
            y1 = min(grid.height - 1, ty + r)

            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    # Only include the "ring" (border) of the square for this radius
                    if max(abs(x - tx), abs(y - ty)) == r:
                        candidates.append((x, y))

            random.shuffle(candidates)
            for x, y in candidates:
                if grid.is_empty(x, y):
                    return x, y

        return None  # no empty spot found

