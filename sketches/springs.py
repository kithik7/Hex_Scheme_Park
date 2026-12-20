"""
springs.py
chapter: the springs between coupled clocks - a ladder graph
"""
import py5
import numpy as np
from hexwalker.interleg.topology import LEG_COLOURS
from scheme_park.core import clock_maths as cm
from scheme_park.core import geometry as geo
from scheme_park.render import drawing as dr
from scheme_park.render.drawing import setup
from scheme_park.render import export 

def settings():
    dr.open_window(800, 480)

SKETCH_NAME = "springs"
OMEGA = 0.168
TEMPO_SPREAD = 0.02 #causes clocks to run at slightly different fixed speeds 
CLOCK_NOISE = 0.0 #gives a clock's hand a random shove each tick 
rng = np.random.default_rng(0)
TEMPOS = cm.draw_tempos(OMEGA, TEMPO_SPREAD, rng)
MEASUREMENTS = geo.DrawingMeasurements()
POSITIONS = geo.fixed_positions(MEASUREMENTS)
phis = cm.TRIPOD_START
previous_distances = cm.how_far_from_rest(cm.pair_gaps(phis))
slipping_springs_frames_left = np.zeros(cm.N_PAIRS)

def draw():
    """in one frame: clocks and springs from the phases which are then integrated"""
    global phis, previous_distances, slipping_springs_frames_left
    export.begin_frame(SKETCH_NAME)
    py5.background(dr.PAPER)
    tips = geo.clock_hand_tips(phis, POSITIONS.centres, MEASUREMENTS.clock_radius)
    gaps = cm.pair_gaps(phis)
    distances_from_rest = cm.how_far_from_rest(gaps)
    slips = cm.slipped_springs(previous_distances, distances_from_rest)                                  # new
    slipping_springs_frames_left = geo.count_down_slip_colour(
        slipping_springs_frames_left, slips, MEASUREMENTS.colored_slip_frames)             
    spring_colours = np.where(slipping_springs_frames_left > 0, dr.SLIP, dr.MUTED)                # new
    previous_distances = distances_from_rest 
    loops = geo.spring_loops(distances_from_rest, POSITIONS.rest_loops,
                            MEASUREMENTS.max_loops_change)
    coils = np.array([geo.coil_points(s, e, n, MEASUREMENTS.coil_radius)
                      for s, e, n in zip(POSITIONS.starts, POSITIONS.ends, loops)]) #the coil of each start, end and the total number of turns they take
    dr.draw_paths(coils, spring_colours)
    dr.draw_circles(POSITIONS.centres, MEASUREMENTS.clock_radius, LEG_COLOURS)
    dr.draw_lines(POSITIONS.centres, tips, LEG_COLOURS)
    export.end_frame(SKETCH_NAME)
    phis = cm.step(phis, TEMPOS, CLOCK_NOISE, rng)

def key_pressed():
    export.handle_key(py5.key)

if __name__ == "__main__":
    py5.run_sketch()
