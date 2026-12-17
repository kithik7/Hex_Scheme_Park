"""
clock_face.py
chapter 1: drawing a single clock (for a single leg) and it's time unfolding continually as a sine wave
"""

import py5
import numpy as np 
from hexwalker.legs.leg import FULL_CYCLE
from collections import deque

RADIUS = 150 
CENTRE_X, CENTRE_Y = 200, 200
OMEGA = 0.168 #angular velocity, tempo
WAVE_START_X = CENTRE_X + RADIUS + 20
STEP = 1 #spacing for each older point in the wave

phi = 0.6 #angle in radians
heights = deque(maxlen=400) #store last 400 positions of where the clock hand has been (y position)

def settings():
    py5.size(800,400)
    py5.pixel_density(py5.display_density()) #without this lines appear jagged on retina displays

def setup():
    py5.background("#FFFFFF")  

def draw():
    global phi
    py5.background('#FFFFFF')
    py5.stroke('#333333')
    py5.stroke_weight(2)
    py5.no_fill()
    py5.circle(CENTRE_X, CENTRE_Y, 2 * RADIUS)
    #the clock hand
    x = CENTRE_X + RADIUS * py5.sin(phi) #sin and cos for x and y as aep is on the top -> clockwise
    y = CENTRE_Y - RADIUS * py5.cos(phi) #+ radius would put the hand downwards 
    #at phi = 0, sin is 0 and cos is 1 (hand points north) growing phi = clockwise
    py5.stroke('#EB4D3D')
    py5.stroke_weight(3)
    py5.line(CENTRE_X, CENTRE_Y, x, y)
    #at 60 fps , 1.6 laps/second 
    #draw the sine wave for a clock
    heights.append(y) #remember height 
    py5.stroke('#EB4D3D')
    py5.stroke_weight(2)
    py5.no_fill()
    py5.begin_shape()
    for age, h in enumerate(reversed(heights)):
        px = WAVE_START_X + age * STEP
        py5.vertex(px, h) 
    py5.end_shape()
    phi = (phi + OMEGA) % FULL_CYCLE #keep phi in the range [0, 2pi]
py5.run_sketch()