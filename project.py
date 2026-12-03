import pygame
import random

pygame.init()

Cell_size = 30
Rows = 20
Columns = 10
SCREEN_Width = Cell_size * Rows
SCREEN_Length = Cell_size * Columns
panel_length = 150
entire_length = SCREEN_Length + panel_length

screen = pygame.display.set_mode((entire_length, SCREEN_Width))
pygame.display.set_caption("Tetris")

clock = pygame.time.Clock()
FPS = 60

min_fallspeed = 100
max_fallspeed = 400
speed_creep = 35
lock_delay = 500

Background = (0, 0, 0) # <- grey
grid_color = (50, 50, 50) # <- black
text = (255, 255, 255) # <- White
OP_Back = (50, 50, 50, 160)
colors = [(0, 255, 255), (0, 0, 255), (255, 165, 0), (255, 255, 0), (0, 255, 0), (128, 0, 128), (255, 0, 0), (255, 165, 128)]
shapes = [
    [[1,1,1,1]],
    [[1,0,0],[1,1,1]],
    [[0,0,1],[1,1,1]],
    [[1,1],[1,1]],
    [[0,1,1],[1,1,0]],
    [[0,1,0],[1,1,1]],
    [[1,1,0],[0,1,1]],
    [[0,1,0],[1,1,1],[0,1,0]]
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

def ghost_preview(tetromino, grid):
    ghost_piece = Tetrimino(tetromino.x, tetromino.y, tetromino.shape, tetromino.color)
    while not check_collision(ghost_piece, grid):
        ghost_piece.y += 1
    ghost_piece.y -= 1

    if ghost_piece.y > tetromino.y:
        for row_idx, row in enumerate(ghost_piece.shape):
            for col_idx, val in enumerate(row):
                if val:
                    pygame.draw.rect(screen, ghost_piece.color, ((ghost_piece.x + col_idx) * Cell_size, (ghost_piece.y + row_idx) * Cell_size, Cell_size, Cell_size), 2)

def rotate(shape):
    return[list(row) for row in zip(*shape[::-1])]

def wall_kick(tetromino, grid):
    rotated_piece = rotate(tetromino.shape)

    kick_offsets = [
        (0,0), 
        (-1,0),
        (1,0),
        (-2,0),
        (2,0),
        (0,-1),
        (-1,1),
        (1, 1)
    ]

    for dx, dy in kick_offsets:
        temp = Tetrimino(tetromino.x + dx, tetromino.y + dy, rotated_piece, tetromino.color)
        if not check_collision(temp, grid):
            tetromino.shape = rotated_piece
            tetromino.x += dx
            tetromino.y += dy
            return True
    return False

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

def new_piece():
    shape = random.choice(shapes)
    color = colors[shapes.index(shape)] if len(colors) == len(shapes) else random.choice(colors)
    return Tetrimino(3, 0, shape, color)

def spawn_lock(state):
    lock_tetris_piece(state['current'], state['grid'])

    state['score'] += 10
    state['grid'], lines = clear_line(state['grid'])
    
    if lines > 0:
        state['score'] += tallied_score(lines)
        state['cleared_total'] += lines
        state['level'] = state['cleared_total'] // 10 + 1
        state['fall_speed'] = max(min_fallspeed, max_fallspeed - (state['level'] - 1) * speed_creep)
    state['current'] = state['next']
    state['next'] = new_piece()
    state['lock_start'] = None  # Reset lock timer for the new piece
    if check_collision(state['current'], state['grid']):
        state['game_over'] = True

def restart():
    return{
        'grid': create_grid(),
        'current': new_piece(),
        'next': new_piece(),
        'fall_speed': 500,
        'last_fall': pygame.time.get_ticks(),
        'lock_start': None,
        'score': 0,
        'cleared_total': 0,
        'level': 1,
        'game_over': False,
    }


current = Tetrimino(3, 0, random.choice(shapes), random.choice(colors))
grid = create_grid()
fall_speed = 500 # in millisecs
last_fall = pygame.time.get_ticks()
score = 0
cleared_total = 0
level = 1

paused = False

font = pygame.font.Font(None, 28)
large_font = pygame.font.Font(None, 56)

state = restart()

running = True
while running:

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:

            if event.key == pygame.K_LSHIFT:
                if not state['game_over']:
                    paused = not paused

            if event.key == pygame.K_RSHIFT:
                if not state['game_over']:
                    paused = not paused

            elif state['game_over']:
                if event.key == pygame.K_r:
                    state = restart()
                elif event.key == pygame.K_ESCAPE:
                    running = False

            elif paused:
                if event.key == pygame.K_r:
                    state = restart()
                elif event.key == pygame.K_ESCAPE:
                    running = False
                    

            elif not paused:
                if event.key == pygame.K_LEFT:
                    state['current'].x -= 1
                    if check_collision(state['current'], state['grid']): state['current'].x += 1
                elif event.key == pygame.K_RIGHT:
                    state['current'].x += 1
                    if check_collision(state['current'], state['grid']): state['current'].x -= 1
                elif event.key == pygame.K_DOWN:
                    state['current'].y += 1
                    if check_collision(state['current'], state['grid']): state['current'].y -= 1
                elif event.key == pygame.K_UP:
                    wall_kick(state['current'], state['grid'])
                elif event.key == pygame.K_SPACE:
                    while not check_collision(state['current'], state['grid']):
                        state['current'].y += 1
                        state['score'] += 2
                    state['current'].y -= 1
                    state['score'] -= 2
                    spawn_lock(state)               

    if not state['game_over'] and not paused:
        current_time = pygame.time.get_ticks()

        if current_time - state['last_fall'] > state['fall_speed']:
            state['current'].y += 1
            if check_collision(state['current'], state['grid']):
                state['current'].y -= 1
            state['last_fall'] = current_time

        state['current'].y += 1
        on_ground = check_collision(state['current'], state['grid'])
        state['current'].y -= 1

        if on_ground:
            if state['lock_start'] is None:
                state['lock_start'] = current_time
            elif current_time - state['lock_start'] >= lock_delay:
                spawn_lock(state)
        else:
            state['lock_start'] = None


    screen.fill(Background)
    draw_grid(state['grid'])

    if not state['game_over']:
        ghost_preview(state['current'], state['grid'])
        state['current'].draw()

    score_hud = font.render(f"SCORE: {state['score']}", True, text)
    screen.blit(score_hud, (320, 150))

    level_hud = font.render(f"LEVEL: {state['level']}", True, text)
    screen.blit(level_hud, (320, 200))

    line_hud = font.render(f"LINES: {state['cleared_total']}", True, text)
    screen.blit(line_hud, (320, 175))

    next_piece = font.render("NEXT: ", True, text)
    screen.blit(next_piece, (SCREEN_Length + 20, 20))
    for row_idx, row in enumerate(state['next'].shape):
        for col_idx, val in enumerate(row):
            if val:
                pygame.draw.rect(screen, state['next'].color, (SCREEN_Length + 20 + col_idx*20, 50 + row_idx*20, 20, 20))
                pygame.draw.rect(screen, Background, (SCREEN_Length + 20 + col_idx*20, 50 + row_idx*20, 20, 20), 1)

    if state['game_over']:
        overlay = pygame.Surface((entire_length, SCREEN_Width), pygame.SRCALPHA)
        overlay.fill(OP_Back)
        screen.blit(overlay, (0,0))
        title = large_font.render("GAME OVER", True, text)
        tip = font.render("Press R to restart or ESC to Quit", True, text)
        score_txt = font.render(f"Final Score: {state['score']}", True, text)
        screen.blit(title, (SCREEN_Length // 2 - title.get_width() // 2, SCREEN_Width // 2 - 80))
        screen.blit(score_txt, (SCREEN_Length // 2 - score_txt.get_width() // 2, SCREEN_Width // 2 - 20))
        screen.blit(tip, (SCREEN_Length // 2 - tip.get_width() // 2, SCREEN_Width // 2 + 20))

    if paused:
        overlay = pygame.Surface((entire_length, SCREEN_Width), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        screen.blit(overlay, (0, 0))

        title = large_font.render("PAUSED", True, text)
        tip = font.render("Press Shift to Resume", True, text)
        tipper = font.render("R to reset or ESC to Quit", True, text)
        screen.blit(title, (entire_length // 2 - title.get_width() // 2, SCREEN_Width // 2 - 40 ))
        screen.blit(tip, (entire_length // 2 - tip.get_width() // 2, SCREEN_Width // 2 + 20))
        screen.blit(tipper, (entire_length // 2 - tipper.get_width() // 2, SCREEN_Width // 2 + 60))


    pygame.display.update()
    clock.tick(FPS)

pygame.quit()