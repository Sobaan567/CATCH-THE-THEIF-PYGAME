import pygame
import random
import heapq

# ---------- SETTINGS ----------
WIDTH, HEIGHT = 600, 600
GRID_SIZE = 20
CELL = WIDTH // GRID_SIZE
FPS = 60

WHITE = (255,255,255)
BLACK = (0,0,0)
BLUE = (0,0,255)
RED = (255,0,0)
GRAY = (120,120,120)
PURPLE = (160,0,160)

# ---------- GRID ----------
def generate_grid():
    return [
        [0 if random.random() > 0.25 else 1 for _ in range(GRID_SIZE)]
        for _ in range(GRID_SIZE)
    ]

grid = generate_grid()
grid[0][0] = 0
grid[-1][-1] = 0

# ---------- HELPERS ----------
def valid(x, y):
    return 0 <= x < GRID_SIZE and 0 <= y < GRID_SIZE and grid[x][y] != 1

def neighbors(pos):
    x, y = pos
    dirs = [(-1,0),(1,0),(0,-1),(0,1)]
    result = []
    for dx, dy in dirs:
        nx, ny = x + dx, y + dy
        if valid(nx, ny):
            result.append((nx, ny))
    return result

def manhattan(a, b):
    return abs(a[0]-b[0]) + abs(a[1]-b[1])

# ---------- A* PATHFINDING ----------
def astar(start, goal):
    open_set = [(0, start)]
    came = {}
    g = {start: 0}

    while open_set:
        _, current = heapq.heappop(open_set)

        if current == goal:
            path = []
            while current in came:
                path.append(current)
                current = came[current]
            return path[::-1]

        for n in neighbors(current):
            temp = g[current] + 1
            if temp < g.get(n, 999):
                came[n] = current
                g[n] = temp
                f = temp + manhattan(n, goal)
                heapq.heappush(open_set, (f, n))

    return []

# ---------- INIT ----------
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Catch the Thief")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 24)

police = [0, 0]
thief = [GRID_SIZE-1, GRID_SIZE-1]

speed = 0.3
move_timer = 0
start_time = pygame.time.get_ticks()

# ---------- GAME LOOP ----------
running = True

while running:
    clock.tick(FPS)
    move_timer += 1 / FPS

    # -------- EVENTS --------
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        # 🎮 PLAYER CONTROL (POLICE)
        if event.type == pygame.KEYDOWN:
            new = police.copy()

            if event.key in (pygame.K_w, pygame.K_UP): new[0] -= 1
            if event.key in (pygame.K_s, pygame.K_DOWN): new[0] += 1
            if event.key in (pygame.K_a, pygame.K_LEFT): new[1] -= 1
            if event.key in (pygame.K_d, pygame.K_RIGHT): new[1] += 1

            if valid(new[0], new[1]):
                police = new

    # -------- THIEF AI (FIXED SMART ESCAPE) --------
    if move_timer > speed:
        possible = neighbors(tuple(thief))

        if possible:
            # pick safest far location
            safe_goal = max(
                [(x, y) for x in range(GRID_SIZE)
                 for y in range(GRID_SIZE) if valid(x, y)],
                key=lambda p: manhattan(p, police)
            )

            path = astar(tuple(thief), safe_goal)

            if path:
                thief = list(path[0])
            else:
                thief = list(random.choice(possible))

        move_timer = 0

    # -------- CATCH CHECK --------
    if police == thief:
        elapsed = (pygame.time.get_ticks() - start_time) // 1000
        print("🎯 Thief caught in", elapsed, "seconds!")
        running = False

    # -------- DRAW --------
    screen.fill(WHITE)

    for x in range(GRID_SIZE):
        for y in range(GRID_SIZE):
            rect = pygame.Rect(y*CELL, x*CELL, CELL, CELL)

            if grid[x][y] == 1:
                pygame.draw.rect(screen, GRAY, rect)
            else:
                pygame.draw.rect(screen, WHITE, rect)

            pygame.draw.rect(screen, BLACK, rect, 1)

    # POLICE
    pygame.draw.rect(screen, BLUE,
                     (police[1]*CELL, police[0]*CELL, CELL, CELL))

    # THIEF
    pygame.draw.rect(screen, RED,
                     (thief[1]*CELL, thief[0]*CELL, CELL, CELL))

    # UI
    time_sec = (pygame.time.get_ticks() - start_time) // 1000
    text = font.render(f"Time: {time_sec}s", True, BLACK)
    screen.blit(text, (10, 570))

    pygame.display.flip()

pygame.quit()