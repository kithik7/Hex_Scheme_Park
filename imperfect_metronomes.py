"""
imperfect_metronomes.py
chapter 3: each clock has its own omega (tempo), they draw different speeds at the start of a run
this is not the addition of noise yet 
contains the draw_tempo function 
"""
import py5
import numpy as np 
from hexwalker.legs.leg import FULL_CYCLE
from hexwalker.interleg.topology import LEG_COLOURS, LEG_LABELS
from drawing import settings, setup, draw_clock, clock_centre, PAPER, draw_six_clocks
from clock_maths import draw_tempos, step, CLOCK_TRIPOD_START

OMEGA = 0.168 
SPREAD = 0.02 #deviation (2% off from the other)
rng = np.random.default_rng(0) #seeded number generator so it is reusable 
TEMPOS = draw_tempos(OMEGA, SPREAD, rng)
phis = CLOCK_TRIPOD_START
#turn into a class soon - this is the __init__ basically 

def draw():
    global phis 
    draw_six_clocks(phis)
    phis = step(phis, TEMPOS)

if __name__ == "__main__":
    py5.run_sketch()