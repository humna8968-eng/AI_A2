import pygame
import heapq
import math
import random
import time

WINDOW_WIDTH = 900
WINDOW_HEIGHT = 700
GRID_AREA = 600

ROWS = 30
COLS = 30
CELL_SIZE = GRID_AREA // ROWS

SIDEBAR_WIDTH = WINDOW_WIDTH - GRID_AREA

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
LIGHT_GRAY = (200, 200, 200)
GREEN = (46, 204, 113)     # Final Path
RED = (255, 99, 71)        # Explored Nodes
YELLOW = (241, 196, 15)    # Frontier Nodes
BLUE = (52, 152, 219)      # Goal
PURPLE = (155, 89, 182)    # Start

def manhattan_distance(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])

def euclidean_distance(a, b):
    return math.sqrt((a[0] - b[0])**2 + (a[1] - b[1])**2)

class PathfindingVisualizer:
    def __init__(self):
        pygame.init()
        self.window = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Dynamic Pathfinding Agent")
        self.font = pygame.font.SysFont("Arial", 16, bold=True)

        self.grid = [[0 for _ in range(COLS)] for _ in range(ROWS)]
        self.start = (2, 2)
        self.goal = (ROWS - 3, COLS - 3)

        self.algorithm = "A*"
        self.heuristic = "manhattan"
        self.dynamic_obstacles = False

        self.path = []
        self.visited = set()
        self.frontier = set()

        self.metrics = {"nodes": 0, "cost": 0, "time": 0.0}

    def generate_random_map(self, obstacle_density=0.3):
        for r in range(ROWS):
            for c in range(COLS):
                if random.random() < obstacle_density:
                    self.grid[r][c] = 1
                else:
                    self.grid[r][c] = 0

        self.grid[self.start[0]][self.start[1]] = 0
        self.grid[self.goal[0]][self.goal[1]] = 0
        self.reset_search()

    def reset_search(self):
        self.path = []
        self.visited = set()
        self.frontier = set()
        self.metrics = {"nodes": 0, "cost": 0, "time": 0.0}

    def run_algorithm(self):
        self.reset_search()
        start_time = time.perf_counter()

        count = 0
        priority_queue = []
        heapq.heappush(priority_queue, (0, count, self.start))
        
        came_from = {self.start: None}
        g_cost = {self.start: 0}
        self.frontier.add(self.start)

        while priority_queue:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return

            current_node = heapq.heappop(priority_queue)[2]
            
            if current_node in self.frontier:
                self.frontier.remove(current_node)
            self.visited.add(current_node)
            self.metrics["nodes"] = len(self.visited)

            if current_node == self.goal:
                temp = current_node
                while temp:
                    self.path.append(temp)
                    temp = came_from[temp]
                self.path = self.path[::-1]
                self.metrics["cost"] = len(self.path)
                self.metrics["time"] = round((time.perf_counter() - start_time) * 1000, 2)
                self.draw()
                return

            if self.dynamic_obstacles and random.random() < 0.05:
                r, c = random.randint(0, ROWS - 1), random.randint(0, COLS - 1)
                if (r, c) not in [self.start, self.goal] and (r, c) not in self.visited:
                    self.grid[r][c] = 1

            for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
                neighbor = (current_node[0] + dx, current_node[1] + dy)

                if 0 <= neighbor[0] < ROWS and 0 <= neighbor[1] < COLS:
                    if self.grid[neighbor[0]][neighbor[1]] == 1:
                        continue

                    new_cost = g_cost[current_node] + 1

                    if neighbor not in g_cost or new_cost < g_cost[neighbor]:
                        g_cost[neighbor] = new_cost
                        
                        if self.heuristic == "manhattan":
                            h = manhattan_distance(neighbor, self.goal)
                        else:
                            h = euclidean_distance(neighbor, self.goal)

                        priority = new_cost + h if self.algorithm == "A*" else h

                        count += 1
                        heapq.heappush(priority_queue, (priority, count, neighbor))
                        came_from[neighbor] = current_node
                        self.frontier.add(neighbor)

            self.metrics["time"] = round((time.perf_counter() - start_time) * 1000, 2)
            self.draw()

        self.metrics["time"] = round((time.perf_counter() - start_time) * 1000, 2)
        print("No path found!")

    def draw(self):
        self.window.fill(WHITE)

        for r in range(ROWS):
            for c in range(COLS):
                cell_color = WHITE

                if self.grid[r][c] == 1:
                    cell_color = BLACK
                elif (r, c) in self.path:
                    cell_color = GREEN
                elif (r, c) == self.start:
                    cell_color = PURPLE
                elif (r, c) == self.goal:
                    cell_color = BLUE
                elif (r, c) in self.frontier:
                    cell_color = YELLOW
                elif (r, c) in self.visited:
                    cell_color = RED

                pygame.draw.rect(self.window, cell_color, (c * CELL_SIZE, r * CELL_SIZE, CELL_SIZE, CELL_SIZE))
                pygame.draw.rect(self.window, LIGHT_GRAY, (c * CELL_SIZE, r * CELL_SIZE, CELL_SIZE, CELL_SIZE), 1)

        sidebar_x = GRID_AREA + 10
        y_offset = 20

        texts = [
            f"Algorithm: {self.algorithm} (TAB)",
            f"Heuristic: {self.heuristic} (H)",
            f"Dynamic Mode: {'ON' if self.dynamic_obstacles else 'OFF'} (D)",
            "",
            f"Visited Nodes: {self.metrics['nodes']}",
            f"Path Cost: {self.metrics['cost']}",
            f"Exec Time: {self.metrics['time']} ms",
            "",
            "CONTROLS:",
            "Left Click: Draw Wall",
            "Right Click: Erase Wall",
            "SPACE: Start Search",
            "C: Clear Search",
            "1: 10% Density Map",
            "2: 30% Density Map",
            "3: 50% Density Map"
        ]

        for text in texts:
            if text == "":
                pygame.draw.line(self.window, BLACK, (GRID_AREA, y_offset), (WINDOW_WIDTH, y_offset))
                y_offset += 15
            else:
                self.window.blit(self.font.render(text, True, BLACK), (sidebar_x, y_offset))
                y_offset += 30

        pygame.display.update()

    def run(self):
        running = True
        while running:
            self.draw()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                if pygame.mouse.get_pressed()[0]:
                    x, y = pygame.mouse.get_pos()
                    if x < GRID_AREA:
                        r, c = y // CELL_SIZE, x // CELL_SIZE
                        if (r, c) not in [self.start, self.goal]:
                            self.grid[r][c] = 1
                elif pygame.mouse.get_pressed()[2]:
                    x, y = pygame.mouse.get_pos()
                    if x < GRID_AREA:
                        self.grid[y // CELL_SIZE][x // CELL_SIZE] = 0

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_1: self.generate_random_map(0.1)
                    if event.key == pygame.K_2: self.generate_random_map(0.3)
                    if event.key == pygame.K_3: self.generate_random_map(0.5)
                    
                    if event.key == pygame.K_c: 
                        self.grid = [[0 for _ in range(COLS)] for _ in range(ROWS)]
                        self.reset_search()

                    if event.key == pygame.K_TAB:
                        self.algorithm = "Greedy" if self.algorithm == "A*" else "A*"
                        self.reset_search()

                    if event.key == pygame.K_h:
                        self.heuristic = "euclidean" if self.heuristic == "manhattan" else "manhattan"
                        self.reset_search()

                    if event.key == pygame.K_d:
                        self.dynamic_obstacles = not self.dynamic_obstacles

                    if event.key == pygame.K_SPACE:
                        self.run_algorithm()

        pygame.quit()

if __name__ == "__main__":
    app = PathfindingVisualizer()
    app.run()
