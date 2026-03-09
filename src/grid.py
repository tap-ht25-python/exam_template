import random
from collections import deque


class Grid:
    """Representerar spelplanen."""

    width = 36
    height = 12
    empty = " "
    wall = "#"

    def __init__(self):
        self.player = None
        self.data = [
            [self.empty for _ in range(self.width)]
            for _ in range(self.height)
        ]

    def get(self, x, y):
        return self.data[y][x]

    def set(self, x, y, value):
        self.data[y][x] = value

    def clear(self, x, y):
        self.set(x, y, self.empty)

    def set_player(self, player):
        self.player = player

    def is_inside(self, x, y):
        return 0 <= x < self.width and 0 <= y < self.height

    def is_empty(self, x, y):
        return self.is_inside(x, y) and self.get(x, y) == self.empty

    def __str__(self):
        xs = ""
        for y, row in enumerate(self.data):
            for x, tile in enumerate(row):
                if self.player is not None and x == self.player.pos_x and y == self.player.pos_y:
                    xs += "@"
                else:
                    xs += str(tile)
            xs += "\n"
        return xs

    def iter_tiles(self):
        for y, row in enumerate(self.data):
            for x, tile in enumerate(row):
                yield x, y, tile

    def all_open_connected(self):
        # Använder Breadth-First Search (BFS) för att kontrollera att alla rutor som inte är väggar hänger ihop.
        # Startar på första öppna rutan, går till alla nåbara grannar,
        # och jämför antalet nådda rutor med det totala antalet öppna rutor.

        start = None
        total_open = 0

        for y in range(self.height):
            for x in range(self.width):
                if self.get(x, y) != self.wall:
                    total_open += 1
                    if start is None:
                        start = (x, y)

        if start is None:
            return False

        queue = deque([start])
        visited = {start}

        while queue:
            x, y = queue.popleft()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx = x + dx
                ny = y + dy
                if not self.is_inside(nx, ny):
                    continue
                if (nx, ny) in visited or self.get(nx, ny) == self.wall:
                    continue
                visited.add((nx, ny))
                queue.append((nx, ny))

        return len(visited) == total_open

    def make_walls(self):
        for y in range(self.height):
            self.set(0, y, self.wall)
            self.set(self.width - 1, y, self.wall)

        for x in range(1, self.width - 1):
            self.set(x, 0, self.wall)
            self.set(x, self.height - 1, self.wall)

    def segment_has_clearance(self, segment, dx, dy):
        segment_tiles = set(segment)

        if dx != 0:
            side_offsets = ((0, -1), (0, 1))
        else:
            side_offsets = ((-1, 0), (1, 0))

        for index, (x, y) in enumerate(segment):
            for offset_x, offset_y in side_offsets:
                side_x = x + offset_x
                side_y = y + offset_y
                if not self.is_inside(side_x, side_y):
                    continue
                if self.get(side_x, side_y) == self.wall and (side_x, side_y) not in segment_tiles:
                    return False

            if index == 0:
                previous_x = x - dx
                previous_y = y - dy
                if self.is_inside(previous_x, previous_y) and self.get(previous_x, previous_y) == self.wall:
                    return False

            if index == len(segment) - 1:
                next_x = x + dx
                next_y = y + dy
                if self.is_inside(next_x, next_y) and self.get(next_x, next_y) == self.wall:
                    return False

        return True

    def random_walls(self, fill_ratio=0.20, max_tries=200, min_length=2, max_length=7):
        max_tiles = int(fill_ratio * (self.height - 2) * (self.width - 2))
        placed = 0
        tries = 0

        min_x = 2
        max_x = self.width - 3
        min_y = 2
        max_y = self.height - 3
        directions = ((1, 0), (-1, 0), (0, 1), (0, -1))

        while placed < max_tiles and tries < max_tries:
            tries += 1
            x = random.randint(min_x, max_x)
            y = random.randint(min_y, max_y)
            dx, dy = random.choice(directions)
            length = random.randint(min_length, max_length)

            new_walls = []
            for step in range(length):
                wall_x = x + (step * dx)
                wall_y = y + (step * dy)

                if not (min_x <= wall_x <= max_x and min_y <= wall_y <= max_y):
                    break
                if not self.is_empty(wall_x, wall_y):
                    break

                new_walls.append((wall_x, wall_y))

            if len(new_walls) < min_length:
                continue

            remaining_tiles = max_tiles - placed
            new_walls = new_walls[:remaining_tiles]
            if not self.segment_has_clearance(new_walls, dx, dy):
                continue

            for wx, wy in new_walls:
                self.set(wx, wy, self.wall)

            if self.all_open_connected():
                placed += len(new_walls)
            else:
                for wx, wy in new_walls:
                    self.clear(wx, wy)

    def get_random_x(self):
        return random.randint(0, self.width - 1)

    def get_random_y(self):
        return random.randint(0, self.height - 1)

    def get_mid(self):
        x = self.width // 2
        y = self.height // 2
        if self.width % 2 == 0:
            x += random.choice((-1, 0))
        if self.height % 2 == 0:
            y += random.choice((-1, 0))
        return x, y

    def find_empty_near(self, tx, ty, max_radius=None):
        if max_radius is None:
            max_radius = max(self.width, self.height)

        if self.is_empty(tx, ty):
            return tx, ty

        for radius in range(1, max_radius + 1):
            candidates = []
            x0 = max(0, tx - radius)
            x1 = min(self.width - 1, tx + radius)
            y0 = max(0, ty - radius)
            y1 = min(self.height - 1, ty + radius)

            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    if max(abs(x - tx), abs(y - ty)) == radius:
                        candidates.append((x, y))

            random.shuffle(candidates)
            for x, y in candidates:
                if self.is_empty(x, y):
                    return x, y

        return None

    def find_random_empty(self):
        candidates = [
            (x, y)
            for y in range(self.height)
            for x in range(self.width)
            if self.is_empty(x, y)
        ]
        if not candidates:
            return None
        return random.choice(candidates)
