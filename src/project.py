import pygame
import random
import json
import os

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

min_fallspeed = 150
max_fallspeed = 1000
speed_creep = 5
lock_delay = 600
clear_animation_time = 250

delay_autoshift = 160
autorate_move = 45
sdrop_autorate = 35
rotate_autorate = 150

sfx_block_place = pygame.mixer.Sound('music_n_sounds/03_ROM_008E16_Voice_1.wav')
sfx_lineclear = pygame.mixer.Sound('music_n_sounds/Group_Code_750A_123.wav')
sfx_tetris = pygame.mixer.Sound('music_n_sounds/18_ROM_00913A_Voice_1.wav')

sfx_block_place.set_volume(.4)
sfx_lineclear.set_volume(.4)
sfx_tetris.set_volume(.4)

Background = (0, 0, 0) # <- black
grid_color = (55, 55, 55) # <- grey
text = (255, 255, 255) # <- White
OP_Back = (50, 50, 50, 160)
colors = [(0, 255, 255), (0, 137, 182), (76, 199, 193), (15, 76, 223), (48, 235, 163), (188, 64, 119), (117, 140, 235)]
shapes = [
    [[1,1,1,1]],
    [[1,0,0],[1,1,1]],
    [[0,0,1],[1,1,1]],
    [[1,1],[1,1]],
    [[0,1,1],[1,1,0]],
    [[0,1,0],[1,1,1]],
    [[1,1,0],[0,1,1]],
]

music_paused = False
muted_music = False
music_set_volume = 0.2

level_tracks = {
    1: 'music_n_sounds/lvl_1_modern_day.mp3',
    3: 'music_n_sounds/lvl_2_firewall.wav',
    5: 'music_n_sounds/lvl_3_QQ.wav',
    7: 'music_n_sounds/lvl_4_try_harder.wav',
    8: 'music_n_sounds/lvl_5_endless.wav',
    10: 'music_n_sounds/lvl_6_tetotris.wav'
}

pause_menu_song = "music_n_sounds/PauseTheme_Breakfast.mp3"
game_over = "music_n_sounds/GameOverTheme_Don't Stop.mp3"
active_track = level_tracks[1]

level_up_sound = pygame.mixer.Sound('music_n_sounds/lvl_up.wav')

level_up_sfx = {
    3: pygame.mixer.Sound('music_n_sounds/21_ROM_0091F6_Voice_1.wav'),
    5: pygame.mixer.Sound('music_n_sounds/22_ROM_009234_Voice_1.wav')
}

HIGHSCORE_FILE = "highscores.json"

def play_track(track_path):
        pygame.mixer.music.load(track_path)
        pygame.mixer.music.set_volume(0.0 if muted_music else music_set_volume)
        pygame.mixer.music.play(-1)

def level_music(level):
    global music_track
    if level in level_tracks:
        music_track = level_tracks[level]
        if not paused:
            play_track(music_track)

def load_screen():
    default = [{"name": "---", "score": 0} for _ in range(3)]
    if os.path.exists(HIGHSCORE_FILE):
        try:
            with open(HIGHSCORE_FILE, "r") as f:
                data = json.load(f)
                if isinstance(data, list) and len(data) == 3 and all(isinstance(x, dict) and "score" in x for x in data):
                    return sorted(data, key=lambda x: x["score"], reverse=True)[:3]
        except (ValueError, json.JSONDecodeError, KeyError):
            pass
    return default

def save_scores(name, new_score, allscores):
    entry = {"name": name.upper() or "AAA", "score": new_score}
    updated = sorted(allscores + [entry], key=lambda x: x["score"], reverse=True)[:3]
    with open(HIGHSCORE_FILE, "w") as f:
        json.dump(updated, f)
    return updated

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

def tallied_score(lines, level=1, state=None):
    reg_points = [0, 150, 500, 750, 1500][lines] if 0 <= lines <= 4 else 0
    point_multiplier = reg_points * level

    if state is not None:
        if lines > 0:
            combo = state.get('combo', -1) + 1
            state['combo'] = combo
            if combo > 0:
                reg_points +=50 * combo * level

            if lines == 4:
                if state.get('continuous_tetris', False):
                    point_multiplier = int(point_multiplier * 1.5)
                state['continuous_tetris'] = True
            else:
                state['continuous_tetris'] = False
        else:
            state['combo'] = -1

    return point_multiplier

def new_piece():
    shape = random.choice(shapes)
    color = colors[shapes.index(shape)] if len(colors) == len(shapes) else random.choice(colors)
    return Tetrimino(3, 0, shape, color)

def get_full_rows(grid):
    return [y for y, row in enumerate(grid) if all(cell != 0 for cell in row)]

def finish_spawn(state):
    state['current'] = state['next']
    state['next'] = new_piece()
    state['lock_start'] = None

    if check_collision(state['current'], state['grid']):
        state['game_over'] = True
        play_track(game_over)
        if state['score'] > 0 and state['score'] > state['allscores'][-1]['score']:
            state['new_score'] = True
            state['initial_entries'] = True

wow_font = pygame.font.SysFont("arial", 28, bold=True)
pop_out = []

def add_pops(label, color, y_offset=0):
    pop_out.append([label, color, pygame.time.get_ticks(), y_offset])

def spawn_lock(state):
    lock_tetris_piece(state['current'], state['grid'])
    sfx_block_place.play()
    state['score'] += 15 * state['level']

    full_rows = get_full_rows(state['grid'])

    if full_rows:
        if len(full_rows) == 4:
            sfx_tetris.play()
            add_pops("TETRIS!", (0,255,255), -25)
        else:
            sfx_lineclear.play()
        state ['clearing_rows'] = full_rows
        state ['clear_timer'] =pygame.time.get_ticks()
    else:
        state['combo'] =-1
        finish_spawn(state)
    
def restart():
    pop_out.clear()
    level_music(1)
    return{
        'grid': create_grid(),
        'current': new_piece(),
        'next': new_piece(),
        'fall_speed': 1000,
        'last_fall': pygame.time.get_ticks(),
        'lock_start': None,
        'clearing_rows': [],
        'clear_timer': None,
        'score': 0,
        'cleared_total': 0,
        'level': 1,
        'allscores': load_screen(),
        'new_score': False,
        'initial_entries': False,
        'initials': "",
        'continuous_tetris': False,
        'combo': -1,
        'game_over': False
    }

current = Tetrimino(3, 0, random.choice(shapes), random.choice(colors))
grid = create_grid()
fall_speed = 100 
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
                    if paused:
                        play_track(pause_menu_song)
                    else:
                        play_track(music_track)

            if event.key == pygame.K_RSHIFT:
                if not state['game_over']:
                    paused = not paused
                    if paused:
                        play_track(pause_menu_song)
                    else:
                        play_track(music_track)

            elif state['game_over']:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif state['initial_entries']:
                    if event.key == pygame.K_BACKSPACE:
                        state['initials'] = state['initials'][:-1]
                    elif event.key == pygame.K_RETURN and len(state['initials']) > 0:
                        state['allscores'] = save_scores(state['initials'], state['score'], state['allscores'])
                        state['initial_entries'] = False
                    elif len(state['initials']) < 3 and event.unicode.isalpha():
                        state['initials'] += event.unicode.upper()
                else:
                    if event.key == pygame.K_r:
                        state = restart()
                        play_track(music_track)

            elif paused:
                if event.key == pygame.K_r:
                    paused = False
                    state = restart()
                    play_track(music_track)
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
                    else:
                        state['last_fall'] = pygame.time.get_ticks()
                        state['score'] += 1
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

        if state['clearing_rows']:
            if current_time - state['clear_timer'] >= clear_animation_time:
                state['grid'], cleared = clear_line(state['grid'])
                state['score'] += tallied_score(cleared, state['level'], state)
                state['cleared_total'] += cleared

                past_level = state['level']

                state['level'] = state['cleared_total'] // 10 + 1
                if state['level'] != past_level:
                    sound_fx = level_up_sfx.get(state['level'], level_up_sound)
                    sound_fx.play()
                    add_pops(f"LEVEL {state['level']}!", (255, 215, 0), 20)

                    level_music(state['level'])

                state['fall_speed'] = max(150, 1000 - (state['level'] - 1) * 120)
                state['clearing_rows'] = []
                state['clear_timer'] = None
                finish_spawn(state)

        else:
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

    if state['clearing_rows']:
        progress = (pygame.time.get_ticks() - state['clear_timer']) / clear_animation_time
        tetris = len(state['clearing_rows']) == 4
        color_flashes = (255, 215, 0) if tetris else (255, 255, 255)

        if int(progress * 6) % 2 == 0:
            for row_y in state['clearing_rows']:
                pygame.draw.rect(screen, color_flashes, (0, row_y * Cell_size, SCREEN_Length, Cell_size))

    elif not state['game_over']:
        ghost_preview(state['current'], state['grid'])
        state['current'].draw()

    score_hud = font.render(f"SCORE:", True, text)
    screen.blit(score_hud, (320, 130))

    actual_score = font.render(f"{state['score']}", True, text)
    screen.blit(actual_score, (320, 150))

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

    for p in pop_out[:]:
        elapsed = pygame.time.get_ticks() - p[2]
        if elapsed > 1200:
            pop_out.remove(p)
        else:
            img = wow_font.render(p[0], True, p[1])
            img.set_alpha(255 - int(255 * (elapsed / 1200)))
            rect = img.get_rect(center=(SCREEN_Length // 2, SCREEN_Width // 2 + p[3] - elapsed // 30))
            screen.blit(img, rect)

    if state['game_over']:
        overlay = pygame.Surface((entire_length, SCREEN_Width), pygame.SRCALPHA)
        overlay.fill(OP_Back)
        screen.blit(overlay, (0,0))

        center_x = entire_length // 2
        
        title = large_font.render("GAME OVER", True, text)
        tip = font.render("Press R to restart or ESC to Quit", True, text)
        score_txt = font.render(f"Final Score: {state['score']}", True, text)

        screen.blit(title, (center_x - title.get_width() // 2, 110))
        screen.blit(score_txt, (center_x - score_txt.get_width() // 2, 165))

        if state['new_score']:
            badge = font.render("NEW HIGH SCORE!", True, (255, 215, 0))
            screen.blit(badge, (center_x - badge.get_width() // 2, 195))

        if state['initial_entries']:
            display_name = state['initials'].ljust(3, "_")
            prompt = font.render(f"Type your Initials: {display_name}  [ENTER]", True, text)
            screen.blit(prompt, (center_x - prompt.get_width() // 2, 230))
        else:
            tip = font.render("Press R to restart or ESC to Quit", True, text)
            screen.blit(tip, (center_x - tip.get_width() // 2, 230))

        lb_title = font.render("--- HIGH SCORES ---", True, (255, 215, 0))
        screen.blit(lb_title, (center_x - lb_title.get_width() // 2, 290))

        for idx, entry in enumerate(state['allscores']):
            row_txt = font.render(f"{idx + 1}.  {entry['name']}   -   {entry['score']}", True, text)
            screen.blit(row_txt, (center_x - row_txt.get_width() // 2, 325 + idx * 30))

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