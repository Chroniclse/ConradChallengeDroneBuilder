import pygame
import sys
import numpy as np
import random
import time
from PathFinding.aStar import a_star
from HumanDetection.cameraDetection import detect_human_color

pygame.init()

# ───────────── GRID CONFIG ─────────────
WIDTH, HEIGHT = 600, 600
ROWS, COLS = 20, 20
CELL_SIZE = WIDTH // COLS

# ───────────── COLORS ─────────────
WHITE   = (255, 255, 255)
BLACK   = (0, 0, 0)
GREY    = (50, 50, 50)
GREEN   = (0, 255, 0)
RED     = (255, 0, 0)
BLUE    = (0, 0, 255)
YELLOW  = (255, 255, 0)
PURPLE  = (200, 0, 255)

# ───────────── WINDOW ─────────────
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Drone Prototype – A*")

# ───────────── STATE VARIABLES ─────────────
grid          = np.zeros((ROWS, COLS), dtype=int)
start         = None
goal          = None
path          = []
drone_pos     = None
path_index    = 0
speed         = 4
moving        = False

humans        = []      # all active humans
active_target = None    # current target human

original_goal = None
waiting       = False
wait_start    = 0
wait_duration = 2  # seconds

# ───────────── HELPER FUNCTIONS ─────────────
def draw_grid():
    for y in range(ROWS):
        for x in range(COLS):
            rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            color = BLACK if grid[y][x] == 1 else WHITE
            pygame.draw.rect(screen, color, rect)
            pygame.draw.rect(screen, GREY, rect, 1)

    # Draw path
    for (x, y) in path:
        pygame.draw.rect(screen, BLUE, (x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE))

    # Draw start, goal, humans
    if start: pygame.draw.rect(screen, GREEN, (*start, CELL_SIZE, CELL_SIZE))
    if goal:  pygame.draw.rect(screen, RED,   (*goal,  CELL_SIZE, CELL_SIZE))
    for h in humans:
        pygame.draw.rect(screen, PURPLE, (h[0] * CELL_SIZE, h[1] * CELL_SIZE, CELL_SIZE, CELL_SIZE))

    # Draw drone
    if drone_pos:
        pygame.draw.circle(screen, YELLOW, (int(drone_pos[0]), int(drone_pos[1])), CELL_SIZE // 3)


def get_cell_from_mouse(pos):
    mx, my = pos
    return (mx // CELL_SIZE, my // CELL_SIZE)

def cell_center(x, y):
    return (x * CELL_SIZE + CELL_SIZE // 2, y * CELL_SIZE + CELL_SIZE // 2)

def random_human():
    while True:
        x, y = random.randint(0, COLS - 1), random.randint(0, ROWS - 1)
        if grid[y][x] == 0:
            return (x, y)

def distance(a, b):
    return ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5

# ───────────── MAIN LOOP ─────────────
clock = pygame.time.Clock()
frames = 0

while True:
    dt = clock.tick(60)
    frames += 1

    # ───────── EVENT HANDLING ─────────
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if not moving:
            # Left click: place start, goal, obstacles
            if pygame.mouse.get_pressed()[0]:
                cell = get_cell_from_mouse(pygame.mouse.get_pos())
                x, y = cell
                if not start:
                    start = (x * CELL_SIZE, y * CELL_SIZE)
                elif not goal:
                    goal = (x * CELL_SIZE, y * CELL_SIZE)
                else:
                    grid[y][x] = 1

            # Right click: clear obstacles
            if pygame.mouse.get_pressed()[2]:
                cell = get_cell_from_mouse(pygame.mouse.get_pos())
                grid[cell[1]][cell[0]] = 0

            if event.type == pygame.KEYDOWN:
                # SPACE: start mission
                if event.key == pygame.K_SPACE and start and goal:
                    s = (start[0] // CELL_SIZE, start[1] // CELL_SIZE)
                    g = (goal[0] // CELL_SIZE, goal[1] // CELL_SIZE)
                    result = a_star(grid, s, g)
                    if result:
                        path = result
                        drone_pos = list(cell_center(*path[0]))
                        path_index = 1
                        moving = True
                        humans.clear()
                        active_target = None

                # C: reset
                if event.key == pygame.K_c:
                    grid.fill(0)
                    start = goal = None
                    path.clear()
                    humans.clear()
                    drone_pos = None
                    moving = False
                    waiting = False
                    active_target = None
                    original_goal = None

    # ───────── DRONE MOVEMENT ─────────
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

    # ───────── HUMAN SPAWN ─────────
    if frames % 180 == 0 and not waiting and goal and moving:
        # Replace this with detect_human_color later
        detected = True
        if detected:
            new_human = random_human()
            if new_human not in humans:
                humans.append(new_human)
                print(f"🧍 Human detected at {new_human}")

    # ───────── HUMAN TARGETING ─────────
    if not active_target and humans and not waiting:
        drone_grid = (int(drone_pos[0] // CELL_SIZE), int(drone_pos[1] // CELL_SIZE))
        active_target = min(humans, key=lambda h: distance(drone_grid, h))
        print(f"🔍 Targeting nearest human at {active_target}")

        original_goal = goal
        s = drone_grid
        g = active_target
        result = a_star(grid, s, g)
        if result and len(result) > 1:
            path = result
            path_index = 1
            moving = True
        else:
            moving = False

    # ───────── ARRIVAL + WAIT + RESUME ─────────
    if active_target and not moving and not waiting and path_index >= len(path):
        waiting = True
        wait_start = time.time()
        print(f"Arrived at {active_target}, rescuing...")

    if waiting and (time.time() - wait_start) > wait_duration:
        waiting = False
        if active_target:
            print(f"Rescue complete at {active_target}")
            if active_target in humans:
                humans.remove(active_target)
            active_target = None

        if humans:
            print("Searching for next human...")
        elif original_goal:
            print("Resuming mission to goal...")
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

    # ───────── DRAW ─────────
    screen.fill(WHITE)
    draw_grid()
    pygame.display.flip()
