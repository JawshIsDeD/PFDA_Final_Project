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

Background = (50, 50, 50) #black
grid_color = (0, 0, 0) #grey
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

def draw_grid():
    for y in range(Rows):
        for x in range(Columns):
            pygame.draw.rect(screen, grid_color, (x * Cell_size, y * Cell_size, Cell_size, Cell_size))
            pygame.draw.rect(screen, Background, (x * Cell_size, y * Cell_size, Cell_size, Cell_size), 1)

def check_collision(tetromino):
    for row_idx, row in enumerate(tetromino.shape):
        for col_idx, val in enumerate(row):
            if val:
                new_x = tetromino.x + col_idx
                new_y = tetromino.y + row_idx
                if new_x < 0 or new_x >= Columns or new_y < 0 or new_y >= Rows:
                    return True
    return False

running = True
current = Tetrimino(3, 0, random.choice(shapes), random.choice(colors))

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_LEFT:
                current.x -= 1
                if check_collision(current): current.x += 1
            elif event.key == pygame.K_RIGHT:
                current.x += 1
                if check_collision(current): current.x -= 1
            elif event.key == pygame.K_DOWN:
                current.y += 1
                if check_collision(current): current.y -= 1

    screen.fill(Background)
    draw_grid()
    current.draw()
    pygame.display.update()
    clock.tick(FPS)

pygame.quit()