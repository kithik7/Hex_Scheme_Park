"""
geometry.py 
turns state into shapes as arrays. Functional core, no rendering, y points up in math convention
"""

import numpy as np
import clock_maths as cm
from hexwalker.legs.leg import FULL_CYCLE

CLOCK_RADIUS = 40
X_LEFT, COLUMN_SPACING = 300, 200
Y_FRONT, ROW_SPACING = 410, 150 #front row is most since y points up 

def clock_centres() -> np.ndarray:
    """(6,2): one point with its (x,y) laid out like my walker"""
    legs = np.arange(cm.N_LEGS)
    side = legs // 3 #[0, 0, 0, 1, 1, 1]: left then right 
    row = legs % 3 #[0, 1, 2, 0, 1, 2]: front middle, hind 
    x = X_LEFT + side * COLUMN_SPACING
    y = Y_FRONT - row * ROW_SPACING
    return np.column_stack([x, y])

def clock_hand_tips(phases: np.ndarray, centres: np.ndarray, clock_radius: float) -> np.ndarray:
    """(6, 2) the point where each clock hand ends, phi = 0 points straight up, growing phi turns clockwise"""
    offsets = np.column_stack([np.sin(phases), np.cos(phases)]) #centre + radius(sin phi i, cos phi i)
    return centres + clock_radius * offsets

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



if __name__ == "__main__":
    from clock_maths import TRIPOD_START
    print(clock_centres())
    print(clock_hand_tips(TRIPOD_START, clock_centres(), RADIUS))
    #spring ends
    starts, ends = spring_ends(clock_centres(), RADIUS)
    print(starts[0], ends[0])   # L1 to L2: expect [300. 370.] [300. 300.]
    print(starts[4], ends[4])   # L1 to R1: expect [340. 410.] [460. 410.]

