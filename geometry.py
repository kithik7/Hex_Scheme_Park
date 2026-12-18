"""
geometry.py 
turns state into shapes as arrays. Functional core, no rendering, y points up in math convention
"""

import numpy as np
from clock_maths import N_LEGS 

RADIUS = 40
X_LEFT, COLUMN_SPACING = 300, 200
Y_FRONT, ROW_SPACING = 410, 150 #front row is most since y points up 

def clock_centres() -> np.ndarray:
    """(6,2): one point with its (x,y) laid out like my walker"""
    legs = np.arange(N_LEGS)
    side = legs // 3 #[0, 0, 0, 1, 1, 1]: left then right 
    row = legs % 3 #[0, 1, 2, 0, 1, 2]: front middle, hind 
    x = X_LEFT + side * COLUMN_SPACING
    y = Y_FRONT - row * ROW_SPACING
    return np.column_stack([x, y])

def clock_hand_tips(phases: np.ndarray, centres: np.ndarray, radius: float) -> np.ndarray:
    """(6, 2) the point where each clock hand ends, phi = 0 points straight up, growing phi turns clockwise"""
    offsets = np.column_stack([np.sin(phases), np.cos(phases)]) #centre + radius(sin phi i, cos phi i)
    return centres + radius * offsets

if __name__ == "__main__":
    from clock_maths import TRIPOD_START
    print(clock_centres())
    print(clock_hand_tips(TRIPOD_START, clock_centres(), RADIUS))

