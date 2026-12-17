import random
from pathlib import Path
import pygame
from backgrounds import load_sprite
from highscore import HighscoreManager
from hud import HUD
from mazegenerator import MazeGenerator

BASE_DIR = Path(__file__).resolve().parent.parent / "images"

NORTH, EAST, SOUTH, WEST = 1, 2, 4, 8
DIRECTION_VECTORS = {
    NORTH: (0, -1),
    EAST: (1, 0),
    SOUTH: (0, 1),
    WEST: (-1, 0),
}
OPPOSITE = {NORTH: SOUTH, SOUTH: NORTH, EAST: WEST, WEST: EAST}
KEY_TO_DIRECTION = {
    pygame.K_w: NORTH, pygame.K_UP: NORTH,
    pygame.K_s: SOUTH, pygame.K_DOWN: SOUTH,
    pygame.K_d: EAST, pygame.K_RIGHT: EAST,
    pygame.K_a: WEST, pygame.K_LEFT: WEST,
}

SPEED = 2

def open_directions(maze_arr, col, row, row_size, col_size) -> list[int]:
    """Return the directions you can leave tile (col, row) through."""
    cell = maze_arr[row][col]
    allowed = []
    if row > 0 and not cell & NORTH:
        allowed.append(NORTH)
    if col < row_size - 1 and not cell & EAST:
        allowed.append(EAST)
    if row < col_size - 1 and not cell & SOUTH:
        allowed.append(SOUTH)
    if col > 0 and not cell & WEST:
        allowed.append(WEST)
    return allowed


class Ghosts:
    def __init__(self, ghost_num: int, x: int, y: int, TILE_SIZE: int,
                 maze_arr, row_size: int, col_size: int) -> None:
        self.start_col = x
        self.start_row = y
        self.col = x
        self.row = y
        self.mode = "chasing"
        self.col_size = col_size
        self.row_size = row_size
        self.maze_arr = maze_arr
        self.TILE_SIZE = TILE_SIZE
        self.pixel_x = x * TILE_SIZE
        self.pixel_y = y * TILE_SIZE
        self.ghost = ghost_num
        self.speed = SPEED
        self.current_direction = None
        self.timer = -1
        self.allowed = []
        self.distance = 0
        self.image = load_sprite(
        BASE_DIR / f"ghost{ghost_num + 1:02d}.png",
        (TILE_SIZE, TILE_SIZE),
        )

    def set_mode(self, mode, time) -> None:
        self.mode = mode
        if self.mode == "eaten":
            self.timer = time + 5000
        return self.mode

    def reset(self) -> None:
        self.col = self.start_col
        self.row = self.start_row
        self.pixel_x = self.start_col * self.TILE_SIZE
        self.pixel_y = self.start_row * self.TILE_SIZE
        self.current_direction = None

    def draw_ghost(self, surface) -> None:
        if self.mode != "eaten":
            surface.blit(self.image, (self.pixel_x, self.pixel_y))


    def choose_direction(self, player_col: int, player_row: int) -> None:
        """Pick a direction. Only called when exactly on a tile."""
        chase_range = {0: 0, 1: 6, 2: 8, 3: 4}[self.ghost]
        if not self.allowed:
            return

        opposite = OPPOSITE.get(self.current_direction)
        candidates = [d for d in self.allowed if d != opposite] or self.allowed

        if self.distance > chase_range and self.mode == "chasing":
            self.current_direction = random.choice(candidates)
        else:
            best = {}
            for d in candidates:
                dc, dr = DIRECTION_VECTORS[d]
                best[d] = (abs(self.col + dc - player_col)
                           + abs(self.row + dr - player_row))
            if self.mode == "chasing":
                self.current_direction = min(best, key=best.get)
            elif self.mode == "edible":
                self.current_direction = max(best, key=best.get)

    def update(self, player_col: int, player_row: int) -> None:
        self.col = self.pixel_x // self.TILE_SIZE
        self.row = self.pixel_y // self.TILE_SIZE
        self.distance = abs(self.col - player_col) + abs(self.row - player_row)

        aligned = (self.pixel_x % self.TILE_SIZE == 0
                   and self.pixel_y % self.TILE_SIZE == 0)
        if aligned:
            self.allowed = open_directions(
                self.maze_arr, self.col, self.row,
                self.row_size, self.col_size)
            self.choose_direction(player_col, player_row)
            if self.mode == "chasing":
                self.speed = 2
            else:
                self.speed = 1
        if self.current_direction is not None:
            dc, dr = DIRECTION_VECTORS[self.current_direction]
            self.pixel_x += dc * self.speed
            self.pixel_y += dr * self.speed


class Pacman:
    def __init__(self, TILE_SIZE: int, lives: int,
                 row_size: int, col_size: int) -> None:
        self.lives = lives
        self.TILE_SIZE = TILE_SIZE
        self.row_size = row_size
        self.col_size = col_size
        self.start_col = row_size // 2
        self.start_row = (col_size // 2) + 2
        self.PLAYER_X = self.start_col * TILE_SIZE
        self.PLAYER_Y = self.start_row * TILE_SIZE
        self.speed = SPEED
        self.boost_avtive = False
        self.current_col = self.start_col
        self.current_row = self.start_row
        self.next_direction = None
        self.current_direction = None 
        self.allowed = []
        self.image = load_sprite(
            BASE_DIR / "pacman.png",
            (TILE_SIZE, TILE_SIZE),
        )

    def draw_pac(self, surface) -> None:
        surface.blit(self.image, (self.PLAYER_X, self.PLAYER_Y))

    def reset_position(self) -> None:
        self.PLAYER_X = self.start_col * self.TILE_SIZE
        self.PLAYER_Y = self.start_row * self.TILE_SIZE
        self.current_direction = None
        self.next_direction = None

    def update_physics(self, maze_arr) -> None:
        self.current_col = self.PLAYER_X // self.TILE_SIZE
        self.current_row = self.PLAYER_Y // self.TILE_SIZE

        aligned = (self.PLAYER_X % self.TILE_SIZE == 0
                   and self.PLAYER_Y % self.TILE_SIZE == 0)
        if aligned:
            self.allowed = open_directions(
                maze_arr, self.current_col, self.current_row,
                self.row_size, self.col_size)
            wanted = KEY_TO_DIRECTION.get(self.next_direction)
            if wanted in self.allowed:
                self.current_direction = wanted
            elif self.current_direction not in self.allowed:
                self.current_direction = None
            
        if self.current_direction is not None:
            if self.boost_avtive:
                self.speed = SPEED * 2
            else:
                self.speed = SPEED
            dc, dr = DIRECTION_VECTORS[self.current_direction]
            self.PLAYER_X += dc * self.speed
            self.PLAYER_Y += dr * self.speed

class Game:
    HUD_HEIGHT = 60

    def __init__(self, config: dict) -> None:
        self.config = config
        self.running = True

        self.CHEAT_MODE = False
        self.INVINCIBIL = False
        self.SKIP_LEVEL = False
        self.BOOST = False

        self.invulnerable_until = 0
        self.lives = config["lives"]
        self.pacgum_points = config["points_per_pacgum"]
        self.level_max_time = config["level_max_time"]
        self.point_per_ghost = config["points_per_ghost"]
        self.point_per_supergum = config["points_per_super_pacgum"]
        self.seed = config["seed"]
        self.score = 0
        self.level = 1
        self.max_level = 10
        self.remaining_time = self.level_max_time
        self.power_until = -1
        self.won = False
        self.row_size = config["levels"]["width"]
        self.col_size = config["levels"]["height"]
        self.TILE_SIZE = 40
        self.GAME_WIDTH = self.TILE_SIZE * self.row_size
        self.GAME_HEIGHT = self.TILE_SIZE * self.col_size
        self.gum_cell = []
        self.super_gums_pos = [(0, 0), (560, 0), (0, 560), (560, 560)]

        self.board = pygame.Surface((self.GAME_WIDTH, self.GAME_HEIGHT))
        self.maze_arr = MazeGenerator(
            (self.row_size, self.col_size), seed=self.seed).maze
        self.pacman = Pacman(
            self.TILE_SIZE, self.lives, self.row_size, self.col_size)
        self.ghosts = self.make_ghosts()
        self.hud = HUD(self.GAME_WIDTH)
        self.highscores = HighscoreManager(
            str(Path(__file__).resolve().parent / "score.json"))
        self.highscores.load_scores()

        self.load_maze_images()
        self.gums_pos()
        self.supergum_image = load_sprite(BASE_DIR / "supergums.png", (32, 32))
        self.pacgums_image = load_sprite(BASE_DIR / "pacgum.png", (32, 32))

        self.start_time = pygame.time.get_ticks()
        self.now = pygame.time.get_ticks()

    def make_ghosts(self) -> list:
        args = (self.TILE_SIZE, self.maze_arr, self.row_size, self.col_size)
        last_col, last_row = self.row_size - 1, self.col_size - 1
        return [
            Ghosts(0, 0, 0, *args),
            Ghosts(1, last_col, 0, *args),
            Ghosts(2, 0, last_row, *args),
            Ghosts(3, last_col, last_row, *args),
        ]

    def load_maze_images(self) -> None:
        self.loaded_images = {}
        for i in range(1, 16):
            path = BASE_DIR / f"{i}.png"
            if not path.exists():
                raise FileNotFoundError(f"Maze image not found: {path}")
            img = pygame.image.load(str(path)).convert()
            self.loaded_images[i] = pygame.transform.scale(
                img, (self.TILE_SIZE, self.TILE_SIZE))

    def generate_maze(self) -> None:
        self.seed = random.random()
        self.maze_arr = MazeGenerator(
            (self.row_size, self.col_size),
            perfect=False, seed=self.seed).maze
        for ghost in self.ghosts:
            ghost.maze_arr = self.maze_arr
        self.reset_positions()

    def gums_pos(self) -> None:
        self.pacgum = 0
        bad_places = [(0, 0), (0, 560), (560, 0), (560, 560), (320, 240), (400, 320)]
        for row_index, row in enumerate(self.maze_arr):
            for col_index, cell_value in enumerate(row):
                if cell_value not in [7, 11, 13, 14, 15]:
                    self.gum_cell.append((col_index * self.TILE_SIZE, row_index * self.TILE_SIZE))
                    self.pacgum += 1
        for point in bad_places:
            self.gum_cell.remove(point)
        self.pacgum -= 6

    def reset_positions(self) -> None:
        self.pacman.reset_position()
        for ghost in self.ghosts:
            ghost.reset()

    def check_level_completion(self) -> None:
        if (self.pacgum == 0 and self.super_gums == 0) or self.SKIP_LEVEL:
            self.SKIP_LEVEL = not self.SKIP_LEVEL
            self.super_gums = 4
            self.super_gums_pos = [(0, 0), (560, 0), (0, 560), (560, 560)]
            if self.level == self.max_level:
                self.won = True
            elif self.level < self.max_level:
                self.level += 1
                self.gums_pos()
                self.generate_maze()
                self.remaining_time = self.level_max_time
                self.start_time = pygame.time.get_ticks()
                self.power_until = -1
                self.invulnerable_until = 0
                self.now = 0
                for ghost in self.ghosts:
                    ghost.set_mode("chasing", self.now)

    def check_ghost_collisions(self) -> None:
        if self.pacman.lives <= 0:
            return
        if self.now < self.invulnerable_until:
            return
        for ghost in self.ghosts:
            dx = self.pacman.PLAYER_X - ghost.pixel_x
            dy = self.pacman.PLAYER_Y - ghost.pixel_y

            if (dx ** 2 + dy ** 2) ** 0.5 < self.TILE_SIZE // 2:
                if ghost.mode == "chasing" and not self.INVINCIBIL:
                    self.pacman.lives -= 1
                    self.reset_positions()
                    self.invulnerable_until = self.now + 1500
                    return
                elif ghost.mode == "edible":
                    self.score += self.point_per_ghost
                    ghost.set_mode("eaten", self.now)


    def update(self) -> None:
        if self.BOOST:
            self.pacman.boost_avtive = True
        if not self.BOOST:
            self.pacman.boost_avtive = False
        self.now = pygame.time.get_ticks() - self.start_time
        elapsed = (pygame.time.get_ticks() - self.start_time) // 1000
        self.remaining_time = max(0, self.level_max_time - elapsed)
        self.check_level_completion()
        self.pacman.update_physics(self.maze_arr)
        self.collect_pacgums_and_supergum()
        for ghost in self.ghosts:
            if ghost.mode == "eaten":
                if self.now <= ghost.timer:
                    continue
                else:
                    ghost.reset()
            if self.now < self.power_until:
                ghost.mode = "edible"
            else:
                ghost.mode = "chasing"
            ghost.update(self.pacman.current_col, self.pacman.current_row)
        self.check_ghost_collisions()

    def draw_maze(self) -> None:
        for row_index, row in enumerate(self.maze_arr):
            for col_index, cell_value in enumerate(row):
                if cell_value > 0:
                    self.board.blit(
                        self.loaded_images[cell_value],
                        (col_index * self.TILE_SIZE,
                         row_index * self.TILE_SIZE))

    def draw_supergums(self) -> None:
        for pos in self.super_gums_pos:
            self.board.blit(self.supergum_image, pos)

    def draw_pacgums(self) -> None:
        for pos in self.gum_cell:
            x, y = pos
            self.board.blit(self.pacgums_image, (x + 4, y + 4))

    def collect_pacgums_and_supergum(self) -> None:
        x = self.pacman.PLAYER_X
        y = self.pacman.PLAYER_Y 
        if (x, y) in self.gum_cell:
            self.score += self.pacgum_points
            self.gum_cell.remove((x, y))
            self.pacgum = len(self.gum_cell)
        if (x, y) in self.super_gums_pos:
            self.score += self.point_per_supergum
            self.super_gums_pos.remove((x, y))
            self.super_gums = len(self.super_gums_pos)
            self.power_until = self.now + 8000

    def draw_game(self, screen) -> None:
        screen.fill((0, 0, 0))
        self.board.fill((0, 0, 0))
        self.draw_maze()
        self.draw_pacgums()
        self.draw_supergums()
        self.pacman.draw_pac(self.board)

        for ghost in self.ghosts:
            ghost.draw_ghost(self.board)

        screen.blit(self.board, (0, self.HUD_HEIGHT))
        self.hud.draw(
            screen,
            score=self.score,
            lives=self.pacman.lives,
            level=self.level,
            remaining_time=self.remaining_time,
        )