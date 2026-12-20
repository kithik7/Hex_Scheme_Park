"""
imperfect_metronomes.py
chapter 3: each clock has its own omega (tempo), they draw different speeds at the start of a run
"""
import py5
import numpy as np 
from hexwalker.legs.leg import FULL_CYCLE
from hexwalker.interleg.topology import LEG_COLOURS, LEG_LABELS
from scheme_park.core import geometry as geo
from scheme_park.render import drawing as dr
from scheme_park.core import clock_maths as cm
from scheme_park.render.drawing import setup 
from scheme_park.render import export

def settings():
    dr.open_window(800, 480)

SKETCH_NAME = "imperfect_metronomes"
OMEGA = 0.168 
TEMPO_SPREAD = 0.02 #deviation (2% off from the other)
CLOCK_NOISE = 0.0 # the phase is nudged, ie the clock hand is pushed with each tick ie omega + wiener process
rng = np.random.default_rng(0) #seeded number generator so it is reusable 
TEMPOS = cm.draw_tempos(OMEGA, TEMPO_SPREAD, rng)
MEASUREMENTS = geo.DrawingMeasurements()
POSITIONS = geo.fixed_positions(MEASUREMENTS)
phis = cm.TRIPOD_START

#turn into a class soon - this is the __init__ basically 

def draw():
    """One frame: draws six clocks from phases, then steps them""" 
    global phis
    export.begin_frame(SKETCH_NAME)
    py5.background(dr.PAPER)
    tips = geo.clock_hand_tips(phis, POSITIONS.centres, MEASUREMENTS.clock_radius) #geometry
    dr.draw_circles(POSITIONS.centres, MEASUREMENTS.clock_radius, LEG_COLOURS) #render: face
    dr.draw_lines(POSITIONS.centres, tips, LEG_COLOURS) #render hands
    export.end_frame(SKETCH_NAME)
    phis = cm.step(phis, TEMPOS, CLOCK_NOISE, rng) #core: the next state
    if py5.frame_count % 60 == 0:
        print(round((phis[3] - phis[0]) % FULL_CYCLE, 3 ))

def key_pressed():
    export.handle_key(py5.key)

if __name__ == "__main__":
    py5.run_sketch()