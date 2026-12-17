"""
drawing.py 
Shared drawing functions for the schemepark: contains where each leg's clock sits, 
and how a single clock is drawn - no rendering, only importable functions
importable py5 setup and settings 
"""
import py5
import numpy as np
from hexwalker.interleg.topology import LEG_COLOURS
from hexwalker.legs.leg import FULL_CYCLE

#color defaults 
INK = '#333333'
MUTED = '#888888'
PAPER = '#FFFFFF'

#clock layout legs 0-5 = L1, L2, L3, R1, R2, R3
RADIUS = 60
X_LEFT, COLUMN_SPACING = 300, 200
Y_TOP, ROW_SPACING = 70, 130

def settings():
    py5.size(800,400)
    py5.pixel_density(py5.display_density()) #without this lines appear jagged on retina displays

def setup():
    py5.background(PAPER)

def clock_centre(i): 
    #returns the centre coordinates of the clock for each leg 
    side = i // 3 #whole number division gives 0 for left and 1 for right
    row = i % 3 #modulus gives 0,1,2 for the 3 rows of legs 
    x = X_LEFT + side * COLUMN_SPACING
    y = Y_TOP + row * ROW_SPACING
    return (x, y)

def draw_clock(centre_x, centre_y, phi, colour):
    #draws a single clock at the given centre coordinates, with the given phase and colour
    py5.stroke(MUTED)
    py5.stroke_weight(2)
    py5.no_fill()
    py5.circle(centre_x, centre_y, 2 * RADIUS)
    #the clock hand
    x = centre_x + RADIUS * py5.sin(phi) #sin and cos for x and y as pep is liftoff -> clockwise
    y = centre_y - RADIUS * py5.cos(phi) #+ radius would put the hand downwards 
    #at phi = 0, sin is 0 and cos is 1 (hand points north) growing phi = clockwise
    py5.stroke(colour)
    py5.stroke_weight(2)
    py5.line(centre_x, centre_y, x, y)

def draw_six_clocks(phis):
    py5.background(PAPER)
    for leg in range(6):
        x, y = clock_centre(leg)
        draw_clock(x, y, phis[leg], LEG_COLOURS[leg])

def draw_coil(ax, ay, bx, by, turns, radius):
    # a coil from (ax,ay) to (bx, by)
    length = bx - ax
    thetas = np.linspace(0, FULL_CYCLE * turns, 300)
    py5.stroke(MUTED)
    py5.stroke_weight(1)
    py5.no_fill()
    py5.begin_shape()
    for theta in thetas: 
        u = length * theta / (FULL_CYCLE * turns) + radius * (np.cos(theta) - 1) #how far along the spring
        v = radius * np.sin(theta) #how far off the side 
        py5.vertex(ax + u, ay + v)
    py5.end_shape()

    #a point travels along a circle, the centre of thsi circle sliders 100 pixels/turn
    # summation len = 6 turns * 100 = 600
    #the radius has to be bigger than the slide divided by 2pi 
    