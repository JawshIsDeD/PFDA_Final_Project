import pygame
import random

pygame.init()

Cell_size = 30
Rows = 20
Columns = 10
SCREEN_Width = Cell_size * Rows
SCREEN_Length = Cell_size * Columns

screen = pygame.display.set_mode((SCREEN_Length, SCREEN_Width))
pygame.display.set_caption("Tetris")

clock = pygame.time.Clock()
FPS = 60

min_fallspeed = 100
max_fallspeed = 500
speed_creep = 35

Background = (50, 50, 50) # <- black
grid_color = (0, 0, 0) # <- grey
text = (255, 255, 255) # <- White
colors = [(0, 255, 255), (0, 0, 255), (255, 165, 0), (255, 255, 0), (0, 255, 0), (128, 0, 128), (255, 0, 0)]
shapes = [
    [[1,1,1,1]],
    [[1,0,0],[1,1,1]],
    [[0,0,1],[1,1,1]],
    [[1,1],[1,1]],
    [[0,1,1],[1,1,0]],
    [[0,1,0],[1,1,1]],
    [[1,1,0],[0,1,1]]
]

class Tetrimino:
    def __init__(self, x, y, shape, color):
        self.x = x
        self.y = y
        self.shape = shape
        self.color = color

    def draw(self):
        for row_idx, row in enumerate(self.shape):
            for col_idx, val in enumerate(row):
                if val:
                    pygame.draw.rect(screen, self.color, ((self.x + col_idx) * Cell_size, (self.y + row_idx) * Cell_size, Cell_size, Cell_size))
                    pygame.draw.rect(screen, Background, ((self.x + col_idx) * Cell_size, (self.y + row_idx) * Cell_size, Cell_size, Cell_size), 1)

def create_grid():
    return [[0 for _ in range(Columns)] for _ in range(Rows)]

def draw_grid(grid):
    for y in range(Rows):
        for x in range(Columns):
            color = grid[y][x] if grid[y][x] else grid_color
            pygame.draw.rect(screen, color, (x * Cell_size, y * Cell_size, Cell_size, Cell_size))
            pygame.draw.rect(screen, Background, (x * Cell_size, y * Cell_size, Cell_size, Cell_size), 1)

def rotate(shape):
    return[list(row) for row in zip(*shape[::-1])]

def check_collision(tetromino, grid):
    for row_idx, row in enumerate(tetromino.shape):
        for col_idx, val in enumerate(row):
            if val:
                new_x = tetromino.x + col_idx
                new_y = tetromino.y + row_idx
                if new_x < 0 or new_x >= Columns or new_y < 0 or new_y >= Rows:
                    return True
                if new_y >= 0 and grid[new_y][new_x]:
                    return True
    return False

def lock_tetris_piece(tetrimino, grid):
    for row_idx, row in enumerate(tetrimino.shape):
        for col_idx, val in enumerate(row):
            if val:
                new_x = tetrimino.x + col_idx
                new_y = tetrimino.y + row_idx
                if 0 <= new_y < Rows and 0 <= new_x < Columns:
                    grid[new_y][new_x] = tetrimino.color

def clear_line(grid):
    new_grid = [row for row in grid if any(cell == 0 for cell in row)]
    clear_s = Rows - len(new_grid)
    for _ in range(clear_s):
        new_grid.insert(0, [0 for _ in range(Columns)])
    return new_grid, clear_s

def tallied_score(lines):
    return [0, 100, 300, 500, 800][lines] if 0 <= lines <= 4 else 0

running = True
current = Tetrimino(3, 0, random.choice(shapes), random.choice(colors))
grid = create_grid()
fall_speed = 500 # in millisecs
last_fall = pygame.time.get_ticks()
score = 0
cleared_total = 0
level = 1
font = pygame.font.Font(None, 28)

while running:
    current_time = pygame.time.get_ticks()
    if current_time - last_fall > fall_speed:
        current.y += 1
        if check_collision(current, grid):
            current.y -= 1
            lock_tetris_piece(current, grid)
            grid, lines = clear_line(grid)
            if lines > 0:
                score += tallied_score(lines)
                cleared_total += lines
                level = cleared_total // 10 + 1
                fall_speed = max(min_fallspeed, max_fallspeed - (level - 1)* speed_creep)
            current = Tetrimino(3, 0, random.choice(shapes), random.choice(colors))
        last_fall = current_time

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_LEFT:
                current.x -= 1
                if check_collision(current, grid): current.x += 1
            elif event.key == pygame.K_RIGHT:
                current.x += 1
                if check_collision(current, grid): current.x -= 1
            elif event.key == pygame.K_DOWN:
                current.y += 1
                if check_collision(current, grid): current.y -= 1
            elif event.key == pygame.K_UP:
                rotated_piece = rotate(current.shape)
                temp = Tetrimino(current.x, current.y, rotated_piece, current.color)
                if not check_collision(temp, grid):
                    current.shape = rotated_piece

    screen.fill(Background)
    draw_grid(grid)
    current.draw()

    hud = font.render(f"Score: {score} Level: {level} Lines: {cleared_total}", True, text)
    screen.blit(hud, (8, 6))

    pygame.display.update()
    clock.tick(FPS)

pygame.quit()