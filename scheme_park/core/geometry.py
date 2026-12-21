"""
geometry.py 
turns state into shapes as arrays. Functional core, no rendering, y points up in math convention
"""

import numpy as np
from dataclasses import dataclass
from scheme_park.core import clock_maths as cm
from hexwalker.legs.leg import FULL_CYCLE

@dataclass(frozen=True)
class DrawingMeasurements: 
    """how clocks and springs are drawn, in pixels"""
    clock_radius: float = 40
    x_left: float = 300
    column_spacing: float = 200
    y_front: float = 410
    row_spacing: float = 150
    coil_radius: float = 6
    pixels_per_loop: float = 14
    max_loops_change: float = 0.5
    colored_slip_frames: int = 60 #no. of frames a spring stays coloured after a slip for visualisation

@dataclass(frozen=True)
class DrawingPositions:
    """positions worked out from the drawing measurements, worked out once for a run, circle centres for eg."""
    centres: np.ndarray #(6,2) clock's centree
    starts: np.ndarray # (7,2) where springs start 
    ends: np.ndarray #(7, 2), where springs end 
    rest_loops: np.ndarray # (7,) each spring's rest loops at rest

@dataclass(frozen=True)
class SharedDialMeasurements:
    """one shared clock face for all legs in pixels"""
    centre_xs: tuple = (230, 610) #left dial : tempo spread, right dial: phase noise
    centre_y: float = 240
    radius: float = 130
    label_placement_gap: float = 20 #labels placed away from edge
    legend_x: float = 40
    legend_top: float = 400
    legend_spacing: float = 24
    title_y: float = 440

MARK_ANGLES = np.array([0, np.pi / 2, np.pi, 3 * np.pi / 2])   # module level in geometry.py
MARK_TEXTS = ("0", "π/2", "π", "3π/2")

@dataclass(frozen=True)
class DialPositions:
    """positions for a row of dials, worked out once from the dial measurements"""
    centres: np.ndarray # (n_dials, 2) each dial's centre
    hand_centres: np.ndarray # (n_dials, 6, 2) the dial's centre, once per hand
    mark_points: np.ndarray # (n_dials, 4, 2) where the phase labels are placed
    title_points: np.ndarray  # (n_dials, 1, 2) where each dial's title sits
    legend: np.ndarray  

def dial_positions(m: SharedDialMeasurements) -> DialPositions:
    """measurements -> every fixed position of the dials"""
    centres = np.column_stack([m.centre_xs, np.full(len(m.centre_xs), m.centre_y)])
    hand_centres = np.repeat(centres[:, None, :], cm.N_LEGS, axis=1)
    marks = [clock_hand_tips(MARK_ANGLES, np.tile(c, (len(MARK_ANGLES), 1)), m.radius + m.label_placement_gap)
             for c in centres]
    titles = np.column_stack([centres[:, 0], np.full(len(centres), m.title_y)])[:, None, :]
    legend = stacked_positions(m.legend_x, m.legend_top, m.legend_spacing, cm.N_LEGS)
    return DialPositions(centres, hand_centres, np.array(marks), titles, legend)

@dataclass(frozen=True)
class LinePlotMeasurements:
    """where a line plot sits in the window, in pixels"""
    x_left: float = 470
    x_right: float = 770
    y_middle: float = 240 # height of the zero line
    half_height: float = 130  # pixels from the zero line to max_offset
    max_offset: float = np.pi # rad, the largest offset that fits

def plot_points(ticks: np.ndarray, offsets: np.ndarray, n_ticks: int, m: LinePlotMeasurements) -> np.ndarray:
    """(n,), (n,) -> (n, 2): time runs left to right, offset runs up and down from the zero line"""
    x = m.x_left + (m.x_right - m.x_left) * ticks / n_ticks
    y = m.y_middle + m.half_height * offsets / m.max_offset
    return np.column_stack([x, y])

def stacked_positions(x:float, top: float, spacing: float, n: int) -> np.ndarray:
    """(n, 2): n points in a column going down from top, a legend"""
    return np.column_stack([np.full(n, x), top - spacing * np.arange(n)])

def clock_centres(measurements: DrawingMeasurements) -> np.ndarray:
    """(6,2): one point with its (x,y) laid out like my walker"""
    legs = np.arange(cm.N_LEGS)
    side = legs // 3 #[0, 0, 0, 1, 1, 1]: left then right 
    row = legs % 3 #[0, 1, 2, 0, 1, 2]: front middle, hind 
    x = measurements.x_left + side * measurements.column_spacing
    y = measurements.y_front - row * measurements.row_spacing
    return np.column_stack([x, y])

def clock_hand_tips(phases: np.ndarray, centres: np.ndarray, clock_radius: float) -> np.ndarray:
    """(6, 2) the point where each clock hand ends, phi = 0 points straight up, growing phi turns clockwise"""
    offsets = np.column_stack([np.sin(phases), np.cos(phases)]) #centre + radius(sin phi i, cos phi i)
    return centres + clock_radius * offsets

def wedge_points(centre: np.ndarray, gap: float, radius: float, n_points: int = 60) -> np.ndarray:
    """(2,) -> (n_points + 1, 2): points to depict tempo spread in clocks"""
    angles = np.linspace(0, gap, n_points)  #evenly spaced from the still hand to the drifting one
    rim = clock_hand_tips(angles, centre, radius) 
    return np.vstack([centre, rim])  

def spring_ends(centres: np.ndarray, clock_radius: float) -> tuple[np.ndarray, np.ndarray]:
    """(6, 2) -> (7, 2), (7, 2): where each spring starts and ends, from the edges of a clock face"""
    from_centres = centres[cm.NEIGHBOUR_PAIRS[:, 0]]
    to_centres = centres[cm.NEIGHBOUR_PAIRS[:, 1]]
    arrows = to_centres - from_centres
    lengths = np.linalg.norm(arrows, axis=1, keepdims=True) #keep dims is true len is now (7, 1) instead of (7,) 
    directions = arrows / lengths 
    starts = from_centres + clock_radius * directions
    ends = to_centres - clock_radius * directions
    return starts, ends

def spring_loops(distances_from_rest: np.ndarray, rest_loops: np.ndarray, max_loops_change: float) -> np.ndarray:
    """(7,) -> (7,): each spring's loops; more when its gap is short of half a lap, fewer when past it"""
    return rest_loops * (1 - max_loops_change * distances_from_rest / np.pi)

def coil_points(
        start: np.ndarray, 
        end: np.ndarray, 
        turns: float, 
        coil_radius: float,
        n_points: int = 300
) -> np.ndarray:
    """(2,), (2,) -> (n_points, 2): the points of one coil from start to end"""
    arrow = end - start 
    length = np.linalg.norm(arrow)
    along_direction = arrow / length
    across_direction = np.array([-along_direction[1], along_direction[0]])
    thetas = np.linspace(0, FULL_CYCLE * turns, n_points)
    end_angle = FULL_CYCLE * turns 
    point_progress = thetas / end_angle 
    along_distance = length * point_progress + coil_radius * (np.cos(thetas) - 1) - coil_radius * (np.cos(end_angle) - 1) * point_progress 
    across_distance = coil_radius * np.sin(thetas) - coil_radius * np.sin(end_angle ) * point_progress 
    return start + along_distance[:, None] * along_direction + across_distance[:, None] * across_direction

def fixed_positions(measurements: DrawingMeasurements) -> DrawingPositions:
    """drawing measurements -> returns class drawing positions: clock centres, spring ends and rest loops, computed once"""
    centres = clock_centres(measurements)
    starts, ends = spring_ends(centres, measurements.clock_radius)
    rest_loops = np.linalg.norm(ends - starts, axis=1) / measurements.pixels_per_loop
    return DrawingPositions(centres=centres, starts=starts, ends=ends, rest_loops=rest_loops)

def count_down_slip_colour(frames_left: np.ndarray, slips: np.ndarray, slip_colour_frames: int) -> np.ndarray:
    """(7,) -> (7,): for each spring, frames left in its slip colour; back to slip_colour_frames when it slips, otherwise one fewer"""
    return np.where(slips, slip_colour_frames, np.maximum(frames_left - 1, 0))


if __name__ == "__main__":
    measurements = DrawingMeasurements()
    centres = clock_centres(measurements)
    print(centres)
    print(clock_hand_tips(cm.TRIPOD_START, centres, measurements.clock_radius))
    #spring ends
    starts, ends = spring_ends(centres, measurements.clock_radius)
    print(starts[0], ends[0])   # L1 to L2: expect [300. 370.] [300. 300.]
    print(starts[4], ends[4])   # L1 to R1: expect [340. 410.] [460. 410.]
    positions = fixed_positions(measurements)
    print(positions.rest_loops)
