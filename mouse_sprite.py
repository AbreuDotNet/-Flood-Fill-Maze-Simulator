"""
mouse_sprite.py — Draws an animated mouse using Pygame primitives.
"""

import math
import pygame


class MouseSprite:
    """A mouse character drawn with pygame primitives, with smooth movement."""

    def __init__(self, cell_size: int):
        self.cell_size = cell_size
        self.cs = cell_size
        # Pixel position (center of current cell)
        self.x = 0.0
        self.y = 0.0
        self.target_x = 0.0
        self.target_y = 0.0
        self.angle = 0.0           # degrees, 0 = facing right
        self.target_angle = 0.0
        self.move_speed = 4.0      # cells per second
        self.t = 0.0               # animation timer
        self.tail_wave = 0.0

    def place(self, row: int, col: int, offset_x: int, offset_y: int):
        """Teleport to a cell (no animation)."""
        self.x = offset_x + col * self.cs + self.cs // 2
        self.y = offset_y + row * self.cs + self.cs // 2
        self.target_x = self.x
        self.target_y = self.y

    def move_to(self, row: int, col: int, offset_x: int, offset_y: int):
        """Set the target cell for smooth movement."""
        new_x = offset_x + col * self.cs + self.cs // 2
        new_y = offset_y + row * self.cs + self.cs // 2
        dx = new_x - self.x
        dy = new_y - self.y
        if abs(dx) > 1 or abs(dy) > 1:
            self.target_angle = math.degrees(math.atan2(dy, dx))
        self.target_x = new_x
        self.target_y = new_y

    def update(self, dt: float):
        self.t += dt
        self.tail_wave = math.sin(self.t * 6) * 15

        # Smooth position
        speed = self.cs * self.move_speed * dt
        dx = self.target_x - self.x
        dy = self.target_y - self.y
        dist = math.hypot(dx, dy)
        if dist > 1:
            factor = min(speed / dist, 1.0)
            self.x += dx * factor
            self.y += dy * factor

        # Smooth angle
        da = (self.target_angle - self.angle + 180) % 360 - 180
        self.angle += da * min(dt * 12, 1.0)

    @property
    def at_target(self) -> bool:
        return math.hypot(self.target_x - self.x, self.target_y - self.y) < 2

    def draw(self, surface: pygame.Surface):
        cs = self.cs
        r = max(int(cs * 0.28), 5)   # body radius
        cx, cy = int(self.x), int(self.y)

        # --- Colours ---
        body_col = (220, 200, 210)
        ear_col = (255, 160, 180)
        eye_col = (30, 10, 40)
        nose_col = (255, 100, 130)
        tail_col = (200, 170, 180)

        rad = math.radians(self.angle)
        cos_a = math.cos(rad)
        sin_a = math.sin(rad)

        def rot(dx, dy):
            return (cx + int(dx * cos_a - dy * sin_a),
                    cy + int(dx * sin_a + dy * cos_a))

        # --- Tail ---
        tail_end = rot(-r * 2.2, self.tail_wave * 0.5)
        tail_mid = rot(-r * 1.5, self.tail_wave * 0.3)
        pygame.draw.lines(surface, tail_col, False,
                          [rot(-r, 0), tail_mid, tail_end], max(2, r // 5))

        # --- Body ---
        pygame.draw.circle(surface, body_col, (cx, cy), r)

        # --- Head ---
        head_center = rot(r * 1.1, 0)
        hr = int(r * 0.75)
        pygame.draw.circle(surface, body_col, head_center, hr)

        # --- Ears ---
        ear1 = rot(r * 0.9, -r * 0.85)
        ear2 = rot(r * 0.9, r * 0.85)
        er = max(int(r * 0.38), 3)
        pygame.draw.circle(surface, body_col, ear1, er)
        pygame.draw.circle(surface, ear_col, ear1, max(er - 2, 2))
        pygame.draw.circle(surface, body_col, ear2, er)
        pygame.draw.circle(surface, ear_col, ear2, max(er - 2, 2))

        # --- Eyes ---
        eye_r = max(int(r * 0.18), 2)
        eye1 = rot(r * 1.25, -hr * 0.4)
        eye2 = rot(r * 1.25, hr * 0.4)
        pygame.draw.circle(surface, eye_col, eye1, eye_r)
        pygame.draw.circle(surface, eye_col, eye2, eye_r)
        # Eye shine
        pygame.draw.circle(surface, (255, 255, 255), eye1, max(eye_r // 2, 1))
        pygame.draw.circle(surface, (255, 255, 255), eye2, max(eye_r // 2, 1))

        # --- Nose ---
        nose_pos = rot(r * 1.75, 0)
        pygame.draw.circle(surface, nose_col, nose_pos, max(int(r * 0.18), 2))
