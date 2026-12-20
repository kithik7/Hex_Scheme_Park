"""
drawing.py 
the imperative shell: no maths, draw the arrays it has been handed, and absolutely nothing else.
Input points are in maths coordinates y point up north, on screen it flip and to_screen flips it 
py5
"""
import py5
import numpy as np
from pathlib import Path

#color defaults 
INK = '#333333'
MUTED = '#888888'
PAPER = '#FFFFFF'
SLIP = '#E0A100' #slipping spring colour

#window 
WIDTH, HEIGHT = 800, 480

def settings() -> None:
    """window: size and pixel density, runs once to paint the background"""
    py5.size(WIDTH, HEIGHT)
    py5.pixel_density(py5.display_density()) #without this lines appear jagged on retina displays

def setup() -> None:
    py5.background(PAPER)

def to_screen(points: np.ndarray) -> np.ndarray:
    """(n,2) - (n,2) -> (n,2): keep x, flip y, since y points down on screen"""
    return np.column_stack([points[:, 0], HEIGHT - points[:, 1]])

def draw_circles(centres: np.ndarray, radius: float, colour: str) -> None:
    """one circle per row of centres"""
    py5.stroke(colour)
    py5.stroke_weight(2)
    py5.no_fill()
    for x, y in to_screen(centres):
        py5.circle(x, y, 2 * radius) 

def draw_lines(starts: np.ndarray, ends: np.ndarray, colours) -> None:
    """one line drawn per row from from start to end , in colours[i]"""
    py5.stroke_weight(2)
    for (x1, y1), (x2, y2), colour in zip(to_screen(starts), to_screen(ends), colours):
        py5.stroke(colour)
        py5.line(x1, y1, x2, y2)

def draw_paths(paths: np.ndarray, colours) -> None: 
    """open line drawn through the points of a path"""
    py5.stroke_weight(2)
    py5.no_fill()
    for path, colour in zip(paths, colours):
        py5.stroke(colour)     
        py5.begin_shape()
        for x, y in to_screen(path):
            py5.vertex(x, y)
        py5.end_shape()

def start_svg(path: str) -> None:
    """start making a copy of the drawing to turn into an SVG file"""
    Path(path).parent.mkdir(parents=True, exist_ok=True) 
    py5.begin_record(py5.SVG, path)

def end_svg() -> None:
    """finish selected frame's svg copying and close"""
    py5.end_record