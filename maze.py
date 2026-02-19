"""
maze.py — Generación del laberinto usando Recursive Backtracker (DFS).
El objetivo (goal) está en el centro del laberinto.
"""

import random

# Direcciones: (dr, dc, wall_from, wall_to)
NORTH = 0
EAST = 1
SOUTH = 2
WEST = 3

OPPOSITE = {NORTH: SOUTH, SOUTH: NORTH, EAST: WEST, WEST: EAST}
DELTA = {NORTH: (-1, 0), SOUTH: (1, 0), EAST: (0, 1), WEST: (0, -1)}


class Cell:
    """Represents a single cell in the maze grid."""
    __slots__ = ("row", "col", "walls", "visited")

    def __init__(self, row: int, col: int):
        self.row = row
        self.col = col
        # walls[direction] = True means the wall is present
        self.walls = [True, True, True, True]  # N, E, S, W
        self.visited = False


class Maze:
    """
    Maze generated with Recursive Backtracker (DFS).
    Dimensions are always odd so the center is a well-defined cell.
    """

    def __init__(self, rows: int = 21, cols: int = 21, seed: int = None):
        # Ensure odd dimensions for a clean center
        self.rows = rows if rows % 2 == 1 else rows + 1
        self.cols = cols if cols % 2 == 1 else cols + 1
        self.seed = seed if seed is not None else random.randint(0, 999999)
        self.grid: list[list[Cell]] = []
        self.generation_steps: list[tuple] = []  # for animated drawing
        self._build()

    # ------------------------------------------------------------------
    def _build(self):
        rng = random.Random(self.seed)

        # Create grid
        self.grid = [[Cell(r, c) for c in range(self.cols)] for r in range(self.rows)]

        # Recursive backtracker
        stack = []
        start = self.grid[0][0]
        start.visited = True
        stack.append(start)
        self.generation_steps.clear()

        while stack:
            current = stack[-1]
            neighbors = self._unvisited_neighbors(current)
            if neighbors:
                direction, neighbor = rng.choice(neighbors)
                self._remove_wall(current, neighbor, direction)
                self.generation_steps.append((current.row, current.col,
                                              neighbor.row, neighbor.col))
                neighbor.visited = True
                stack.append(neighbor)
            else:
                stack.pop()

        # Reset visited flag (reused by BFS later)
        for row in self.grid:
            for cell in row:
                cell.visited = False

    # ------------------------------------------------------------------
    def _unvisited_neighbors(self, cell: Cell) -> list:
        result = []
        for d, (dr, dc) in DELTA.items():
            nr, nc = cell.row + dr, cell.col + dc
            if 0 <= nr < self.rows and 0 <= nc < self.cols:
                neighbor = self.grid[nr][nc]
                if not neighbor.visited:
                    result.append((d, neighbor))
        return result

    def _remove_wall(self, a: Cell, b: Cell, direction: int):
        a.walls[direction] = False
        b.walls[OPPOSITE[direction]] = False

    # ------------------------------------------------------------------
    @property
    def center(self) -> tuple[int, int]:
        return (self.rows // 2, self.cols // 2)

    @property
    def start(self) -> tuple[int, int]:
        return (0, 0)

    def cell(self, row: int, col: int) -> Cell:
        return self.grid[row][col]

    def neighbors(self, row: int, col: int) -> list[tuple[int, int]]:
        """Return accessible neighbors (no wall between them)."""
        cell = self.grid[row][col]
        result = []
        for d, (dr, dc) in DELTA.items():
            if not cell.walls[d]:
                result.append((row + dr, col + dc))
        return result
