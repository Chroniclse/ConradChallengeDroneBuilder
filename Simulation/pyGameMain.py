import pygame
import sys
import numpy as np
import random
import time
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
PURPLE = (200, 0, 255)

# ----- WINDOW -----
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Drone Prototype - A* with Detection")

# ----- GRID STATE -----
grid = np.zeros((ROWS, COLS), dtype=int)
start = None
goal = None
path = []
drone_pos = None
moving = False
path_index = 0
speed = 4
human = None
detect_radius = 3

# Mission state variables
original_goal = None
waiting = False
wait_start = 0
wait_duration = 2  # seconds

def draw_grid():
    for y in range(ROWS):
        for x in range(COLS):
            rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            color = WHITE
            if grid[y][x] == 1:
                color = BLACK
            pygame.draw.rect(screen, color, rect)
            pygame.draw.rect(screen, GREY, rect, 1)

    # Draw path
    for (x, y) in path:
        pygame.draw.rect(screen, BLUE, (x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE))

    # Draw start/goal/human
    if start:
        pygame.draw.rect(screen, GREEN, (*start, CELL_SIZE, CELL_SIZE))
    if goal:
        pygame.draw.rect(screen, RED, (*goal, CELL_SIZE, CELL_SIZE))
    if human:
        pygame.draw.rect(screen, PURPLE, (human[0] * CELL_SIZE, human[1] * CELL_SIZE, CELL_SIZE, CELL_SIZE))

    # Draw drone
    if drone_pos:
        pygame.draw.circle(screen, YELLOW, (int(drone_pos[0]), int(drone_pos[1])), CELL_SIZE // 3)

def get_cell_from_mouse(pos):
    mx, my = pos
    return (mx // CELL_SIZE, my // CELL_SIZE)

def cell_center(x, y):
    return (x * CELL_SIZE + CELL_SIZE // 2, y * CELL_SIZE + CELL_SIZE // 2)

def random_human():
    # Spawn a human at random empty spot
    while True:
        x, y = random.randint(0, COLS - 1), random.randint(0, ROWS - 1)
        if grid[y][x] == 0:
            return (x, y)

def distance(a, b):
    return ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5

# ----- MAIN LOOP -----
clock = pygame.time.Clock()
frames = 0

while True:
    dt = clock.tick(60)
    frames += 1

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if not moving:
            # LEFT CLICK — place start/goal/obstacles
            if pygame.mouse.get_pressed()[0]:
                cell = get_cell_from_mouse(pygame.mouse.get_pos())
                x, y = cell
                if not start:
                    start = (x * CELL_SIZE, y * CELL_SIZE)
                elif not goal:
                    goal = (x * CELL_SIZE, y * CELL_SIZE)
                else:
                    grid[y][x] = 1

            # RIGHT CLICK — clear
            if pygame.mouse.get_pressed()[2]:
                cell = get_cell_from_mouse(pygame.mouse.get_pos())
                grid[cell[1]][cell[0]] = 0

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and start and goal:
                    s = (start[0] // CELL_SIZE, start[1] // CELL_SIZE)
                    g = (goal[0] // CELL_SIZE, goal[1] // CELL_SIZE)
                    result = a_star(grid, s, g)
                    path = result if result else []
                    if path:
                        drone_pos = list(cell_center(*path[0]))
                        moving = True
                        path_index = 1
                        human = None

                if event.key == pygame.K_c:
                    grid.fill(0)
                    start = goal = None
                    path = []
                    drone_pos = None
                    moving = False
                    human = None
                    waiting = False
                    original_goal = None

    # ----------------------------------------
    # MOVEMENT LOGIC
    # ----------------------------------------
    if moving and path_index < len(path):
        target = cell_center(*path[path_index])
        dx, dy = target[0] - drone_pos[0], target[1] - drone_pos[1]
        dist = (dx ** 2 + dy ** 2) ** 0.5
        if dist < speed:
            drone_pos = list(target)
            path_index += 1
        else:
            drone_pos[0] += speed * dx / dist
            drone_pos[1] += speed * dy / dist

    elif moving and path_index >= len(path):
        moving = False

    # ----------------------------------------
    # HUMAN SPAWN + WAIT + RESUME LOGIC
    # ----------------------------------------

    # Spawn a human every few seconds
    if human is None and frames % 300 == 0 and not waiting and goal and moving:
        human = random_human()
        print(f"New human spotted at {human}! Re-routing...")
        original_goal = goal
        drone_grid = (int(drone_pos[0] // CELL_SIZE), int(drone_pos[1] // CELL_SIZE))
        s = drone_grid
        g = human
        result = a_star(grid, s, g)
        if result and len(result) > 1:
            path = result
            path_index = 1
            moving = True
        else:
            moving = False

    # Once drone reaches the human, wait before resuming mission
    if human and not moving and not waiting and path_index >= len(path):
        waiting = True
        wait_start = time.time()
        print("Drone arrived at human, waiting before resuming mission...")

    # After wait time, resume original trajectory
    if waiting and (time.time() - wait_start) > wait_duration:
        waiting = False
        human = None
        if original_goal:
            print("Resuming original mission...")
            drone_grid = (int(drone_pos[0] // CELL_SIZE), int(drone_pos[1] // CELL_SIZE))
            s = drone_grid
            g = (original_goal[0] // CELL_SIZE, original_goal[1] // CELL_SIZE)
            result = a_star(grid, s, g)
            if result and len(result) > 1:
                path = result
                path_index = 1
                moving = True
            else:
                moving = False

    # ----------------------------------------
    # DRAW
    # ----------------------------------------
    screen.fill(WHITE)
    draw_grid()
    pygame.display.flip()
