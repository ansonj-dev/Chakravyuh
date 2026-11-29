"""Shared layout constants for the Chakravyuh scene (used by the texture, composite and TS generators)."""
import math

PARCELS_X = 5
PARCELS_Z = 5
SIZE = 16 * PARCELS_X            # 80 m
CX, CZ = SIZE / 2.0, SIZE / 2.0  # centre of the vyuha

# Six concentric walls (outer -> inner). Corridors lie between consecutive walls.
WALL_R = [33.0, 28.4, 23.8, 19.2, 14.6, 10.0]
WALL_T = 0.9        # wall thickness (m)
WALL_H = 3.6        # wall height (m)
SEG_LEN = 2.9       # target segment length (m)
YARD_OUT = 38.4     # outer limit of the yard fighting band
CORE_R = WALL_R[-1] - WALL_T / 2 - 0.2

# Gate angle (degrees, from +x towards +z) per wall. Gate 1 faces south (the spawn).
GATE_DEG = [-90, 20, 130, 240, 350, 100]

# Monster groups -> which corridor they fight in.
# group 0 = yard (outside wall 1), group g (1..5) = corridor between wall g and wall g+1
GROUPS = [
    list("ABCDE"),
    list("FGHIJ"),
    list("KLMN"),
    list("OPQR"),
    list("STUV"),
    list("WXY"),
]
BOSS_LETTER = "Z"


def corridor_bounds(group):
    """(rmin, rmax) usable radial range (wall faces) for the group's fighting band."""
    if group == 0:
        return WALL_R[0] + WALL_T / 2 + 0.1, YARD_OUT
    outer = WALL_R[group - 1] - WALL_T / 2
    inner = WALL_R[group] + WALL_T / 2
    return inner, outer


def seg_count(r):
    return int(math.ceil(2 * math.pi * r / SEG_LEN))


def gate_snapped(wall_index):
    """Return (segment_count, gate_segment_index, theta0) with the gate snapped to a segment centre."""
    r = WALL_R[wall_index]
    n = seg_count(r)
    step = 2 * math.pi / n
    g = math.radians(GATE_DEG[wall_index])
    # segments are centred at theta0 + i*step with theta0 chosen so one lands exactly on g
    theta0 = g
    return n, 0, theta0


def pol(r, theta):
    return CX + r * math.cos(theta), CZ + r * math.sin(theta)
