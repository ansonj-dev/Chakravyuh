#!/usr/bin/env python3
"""
Procedural low-poly 3D models of the 25 Chakravyuh guardian asuras (A-Y), built from the
roster concept art.  Output: assets/Models/asuras/<L>_<Name>.glb  (+ tools/out/asura_manifest.json)

Conventions: metres, origin = centre of the feet on the ground, character faces +Z, +Y up.
Each GLB has only a handful of PBR materials (emissive used for eyes / magic glow).
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from asura_kit import *  # noqa

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'assets', 'Models', 'asuras')
os.makedirs(OUT, exist_ok=True)
os.makedirs(os.path.join(ROOT, 'tools', 'out'), exist_ok=True)


def H(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def mat(name, hexc, metal=0.15, rough=0.7, glow=None, gi=0.0, alpha=1.0):
    return Mat(name, H(hexc), metal, rough, H(glow) if glow else None, gi, alpha)


GOLD = mat('gold', '#d9a62e', 0.85, 0.35, '#ffb020', 0.25)
DARKGOLD = mat('darkgold', '#8a6a22', 0.8, 0.4)
BONE = mat('bone', '#e8e0cc', 0.05, 0.6)
BLACK = mat('black', '#15121a', 0.3, 0.6)
STEEL = mat('steel', '#9aa3ad', 0.8, 0.35)


def eyes(m, c, spread, r, col, s=1.0, intens=5.0):
    e = mat('eye_' + col.lstrip('#'), col, 0, 0.3, col, intens)
    for sx in (-1, 1):
        m.add(ell((c[0] + sx * spread, c[1], c[2]), (r * 1.3, r, r * 0.8)), e)


def arm(m, S, T, side, skin, trim, r0=0.075, r1=0.055, bracer=True, elbow_out=0.09):
    S, T = V(*S), V(*T)
    mid = (S + T) / 2
    elbow = mid + V(side * elbow_out, -0.07, -0.07)
    m.add(chain([S, elbow, T], [r0, (r0 + r1) / 2, r1], 8), skin)
    m.add(ell(T, (0.06, 0.06, 0.06)), skin)
    if bracer:
        w = T + (elbow - T) * 0.25
        m.add(frustum(T + (elbow - T) * 0.1, w, r1 + 0.012, r1 + 0.02, 8), trim)


def human(m, skin, armor, trim, cloth, boots=None, bulk=1.0, belly=0.0, tR=None, tL=None,
          head=True, skirt=True, cape=None, hair=None, spike=False, eyec='#ff3020', legs=True,
          pauld=True, brow=True, neckr=0.075, eye_i=5.0):
    b = bulk
    boots = boots or armor
    A = {}
    if legs:
        for s in (-1, 1):
            hip = V(s * 0.11 * b, 0.95, 0)
            knee = V(s * 0.13 * b, 0.5, 0.03)
            ank = V(s * 0.15 * b, 0.09, 0)
            m.add(frustum(hip, knee, 0.105 * b, 0.075 * b), skin)
            m.add(frustum(knee, ank, 0.085 * b, 0.055 * b), armor)
            m.add(ell(knee + V(0, 0, 0.04), (0.085 * b, 0.075, 0.07)), trim)
            m.add(ell(V(s * 0.15 * b, 0.055, 0.07), (0.075 * b, 0.055, 0.15)), boots)
    if skirt:
        m.add(frustum(V(0, 1.02, 0), V(0, 0.52, 0), 0.19 * b, 0.27 * b, 10), cloth)
        m.add(box(V(0, 0.72, 0.19 * b + 0.02), (0.17, 0.5, 0.035), (-4, 0, 0)), cloth)
        m.add(box(V(0, 0.47, 0.19 * b + 0.03), (0.17, 0.03, 0.045), (-4, 0, 0)), trim)
    # torso
    m.add(frustum(V(0, 0.98, 0), V(0, 1.32, 0), (0.16 + belly * 0.5) * b, 0.2 * b, 10), skin)
    if belly > 0:
        m.add(ell(V(0, 1.17, 0.07), (0.2 * b + belly, 0.2 + belly * 0.3, 0.17 + belly), sub=2), skin)
    m.add(ell(V(0, 1.4, 0), (0.27 * b, 0.2, 0.17 * b), sub=2), armor)
    m.add(ell(V(0, 1.44, 0.15 * b), (0.1 * b, 0.07, 0.035), sub=1), trim)
    m.add(frustum(V(0, 0.99, 0), V(0, 1.07, 0), 0.2 * b + belly * 0.5, 0.21 * b + belly * 0.5, 10), trim)
    m.add(ell(V(0, 1.03, 0.19 * b + belly * 0.8), (0.05, 0.05, 0.03)), trim)
    # neck
    m.add(frustum(V(0, 1.58, 0), V(0, 1.73, 0.01), neckr, neckr * 0.9), skin)
    # shoulders / arms
    for s in (-1, 1):
        S = V(s * 0.3 * b, 1.55, 0)
        if pauld:
            m.add(ell(S + V(s * 0.02, 0.03, 0), (0.13 * b, 0.09, 0.12), (0, 0, s * -15)), armor)
            m.add(ell(S + V(s * 0.04, 0.09, 0), (0.1 * b, 0.025, 0.1), (0, 0, s * -15)), trim)
            if spike:
                m.add(cone(S + V(s * 0.06, 0.1, 0), S + V(s * 0.12, 0.34, 0), 0.04), trim)
        T = tR if s == 1 and tR is not None else tL if s == -1 and tL is not None else None
        if T is None:
            T = S + V(s * 0.33, -0.55, 0.12)
        arm(m, S, T, s, skin, trim, 0.075 * b, 0.055 * b)
        A['hR' if s == 1 else 'hL'] = V(*T)
    if head:
        hc = V(0, 1.84, 0.015)
        m.add(ell(hc, (0.15, 0.175, 0.165), sub=2), skin)
        m.add(ell(hc + V(0, -0.1, 0.03), (0.115, 0.09, 0.115)), skin)
        eyes(m, hc + V(0, 0.02, 0.135), 0.065, 0.024, eyec, intens=eye_i)
        if brow:
            m.add(box(hc + V(0, 0.07, 0.15), (0.26, 0.03, 0.04), (-10, 0, 0)), skin)
        A['head'] = hc
    if cape:
        m.add(box(V(0, 1.05, -0.2 * b - 0.02), (0.62 * b, 1.15, 0.03), (-6, 0, 0)), cape)
        m.add(frustum(V(-0.28 * b, 1.58, -0.12), V(0.28 * b, 1.58, -0.12), 0.07, 0.07), cape)
        m.add(box(V(0, 0.45, -0.3 * b), (0.82 * b, 0.35, 0.03), (-14, 0, 0)), cape)
    if hair:
        seed = int(sum(hair.rgb) * 100)
        spikes(m, hair, V(0, 1.86, -0.03), 0.16, 28, 0.34, seed=seed, hemi=(0, 0.3, -1), base=0.045, up_bias=0.2)
    return A


def crown(m, c, r=0.17, n=7, h=0.2, mat_=GOLD, jewel=None):
    c = V(*c)
    m.add(frustum(c, c + V(0, 0.06, 0), r, r * 1.05, 12), mat_)
    for i in range(n):
        a = 2 * math.pi * i / n
        p = c + V(math.cos(a) * r, 0.05, math.sin(a) * r)
        m.add(cone(p, p + V(0, h * (1.0 if i % 2 == 0 else 0.7), 0), 0.03), mat_)
    if jewel:
        m.add(ell(c + V(0, 0.04, r + 0.01), 0.03), jewel)


# ---- weapons -----------------------------------------------------------------------------------
def mace(m, hand, ballr, shaft, head_mat, up=(0, 1, 0), glow=None, length=0.9, spikes_n=14):
    h = V(*hand)
    u = norm(V(*up))
    top = h + u * length
    m.add(frustum(h - u * 0.2, top, 0.03, 0.025), shaft)
    bc = top + u * ballr * 0.8
    m.add(ell(bc, ballr, sub=2), head_mat)
    spikes(m, head_mat, bc, ballr, spikes_n, ballr * 0.55, seed=3, base=ballr * 0.18)
    if glow:
        m.add(ell(bc, ballr * 0.55, sub=1), glow)
    return bc


def blade(m, hand, side, blade_mat, glow_mat=None, length=0.95, curve=0.35, up=(0, 1, 0), fwd=(0, 0, 1)):
    h = V(*hand)
    u, f = norm(V(*up)), norm(V(*fwd))
    m.add(frustum(h - u * 0.12, h + u * 0.1, 0.022, 0.022), BLACK)
    m.add(box(h + u * 0.1, (0.15, 0.025, 0.05)), GOLD)
    pts = bezier(h + u * 0.1, h + u * (length * 0.6) + f * curve * 0.2, h + u * length + f * curve, 8)
    for i in range(len(pts) - 1):
        w = 0.05 * (1 - i / 9)
        m.add(frustum(pts[i], pts[i + 1], w, w * 0.8, 4), glow_mat or blade_mat)


def trident(m, hand, top_mat, shaft, glow=None, length=1.5, up=(0, 1, 0)):
    h = V(*hand)
    u = norm(V(*up))
    t = h + u * length
    m.add(frustum(h - u * 0.35, t, 0.025, 0.022), shaft)
    x, y, z = basis(u)
    for k, off in enumerate((-0.12, 0, 0.12)):
        p = t + x * off
        L = 0.4 if k == 1 else 0.3
        m.add(frustum(p, p + u * L, 0.016, 0.014, 5), glow or top_mat)
        m.add(cone(p + u * L, p + u * (L + 0.1), 0.026, 5), glow or top_mat)
    m.add(frustum(t - x * 0.12, t + x * 0.12, 0.018, 0.018, 5), top_mat)
    m.add(frustum(t + x * 0.11 - u * 0.0, t + x * 0.12 + u * 0.12, 0.018, 0.016, 5), top_mat)


def bow(m, c, bow_mat, string_mat, arrow_glow=None, size=0.9):
    c = V(*c)
    pts = bezier3(c + V(0, -size, 0.0), c + V(0, -size * 0.5, 0.45), c + V(0, size * 0.5, 0.45), c + V(0, size, 0.0), 10)
    m.add(chain(pts, [0.02] * 10, 5), bow_mat)
    m.add(frustum(c + V(0, -size, 0), c + V(0, size, 0), 0.006, 0.006, 3), string_mat)
    if arrow_glow:
        m.add(frustum(c + V(0, 0, -0.1), c + V(0, 0, 0.8), 0.012, 0.012, 5), STEEL)
        m.add(cone(c + V(0, 0, 0.8), c + V(0, 0, 0.98), 0.04, 5), arrow_glow)


def waves(m, mat_, foam, R=0.9, n=9, seed=1):
    rng = np.random.default_rng(seed)
    m.add(torus(V(0, 0.12, 0), R, 0.13, (0, 1, 0), 20, 6, 0.8), mat_)
    m.add(torus(V(0, 0.22, 0), R * 0.7, 0.1, (0, 1, 0), 18, 6, 0.8), foam)
    for i in range(n):
        a = 2 * math.pi * i / n + rng.uniform(-0.2, 0.2)
        r = R * rng.uniform(0.85, 1.1)
        p = V(math.cos(a) * r, 0.12, math.sin(a) * r)
        m.add(cone(p, p + V(math.cos(a) * 0.12, rng.uniform(0.35, 0.6), math.sin(a) * 0.12), 0.1, 6), foam)


def coil(m, skin, belly, r0, r1, turns, height, rad, seg=34, spines=None):
    """spiral serpent body from ground (r0 thick) up to height (r1 thin), returns top position."""
    pts, rs = [], []
    for i in range(seg):
        t = i / (seg - 1)
        a = turns * 2 * math.pi * t
        rr = rad * (1 - t) ** 0.9
        y = r0 + height * t ** 1.1
        pts.append(V(math.cos(a) * rr, y, math.sin(a) * rr))
        rs.append(r0 + (r1 - r0) * t)
    ms = chain(pts, rs, 8)
    m.add(ms, skin)
    if spines:
        for i in range(2, seg, 3):
            p = pts[i]
            d = norm(V(p[0], 0.4, p[2]))
            m.add(cone(p + d * rs[i] * 0.7, p + d * (rs[i] + 0.12), 0.03, 5), spines)
    return pts


# =================================================================================================
BUILDERS = {}


def asura(letter, name, scale=1.0, title=''):
    def deco(fn):
        BUILDERS[letter] = (name, scale, fn, title)
        return fn
    return deco


@asura('A', 'Aghasura', 1.15, 'The Serpent Demon')
def build_A(m):
    GR = mat('serp', '#2d6a35', 0.3, 0.5, '#33ff55', 0.08)
    GL = mat('serp_belly', '#c8b24a', 0.2, 0.6)
    ARM = mat('arm_dgreen', '#1f3b27', 0.6, 0.45)
    GG = mat('glow_green', '#44ff55', 0, 0.3, '#44ff55', 4.0)
    CL = mat('cloak', '#143020', 0.1, 0.8)
    pts = coil(m, GR, GL, 0.2, 0.16, 1.5, 0.7, 0.62, 30, spines=DARKGOLD)
    # head of coil at tail end
    m.add(ell(pts[0] + V(0, 0.05, 0), (0.2, 0.15, 0.25)), GR)
    # humanoid upper body rising from coil
    off = V(0, 0.05, 0)
    sub = Model()
    A = human(sub, GR, ARM, GOLD, CL, tR=V(0.46, 1.05, 0.4), tL=V(-0.42, 1.0, 0.25), legs=False, skirt=False, eyec='#7dff3a', spike=True)
    for k, ms in sub.parts.items():
        for mm in ms:
            mm.apply_translation(off - V(0, 0.1, 0))
            m.add(mm, sub.mats[k])
    a = A['hR'] + off - V(0, 0.1, 0)
    mace(m, a, 0.14, DARKGOLD, ARM, glow=GG, length=0.55, spikes_n=10)
    top = V(0, 2.1 + 0.3, 0)
    # hood + two cobra heads behind
    m.add(ell(V(0, 1.95, -0.06), (0.24, 0.22, 0.24)), CL)
    for s in (-1, 1):
        pts2 = bezier3(V(s * 0.3, 1.65, -0.1), V(s * 0.65, 1.9, -0.2), V(s * 0.65, 2.45, -0.1), V(s * 0.4, 2.4, 0.18), 8)
        m.add(chain(pts2, [0.08, 0.07, 0.06, 0.05, 0.045, 0.045, 0.06, 0.07], 8), GR)
        m.add(ell(pts2[-1] + V(0, 0.0, 0.06), (0.1, 0.07, 0.13)), GR)
        m.add(ell(pts2[-1] + V(s * 0.0, 0.02, 0.15), (0.03, 0.03, 0.02)), GG)


@asura('B', 'Bakasura', 1.1, 'The Crane Demon')
def build_B(m):
    W = mat('feather', '#eceae6', 0.05, 0.8)
    WS = mat('feather_shade', '#bdb8b0', 0.05, 0.8)
    RED = mat('beak', '#c32a2a', 0.2, 0.5)
    TAN = mat('talon', '#6a5a40', 0.3, 0.6)
    CL = mat('rags', '#8b7a5c', 0.0, 0.9)
    for s in (-1, 1):
        # legs (digitigrade)
        hip = V(s * 0.11, 0.95, 0)
        kn = V(s * 0.12, 0.62, -0.12)
        ank = V(s * 0.13, 0.12, 0.05)
        m.add(chain([hip, kn, ank], [0.08, 0.05, 0.04], 7), W)
        m.add(ell(kn, 0.07), GOLD)
        m.add(ell(V(s * 0.13, 0.04, 0.12), (0.06, 0.04, 0.13)), TAN)
        for k in (-0.05, 0, 0.05):
            m.add(cone(V(s * 0.13 + k, 0.04, 0.2), V(s * 0.13 + k * 1.5, 0.02, 0.36), 0.025, 5), BLACK)
        m.add(cone(V(s * 0.13, 0.05, 0.0), V(s * 0.13, 0.03, -0.15), 0.025, 5), BLACK)
    m.add(ell(V(0, 1.1, 0), (0.24, 0.24, 0.2), sub=2), W)
    m.add(frustum(V(0, 0.98, 0), V(0, 1.1, 0), 0.22, 0.24), GOLD)
    m.add(ell(V(0, 1.38, 0.01), (0.27, 0.22, 0.2), sub=2), WS)
    m.add(ell(V(0, 1.4, 0.15), (0.16, 0.14, 0.08)), GOLD)
    # rags skirt
    for i in range(7):
        a = 2 * math.pi * i / 7
        p = V(math.cos(a) * 0.2, 1.0, math.sin(a) * 0.2)
        m.add(cone(p, p + V(math.cos(a) * 0.04, -0.4, math.sin(a) * 0.04), 0.07, 5), CL)
    # long neck + head
    nk = bezier3(V(0, 1.5, 0.05), V(0, 1.8, -0.12), V(0, 2.0, 0.18), V(0, 2.2, 0.1), 7)
    m.add(chain(nk, [0.09, 0.075, 0.065, 0.06, 0.06, 0.06, 0.06], 8), W)
    hc = V(0, 2.28, 0.14)
    m.add(ell(hc, (0.1, 0.1, 0.13), sub=2), W)
    m.add(cone(hc + V(0, -0.01, 0.1), hc + V(0, -0.07, 0.62), 0.045, 6), RED)
    m.add(cone(hc + V(0, -0.045, 0.1), hc + V(0, -0.09, 0.5), 0.03, 6), RED)
    eyes(m, hc + V(0, 0.03, 0.07), 0.075, 0.02, '#ffd23a', intens=3)
    for i in range(5):
        m.add(cone(hc + V(0, 0.08, -0.06), hc + V(0, 0.2 + i * 0.015, -0.15 - i * 0.05), 0.02, 5), W)
    # wings spread
    for s in (-1, 1):
        sh = V(s * 0.28, 1.52, -0.08)
        tip = V(s * 1.55, 1.9, -0.25)
        m.add(chain([sh, V(s * 0.55, 1.85, -0.12), V(s * 0.95, 1.95, -0.2), tip], [0.06, 0.06, 0.05, 0.03], 6), WS)
        for i in range(8):
            t = i / 7
            base = V(s * (0.4 + 1.1 * t), 1.85 + 0.1 * t, -0.12 - 0.1 * t)
            L = 0.75 - 0.3 * abs(t - 0.4)
            ang = 25 + 40 * t
            d = V(s * 0.25, -math.cos(math.radians(ang)) * 0.9, -0.35 - 0.2 * t)
            m.add(cone(base, base + norm(d) * L, 0.065, 5), W if i % 2 else WS)
    # arms folded: talon hands at chest
    for s in (-1, 1):
        m.add(chain([V(s * 0.26, 1.5, 0.05), V(s * 0.36, 1.25, 0.12), V(s * 0.28, 1.05, 0.28)], [0.05, 0.045, 0.04], 6), W)
        m.add(cone(V(s * 0.28, 1.05, 0.28), V(s * 0.28, 0.95, 0.42), 0.04, 5), BLACK)
    # tail feathers
    for i in range(5):
        m.add(cone(V(0, 0.95, -0.15), V((i - 2) * 0.18, 0.75 + 0.05 * abs(i - 2), -0.7), 0.07, 5), W)


@asura('C', 'Chanda', 1.0, 'The Fierce')
def build_C(m):
    SK = mat('skin_red', '#8a1a1a', 0.1, 0.6)
    AR = mat('armor_dred', '#3a0d12', 0.65, 0.4)
    CL = mat('cloth_red', '#7a1018', 0.0, 0.85)
    HAIR = mat('hair_black', '#0d0a0d', 0, 0.9)
    GL = mat('glow_red', '#ff2a1a', 0, 0.3, '#ff2a1a', 4)
    A = human(m, SK, AR, GOLD, CL, tR=V(0.5, 1.15, 0.3), tL=V(-0.5, 1.15, 0.3), hair=HAIR, eyec='#ff3b20', spike=True)
    hc = A['head']
    for s in (-1, 1):
        h = A['hR' if s == 1 else 'hL']
        blade(m, h, s, STEEL, GL, length=1.05, curve=0.55 * s * 0 + 0.5, up=(s * 0.25, 1, 0.1), fwd=(0, 0, 1))
    for s in (-1, 1):
        m.add(cone(hc + V(s * 0.12, 0.12, 0.05), hc + V(s * 0.2, 0.35, 0.0), 0.035), BONE)


@asura('D', 'Dhenukasura', 1.15, 'The Donkey Demon')
def build_D(m):
    FUR = mat('fur_brown', '#6a5440', 0.0, 0.95)
    FURD = mat('fur_dark', '#463828', 0.0, 0.95)
    AR = mat('armor_brown', '#4f4638', 0.6, 0.5)
    CL = mat('cloth_brown', '#5a3a28', 0.0, 0.9)
    A = human(m, FUR, AR, GOLD, CL, bulk=1.15, head=False, tR=V(0.42, 0.9, 0.3), tL=V(-0.5, 0.55, 0.3), spike=True)
    # donkey head
    hc = V(0, 1.86, 0.06)
    m.add(ell(hc, (0.14, 0.17, 0.2), (-10, 0, 0), sub=2), FUR)
    m.add(ell(hc + V(0, -0.1, 0.22), (0.1, 0.1, 0.18), (-12, 0, 0), sub=2), FURD)
    m.add(ell(hc + V(0, -0.12, 0.38), (0.085, 0.07, 0.06)), mat('muzzle', '#b9a58b', 0, 0.9))
    for s in (-1, 1):
        m.add(ell(hc + V(s * 0.11, 0.3, -0.03), (0.045, 0.2, 0.07), (0, 0, s * -18), sub=1), FURD)
        m.add(ell(hc + V(s * 0.095, 0.04, 0.12), (0.03, 0.025, 0.02)), mat('eye_ylw', '#ffcc33', 0, 0.3, '#ffcc33', 3))
    # mane
    for i in range(6):
        m.add(cone(hc + V(0, 0.17 - i * 0.045, -0.12 - i * 0.02), hc + V(0, 0.28 - i * 0.07, -0.26 - i * 0.04), 0.045, 5), FURD)
    mace(m, V(-0.55, 0.45, 0.45), 0.2, DARKGOLD, STEEL, up=(0, 1, 0.0), length=0.3, spikes_n=16)
    m.add(ell(V(-0.55, 0.22, 0.5), (0.2, 0.2, 0.2), sub=2), STEEL)


@asura('E', 'Ekaaksha', 1.0, 'The One-Eyed')
def build_E(m):
    SK = mat('skin_purple', '#6a3f9a', 0.1, 0.55)
    AR = mat('armor_plum', '#33204f', 0.55, 0.45)
    CL = mat('robe_purple', '#4a2a78', 0.0, 0.8)
    ORB = mat('orb_purple', '#c06bff', 0, 0.3, '#c06bff', 4)
    EYE = mat('eye_big', '#ffdf70', 0, 0.2, '#ffdf70', 4)
    A = human(m, SK, AR, GOLD, CL, tR=V(0.45, 1.2, 0.35), tL=V(-0.5, 1.15, 0.3), eyec='#222222', eye_i=0, cape=CL, spike=False)
    hc = A['head']
    m.add(ell(hc + V(0, 0.04, 0.15), (0.075, 0.06, 0.03)), BONE)
    m.add(ell(hc + V(0, 0.04, 0.165), (0.045, 0.045, 0.02)), EYE)
    m.add(ell(hc + V(0, 0.04, 0.178), (0.016, 0.03, 0.01)), BLACK)
    crown(m, hc + V(0, 0.13, 0), 0.15, 5, 0.17, GOLD, ORB)
    m.add(ell(A['hL'] + V(0, 0.12, 0.05), 0.11, sub=2), ORB)
    m.add(ell(A['hL'] + V(0, 0.12, 0.05), 0.15, sub=1), mat('orb_halo', '#c06bff', 0, 0.3, '#c06bff', 1.5, 0.35))


@asura('F', 'Phenasura', 1.1, 'The Foam Demon')
def build_F(m):
    WB = mat('water_blue', '#3f86c9', 0.2, 0.25, '#2a74c0', 0.5)
    FO = mat('foam', '#eef6ff', 0.0, 0.6, '#cfe6ff', 0.35)
    DEEP = mat('water_deep', '#1c4f8a', 0.3, 0.3)
    waves(m, WB, FO, 0.95, 10)
    A = human(m, WB, DEEP, mat('foam_trim', '#cfe8ff', 0.2, 0.4, '#cfe8ff', 0.3), DEEP, tR=V(0.55, 1.0, 0.2), tL=V(-0.55, 1.0, 0.2),
              legs=False, skirt=False, eyec='#ffffff', bulk=1.05, hair=None, brow=False)
    m.add(frustum(V(0, 0.2, 0), V(0, 1.1, 0), 0.4, 0.24, 10), WB)
    hc = A['head']
    spikes(m, FO, hc + V(0, 0.05, -0.04), 0.17, 22, 0.28, seed=5, hemi=(0, 0.5, -0.5), base=0.07)
    for s in (-1, 1):
        for k in range(3):
            m.add(ell(V(s * (0.34 + k * 0.05), 1.62 + k * 0.08, 0.0), 0.1 - k * 0.015), FO)
    for k in range(5):
        a = k * 1.3
        m.add(ell(V(math.cos(a) * 0.55, 1.2 + k * 0.1, math.sin(a) * 0.55), 0.06), FO)


@asura('G', 'Gajasura', 1.3, 'The Elephant Demon')
def build_G(m):
    SK = mat('skin_gray', '#5a5560', 0.1, 0.8)
    AR = mat('armor_gray', '#3d3a45', 0.6, 0.5)
    CL = mat('cloth_crim', '#8b2430', 0.0, 0.85)
    TUSK = mat('tusk', '#f2ecd8', 0.05, 0.5)
    CH = mat('chain', '#8b7a3a', 0.8, 0.4)
    A = human(m, SK, AR, GOLD, CL, bulk=1.3, belly=0.06, head=False, tR=V(0.62, 0.8, 0.2), tL=V(-0.62, 0.8, 0.2), spike=True)
    hc = V(0, 1.88, 0.06)
    m.add(ell(hc, (0.22, 0.25, 0.22), sub=2), SK)
    for s in (-1, 1):
        m.add(ell(hc + V(s * 0.3, 0.0, -0.02), (0.05, 0.27, 0.22), (0, s * 10, 0), sub=2), mat('ear', '#6e6672', 0, 0.85))
        m.add(ell(hc + V(s * 0.09, 0.07, 0.19), 0.026), mat('eye_red', '#ff4020', 0, 0.3, '#ff4020', 4))
    tr = bezier3(hc + V(0, -0.05, 0.2), hc + V(0, -0.2, 0.34), hc + V(0, -0.55, 0.3), hc + V(0, -0.72, 0.4), 8)
    m.add(chain(tr, [0.1, 0.085, 0.07, 0.055, 0.045, 0.04, 0.04, 0.04], 8), SK)
    for s in (-1, 1):
        tk = bezier3(hc + V(s * 0.1, -0.1, 0.2), hc + V(s * 0.2, -0.3, 0.4), hc + V(s * 0.25, -0.35, 0.6), hc + V(s * 0.2, -0.15, 0.78), 7)
        m.add(chain(tk, [0.045, 0.04, 0.035, 0.03, 0.022, 0.015, 0.008], 7), TUSK)
        m.add(frustum(hc + V(s * 0.1, 0.18, 0.15), hc + V(s * 0.05, 0.3, 0.2), 0.05, 0.05), GOLD)
    m.add(box(hc + V(0, 0.22, 0.1), (0.2, 0.05, 0.1)), GOLD)
    for i in range(8):
        a = i / 8 * math.pi
        m.add(ell(V(math.cos(a) * 0.36 - 0.0, 1.0 + 0.5 * math.sin(a) - 0.2, 0.22), 0.04), CH)
    m.add(torus(V(0, 1.5, 0.12), 0.3, 0.025, (0.2, 0.9, 0.35), 18, 5), CH)


@asura('H', 'Hiranyakashipu', 1.15, 'The Golden King')
def build_H(m):
    SK = mat('skin_golden', '#d6a23a', 0.4, 0.4, '#ffb020', 0.15)
    AR = mat('armor_gold', '#b8862a', 0.8, 0.35, '#ff9a10', 0.12)
    CL = mat('robe_gold', '#e0b040', 0.3, 0.6, '#ffb020', 0.2)
    MANE = mat('mane', '#f2b523', 0.4, 0.5, '#ffb020', 0.5)
    A = human(m, SK, AR, GOLD, CL, tR=V(0.78, 1.25, 0.25), tL=V(-0.78, 1.25, 0.25), cape=CL, eyec='#ffffff', spike=True, eye_i=3)
    # long open robe
    m.add(frustum(V(0, 1.4, 0.0), V(0, 0.05, 0), 0.26, 0.55, 14), CL)
    m.add(box(V(0, 0.8, 0.3), (0.2, 1.2, 0.03)), mat('sash', '#a8222a', 0, 0.8))
    hc = A['head']
    spikes(m, MANE, hc, 0.16, 46, 0.34, seed=8, hemi=(0, 0.2, -0.6), base=0.05, up_bias=0.5)
    spikes(m, MANE, hc, 0.16, 12, 0.2, seed=2, hemi=(0, 1, 0), base=0.045)
    crown(m, hc + V(0, 0.15, 0), 0.15, 7, 0.18, GOLD)


@asura('I', 'Indrajit', 1.0, 'The Archer Prince')
def build_I(m):
    SK = mat('skin_blue', '#4a63c9', 0.1, 0.55)
    AR = mat('armor_nblue', '#2a2f7a', 0.6, 0.4)
    CL = mat('cloth_blue', '#3a4fae', 0.0, 0.8)
    GL = mat('glow_cyan', '#55e6ff', 0, 0.3, '#55e6ff', 4)
    HAIR = mat('hair_dark', '#14102a', 0, 0.9)
    A = human(m, SK, AR, GOLD, CL, tR=V(0.3, 1.45, 0.55), tL=V(-0.35, 1.5, 0.85), hair=HAIR, cape=CL, eyec='#aef2ff', spike=False)
    hc = A['head']
    crown(m, hc + V(0, 0.14, 0), 0.14, 5, 0.2, GOLD, GL)
    bow(m, V(-0.35, 1.5, 0.9), mat('bow_wood', '#5a3a22', 0.1, 0.6), mat('bowstring', '#e8e0d0', 0, 0.5), GL, 0.95)
    m.add(ell(V(-0.35, 1.5, 0.92), (0.07, 0.07, 0.07)), GL)
    m.add(torus(V(0.35, 1.45, 0.5), 0.1, 0.012, (1, 0, 0), 14, 4), GL)


@asura('J', 'Jalandhara', 1.15, 'Lord of the Seas')
def build_J(m):
    SK = mat('skin_teal', '#2f8f95', 0.2, 0.45, '#20a5b0', 0.2)
    AR = mat('armor_seagreen', '#1d5a63', 0.5, 0.45)
    CL = mat('cloth_teal', '#2a7f80', 0.0, 0.8)
    CORAL = mat('coral', '#58d8d0', 0.1, 0.5, '#58d8d0', 0.4)
    FO = mat('foam_t', '#cdfaf6', 0, 0.6, '#cdfaf6', 0.3)
    waves(m, CL, FO, 1.0, 9, seed=4)
    A = human(m, SK, AR, GOLD, CL, tR=V(0.55, 1.2, 0.35), tL=V(-0.5, 1.1, 0.3), legs=True, skirt=True, eyec='#e8ffff', spike=True, boots=AR)
    hc = A['head']
    for i in range(9):
        a = math.pi * (0.1 + 0.8 * i / 8)
        p = hc + V(math.cos(a) * 0.15, 0.12 + 0.03 * math.sin(a), 0.0)
        m.add(cone(p, p + V(math.cos(a) * 0.12, 0.2 + 0.18 * math.sin(a), -0.03), 0.04, 5), CORAL)
    trident(m, A['hR'] + V(0, 0, 0.02), GOLD, DARKGOLD, CORAL, 1.55)


@asura('K', 'Kumbhakarna', 1.55, 'The Sleeping Giant')
def build_K(m):
    SK = mat('stone_skin', '#5d5766', 0.1, 0.85)
    AR = mat('armor_slate', '#3a3744', 0.6, 0.5)
    CL = mat('loin_plum', '#7a2848', 0.0, 0.9)
    HAIR = mat('hair_darkbrown', '#201a1c', 0, 0.9)
    A = human(m, SK, AR, GOLD, CL, bulk=1.45, belly=0.14, tR=V(0.72, 0.7, 0.3), tL=V(-0.75, 0.55, 0.35), hair=HAIR, eyec='#ffb060', spike=True, brow=True)
    hc = A['head']
    m.add(ell(hc + V(0, -0.14, 0.08), (0.11, 0.1, 0.06)), HAIR)  # beard
    for s in (-1, 1):
        m.add(torus(hc + V(s * 0.14, -0.03, 0), 0.035, 0.012, (1, 0, 0), 10, 4), GOLD)
    # round drum-mace/shield at left
    SH = mat('drum_gold', '#b98a30', 0.85, 0.35)
    m.add(frustum(V(-0.75, 0.3, 0.45), V(-0.75, 0.3, 0.7), 0.4, 0.4, 16), SH)
    m.add(frustum(V(-0.75, 0.3, 0.7), V(-0.75, 0.3, 0.74), 0.32, 0.3, 16), DARKGOLD)
    m.add(torus(V(-0.75, 0.3, 0.72), 0.36, 0.03, (0, 0, 1), 18, 5), GOLD)
    m.add(ell(V(-0.75, 0.3, 0.76), 0.08), GOLD)
    m.add(box(V(-0.75, 0.3, 0.7), (0.7, 0.04, 0.04)), GOLD)
    m.add(box(V(-0.75, 0.3, 0.7), (0.04, 0.7, 0.04)), GOLD)


@asura('L', 'Lavanasura', 1.05, 'The Violet Sorcerer')
def build_L(m):
    SK = mat('skin_violet', '#7b4fb0', 0.1, 0.5)
    AR = mat('armor_violet', '#38235c', 0.55, 0.4)
    CL = mat('cape_violet', '#52308a', 0.0, 0.8, '#8a40ff', 0.1)
    GL = mat('glow_violet', '#c78bff', 0, 0.3, '#c78bff', 4)
    A = human(m, SK, AR, GOLD, CL, tR=V(0.45, 1.25, 0.4), tL=V(-0.5, 1.0, 0.25), cape=CL, eyec='#e8c0ff', spike=True)
    hc = A['head']
    crown(m, hc + V(0, 0.13, 0), 0.15, 5, 0.22, GOLD, GL)
    trident(m, A['hR'] + V(0, 0, 0.03), GOLD, mat('shaft_violet', '#2c1a46', 0.6, 0.4), GL, 1.5)
    for k in range(4):
        m.add(ell(V(-0.6 - k * 0.05, 0.5 + k * 0.22, -0.1 - k * 0.06), 0.045), GL)


@asura('M', 'Mahishasura', 1.3, 'The Buffalo Demon')
def build_M(m):
    SK = mat('skin_blackred', '#241418', 0.1, 0.6, '#ff2a14', 0.12)
    AR = mat('armor_obsidian', '#1b1519', 0.7, 0.4)
    CL = mat('cloth_blood', '#7a1a1c', 0.0, 0.85)
    VEIN = mat('vein_red', '#ff2a14', 0, 0.3, '#ff2a14', 3.5)
    A = human(m, SK, AR, DARKGOLD, CL, bulk=1.3, head=False, tR=V(0.55, 1.2, 0.5), tL=V(-0.55, 0.9, 0.2), spike=True)
    hc = V(0, 1.86, 0.06)
    m.add(ell(hc, (0.18, 0.2, 0.22), sub=2), SK)
    m.add(ell(hc + V(0, -0.1, 0.2), (0.13, 0.11, 0.17), sub=2), SK)
    m.add(ell(hc + V(0, -0.15, 0.33), (0.1, 0.06, 0.06)), mat('nose_ring', '#3a2a2a', 0.2, 0.7))
    m.add(torus(hc + V(0, -0.2, 0.36), 0.05, 0.01, (0, 0, 1), 10, 4), GOLD)
    for s in (-1, 1):
        horn(m, mat('horn', '#cdbfa8', 0.1, 0.5), hc + V(s * 0.14, 0.12, 0.0), (s, 0.1, 0), (0, 1, 0.1), 0.2, 0.09, 8, 0.75)
        m.add(ell(hc + V(s * 0.2, 0.0, -0.02), (0.07, 0.04, 0.09), (0, 0, s * 20)), SK)
        m.add(ell(hc + V(s * 0.075, 0.04, 0.17), (0.034, 0.024, 0.02)), VEIN)
    # glowing veins on chest/arms
    for i in range(6):
        y = 1.3 + 0.05 * i
        m.add(box(V(-0.12 + 0.05 * i, y, 0.17), (0.02, 0.09, 0.012), (0, 0, 20 * (-1) ** i)), VEIN)
    # battle axe
    hnd = A['hR']
    m.add(frustum(hnd - V(0, 0.3, 0), hnd + V(0, 0.9, 0), 0.03, 0.028), DARKGOLD)
    AXE = mat('axe_steel', '#8a8f9a', 0.9, 0.3)
    m.add(ell(hnd + V(0.0, 0.75, 0.0), (0.03, 0.26, 0.2), (0, 0, 0), sub=1), AXE)
    m.add(ell(hnd + V(-0.0, 0.75, 0.0), (0.035, 0.2, 0.12), (0, 0, 0)), VEIN)
    m.add(cone(hnd + V(0, 0.9, 0), hnd + V(0, 1.15, 0), 0.04, 5), AXE)


@asura('N', 'Narakasura', 1.1, 'The Hell Lord')
def build_N(m):
    SK = mat('skin_crimson', '#b0302a', 0.1, 0.55)
    AR = mat('armor_crim', '#5c1218', 0.6, 0.4)
    CL = mat('cape_crim', '#8c1a22', 0.0, 0.8, '#ff3040', 0.1)
    GL = mat('glow_pink', '#ff4a8a', 0, 0.3, '#ff4a8a', 4)
    A = human(m, SK, AR, GOLD, CL, tR=V(0.55, 1.15, 0.3), tL=V(-0.55, 1.15, 0.3), cape=CL, eyec='#ff4a8a', spike=True, hair=mat('hair_dk', '#1a0c10', 0, 0.9))
    hc = A['head']
    crown(m, hc + V(0, 0.13, 0), 0.16, 7, 0.3, GOLD, GL)
    for s in (-1, 1):
        m.add(ell(V(s * 0.4, 1.2, 0.12), (0.08, 0.15, 0.04), (0, 0, s * 30)), GL)
        m.add(cone(V(s * 0.3, 1.5, -0.05), V(s * 0.75, 1.1, -0.35), 0.05, 5), CL)


@asura('O', 'Oghasura', 1.2, 'The Flood Dragon')
def build_O(m):
    SK = mat('scale_cyan', '#25a5c9', 0.3, 0.35, '#25c5e0', 0.25)
    DK = mat('scale_deep', '#14607f', 0.4, 0.4)
    FIN = mat('fin_blue', '#3a6cf0', 0.2, 0.4, '#4a7cff', 0.5)
    FO = mat('foam_c', '#dff8ff', 0, 0.6, '#dff8ff', 0.3)
    waves(m, DK, FO, 1.0, 11, seed=9)
    # hunched fish-man torso
    m.add(frustum(V(0, 0.3, 0), V(0, 1.1, 0), 0.4, 0.3, 10), SK)
    for s in (-1, 1):
        m.add(chain([V(s * 0.3, 1.25, 0.05), V(s * 0.62, 0.8, 0.2), V(s * 0.62, 0.45, 0.5)], [0.1, 0.085, 0.07], 8), SK)
        m.add(ell(V(s * 0.62, 0.4, 0.56), (0.08, 0.05, 0.1)), DK)
        for k in (-1, 0, 1):
            m.add(cone(V(s * 0.62 + k * 0.04, 0.4, 0.62), V(s * 0.62 + k * 0.06, 0.33, 0.76), 0.02, 4), BONE)
    m.add(ell(V(0, 1.3, 0.0), (0.38, 0.3, 0.3), sub=2), SK)
    m.add(ell(V(0, 1.25, 0.2), (0.25, 0.2, 0.1)), mat('belly_light', '#9fe4f0', 0.1, 0.6))
    nk = bezier(V(0, 1.45, 0.05), V(0, 1.75, 0.2), V(0, 1.7, 0.45), 6)
    m.add(chain(nk, [0.18, 0.14, 0.12, 0.12, 0.12, 0.12], 8), SK)
    hc = V(0, 1.7, 0.55)
    m.add(ell(hc, (0.17, 0.15, 0.22), sub=2), SK)
    m.add(ell(hc + V(0, -0.09, 0.15), (0.14, 0.05, 0.22)), DK)
    for i in range(7):
        x = (-0.09 + 0.03 * i)
        m.add(cone(hc + V(x, -0.07, 0.3), hc + V(x, -0.16, 0.27), 0.015, 4), BONE)
        m.add(cone(hc + V(x, -0.1, 0.3), hc + V(x, -0.02, 0.28), 0.015, 4), BONE)
    eyes(m, hc + V(0, 0.07, 0.13), 0.1, 0.03, '#ffe040', intens=4)
    for i in range(9):
        t = i / 8
        p = V(0, 1.82 - 0.7 * t + 0.05, 0.55 - 0.8 * t)
        m.add(cone(p, p + V(0, 0.25 - 0.1 * t, -0.08), 0.06, 4), FIN)
    for s in (-1, 1):
        m.add(ell(hc + V(s * 0.17, 0.0, -0.08), (0.04, 0.12, 0.12), (0, s * 20, 0)), FIN)


@asura('P', 'Putana', 0.95, 'The Poison Nurse')
def build_P(m):
    SK = mat('skin_pale', '#b6bfae', 0.0, 0.6)
    AR = mat('armor_deepgreen', '#1d2a22', 0.4, 0.5)
    RB = mat('robe_dark', '#232d26', 0.0, 0.9, '#7aff2a', 0.06)
    GL = mat('glow_lime', '#a6ff2a', 0, 0.3, '#a6ff2a', 4)
    HAIR = mat('hair_black2', '#0c0a0e', 0, 0.9)
    A = human(m, SK, AR, DARKGOLD, RB, bulk=0.85, tR=V(0.5, 1.15, 0.4), tL=V(-0.4, 1.0, 0.3), hair=HAIR, cape=RB, eyec='#a6ff2a', pauld=False, brow=False)
    m.add(frustum(V(0, 1.0, 0), V(0, 0.03, 0), 0.19, 0.52, 14), RB)
    for i in range(8):
        a = 2 * math.pi * i / 8
        p = V(math.cos(a) * 0.5, 0.05, math.sin(a) * 0.5)
        m.add(cone(p + V(0, 0.2, 0), p + V(math.cos(a) * 0.04, -0.03, math.sin(a) * 0.04), 0.07, 4), RB)
        m.add(ell(p + V(0, 0.03, 0), (0.06, 0.02, 0.06)), GL) if i % 2 == 0 else None
    for k in range(4):
        m.add(cone(A['hR'] + V(0.01 * k, 0.04, 0), A['hR'] + V(0.03 * k - 0.04, 0.3 + 0.08 * k, 0.04), 0.04, 5), GL)
    m.add(ell(A['hR'] + V(0, 0.08, 0), 0.08), GL)
    # hanging hair strands long
    for s in (-1, 1):
        m.add(chain([V(s * 0.12, 1.85, -0.05), V(s * 0.2, 1.5, -0.1), V(s * 0.22, 1.1, -0.12)], [0.05, 0.04, 0.025], 5), HAIR)


@asura('Q', 'Qalasura', 1.1, 'The Time Wraith')
def build_Q(m):
    RB = mat('robe_purple_d', '#2b1747', 0.1, 0.8, '#6a2cc8', 0.12)
    RB2 = mat('robe_purple_l', '#4b2a82', 0.1, 0.8, '#8a40ff', 0.15)
    GL = mat('glow_vio2', '#b07bff', 0, 0.3, '#b07bff', 4)
    SAND = mat('sand', '#ff9ae0', 0, 0.3, '#ff7ad8', 3)
    m.add(frustum(V(0, 1.7, 0), V(0, 0.04, 0), 0.22, 0.55, 16), RB)
    for i in range(10):
        a = 2 * math.pi * i / 10
        p = V(math.cos(a) * 0.55, 0.0, math.sin(a) * 0.55)
        m.add(cone(p + V(0, 0.4, 0), p + V(math.cos(a) * 0.1, -0.02, math.sin(a) * 0.1), 0.1, 4), RB2)
    m.add(ell(V(0, 1.45, 0.02), (0.26, 0.22, 0.18), sub=2), RB2)
    m.add(ell(V(0, 1.45, 0.14), (0.1, 0.1, 0.05)), GOLD)
    # hood + skull face
    m.add(ell(V(0, 1.9, -0.02), (0.22, 0.26, 0.24), sub=2), RB)
    m.add(ell(V(0, 1.86, 0.1), (0.11, 0.13, 0.1)), mat('shadow', '#08050d', 0, 1))
    eyes(m, V(0, 1.9, 0.18), 0.055, 0.02, '#e0a8ff', intens=5)
    for s in (-1, 1):
        m.add(ell(V(s * 0.3, 1.62, 0.0), (0.14, 0.09, 0.13), (0, 0, s * -20)), RB2)
    m.add(chain([V(0.3, 1.58, 0), V(0.46, 1.25, 0.2), V(0.4, 1.0, 0.34)], [0.07, 0.06, 0.05], 6), RB)
    m.add(chain([V(-0.3, 1.58, 0), V(-0.48, 1.3, 0.22), V(-0.4, 1.35, 0.42)], [0.07, 0.06, 0.05], 6), RB)
    # hourglass lantern
    hc = V(0.4, 0.85, 0.36)
    m.add(frustum(hc + V(0, -0.15, 0), hc + V(0, 0.15, 0), 0.01, 0.01), GOLD)
    m.add(cone(hc + V(0, 0.0, 0), hc + V(0, 0.14, 0), 0.07, 8), SAND)
    m.add(cone(hc + V(0, 0.0, 0), hc + V(0, -0.14, 0), 0.07, 8), SAND)
    m.add(torus(hc + V(0, 0.15, 0), 0.07, 0.015, (0, 1, 0), 10, 4), GOLD)
    m.add(torus(hc + V(0, -0.15, 0), 0.07, 0.015, (0, 1, 0), 10, 4), GOLD)
    # giant clock ring behind
    m.add(torus(V(0, 1.8, -0.35), 0.78, 0.04, (0, 0, 1), 28, 5), GL)
    m.add(torus(V(0, 1.8, -0.35), 0.6, 0.015, (0, 0, 1), 28, 4), GL)
    for i in range(12):
        a = 2 * math.pi * i / 12
        m.add(box(V(math.cos(a) * 0.68, 1.8 + math.sin(a) * 0.68, -0.35), (0.04, 0.09, 0.03), (0, 0, math.degrees(a) - 90)), GL)
    m.add(box(V(0, 1.95, -0.35), (0.025, 0.3, 0.02)), GL)
    m.add(box(V(0.1, 1.8, -0.35), (0.22, 0.025, 0.02), (0, 0, 20)), GL)


@asura('R', 'Raktabija', 1.05, 'The Blood-Seed')
def build_R(m):
    SK = mat('skin_blood', '#a8141c', 0.1, 0.4, '#e01020', 0.2)
    AR = mat('armor_bloodplate', '#5a0c12', 0.6, 0.4)
    CL = mat('cloth_bloodrag', '#4a0a10', 0.0, 0.9)
    DR = mat('blood_drop', '#d01020', 0.1, 0.2, '#ff2030', 1.2)
    A = human(m, SK, AR, mat('bone_red', '#d8b8a0', 0.2, 0.6), CL, tR=V(0.5, 1.1, 0.3), tL=V(-0.5, 1.1, 0.3), eyec='#ffee66', spike=True, hair=None)
    hc = A['head']
    for s in (-1, 1):
        m.add(cone(hc + V(s * 0.1, 0.14, 0.0), hc + V(s * 0.22, 0.38, -0.04), 0.035), BONE)
    spikes(m, mat('thorn', '#7a1018', 0.4, 0.5), V(0, 1.4, 0), 0.25, 26, 0.12, seed=11, hemi=(0, 0.3, -1), base=0.03)
    rng = np.random.default_rng(21)
    for i in range(16):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(0.35, 0.8)
        y = rng.uniform(0.1, 1.8)
        m.add(ell(V(math.cos(a) * r, y, math.sin(a) * r), (0.035, 0.06, 0.035)), DR)
    for i in range(6):
        a = 2 * math.pi * i / 6
        p = V(math.cos(a) * 0.5, 0.02, math.sin(a) * 0.5)
        m.add(ell(p, (0.16, 0.012, 0.16)), DR)


@asura('S', 'Shumbha', 1.1, 'The Horned Brother')
def build_S(m):
    SK = mat('skin_bronze', '#a67a52', 0.2, 0.55)
    AR = mat('armor_copper', '#8c5a30', 0.75, 0.4)
    CL = mat('cape_brown', '#6a2a2a', 0.0, 0.85)
    A = human(m, SK, AR, GOLD, CL, tR=V(0.72, 1.25, 0.25), tL=V(-0.72, 1.25, 0.25), cape=CL, eyec='#ffd890', spike=True, hair=mat('hair_brn', '#3a2418', 0, 0.9), eye_i=3)
    m.add(frustum(V(0, 1.0, 0), V(0, 0.15, 0), 0.2, 0.42, 12), mat('robe_red', '#8a2a24', 0, 0.85))
    hc = A['head']
    for s in (-1, 1):
        horn(m, mat('horn_gold', '#d0a64a', 0.5, 0.4), hc + V(s * 0.1, 0.13, 0.0), (s, 0.0, 0), (0, 1, 0.0), 0.3, 0.05, 6, 0.38)
    crown(m, hc + V(0, 0.15, 0), 0.12, 5, 0.12, GOLD)


@asura('T', 'Tadaka', 1.1, 'The Forest Ogress')
def build_T(m):
    SK = mat('skin_forest', '#5f8f3a', 0.0, 0.6)
    AR = mat('armor_bark', '#3a3a24', 0.3, 0.7)
    CL = mat('cloth_leaf', '#4a5a28', 0.0, 0.9)
    HAIR = mat('hair_black3', '#16130f', 0, 0.9)
    WOOD = mat('antler', '#6a5638', 0.0, 0.9)
    A = human(m, SK, AR, WOOD, CL, bulk=1.1, tR=V(0.55, 1.0, 0.3), tL=V(-0.55, 1.0, 0.3), hair=HAIR, eyec='#ffee44', pauld=True, brow=True)
    hc = A['head']
    for s in (-1, 1):
        pts = bezier3(hc + V(s * 0.1, 0.12, 0), hc + V(s * 0.25, 0.3, 0), hc + V(s * 0.45, 0.35, 0), hc + V(s * 0.5, 0.62, 0), 6)
        m.add(chain(pts, [0.03, 0.028, 0.025, 0.02, 0.012, 0.008], 5), WOOD)
        for k in (2, 3):
            m.add(cone(pts[k], pts[k] + V(s * 0.12, 0.2, 0.0), 0.016, 4), WOOD)
    # skull belt
    for i in range(7):
        a = math.pi * (i / 6) - math.pi * 0.0
        p = V(math.cos(a) * 0.23 - 0.0, 1.04, math.sin(a) * 0.23 + 0.05)
        p = V(math.sin(a - math.pi / 2) * 0.24, 1.02, math.cos(a - math.pi / 2) * 0.24 * 0.9)
        m.add(ell(p, (0.045, 0.05, 0.045)), BONE)
    # tangled vines on shoulders
    VINE = mat('vine', '#2f5a20', 0, 0.8)
    for s in (-1, 1):
        m.add(torus(V(s * 0.3, 1.6, 0), 0.12, 0.02, (0, 1, 0.2), 10, 4), VINE)
    # little beasts at feet
    for s in (-1, 1):
        c = V(s * 0.6, 0.0, 0.25)
        m.add(ell(c + V(0, 0.2, 0), (0.15, 0.13, 0.25)), mat('beast_green', '#3a6a28', 0, 0.8))
        m.add(ell(c + V(0, 0.28, 0.25), (0.09, 0.08, 0.1)), mat('beast_green', '#3a6a28', 0, 0.8))
        for q in (-1, 1):
            m.add(cone(c + V(q * 0.05, 0.34, 0.26), c + V(q * 0.07, 0.46, 0.24), 0.02, 4), BONE)
            m.add(frustum(c + V(q * 0.08, 0.2, 0.1), c + V(q * 0.08, 0.0, 0.12), 0.03, 0.025), mat('beast_green', '#3a6a28', 0, 0.8))
            m.add(frustum(c + V(q * 0.08, 0.2, -0.1), c + V(q * 0.08, 0.0, -0.12), 0.03, 0.025), mat('beast_green', '#3a6a28', 0, 0.8))


@asura('U', 'Upasunda', 1.15, 'The Mace Brother')
def build_U(m):
    SK = mat('skin_tan', '#9a6c48', 0.1, 0.65)
    AR = mat('armor_umber', '#6a2a22', 0.65, 0.45)
    CL = mat('cloth_crimson2', '#8c2a2a', 0.0, 0.85)
    HAIR = mat('hair_wild', '#2c2018', 0, 0.9)
    A = human(m, SK, AR, GOLD, CL, bulk=1.25, tR=V(0.6, 0.95, 0.3), tL=V(-0.6, 0.75, 0.3), hair=HAIR, eyec='#ffd070', spike=True, eye_i=3)
    hc = A['head']
    m.add(ell(hc + V(0, -0.14, 0.09), (0.1, 0.1, 0.06)), HAIR)
    m.add(ell(V(-0.7, 0.2, 0.4), (0.22, 0.22, 0.22), sub=2), mat('ball_gold', '#b88a2c', 0.85, 0.35))
    spikes(m, mat('ball_gold', '#b88a2c', 0.85, 0.35), V(-0.7, 0.22, 0.4), 0.22, 18, 0.1, seed=14, base=0.03)
    m.add(torus(V(-0.7, 0.22, 0.4), 0.22, 0.02, (0, 1, 0), 14, 4), GOLD)
    mace(m, A['hR'] + V(0.0, 0.0, 0.0), 0.15, DARKGOLD, mat('ball_gold', '#b88a2c', 0.85, 0.35), length=0.7, spikes_n=10)


@asura('V', 'Vritra', 1.35, 'The Storm Serpent')
def build_V(m):
    SK = mat('scale_navy', '#233b78', 0.4, 0.35, '#2a4ab0', 0.25)
    BL = mat('belly_slate', '#7a8fb8', 0.1, 0.5)
    BOL = mat('bolt', '#9ac8ff', 0, 0.2, '#9ac8ff', 4)
    GD = mat('horn_ivory', '#eadfc0', 0.2, 0.5)
    pts = coil(m, SK, BL, 0.26, 0.16, 1.6, 0.6, 0.85, 40, spines=BOL)
    top = pts[-1]
    # raised neck + dragon head
    nk = bezier3(top, top + V(0, 0.4, 0.0), top + V(0, 0.9, -0.1), top + V(0.0, 1.3, 0.25), 9)
    m.add(chain(nk, [0.16, 0.15, 0.14, 0.13, 0.12, 0.11, 0.1, 0.1, 0.1], 8), SK)
    hc = nk[-1] + V(0, 0.05, 0.06)
    m.add(ell(hc, (0.14, 0.12, 0.2), (-10, 0, 0), sub=2), SK)
    m.add(ell(hc + V(0, -0.04, 0.2), (0.1, 0.07, 0.18), (-8, 0, 0)), SK)
    for i in range(6):
        x = -0.06 + 0.024 * i
        m.add(cone(hc + V(x, -0.09, 0.3), hc + V(x, -0.17, 0.28), 0.014, 4), BONE)
    eyes(m, hc + V(0, 0.05, 0.1), 0.08, 0.025, '#bfe4ff', intens=5)
    for s in (-1, 1):
        horn(m, GD, hc + V(s * 0.09, 0.1, -0.05), (s * 0.4, 0.5, -1), (0, 1, 0.2), 0.0, 0.04, 6, 0.55)
        for k in range(2):
            m.add(chain([hc + V(s * 0.08, -0.04, 0.3), hc + V(s * 0.2, -0.06 - 0.1 * k, 0.4), hc + V(s * 0.35, -0.12 - 0.12 * k, 0.28)], [0.008, 0.006, 0.004], 4), BOL)
    for i in range(10):
        t = i / 9
        p = nk[min(8, int(t * 8))] + V(0, 0.08, -0.08)
        m.add(cone(p, p + V(0, 0.18, -0.08), 0.05, 4), BOL)
    # bolts floating
    rng = np.random.default_rng(31)
    for i in range(5):
        a = rng.uniform(0, 2 * math.pi)
        c = V(math.cos(a) * 1.1, rng.uniform(0.4, 1.8), math.sin(a) * 1.1)
        m.add(chain([c, c + V(0.07, 0.12, 0), c + V(-0.03, 0.2, 0.0), c + V(0.06, 0.34, 0)], [0.012, 0.012, 0.01, 0.006], 4), BOL)


@asura('W', 'Wyala', 1.05, 'The Lion-Scorpion')
def build_W(m):
    FUR = mat('fur_gold', '#c89a3a', 0.15, 0.6)
    MANE = mat('mane2', '#e8a626', 0.4, 0.5, '#ffb020', 0.35)
    AR = mat('armor_plate', '#b8892c', 0.85, 0.35)
    DK = mat('fur_dark2', '#8a5a1e', 0.1, 0.7)
    TEAL = mat('gem_teal', '#47e0d0', 0, 0.3, '#47e0d0', 3)
    # body
    m.add(ell(V(0, 0.85, -0.15), (0.38, 0.38, 0.8), sub=2), FUR)
    m.add(ell(V(0, 1.0, 0.45), (0.38, 0.45, 0.35), sub=2), FUR)
    for s in (-1, 1):
        for z, front in ((0.5, 1), (-0.65, 0)):
            hp = V(s * 0.26, 0.75, z)
            kn = V(s * 0.27, 0.45, z + (0.08 if front else -0.14))
            ft = V(s * 0.27, 0.07, z + (0.1 if front else -0.02))
            m.add(chain([hp, kn, ft], [0.13, 0.085, 0.07], 8), FUR)
            m.add(ell(ft + V(0, 0, 0.07), (0.09, 0.06, 0.13)), DK)
            for k in (-1, 0, 1):
                m.add(cone(ft + V(k * 0.03, 0.0, 0.14), ft + V(k * 0.035, -0.03, 0.26), 0.02, 4), BLACK)
        m.add(ell(V(s * 0.3, 1.2, 0.5), (0.12, 0.09, 0.13)), AR)
    # armour plates along back
    for i in range(5):
        m.add(box(V(0, 1.22 - 0.02 * i, 0.45 - 0.28 * i), (0.5 - 0.04 * i, 0.04, 0.18)), AR)
    m.add(ell(V(0, 1.05, 0.7), (0.25, 0.2, 0.1)), AR)
    m.add(ell(V(0, 1.05, 0.78), 0.05), TEAL)
    # head and mane
    hc = V(0, 1.55, 0.78)
    m.add(ell(hc, (0.22, 0.23, 0.24), sub=2), FUR)
    m.add(ell(hc + V(0, -0.1, 0.2), (0.14, 0.11, 0.15)), FUR)
    m.add(ell(hc + V(0, -0.02, 0.33), (0.05, 0.04, 0.04)), BLACK)
    m.add(ell(hc + V(0, -0.18, 0.22), (0.1, 0.03, 0.14)), mat('mouth', '#6a1212', 0, 0.6))
    for s in (-1, 1):
        m.add(cone(hc + V(s * 0.05, -0.17, 0.3), hc + V(s * 0.05, -0.34, 0.31), 0.022, 4), BONE)
    eyes(m, hc + V(0, 0.07, 0.19), 0.09, 0.03, '#ffee66', intens=4)
    spikes(m, MANE, hc + V(0, 0.0, -0.05), 0.2, 56, 0.34, seed=17, hemi=(0, 0.1, -1), base=0.06, up_bias=0.3)
    spikes(m, MANE, hc + V(0, 0.1, -0.05), 0.2, 12, 0.24, seed=18, hemi=(0, 1, 0), base=0.05)
    for s in (-1, 1):
        m.add(ell(hc + V(s * 0.17, 0.17, -0.0), 0.06), FUR)
    # scorpion tail
    tail = bezier3(V(0, 0.9, -0.85), V(0, 0.9, -1.45), V(0, 2.1, -1.5), V(0, 2.1, -0.65), 10)
    m.add(chain(tail, [0.11, 0.1, 0.09, 0.08, 0.07, 0.07, 0.06, 0.055, 0.05, 0.05], 8), AR)
    for p in tail[1:9:2]:
        m.add(ell(p, 0.075, sub=1), GOLD)
    m.add(ell(tail[-1] + V(0, -0.05, 0.0), (0.09, 0.1, 0.09)), AR)
    m.add(cone(tail[-1] + V(0, -0.1, 0.05), tail[-1] + V(0, -0.3, 0.22), 0.04, 5), TEAL)


@asura('X', 'Akshasura', 1.05, 'The Many-Faced')
def build_X(m):
    SK = mat('skin_indigo', '#4561c0', 0.1, 0.55)
    AR = mat('armor_midnight', '#252e6e', 0.55, 0.45)
    CL = mat('cape_indigo', '#3c4a9a', 0.0, 0.8, '#5a78ff', 0.1)
    GH = mat('ghost_face', '#8fb4ff', 0, 0.4, '#8fb4ff', 1.2, 0.8)
    A = human(m, SK, AR, GOLD, CL, tR=V(0.75, 1.3, 0.2), tL=V(-0.75, 1.3, 0.2), cape=CL, eyec='#e8f4ff', spike=False)
    m.add(frustum(V(0, 1.0, 0), V(0, 0.15, 0), 0.2, 0.4, 12), mat('robe_indigo', '#2f3a86', 0, 0.85))
    hc = A['head']
    crown(m, hc + V(0, 0.15, 0), 0.14, 5, 0.12, GOLD)
    # arc of 6 spectral heads
    for i in range(6):
        a = math.radians(30 + 120 * i / 5)
        c = hc + V(math.cos(a) * 0.65, 0.36 + math.sin(a) * 0.28, -0.1)
        m.add(ell(c, (0.1, 0.12, 0.1), sub=1), GH)
        eyes(m, c + V(0, 0.015, 0.085), 0.04, 0.014, '#ffffff', intens=3)
        m.add(ell(c + V(0, -0.14, -0.0), (0.05, 0.1, 0.05)), mat('ghost_tail', '#8fb4ff', 0, 0.4, '#8fb4ff', 0.8, 0.45))


@asura('Y', 'Yatudhana', 1.1, 'The Spirit Demon')
def build_Y(m):
    SK = mat('skin_dviolet', '#3a2858', 0.2, 0.5)
    AR = mat('armor_voidplate', '#1d1428', 0.75, 0.35)
    CL = mat('cloth_void', '#2a1a40', 0.0, 0.85)
    FL = mat('flame_violet', '#b04aff', 0, 0.3, '#b04aff', 3.5, 0.9)
    GL = mat('glow_vio3', '#d070ff', 0, 0.3, '#d070ff', 5)
    A = human(m, SK, AR, mat('trim_purple', '#8a3adc', 0.7, 0.35, '#8a3adc', 0.4), CL, bulk=1.15, tR=V(0.58, 1.1, 0.3), tL=V(-0.58, 1.1, 0.3), cape=CL, eyec='#e090ff', spike=True)
    hc = A['head']
    for s in (-1, 1):
        horn(m, mat('horn_black', '#2a1a30', 0.4, 0.4), hc + V(s * 0.1, 0.12, 0.0), (s, 0.3, 0), (0, 1, 0.1), 0.2, 0.05, 6, 0.5)
    for s in (-1, 1):
        for k in range(4):
            p = A['hR' if s == 1 else 'hL'] + V(0.0, 0.05, 0)
            m.add(cone(p + V(0.02 * (k - 1.5), 0, 0), p + V(0.05 * (k - 1.5), 0.2 + 0.07 * (k % 2), 0.03), 0.04, 5), FL)
        m.add(ell(A['hR' if s == 1 else 'hL'] + V(0, 0.08, 0), 0.07), GL)
    for s in (-1, 1):
        for k in range(3):
            p = V(s * 0.3, 1.6, 0) + V(s * 0.06, 0.1, 0)
            m.add(cone(p, p + V(s * 0.05 * k, 0.28 + 0.08 * k, -0.02 * k), 0.035, 5), FL)
    for i in range(6):
        a = 2 * math.pi * i / 6
        p = V(math.cos(a) * 0.35, 0.0, math.sin(a) * 0.35)
        m.add(cone(p, p + V(0, 0.45 + 0.1 * (i % 2), 0), 0.07, 5), FL)


# =================================================================================================
def main():
    manifest = {}
    only = set(sys.argv[1:])
    for L in sorted(BUILDERS):
        if only and L not in only:
            continue
        name, scale, fn, title = BUILDERS[L]
        m = Model()
        fn(m)
        sc = m.scene(scale)
        path = os.path.join(OUT, f'{L}_{name}.glb')
        sc.export(path)
        b = sc.bounds
        manifest[L] = dict(name=name, title=title, file=os.path.relpath(path, ROOT), tris=int(m.tris()), materials=len(m.parts),
                           height=round(float(b[1][1]), 2), width=round(float(b[1][0] - b[0][0]), 2), depth=round(float(b[1][2] - b[0][2]), 2),
                           kb=round(os.path.getsize(path) / 1024, 1))
        print(L, name, manifest[L])
    if not only:
        json.dump(manifest, open(os.path.join(ROOT, 'tools', 'out', 'asura_manifest.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
