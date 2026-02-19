"""
gui.py — Animated Pygame GUI for the Flood Fill Maze Simulator.

Animation phases:
  1. BUILDING   — The maze walls are drawn progressively
  2. FLOODING   — BFS flood values coloured cell by cell
  3. RUNNING    — The mouse follows the shortest path to the center
  4. DONE       — Victory screen with replay option
"""

import math
import pygame
import sys

from maze import Maze
from flood_fill import compute_flood_values, bfs_order, shortest_path
from mouse_sprite import MouseSprite

# ── Colour palette ─────────────────────────────────────────────────────────
BG          = (15,  12,  30)   # dark background
WALL_COL    = (80,  70, 140)   # maze wall colour
PATH_COL    = (255, 220,  80)  # shortest path highlight
GOAL_COL    = (255,  80, 120)  # center cell
START_COL   = (80,  200, 255)  # start cell
GRID_COL    = (30,  25,  55)   # cell background
TEXT_COL    = (220, 210, 255)
HUD_BG      = (20,  16,  40, 200)

# Flood fill gradient: deep blue → cyan → green → yellow
FLOOD_GRAD  = [
    (20,  40, 180),
    (20, 150, 220),
    (40, 210, 160),
    (180,230,  60),
    (255,200,  30),
]

def lerp_color(c1, c2, t):
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))

def flood_color(value: int, max_val: int) -> tuple:
    if max_val == 0:
        return FLOOD_GRAD[0]
    t = min(value / max_val, 1.0)
    seg = t * (len(FLOOD_GRAD) - 1)
    idx = int(seg)
    frac = seg - idx
    if idx >= len(FLOOD_GRAD) - 1:
        return FLOOD_GRAD[-1]
    return lerp_color(FLOOD_GRAD[idx], FLOOD_GRAD[idx + 1], frac)


# ── Phase constants ─────────────────────────────────────────────────────────
PHASE_BUILDING = "building"
PHASE_FLOOD    = "flood"
PHASE_RUNNING  = "running"
PHASE_DONE     = "done"


class SimulatorGUI:
    def __init__(self, rows: int = 21, cols: int = 21,
                 cell_size: int = 28, fps: int = 60):
        pygame.init()
        pygame.display.set_caption("🐭  Flood Fill Maze — Shortest Path")

        self.rows = rows
        self.cols = cols
        self.cell_size = cell_size
        self.fps = fps

        # HUD area at the bottom
        self.hud_h = 60
        self.margin = 10

        # Layout
        maze_w = cols * cell_size + self.margin * 2
        maze_h = rows * cell_size + self.margin * 2
        win_w  = max(maze_w, 500)
        win_h  = maze_h + self.hud_h

        self.offset_x = (win_w - cols * cell_size) // 2
        self.offset_y = self.margin

        self.screen = pygame.display.set_mode((win_w, win_h))
        self.clock  = pygame.time.Clock()

        # Fonts
        self.font_big   = pygame.font.SysFont("consolas", 22, bold=True)
        self.font_small = pygame.font.SysFont("consolas", 15)
        self.font_emoji = pygame.font.SysFont("segoeuiemoji", 30)

        self._new_game()

    # ── Setup ────────────────────────────────────────────────────────────────
    def _new_game(self):
        self.maze = Maze(self.rows, self.cols)
        self.flood_values = compute_flood_values(self.maze)
        self.bfs_expansion = bfs_order(self.maze)
        self.path = shortest_path(self.maze, self.flood_values)
        self.max_dist = max(self.flood_values.values()) if self.flood_values else 1

        # Animation state
        self.phase = PHASE_BUILDING
        self.build_idx = 0          # index into maze.generation_steps
        self.flood_idx = 0          # index into bfs_expansion
        self.mouse_idx = 0          # index into path

        self.flooded_cells: dict[tuple, int] = {}
        self.path_cells_drawn: list[tuple] = []

        # Speeds (steps per frame)
        self.build_speed = 3
        self.flood_speed = 4
        self.mouse_speed_delay = 0.07   # seconds between moves

        self._mouse_timer = 0.0
        self.frame_count = 0
        self.elapsed = 0.0
        self.steps_taken = 0

        # Mouse sprite
        self.mouse = MouseSprite(self.cell_size)
        sr, sc = self.maze.start
        self.mouse.place(sr, sc, self.offset_x, self.offset_y)
        self.mouse.target_angle = 0

        # Drawn walls (for building animation)
        self.drawn_steps: set = set()

    # ── Main loop ────────────────────────────────────────────────────────────
    def run(self):
        while True:
            dt = self.clock.tick(self.fps) / 1000.0
            self.elapsed += dt
            self.frame_count += 1

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_ESCAPE, pygame.K_q):
                        pygame.quit()
                        sys.exit()
                    if event.key == pygame.K_r:
                        self._new_game()
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if self._reset_rect.collidepoint(event.pos):
                        self._new_game()
                    if self.phase == PHASE_DONE:
                        self._new_game()

            self._update(dt)
            self._draw()
            pygame.display.flip()

    # ── Update logic ─────────────────────────────────────────────────────────
    def _update(self, dt: float):
        if self.phase == PHASE_BUILDING:
            steps = self.maze.generation_steps
            for _ in range(self.build_speed):
                if self.build_idx < len(steps):
                    self.drawn_steps.add(self.build_idx)
                    self.build_idx += 1
                else:
                    self.phase = PHASE_FLOOD
                    break

        elif self.phase == PHASE_FLOOD:
            for _ in range(self.flood_speed):
                if self.flood_idx < len(self.bfs_expansion):
                    cell = self.bfs_expansion[self.flood_idx]
                    self.flooded_cells[cell] = self.flood_values.get(cell, 0)
                    self.flood_idx += 1
                else:
                    self.phase = PHASE_RUNNING
                    break

        elif self.phase == PHASE_RUNNING:
            self.mouse.update(dt)
            self._mouse_timer += dt
            if self._mouse_timer >= self.mouse_speed_delay and self.mouse.at_target:
                self._mouse_timer = 0.0
                if self.mouse_idx < len(self.path) - 1:
                    self.mouse_idx += 1
                    r, c = self.path[self.mouse_idx]
                    self.mouse.move_to(r, c, self.offset_x, self.offset_y)
                    self.steps_taken = self.mouse_idx
                    self.path_cells_drawn.append(self.path[self.mouse_idx - 1])
                elif self.mouse.at_target:
                    self.path_cells_drawn.append(self.path[-1])
                    self.phase = PHASE_DONE

        elif self.phase == PHASE_DONE:
            self.mouse.update(dt)

    # ── Drawing ──────────────────────────────────────────────────────────────
    def _draw(self):
        self.screen.fill(BG)
        cs = self.cell_size
        ox, oy = self.offset_x, self.offset_y

        # ---- Cell backgrounds ----
        for r in range(self.maze.rows):
            for c in range(self.maze.cols):
                x = ox + c * cs
                y = oy + r * cs
                rect = pygame.Rect(x, y, cs, cs)
                # Flood colour
                pos = (r, c)
                if pos in self.flooded_cells:
                    val = self.flooded_cells[pos]
                    col = flood_color(val, self.max_dist)
                    # Pulse goal cell
                    if pos == self.maze.center:
                        pulse = int(abs(math.sin(self.elapsed * 3)) * 40)
                        col = (min(255, GOAL_COL[0] + pulse),
                               GOAL_COL[1], GOAL_COL[2])
                    pygame.draw.rect(self.screen, col, rect)
                else:
                    pygame.draw.rect(self.screen, GRID_COL, rect)

        # ---- Path highlight ----
        for pos in self.path_cells_drawn:
            r, c = pos
            x = ox + c * cs + 3
            y = oy + r * cs + 3
            s = cs - 6
            surf = pygame.Surface((s, s), pygame.SRCALPHA)
            surf.fill((*PATH_COL, 140))
            self.screen.blit(surf, (x, y))

        # ---- Goal cell glow ----
        gr, gc = self.maze.center
        gx = ox + gc * cs + cs // 2
        gy = oy + gr * cs + cs // 2
        for radius in range(cs // 2 + 10, cs // 4, -4):
            alpha = max(0, 80 - (radius - cs // 4) * 3)
            glow = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(glow, (*GOAL_COL, alpha), (radius, radius), radius)
            self.screen.blit(glow, (gx - radius, gy - radius))

        # ---- Start cell marker ----
        sx, sy = ox + cs // 2, oy + cs // 2
        pygame.draw.circle(self.screen, START_COL, (sx, sy), cs // 5)

        # ---- Walls ----
        if self.phase == PHASE_BUILDING:
            # Only draw walls for steps already processed
            drawn_pairs = set()
            for idx in range(self.build_idx):
                ar, ac, br, bc = self.maze.generation_steps[idx]
                drawn_pairs.add((ar, ac))
                drawn_pairs.add((br, bc))
            # Draw all walls for visited cells
            self._draw_walls_for_cells(drawn_pairs)
        else:
            self._draw_all_walls()

        # ---- Mouse sprite ----
        if self.phase in (PHASE_RUNNING, PHASE_DONE):
            self.mouse.draw(self.screen)

        # ---- HUD ----
        self._draw_hud()

        # ---- Victory overlay ----
        if self.phase == PHASE_DONE:
            self._draw_victory()

    def _draw_walls_for_cells(self, cells: set):
        cs = self.cell_size
        ox, oy = self.offset_x, self.offset_y
        wt = max(2, cs // 14)
        col = WALL_COL
        for r in range(self.maze.rows):
            for c in range(self.maze.cols):
                if (r, c) not in cells:
                    continue
                cell = self.maze.cell(r, c)
                x, y = ox + c * cs, oy + r * cs
                if cell.walls[0]: pygame.draw.line(self.screen, col, (x, y), (x+cs, y), wt)
                if cell.walls[1]: pygame.draw.line(self.screen, col, (x+cs, y), (x+cs, y+cs), wt)
                if cell.walls[2]: pygame.draw.line(self.screen, col, (x, y+cs), (x+cs, y+cs), wt)
                if cell.walls[3]: pygame.draw.line(self.screen, col, (x, y), (x, y+cs), wt)

    def _draw_all_walls(self):
        cs = self.cell_size
        ox, oy = self.offset_x, self.offset_y
        wt = max(2, cs // 14)
        col = WALL_COL
        for r in range(self.maze.rows):
            for c in range(self.maze.cols):
                cell = self.maze.cell(r, c)
                x, y = ox + c * cs, oy + r * cs
                if cell.walls[0]: pygame.draw.line(self.screen, col, (x, y), (x+cs, y), wt)
                if cell.walls[1]: pygame.draw.line(self.screen, col, (x+cs, y), (x+cs, y+cs), wt)
                if cell.walls[2]: pygame.draw.line(self.screen, col, (x, y+cs), (x+cs, y+cs), wt)
                if cell.walls[3]: pygame.draw.line(self.screen, col, (x, y), (x, y+cs), wt)

    def _draw_hud(self):
        win_w, win_h = self.screen.get_size()
        hud_rect = pygame.Rect(0, win_h - self.hud_h, win_w, self.hud_h)

        # Translucent HUD background
        hud_surf = pygame.Surface((win_w, self.hud_h), pygame.SRCALPHA)
        hud_surf.fill((20, 16, 40, 210))
        self.screen.blit(hud_surf, hud_rect.topleft)

        phase_labels = {
            PHASE_BUILDING: "⚙  Generating maze...",
            PHASE_FLOOD:    "🌊  Flood fill BFS in progress...",
            PHASE_RUNNING:  f"🐭  Following shortest path — step {self.steps_taken}/{len(self.path)-1}",
            PHASE_DONE:     f"🏆  Done! Shortest path: {len(self.path)-1} steps",
        }
        label = phase_labels.get(self.phase, "")
        txt = self.font_big.render(label, True, TEXT_COL)
        self.screen.blit(txt, (14, win_h - self.hud_h + 10))

        info = f"Maze {self.maze.rows}×{self.maze.cols}  |  Seed: {self.maze.seed}  |  [R] Reset  [ESC] Quit"
        itxt = self.font_small.render(info, True, (140, 130, 180))
        self.screen.blit(itxt, (14, win_h - self.hud_h + 36))

        # Reset button
        btn_w, btn_h = 90, 28
        self._reset_rect = pygame.Rect(win_w - btn_w - 12,
                                       win_h - self.hud_h + (self.hud_h - btn_h) // 2,
                                       btn_w, btn_h)
        mouse_pos = pygame.mouse.get_pos()
        btn_col = (90, 70, 160) if self._reset_rect.collidepoint(mouse_pos) else (55, 45, 110)
        pygame.draw.rect(self.screen, btn_col, self._reset_rect, border_radius=8)
        pygame.draw.rect(self.screen, WALL_COL, self._reset_rect, 2, border_radius=8)
        btxt = self.font_small.render("↺  Reset", True, TEXT_COL)
        self.screen.blit(btxt, btxt.get_rect(center=self._reset_rect.center))

    def _draw_victory(self):
        win_w, win_h = self.screen.get_size()
        overlay = pygame.Surface((win_w, win_h), pygame.SRCALPHA)
        overlay.fill((10, 5, 25, 170))
        self.screen.blit(overlay, (0, 0))

        pulse = abs(math.sin(self.elapsed * 2))
        star_col = lerp_color((255, 200, 50), (255, 100, 200), pulse)

        lines = [
            ("🎉  ¡LLEGUÉ AL CENTRO!", self.font_big, star_col),
            (f"Pasos más cortos: {len(self.path)-1}", self.font_big, TEXT_COL),
            ("Presiona R o clic para jugar de nuevo", self.font_small, (170, 160, 210)),
        ]
        total_h = sum(self.font_big.get_height() + 8 for _ in lines)
        y = (win_h - total_h) // 2 - 20
        for text, font, color in lines:
            surf = font.render(text, True, color)
            rect = surf.get_rect(centerx=win_w // 2, y=y)
            self.screen.blit(surf, rect)
            y += surf.get_height() + 10
