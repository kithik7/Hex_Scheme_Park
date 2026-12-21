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
SLIP = '#E0A100' #slipping spring colour
WEDGE = '#E6E6E6' #filled gap between two clock hands

def open_window(width: int, height: int) -> None: #has to be defined in each sketch, setup is imported
    py5.size(width, height)
    py5.pixel_density(py5.display_density())

def setup() -> None:
    py5.background(PAPER)
    py5.text_font(py5.create_font("LMRoman10-Regular", 14))

def to_screen(points: np.ndarray) -> np.ndarray:
    """(n,2) - (n,2) -> (n,2): keep x, flip y, since y points down on screen"""
    return np.column_stack([points[:, 0], py5.height - points[:, 1]])

def draw_circles(centres: np.ndarray, radius: float, colours) -> None:
    """one circle per row of centres, in colours according to leg_labels"""
    py5.stroke_weight(2)
    py5.no_fill()
    for (x, y), colour in zip(to_screen(centres), colours):
        py5.stroke(colour)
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

def draw_labels(points: np.ndarray, texts, colours) -> None:
    """one piece of text per row of points, centred on the point, in colours[i]"""
    py5.text_align(py5.CENTER, py5.CENTER)
    py5.text_size(14)
    for (x, y), text, colour in zip(to_screen(points), texts, colours):
        py5.fill(colour)          # text is coloured with fill, not stroke
        py5.text(text, x, y)

def draw_filled_shape(points: np.ndarray, colour: str) -> None:
    """closed shape through points, filled with no outline"""
    py5.no_stroke()
    py5.fill(colour)
    py5.begin_shape()
    for x, y in to_screen(points):
        py5.vertex(x,y)
    py5.end_shape(py5.CLOSE)

def draw_beads(points: np.ndarray, radii: np.ndarray, colours) -> None:
    """one filled dot per row of points, each with its own radius and colour"""
    py5.no_stroke()
    for (x, y), radius, colour in zip(to_screen(points), radii, colours):
        py5.fill(colour)
        py5.circle(x, y, 2 * radius)     