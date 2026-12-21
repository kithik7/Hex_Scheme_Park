"""
pull_and_beads.py
K = coupling strength, H - shape of the coupling (pull: changed by a2 and a3)
left: the pull between two clocks, the coupling function H 
right: six clocks as beads on a circle (phase difference polar plot)
"""
import numpy as np
import matplotlib.pyplot as plt
from hexwalker.legs.leg import FULL_CYCLE
from scheme_park.core import clock_maths as cm
from matplotlib.widgets import Slider, Button
from matplotlib.animation import FuncAnimation
from hexwalker.interleg.topology import LEG_COLOURS, LEG_LABELS
from scheme_park.core import geometry as geo

plt.rcParams.update({"font.family": "serif", "font.serif": ["cmr10"], "mathtext.fontset": "cm", "axes.formatter.use_mathtext": True, "font.size": 12})
INK = "#333333"
MUTED = "#888888"

figure = plt.figure(figsize=(11, 7.5))
pull_axes = figure.add_axes([0.08, 0.55, 0.4, 0.38])     # [left, bottom, width, height]
beads_axes = figure.add_axes([0.55, 0.53, 0.4, 0.4])
strip_axes = figure.add_axes([0.08, 0.26, 0.87, 0.17])

# every gap, from 0 to one lap
gaps = np.linspace(0, FULL_CYCLE, 300) # (300,)
laps = gaps / FULL_CYCLE
pull_axes.set_xlim(0, 1)
pull_axes.set_ylim(-2.6, 2.6)  # the tallest curve reaches 2.5
pull_axes.set_xticks([0, 1/3, 1/2, 2/3, 1], ["0", r"$2\pi/3$", r"$\pi$", r"$4\pi/3$", r"$2\pi$"])
pull_axes.set_title("Coupling function")
pull_axes.set_xlabel(r"Phase difference $\Delta\varphi$ [rad]")
pull_axes.set_ylabel(r"$H(\Delta\varphi)$")
pull_axes.axhline(0, color=MUTED, linewidth=0.8)

# the four lines, flat for now
thin_lines = [pull_axes.plot(laps, np.zeros(300), color=MUTED, linewidth=1)[0] for _ in range(3)]
thick_line = pull_axes.plot(laps, np.zeros(300), color=INK, linewidth=3)[0]

# the sliders: [left, bottom, width, height] as a share of the window
a2_slider = Slider(figure.add_axes([0.15, 0.12, 0.3, 0.03]), "a2", 0.0, 1.0, valinit=0.0)
a3_slider = Slider(figure.add_axes([0.15, 0.06, 0.3, 0.03]), "a3", 0.0, 1.0, valinit=0.0)

def redraw_curve(value) -> None:
    """read both sliders and give the four lines their new heights"""
    a2 = a2_slider.val
    a3 = a3_slider.val
    for line, wave in zip(thin_lines, cm.harmonic_parts(gaps, a2, a3)):
        line.set_ydata(wave)
    thick_line.set_ydata(cm.pull_shape(gaps, a2, a3))
    figure.canvas.draw_idle()

a2_slider.on_changed(redraw_curve) # when a2 moves, call redraw_curve
a3_slider.on_changed(redraw_curve)
redraw_curve(None) # draw it once at the start

#phase circle plot with beads on the right 
beads_axes.set_aspect("equal")
beads_axes.set_xlim(-1.4, 1.4)
beads_axes.set_ylim(-1.4, 1.4)
beads_axes.axis("off")
beads_axes.set_title("Phase Circle (N=6)")
beads_axes.add_patch(plt.Circle((0, 0), 1, fill=False, edgecolor=MUTED))
#labels
ANGLE_TEXTS = [r"$0,\ 2\pi$", r"$\pi/2$", r"$\pi$", r"$3\pi/2$"]
label_points = geo.clock_hand_tips(geo.MARK_ANGLES, np.zeros(2), 1.25)   # (4, 2), just outside the circle
for (x, y), text in zip(label_points, ANGLE_TEXTS):
    beads_axes.text(x, y, text, ha="center", va="center")
BEAD_SIZES = [22, 19, 16, 13, 10, 7] #diff bead sizes so superimposed beads are still visible
beads = [beads_axes.plot([], [], "o", color=colour, markersize=size)[0]
         for colour, size in zip(LEG_COLOURS, BEAD_SIZES)]
polygon = beads_axes.fill([0, 0, 0], [0, 0, 0], facecolor="#E6E6E6", edgecolor=INK)[0]
daido_order_line = beads_axes.plot([], [], color=INK, linewidth=3)[0]
order_text = beads_axes.text(0, -1.6, "", ha="center") #under the circle, centred

#coupling H plotted against time, for the last 300 ticks
STRIP_TICKS = 300
strip_axes.set_title("Frequency adjustment via inter-clock coupling")
strip_axes.set_ylim(-0.04, 0.04)
strip_axes.set_xlabel("Time [ticks, 1 tick = 2 ms]")
strip_axes.set_ylabel(r"$\Delta\omega$ [rad per tick]")
pull_history = np.full((STRIP_TICKS, cm.N_LEGS), np.nan)  # (300, 6), empty at first, newest row comes last
strip_lines = [strip_axes.plot([], [], color=LEG_COLOURS[leg])[0] for leg in range(cm.N_LEGS)]
figure.legend(strip_lines, LEG_LABELS, loc="center right", bbox_to_anchor=(0.98, 0.73), frameon=False)

K_slider = Slider(figure.add_axes([0.6, 0.12, 0.28, 0.03]), "K", -0.02, 0.0, valinit=-0.01, valfmt="%.3f", color=MUTED, initcolor="none")
noise_slider = Slider(figure.add_axes([0.6, 0.06, 0.28, 0.03]), "Noise", 0.0, 0.05, valinit=0.005, valfmt="%.3f", color=MUTED, initcolor="none")

# the state: six phases, scattered at the start
rng = np.random.default_rng(0)
phases = rng.uniform(0, FULL_CYCLE, cm.N_LEGS) # (6,)

def next_tick(frame) -> None:
    """one tick: read the sliders, move the six clocks, move the six beads"""
    global phases, pull_history
    parameters = cm.ClockParameters(coupling=K_slider.val, a2=a2_slider.val, a3=a3_slider.val, clock_noise=noise_slider.val)
    pulls = cm.clock_pulls(phases, parameters) # (6,)
    phases = cm.step(phases, parameters.omega + pulls, parameters.clock_noise, rng)
    points = geo.clock_hand_tips(phases, np.zeros(2), 1) # (6, 2)
    for bead, (x, y) in zip(beads, points):
        bead.set_data([x], [y])
    polygon.set_xy(points[np.argsort(phases)]) # join the beads in order round the circle
    pull_history = np.vstack([pull_history[1:], pulls])  # drop the oldest row, add the newest
    order = cm.km_daido_order_parameter(phases, 2)
    direction = cm.daido_mean_field_vector(phases, 2) 
    tip_x = order * np.sin(direction) #angle -> coordinates
    tip_y = order * np.cos(direction)
    daido_order_line.set_data([-tip_x, tip_x], [-tip_y, tip_y])
    order_text.set_text(rf"Kuramoto-Daido order parameter $r_2$ = {order:.2f}")
    ticks = np.arange(frame - STRIP_TICKS + 1, frame + 1)     # the last 300 tick numbers
    for leg, line in enumerate(strip_lines):
        line.set_data(ticks, pull_history[:, leg])
    strip_axes.set_xlim(max(0, frame - STRIP_TICKS), max(STRIP_TICKS, frame))

restart_button = Button(figure.add_axes([0.42, 0.005, 0.16, 0.04]), "New random start")

def new_start(event) -> None:
    """draw six new random phases; the clocks start again from there"""
    global phases, pull_history
    phases = rng.uniform(0, FULL_CYCLE, cm.N_LEGS)
    pull_history[:] = np.nan

restart_button.on_clicked(new_start)

animation = FuncAnimation(figure, next_tick, interval=80, cache_frame_data=False)

if __name__ == "__main__":
    plt.show()