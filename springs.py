"""
springs.py
chapter: the springs between coupled clocks - a ladder graph
"""

import py5
import numpy as np
from hexwalker.interleg.topology import LEG_COLOURS
import clock_maths as cm
import geometry as geo
import drawing as dr
from drawing import settings, setup

OMEGA = 0.168
TEMPO_SPREAD = 0.02
CLOCK_NOISE = 0.0
COIL_RADIUS = 6
rng = np.random.default_rng(0)
TEMPOS = cm.draw_tempos(OMEGA, TEMPO_SPREAD, rng)
CENTRES = geo.clock_centres()
STARTS, ENDS = geo.spring_ends(CENTRES, geo.RADIUS)
PIXELS_PER_TURN = 14
SPRING_LENGTHS = np.linalg.norm(ENDS - STARTS, axis =1)
REST_TURNS = SPRING_LENGTHS / PIXELS_PER_TURN
phis = cm.TRIPOD_START

def draw():
    """in one frame: clocks and springs from the phases which are then integrated"""
    global phis
    py5.background(dr.PAPER)
    tips = geo.clock_hand_tips(phis, CENTRES, geo.RADIUS)
    coils = np.array([geo.coil_points(s, e, n, COIL_RADIUS )
                      for s, e, n in zip(STARTS, ENDS, REST_TURNS)]) #the coil of each start, end and the total number of turns they take
    dr.draw_paths(coils, dr.MUTED)
    dr.draw_circles(CENTRES, geo.RADIUS, dr.MUTED)
    dr.draw_lines(CENTRES, tips, LEG_COLOURS)
    phis = cm.step(phis, TEMPOS, CLOCK_NOISE, rng)

if __name__ == "__main__":
    py5.run_sketch()
