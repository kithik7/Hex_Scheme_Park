import py5
import numpy as np
from hexwalker.interleg.topology import LEG_COLOURS, LEG_LABELS
from scheme_park.core import clock_maths as cm
from scheme_park.core import geometry as geo
from scheme_park.render import drawing as dr
from scheme_park.render.drawing import setup
from scheme_park.render import export 

def settings():
    dr.open_window(800, 480)
    
SKETCH_NAME = "timing_errors"
SETTINGS ={"spread": cm.ClockParameters(tempo_spread=0.03),
           "noise": cm.ClockParameters(clock_noise=0.03)}
MODE_TEXTS = {"spread": "Tempo spread", "noise": "Phase noise"}
rng = np.random.default_rng(SETTINGS["spread"].seed)
TEMPOS = {name: cm.draw_tempos(p.omega, p.tempo_spread, rng) for name, p in SETTINGS.items()}
DIAL = geo.SharedDialMeasurements()
MODES = ["spread", "noise"]
POSITIONS = geo.dial_positions(DIAL)
phis = {name: cm.TRIPOD_START for name in MODES}      # both start from the tripod

def draw():
    """one frame: shared dial and stepped forward one tick"""
    global phis
    export.begin_frame(SKETCH_NAME)
    py5.background(dr.PAPER)
    for i, name in enumerate(MODES):
        tips = geo.clock_hand_tips(phis[name], POSITIONS.hand_centres[i], DIAL.radius)
        dr.draw_circles(POSITIONS.centres[i][None, :], DIAL.radius, [dr.MUTED])
        dr.draw_lines(POSITIONS.hand_centres[i], tips, LEG_COLOURS)
        dr.draw_labels(POSITIONS.mark_points[i], geo.MARK_TEXTS, [dr.MUTED] * len(geo.MARK_TEXTS))
        dr.draw_labels(POSITIONS.title_points[i], [MODE_TEXTS[name]], [dr.INK])
    dr.draw_labels(POSITIONS.legend, LEG_LABELS, LEG_COLOURS)
    export.end_frame(SKETCH_NAME)
    phis = {name: cm.step(phis[name], TEMPOS[name], SETTINGS[name].clock_noise, rng) for name in MODES}
   
def key_pressed():
    """s: saves svg, r records, pressing t switches the kind of timing error"""
    global mode, phis
    export.handle_key(py5.key)

if __name__ == "__main__":
    py5.run_sketch()