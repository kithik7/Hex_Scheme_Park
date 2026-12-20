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
TEMPO_SPREAD = 0.02 #causes clocks to run at slightly different fixed speeds 
CLOCK_NOISE = 0.0 #gives a clock's hand a random shove each tick 
rng = np.random.default_rng(0)
TEMPOS = cm.draw_tempos(OMEGA, TEMPO_SPREAD, rng)
MEASUREMENTS = geo.DrawingMeasurements()
POSITIONS = geo.fixed_positions(MEASUREMENTS)
phis = cm.TRIPOD_START
previous_distances = cm.how_far_from_rest(cm.pair_gaps(phis))
slipping_springs_frames_left = np.zeros(cm.N_PAIRS)
save_next_frame = False

def draw():
    """in one frame: clocks and springs from the phases which are then integrated"""
    global phis, previous_distances, slipping_springs_frames_left, save_next_frame
    saving = save_next_frame
    if saving:
        dr.start.svg(f"exports/c05_springs/frame_{py5.frame_count:05d}.svg")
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
    dr.draw_circles(POSITIONS.centres, MEASUREMENTS.clock_radius, dr.MUTED)
    dr.draw_lines(POSITIONS.centres, tips, LEG_COLOURS)
    if saving:
        dr.end_svg()
        save_next_frame = False
    phis = cm.step(phis, TEMPOS, CLOCK_NOISE, rng)

def key_pressed():
    """press s to save the next frame as an svg file"""
    global save_next_frame
    if py5.key == "s":
        save_next_frame = True 

if __name__ == "__main__":
    py5.run_sketch()
