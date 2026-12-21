"""
clock_noise_drift.py
two kinds of timing error in uncoupled clocks
left: angular velocity spread, each clock drifts steadily at its own speed
right: phase noise, each clock jitters 
900 ticks ie 24 laps
"""
import py5
import numpy as np
from hexwalker.interleg.topology import LEG_COLOURS, LEG_LABELS
from hexwalker.legs.leg import FULL_CYCLE
from scheme_park.core import clock_maths as cm
from scheme_park.core import geometry as geo
from scheme_park.render import drawing as dr
from scheme_park.render.drawing import setup
from scheme_park.render import export

def settings():
    dr.open_window(800, 480)

SKETCH_NAME = "clock_noise_drift"
N_TICKS = 900  # length of the run, then both sides start again
TICKS_BETWEEN_POINTS = 4 # the lines use every 4th tick, so drawing stays fast
SPREAD = cm.ClockParameters(tempo_spread=0.03)
NOISE = cm.ClockParameters(clock_noise=0.03)
SPREAD_DRIFT = cm.offsets_from_perfect_clock(SPREAD, N_TICKS)
NOISE_DRIFT = cm.offsets_from_perfect_clock(NOISE, N_TICKS)

# where things sit in the window
LEFT_PLOT = geo.LinePlotMeasurements(x_left=110, x_right=390)
RIGHT_PLOT = geo.LinePlotMeasurements(x_left=490, x_right=770)
LEGEND = geo.stacked_positions(30, 300, 24, cm.N_LEGS)

DRIFT_MARKS = np.array([np.pi, 0, -np.pi])
DRIFT_TEXTS = ("π", "0", "-π")
LAP_MARKS = np.array([0, 10, 20])

def draw_drift_plot(drift: np.ndarray, tick: int, plot: geo.LinePlotMeasurements, title: str) -> None:
    """one plot: six lines from the start of the run up to this tick"""
    ticks = np.arange(0, tick + 1, TICKS_BETWEEN_POINTS)
    paths = [geo.plot_points(ticks, drift[ticks, leg], N_TICKS, plot) for leg in range(cm.N_LEGS)]
    zero_line = geo.plot_points(np.array([0, N_TICKS]), np.zeros(2), N_TICKS, plot)
    drift_labels = geo.plot_points(np.zeros(3), DRIFT_MARKS, N_TICKS, plot) - [20, 0]
    lap_ticks = LAP_MARKS * FULL_CYCLE / SPREAD.omega      # laps turned into ticks
    lap_labels = geo.plot_points(lap_ticks, np.full(3, -np.pi), N_TICKS, plot) - [0, 25]
    centre_x = (plot.x_left + plot.x_right) / 2
    names = np.array([[centre_x, 440], [centre_x, 55], [plot.x_left, 400]])

    axes = geo.plot_points(np.array([0, 0, N_TICKS]), np.array([np.pi, -np.pi, -np.pi]), N_TICKS, plot)
    dr.draw_paths([zero_line, axes], [dr.MUTED, dr.INK])
    dr.draw_paths(paths, LEG_COLOURS)
    dr.draw_labels(drift_labels, DRIFT_TEXTS, [dr.INK] * 3)
    dr.draw_labels(lap_labels, [str(lap) for lap in LAP_MARKS], [dr.INK] * 3)
    dr.draw_labels(names, [title, "Time [laps]", "Drift [rad]"], [dr.INK] * 3)

def draw():
    """one frame: both sides at the same tick"""
    tick = py5.frame_count % N_TICKS
    export.begin_frame(SKETCH_NAME)
    py5.background(dr.PAPER)
    draw_drift_plot(SPREAD_DRIFT, tick, LEFT_PLOT, "Angular frequency spread")
    draw_drift_plot(NOISE_DRIFT, tick, RIGHT_PLOT, "Phase noise")
    dr.draw_labels(LEGEND, LEG_LABELS, LEG_COLOURS)
    export.end_frame(SKETCH_NAME)

def key_pressed():
    """s: save an SVG, r: start or stop recording"""
    export.handle_key(py5.key)

if __name__ == "__main__":
    py5.run_sketch()