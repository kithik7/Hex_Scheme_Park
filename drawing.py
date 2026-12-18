"""
drawing.py 
the imperative shell: no maths, draw the arrays it has been handed, and absolutely nothing else.
Input points are in maths coordinates y point up north, on screen it flip and to_screen flips it 
py5
"""
import py5
import numpy as np

#color defaults 
INK = '#333333'
MUTED = '#888888'
PAPER = '#FFFFFF'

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
        
def draw_coil(ax: float, ay: float, bx: float, by: float, turns: float, radius: float) -> None:
    # a coil from (ax,ay) to (bx, by)
    dx, dy = bx - ax, by - ay #gap from point a to point b
    length = np.hypot(dx, dy) #pythagoras theorem to find length 
    ex, ey = dx / length, dy / length #along direction with length 1 
    nx , ny = -ey , ex #n is the across direction turned 90 deg
    thetas = np.linspace(0, FULL_CYCLE * turns, 300)
    py5.stroke(MUTED)
    py5.stroke_weight(1)
    py5.no_fill()
    py5.begin_shape()
    for theta in thetas: 
        u = length * theta / (FULL_CYCLE * turns) + radius * (np.cos(theta) - 1) #how far along the spring
        v = radius * np.sin(theta) #how far off the side 
        py5.vertex(ax + u * ex + v * nx, ay + u * ey + v * ny)
    py5.end_shape()

    #a point travels along a circle, the centre of thsi circle sliders 100 pixels/turn
    # summation len = 6 turns * 100 = 600
    #the radius has to be bigger than the slide divided by 2pi 
    
    #def draw_spring(i: int, j: int, turns: int) -> None: 
