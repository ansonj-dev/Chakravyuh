"""Shared layout constants for the Chakravyuh scene (used by the texture, composite and TS generators).

v3 ("Mantra"): corridors widened as far as the 80 x 80 m parcels allow, taller walls, wider gates.
Radial budget: 40 m to the parcel edge = yard (~4.4 m) + 5 corridors + boss core (8 m).
"""
import math

PARCELS_X = 5
PARCELS_Z = 5
SIZE = 16 * PARCELS_X            # 80 m
CX, CZ = SIZE / 2.0, SIZE / 2.0  # centre of the vyuha

# Six concentric walls (outer -> inner). Corridors lie between consecutive walls.
WALL_T = 0.6        # wall thickness (m)   (was 0.9)
R_OUTER, R_INNER = 34.8, 8.0
WALL_R = [round(R_OUTER - i * (R_OUTER - R_INNER) / 5, 3) for i in range(6)]   # 5.36 m spacing (was 4.6)
WALL_H = [6.8, 5.4, 5.1, 4.9, 4.7, 4.6]   # visible height per wall (outer is the tallest)
LEDGE = 3.2         # invisible anti-glide collider stacked on top of every wall
SEG_LEN = 3.2       # target wall segment length along the arc (m)
GATE_W = 4.6        # gate opening width (m)   (was one ~2.9 m segment)
YARD_OUT = 39.2     # outer limit of the yard fighting band
CORE_R = WALL_R[-1] - WALL_T / 2 - 0.2

# Gate angle (degrees, from +x towards +z) per wall. Gate 1 faces south (the spawn).
GATE_DEG = [-90, 20, 130, 240, 350, 100]

GROUPS = [
    list("ABCDE"),
    list("FGHIJ"),
    list("KLMN"),
    list("OPQR"),
    list("STUV"),
    list("WXY"),
]
BOSS_LETTER = "Z"

# Seal word: the six seals spell OM KAAL (Latin face / Devanagari face)
SEAL_WORD = ["O", "M", "K", "A", "A", "L"]


def corridor_bounds(group):
    """(rmin, rmax) usable radial range (wall faces) for the group's fighting band."""
    if group == 0:
        return WALL_R[0] + WALL_T / 2 + 0.1, YARD_OUT
    outer = WALL_R[group - 1] - WALL_T / 2
    inner = WALL_R[group] + WALL_T / 2
    return inner, outer


def segments(k):
    """Wall k segments: list of (theta_centre, chord) skipping the gate opening."""
    r = WALL_R[k]
    g = math.radians(GATE_DEG[k])
    half = (GATE_W / 2) / r
    avail = 2 * math.pi - 2 * half
    n = int(math.ceil(avail * r / SEG_LEN))
    step = avail / n
    return [(g + half + (i + 0.5) * step, 2 * r * math.sin(step / 2)) for i in range(n)]


def pol(r, theta):
    return CX + r * math.cos(theta), CZ + r * math.sin(theta)
