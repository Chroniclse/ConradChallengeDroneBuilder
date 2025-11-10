import pygame
import sys
import numpy as np
from PathFinding.aStar import a_star

pygame.init()

# ----- GRID CONFIG -----
WIDTH, HEIGHT = 600, 600
ROWS, COLS = 20, 20
CELL_SIZE = WIDTH // COLS

# ----- COLORS -----
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREY = (50, 50, 50)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)

# ----- WINDOW -----
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Drone Prototype - A* Pathfinding")

# ----- GRID STATE -----
grid = np.zeros((ROWS, COLS), dtype=int)
start = None
goal = None
path = []

def draw_grid():
    for y in range(ROWS):
        for x in range(COLS):
            rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            color = WHITE
            if grid[y][x] == 1:
                color = BLACK  # obstacle
            pygame.draw.rect(screen, color, rect)
            pygame.draw.rect(screen, GREY, rect, 1)

    # draw start, goal, and path
    if start:
        pygame.draw.rect(screen, GREEN, (*start, CELL_SIZE, CELL_SIZE))
    if goal:
        pygame.draw.rect(screen, RED, (*goal, CELL_SIZE, CELL_SIZE))
    for (x, y) in path:
        pygame.draw.rect(screen, BLUE, (x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE))

def get_cell_from_mouse(pos):
    mx, my = pos
    return (mx // CELL_SIZE, my // CELL_SIZE)

# ----- MAIN LOOP -----
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        # LEFT CLICK — place start/goal/obstacles
        if pygame.mouse.get_pressed()[0]:
            cell = get_cell_from_mouse(pygame.mouse.get_pos())
            x, y = cell
            if not start:
                start = (x * CELL_SIZE, y * CELL_SIZE)
            elif not goal:
                goal = (x * CELL_SIZE, y * CELL_SIZE)
            else:
                grid[y][x] = 1  # obstacle

        # RIGHT CLICK — clear a cell
        if pygame.mouse.get_pressed()[2]:
            cell = get_cell_from_mouse(pygame.mouse.get_pos())
            x, y = cell
            grid[y][x] = 0

        # SPACE — run A*
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and start and goal:
                s = (start[0] // CELL_SIZE, start[1] // CELL_SIZE)
                g = (goal[0] // CELL_SIZE, goal[1] // CELL_SIZE)
                result = a_star(grid, s, g)
                path = result if result else []

            if event.key == pygame.K_c:
                grid.fill(0)
                start = goal = None
                path = []

    screen.fill(WHITE)
    draw_grid()
    pygame.display.flip()
