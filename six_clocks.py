"""
six_clocks.py
chapter 2: drawing six clock faces arranged like my walker. 
a clock is just a phase and its tempo (omega)
"""

import py5
import numpy as np 
from hexwalker.legs.leg import FULL_CYCLE
from hexwalker.interleg.topology import LEG_COLOURS, LEG_LABELS

OMEGA = 0.168 #angular velocity, tempo
RADIUS = 60 
#each leg L1 tells you which side and which leg, and if k is the leg number k//3 tells you which side 
# coordinates can thus be calculated from this by x = x_left + side_x x column_spacing
#y = y_top + row * row_spacing
X_LEFT, COLUMN_SPACING = 300, 200
Y_TOP, ROW_SPACING = 70, 130

#six phases one per leg as a list where A is L1, R2, L3 at phase 0 and L2, R1, R3 at phase pi (180 degrees)
phis = [0.0, FULL_CYCLE/2, 0.0, FULL_CYCLE/2, 0.0, FULL_CYCLE/2] 

def settings():
    py5.size(800,400)
    py5.pixel_density(py5.display_density()) #without this lines appear jagged on retina displays

def setup():
    py5.background("#FFFFFF")  

def draw_clock(centre_x, centre_y, phi, colour):
    py5.stroke('#888888')
    py5.stroke_weight(2)
    py5.no_fill()
    py5.circle(centre_x, centre_y, 2 * RADIUS)
    #the clock hand
    x = centre_x + RADIUS * py5.sin(phi) #sin and cos for x and y as aep is 0 -> clockwise
    y = centre_y - RADIUS * py5.cos(phi) #+ radius would put the hand downwards 
    #at phi = 0, sin is 0 and cos is 1 (hand points north) growing phi = clockwise
    py5.stroke(colour)
    py5.stroke_weight(2)
    py5.line(centre_x, centre_y, x, y)

def step(phases):
    #old phases in, new phases out, reads the snapshot 
    return tuple((p + OMEGA) % FULL_CYCLE for p in phases)

def draw():
    global phis
    py5.background('#FFFFFF')
    for leg in range(6):
        side = leg // 3
        row = leg % 3
        x = X_LEFT + side * COLUMN_SPACING
        y = Y_TOP + row * ROW_SPACING
        draw_clock(x, y, phis[leg], LEG_COLOURS[leg])
    phis = step(phis)
py5.run_sketch()