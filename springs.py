"""
springs.py
chapter: the springs between coupled clocks - a ladder graph
"""

import py5
from drawing import settings, setup, draw_coil, PAPER

def draw():
    py5.background(PAPER)
    draw_coil(100, 200, 700, 200, 3, 25)

if __name__ == "__main__":
    py5.run_sketch()
