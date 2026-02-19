"""
main.py — Entry point for the Flood Fill Maze Simulator.
"""

import sys
import pygame
from gui import SimulatorGUI


def main():
    # Maze size — must be odd numbers for a well-centred maze
    ROWS      = 21
    COLS      = 21
    CELL_SIZE = 28   # pixels per cell
    FPS       = 60

    app = SimulatorGUI(rows=ROWS, cols=COLS, cell_size=CELL_SIZE, fps=FPS)
    app.run()


if __name__ == "__main__":
    main()
