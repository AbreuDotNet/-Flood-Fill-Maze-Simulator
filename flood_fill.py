"""
flood_fill.py — BFS flood fill algorithm.
Computes distances from the goal (center) to every reachable cell,
then traces the shortest path from start to goal.
"""

from collections import deque
from maze import Maze


def compute_flood_values(maze: Maze) -> dict[tuple, int]:
    """
    BFS from the center outward.
    Returns a dict {(row, col): distance_from_center}.
    The animation steps are the BFS expansion order.
    """
    goal = maze.center
    dist: dict[tuple, int] = {}
    queue = deque()
    queue.append(goal)
    dist[goal] = 0

    while queue:
        r, c = queue.popleft()
        for nr, nc in maze.neighbors(r, c):
            if (nr, nc) not in dist:
                dist[(nr, nc)] = dist[(r, c)] + 1
                queue.append((nr, nc))

    return dist


def bfs_order(maze: Maze) -> list[tuple[int, int]]:
    """
    Returns cells in BFS expansion order (from center), used for animation.
    """
    goal = maze.center
    visited = {goal}
    queue = deque([goal])
    order = []

    while queue:
        r, c = queue.popleft()
        order.append((r, c))
        for nr, nc in maze.neighbors(r, c):
            if (nr, nc) not in visited:
                visited.add((nr, nc))
                queue.append((nr, nc))

    return order


def shortest_path(maze: Maze, flood_values: dict) -> list[tuple[int, int]]:
    """
    Traces the shortest path from start to center using the flood values.
    Follows decreasing distance (greedy descent).
    """
    path = []
    current = maze.start

    while current != maze.center:
        path.append(current)
        r, c = current
        neighbors = maze.neighbors(r, c)
        # Move to neighbor with lowest flood value
        best = min(neighbors, key=lambda pos: flood_values.get(pos, float("inf")))
        if flood_values.get(best, float("inf")) >= flood_values.get(current, float("inf")):
            # Shouldn't happen in a well-formed maze, but safety break
            break
        current = best

    path.append(maze.center)
    return path
