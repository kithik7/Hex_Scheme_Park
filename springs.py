"""
springs.py
chapter: the springs between coupled clocks - a ladder graph
"""

import py5
from drawing import settings, setup, draw_coil, PAPER

def draw():
    py5.background(PAPER)
    draw_coil(100, 100, 500, 350, 6, 25)

if __name__ == "__main__":
    py5.run_sketch()
