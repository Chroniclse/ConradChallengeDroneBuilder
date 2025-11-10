from heapq import heappush, heappop

class Node:
    def __init__(self, position, parent=None):
        self.position = position  # (x, y)
        self.parent = parent
        self.g = 0  # distance from start
        self.h = 0  # heuristic (to goal)
        self.f = 0  # total cost

    def __lt__(self, other):
        return self.f < other.f


def heuristic(a, b):
    # Manhattan distance (works well for grids)
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def a_star(grid, start, end):
    """
    grid: 2D list of 0 (empty) or 1 (obstacle)
    start, end: (x, y)
    returns: list of (x, y) path coordinates or None if no path
    """
    open_list = []
    closed_set = set()

    start_node = Node(start)
    goal_node = Node(end)

    heappush(open_list, start_node)

    while open_list:
        current = heappop(open_list)
        if current.position == goal_node.position:
            path = []
            while current:
                path.append(current.position)
                current = current.parent
            return path[::-1]  # reverse path

        closed_set.add(current.position)

        x, y = current.position
        neighbors = [
            (x+1, y), (x-1, y),
            (x, y+1), (x, y-1)
        ]

        for next_pos in neighbors:
            nx, ny = next_pos
            if nx < 0 or ny < 0 or nx >= len(grid[0]) or ny >= len(grid):
                continue  # skip out of bounds
            if grid[ny][nx] == 1:
                continue  # obstacle
            if next_pos in closed_set:
                continue

            neighbor = Node(next_pos, current)
            neighbor.g = current.g + 1
            neighbor.h = heuristic(neighbor.position, goal_node.position)
            neighbor.f = neighbor.g + neighbor.h

            # skip if this position already in open_list with lower f
            if any(open_node.position == neighbor.position and open_node.f <= neighbor.f for open_node in open_list):
                continue

            heappush(open_list, neighbor)
    return None

if __name__ == "__main__":
    grid = [
        [0,0,0,0,0],
        [1,1,0,1,0],
        [0,0,0,0,0],
        [0,1,1,1,0],
        [0,0,0,0,0],
    ]
    start = (0, 0)
    end = (4, 4)
    path = a_star(grid, start, end)
    print(path)


      # no path found
