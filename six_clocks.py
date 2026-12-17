"""
six_clocks.py
chapter 2: drawing six clock faces arranged like my walker. 
a clock is just a phase and its tempo (omega)
"""

import py5
import numpy as np 
from hexwalker.legs.leg import FULL_CYCLE
from hexwalker.interleg.topology import LEG_COLOURS, LEG_LABELS
from drawing import setup, settings, draw_clock, clock_centre, PAPER, draw_six_clocks
from clock_maths import draw_tempos, step, CLOCK_TRIPOD_START

OMEGA = 0.168 #angular velocity, tempo
rng = np.random.default_rng(0)
TEMPOS = draw_tempos(OMEGA, 0.0, rng) #spread 0 = 6 identical metronomes
phis = CLOCK_TRIPOD_START #Phis = phases

def draw():
    global phis
    py5.background(PAPER)
    draw_six_clocks(phis)
    phis = step(phis, TEMPOS)
py5.run_sketch()