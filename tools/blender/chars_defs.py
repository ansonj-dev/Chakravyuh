"""The 25 guardians (A-Y). Each builder fills a Char from chars_lib. exec'd after chars_lib."""
import math
from mathutils import Vector

V = Vector


def R(*a):
    return V(a)


# ---------------------------------------------------------------- A Aghasura (naga sorcerer)
def build_A():
    ch = Char('A', 'Aghasura')
    C('naga', (0.07, 0.25, 0.1)); C('naga_belly', (0.62, 0.52, 0.22), 0.3, 0.5)
    C('naga_cloth', (0.04, 0.16, 0.07)); C('venom', (0.35, 1.0, 0.2), 0, 0.4, 1.0); C('gem_g', (0.2, 1, 0.3), 0, 0.3, 1.0)
    # coiled serpent tail
    coil = []
    for i in range(28):
        t = i / 27
        a = t * TAU * 1.35 + 1.2
        rr = 0.95 - 0.45 * t
        coil.append(V((math.cos(a) * rr, math.sin(a) * rr + 0.1, 0.22 + 0.25 * max(0, t - 0.75) * 4)))
    coil.append(V((0, 0.02, 1.3)))
    ch.tube(coil, [0.06 + 0.24 * (i / 28) for i in range(29)], 'naga', seg=10)
    ch.tube([p + V((0, 0, 0.02)) - (p - V((0, 0.1, p.z))).normalized() * 0.04 for p in coil[8:]], [0.05 + 0.15 * (i / 21) for i in range(21)], 'naga_belly', seg=8)
    for p in coil[2:24:2]:
        ch.cone(p + V((0, 0, 0.12)), p + V((0, 0, 0.32)), 0.06, 'gold')
    # everything above the coil sways on a waist pivot (like the old serpent's segment wiggle)
    ch.body_group = 'upper'
    ch.pivots['upper'] = V((0, 0.05, 1.3))
    ch.parents['armL'] = ch.parents['armR'] = 'upper'
    pts = humanoid(ch, 'naga', bulk=0.95, legs='none' if False else 'human', chest='plate', plate='naga_cloth',
                   armL=(R(0.75, -0.1, 1.95), R(0.85, -0.35, 2.05)), armR=(R(-0.7, 0.0, 1.85), R(-0.85, -0.25, 1.55)))
    for g in ('legL', 'legR'):
        ch.parts.pop(g, None); ch.pivots.pop(g, None)
    ch.ell((0, -0.02, 1.5), (0.33, 0.25, 0.25), 'naga_belly')
    skirt(ch, ['naga_cloth', 'naga', 'naga_cloth'], z0=1.6, z1=0.75, r0=0.34, r1=0.55, n=14, front='naga_belly', gold='gold')
    h = head(ch, 'naga', eyes='venom', brow=False)
    # hood
    ch.ell(h + V((0, 0.06, 0.05)), (0.25, 0.25, 0.3), 'naga_cloth', seg=10, rings=6)
    ch.cone(h + V((0, 0.0, 0.25)), h + V((0, 0.12, 0.45)), 0.14, 'naga_cloth', seg=8)
    # three cobra heads
    for s, hgt in ((-1, 3.05), (0, 3.4), (1, 3.05)):
        base = V((s * 0.3, 0.32, 2.2))
        top = V((s * 0.55, 0.28, hgt))
        ch.tube(bez(base, base + V((s * 0.1, 0.15, 0.4)), top, 6), [0.12, 0.13, 0.13, 0.12, 0.11, 0.1], 'naga', seg=8)
        ch.ell(top + V((0, 0.02, 0.05)), (0.3, 0.07, 0.3), 'naga', seg=10, rings=5)      # hood flare
        ch.ell(top + V((0, -0.02, 0.0)), (0.17, 0.04, 0.22), 'naga_belly', seg=8, rings=4)
        hd = top + V((0, -0.12, 0.26))
        ch.ell(hd, (0.11, 0.16, 0.08), 'naga', seg=8, rings=5)
        for e in (-1, 1):
            ch.ell(hd + V((e * 0.07, -0.08, 0.04)), 0.025, 'venom', seg=5, rings=3)
        ch.cone(hd + V((0, -0.12, -0.03)), hd + V((0, -0.24, -0.12)), 0.03, 'bone', seg=4)
    # green fire in both hands
    for k in ('handL', 'handR'):
        g = 'armL' if k == 'handL' else 'armR'
        ch.ell(pts[k], 0.13, 'venom', g, seg=8, rings=5)
        ch.flames(pts[k], 0.28, 'venom', g, n=5, seed=len(k))
    ch.body_group = 'body'
    ch.wisps((0, 0.1, 0.05), 1.0, 0.6, 'venom', n=8, seed=11)
    return ch


# ---------------------------------------------------------------- B Bakasura (crane demon)
def build_B():
    ch = Char('B', 'Bakasura')
    C('feather', (0.85, 0.85, 0.88)); C('feather_dk', (0.45, 0.45, 0.5)); C('beak', (0.75, 0.15, 0.12))
    pts = humanoid(ch, 'feather', bulk=0.9, legs='bird', foot='gold_dk', chest='bare', pauldrons=False, claws=True,
                   armR=(R(-0.62, 0.05, 1.85), R(-0.7, -0.08, 1.5)), armL=(R(0.62, 0.05, 1.85), R(0.7, -0.08, 1.5)))
    skirt(ch, ['red_cloth', 'feather_dk'], z0=1.55, z1=0.95, r0=0.3, r1=0.4, n=10, front='red_cloth', front_len=0.6)
    # feather ruff
    for i in range(14):
        a = TAU * i / 14
        p = V((math.cos(a) * 0.32, math.sin(a) * 0.24, 2.25))
        ch.ribbon([p, p + V((math.cos(a) * 0.18, math.sin(a) * 0.12, -0.25))], [0.12, 0.02], V((-math.sin(a), math.cos(a), 0)), 'feather', thick=0.03)
    # long neck and crane head
    neck = bez((0, 0, 2.35), (0, 0.15, 2.8), (0, -0.15, 3.15), 6)
    ch.tube(neck, [0.12, 0.1, 0.09, 0.08, 0.08, 0.08], 'feather', seg=8)
    hc = neck[-1] + V((0, -0.05, 0.05))
    ch.ell(hc, (0.11, 0.16, 0.12), 'feather', seg=8, rings=5)
    ch.tube(bez(hc + V((0, -0.12, 0)), hc + V((0, -0.45, 0.0)), hc + V((0, -0.75, -0.18)), 5), [0.06, 0.045, 0.03, 0.02, 0.0], 'beak', seg=6)
    ch.ell(hc + V((0, -0.05, 0.1)), (0.09, 0.1, 0.03), 'red_cloth', seg=6, rings=3)
    for s in (-1, 1):
        ch.ell(hc + V((s * 0.09, -0.06, 0.03)), 0.025, 'eye_red', seg=5, rings=3)
    for k in range(5):
        ch.ribbon(bez(hc + V((0, 0.08, 0.05)), hc + V((0, 0.3, 0.12 + k * 0.03)), hc + V((0, 0.5, 0.05 + k * 0.06)), 4), [0.05, 0.04, 0.03, 0], (1, 0, 0), 'feather', thick=0.01)
    # wings: feather fans on both sides
    for s, g in ((-1, 'wingR'), (1, 'wingL')):
        root = V((s * 0.3, 0.2, 2.2))
        ch.pivots[g] = root
        for k in range(11):
            t = k / 10
            a = 0.25 + t * 1.25
            tip = root + V((s * math.cos(a) * (1.7 - t * 0.5), 0.35, math.sin(a) * 1.4 - 0.6 + t * 0.2))
            mid = root.lerp(tip, 0.4) + V((0, 0.1, 0.25))
            ch.ribbon([root, mid, tip], [0.12, 0.28, 0.0], V((0, 1, 0)).cross(tip - root).normalized(), 'feather' if k % 3 else 'feather_dk', g, thick=0.025)
    return ch


# ---------------------------------------------------------------- C Chanda (twin blades)
def build_C():
    ch = Char('C', 'Chanda')
    C('chanda', (0.55, 0.12, 0.1)); C('hair_blk', (0.06, 0.04, 0.04)); C('fire', (1, 0.35, 0.05), 0, 0.4, 1.0); C('blade_red', (0.35, 0.04, 0.03), 0.4, 0.4, 0.35)
    pts = humanoid(ch, 'chanda', bulk=1.1, stance=0.12, chest='bare',
                   armR=(R(-0.68, 0.0, 1.85), R(-0.82, -0.08, 1.45)), armL=(R(0.68, 0.0, 1.85), R(0.82, -0.08, 1.45)))
    skirt(ch, ['red_cloth', 'red_dk', 'black'], z0=1.55, z1=0.62, r0=0.34, r1=0.55, n=14, jag=0.25, front='red_cloth', front_len=0.45)
    h = head(ch, 'chanda', eyes='eye_gold')
    hair_mane(ch, h, 0.17, 'hair_blk', n=16, length=0.75, rad=0.08)
    horns(ch, h + V((0, 0, 0.1)), 'gold_dk', span=0.22, rise=0.22, curl=0.1, r=0.045)
    for k, g in (('handR', 'armR'), ('handL', 'armL')):
        s = -1 if k == 'handR' else 1
        sword(ch, pts[k], V((s * 0.75, -0.2, -0.65)), V((s * 0.2, -0.3, 1)), 1.05, 0.14, 'blade_red', flame='fire', group=g, curve=0.3, seed=len(k))
    return ch


# ---------------------------------------------------------------- D Dhenukasura (donkey + flail)
def build_D():
    ch = Char('D', 'Dhenukasura')
    C('donkey', (0.35, 0.3, 0.27)); C('donkey_dk', (0.2, 0.17, 0.16)); C('muzzle', (0.75, 0.72, 0.68))
    pts = humanoid(ch, 'donkey', bulk=1.05, stance=0.15, legs='hoof', chest='bare', plate='iron',
                   armR=(R(-0.75, -0.05, 1.85), R(-0.95, -0.25, 1.55)), armL=(R(0.66, 0.0, 1.8), R(0.78, -0.12, 1.45)))
    skirt(ch, ['red_cloth', 'donkey_dk', 'iron'], z0=1.55, z1=0.75, r0=0.34, r1=0.5, n=14, jag=0.25, front='red_cloth', front_len=0.55)
    for s in (-1, 1):  # spiked pauldron rows
        for k in range(5):
            ch.cone(V((s * (0.35 + k * 0.06), 0.05 - k * 0.03, 2.3 + k * 0.02)), V((s * (0.42 + k * 0.08), 0.0, 2.52 + k * 0.02)), 0.035, 'gold')
    ch.chain(V((-0.4, -0.22, 2.25)), V((0.3, -0.22, 1.6)), 'gold', n=8)
    # donkey head
    hc = V((0, -0.05, 2.65))
    ch.ell(hc, (0.16, 0.2, 0.18), 'donkey')
    ch.tube(bez(hc + V((0, -0.1, 0.02)), hc + V((0, -0.3, -0.05)), hc + V((0, -0.45, -0.15)), 4), [0.14, 0.13, 0.12, 0.11], 'donkey', seg=8)
    ch.ell(hc + V((0, -0.48, -0.17)), (0.12, 0.1, 0.1), 'muzzle', seg=8, rings=5)
    for s in (-1, 1):
        ch.ell(hc + V((s * 0.13, -0.15, 0.08)), 0.03, 'eye_gold', seg=5, rings=3)
        ch.tube(bez(hc + V((s * 0.08, 0.05, 0.14)), hc + V((s * 0.14, 0.06, 0.4)), hc + V((s * 0.13, 0.02, 0.62)), 4), [0.06, 0.07, 0.05, 0.0], 'donkey', seg=6)
    for k in range(6):
        ch.cone(hc + V((0, 0.05 + k * 0.05, 0.15 - k * 0.07)), hc + V((0, 0.15 + k * 0.06, 0.27 - k * 0.07)), 0.04, 'donkey_dk', seg=4)
    # flail from right hand
    hR = pts['handR']
    ball = hR + V((-0.35, -0.3, -1.05))
    ch.limb(hR + V((0, 0, 0.1)), hR - V((0, 0, 0.12)), 0.04, 0.04, 'leather', 'armR', seg=6, joint=False)
    ch.chain(hR - V((0, 0, 0.1)), ball + V((0, 0, 0.25)), 'gold', 'armR', n=7)
    ch.spiked_ball(ball, 0.27, 'iron', 'gold', 'armR', n=20)
    return ch


# ---------------------------------------------------------------- E Ekaaksha (one eye, orb)
def build_E():
    ch = Char('E', 'Ekaaksha')
    C('purple', (0.38, 0.22, 0.55)); C('purple_cl', (0.25, 0.08, 0.4)); C('purple_glow', (0.75, 0.3, 1.0), 0, 0.3, 1.0); C('hair_grey', (0.28, 0.26, 0.32))
    pts = humanoid(ch, 'purple', bulk=1.05, chest='bare',
                   armL=(R(0.7, -0.05, 1.98), R(0.72, -0.35, 2.25)), armR=(R(-0.68, 0.0, 1.85), R(-0.75, -0.12, 1.5)))
    robe(ch, ['purple_cl', 'purple', 'purple_cl', 'black'], z0=1.6, r0=0.35, r1=0.8, n=16, jag=0.35)
    skirt(ch, ['purple_cl'], z0=1.56, z1=0.3, r0=0.3, r1=0.36, n=0, front='purple_cl', front_len=0.3, front_w=0.26)
    ch.ell((0, -0.3, 1.62), (0.16, 0.06, 0.16), 'gold')
    ch.ell((0, -0.35, 1.62), (0.07, 0.04, 0.07), 'gem_red', seg=6, rings=4)
    h = head(ch, 'purple', eyes='purple_glow', eye_n=1, r=0.18)
    hair_mane(ch, h, 0.18, 'hair_grey', n=12, length=0.6, rad=0.06)
    crown(ch, h + V((0, 0, 0.12)), 0.19, n=7, h=0.2, gem='purple_glow')
    horns(ch, h + V((0, 0, 0.12)), 'gold', span=0.33, rise=0.3, curl=0.14, r=0.045)
    orb = pts['handL'] + V((0, -0.05, 0.2))
    ch.ell(orb, 0.17, 'purple_glow', 'armL', seg=10, rings=6)
    ch.lightning(orb, orb + V((0.25, 0, 0.35)), 'purple_glow', 'armL', n=4, jitter=0.08, r=0.015)
    ch.lightning(orb, orb + V((-0.15, -0.1, 0.4)), 'purple_glow', 'armL', n=4, jitter=0.08, r=0.015, seed=5)
    return ch


# ---------------------------------------------------------------- F Phenasura (foam demon)
def build_F():
    ch = Char('F', 'Phenasura')
    C('foam', (0.88, 0.94, 1.0), 0, 0.3, 0.15); C('water', (0.15, 0.45, 0.8), 0.1, 0.2, 0.25); C('water_dk', (0.05, 0.2, 0.45), 0.1, 0.2)
    pts = humanoid(ch, 'water', bulk=1.2, chest='bare', greaves=False, claws=False, arm_bulk=1.1,
                   armR=(R(-0.8, 0.0, 1.9), R(-0.95, -0.15, 1.55)), armL=(R(0.8, 0.0, 1.9), R(0.95, -0.15, 1.55)))
    for g in ('legL', 'legR'):
        ch.parts.pop(g, None); ch.pivots.pop(g, None)
    ch.lathe((0, 0, 0), [(0, 0.9), (0.4, 0.75), (0.9, 0.45), (1.45, 0.33)], 'water_dk', seg=14)
    ch.waves((0, 0, 0), 1.3, 0.9, ['foam', 'water', 'foam'], n=11)
    h = head(ch, 'water', eyes='foam')
    hair_mane(ch, h, 0.18, 'foam', n=18, length=0.7, spread=1.3, up=0.6, rad=0.1)
    for k in range(9):  # foam beard
        a = -math.pi / 2 + (k - 4) * 0.18
        p0 = h + V((math.cos(a) * 0.12, math.sin(a) * 0.12, -0.12))
        ch.tube(bez(p0, p0 + V((0, -0.08, -0.25)), p0 + V((0, -0.02, -0.55 + abs(k - 4) * 0.06)), 4), [0.06, 0.06, 0.04, 0], 'foam', seg=5)
    for k, g in (('handR', 'armR'), ('handL', 'armL')):
        ch.ell(pts[k], 0.16, 'foam', g, seg=8, rings=5)
    for s in (-1, 1):
        ch.ell(V((s * 0.5, 0, 2.3)), (0.24, 0.22, 0.16), 'foam', 'armR' if s < 0 else 'armL', seg=8, rings=5)
    return ch


# ---------------------------------------------------------------- G Gajasura (elephant)
def build_G():
    ch = Char('G', 'Gajasura')
    C('ele', (0.3, 0.3, 0.32)); C('ele_dk', (0.18, 0.18, 0.2))
    pts = humanoid(ch, 'ele', bulk=1.35, stance=0.12, chest='plate', plate='ele_dk', gut=0.3, claws=False, arm_bulk=1.15,
                   armR=(R(-0.85, 0.0, 1.8), R(-0.95, -0.12, 1.4)), armL=(R(0.85, 0.0, 1.8), R(0.95, -0.12, 1.4)))
    skirt(ch, ['red_cloth', 'ele_dk', 'red_dk'], z0=1.55, z1=0.7, r0=0.45, r1=0.62, n=14, jag=0.2, front='red_cloth', front_len=0.5)
    hc = V((0, -0.12, 2.65))
    ch.ell(hc, (0.3, 0.3, 0.3), 'ele')
    ch.ell(hc + V((0, -0.2, 0.15)), (0.22, 0.12, 0.18), 'ele', seg=8, rings=5)
    ch.tube(bez(hc + V((0, -0.3, 0.0)), hc + V((0, -0.5, -0.5)), hc + V((0, -0.35, -1.05)), 7, hc + V((0, -0.55, -1.15))), [0.13, 0.12, 0.1, 0.085, 0.07, 0.06, 0.05], 'ele', seg=8)
    for s in (-1, 1):
        ch.ell(hc + V((s * 0.38, 0.05, 0.02)), (0.25, 0.05, 0.3), 'ele_dk', seg=8, rings=5, rot=None)  # ears
        ch.ell(hc + V((s * 0.15, -0.27, 0.1)), 0.035, 'eye_gold', seg=5, rings=3)
        ch.tube(bez(hc + V((s * 0.14, -0.32, -0.15)), hc + V((s * 0.22, -0.65, -0.25)), hc + V((s * 0.18, -0.8, 0.05)), 5), [0.06, 0.05, 0.04, 0.025, 0], 'bone', seg=6)
    crown(ch, hc + V((0, -0.02, 0.22)), 0.2, n=5, h=0.15)
    ch.ribbon([hc + V((0, -0.32, 0.28)), hc + V((0, -0.38, -0.1))], 0.1, (1, 0, 0), 'red_cloth', thick=0.02)
    for k, g in (('handR', 'armR'), ('handL', 'armL')):
        ch.chain(pts[k], pts[k] + V((0, 0, -0.6)), 'gold', g, n=5)
    return ch


# ---------------------------------------------------------------- H Hiranyakashipu (golden king)
def build_H():
    ch = Char('H', 'Hiranyakashipu')
    C('hk_skin', (0.75, 0.55, 0.25), 0.2, 0.5); C('hk_cloth', (0.75, 0.55, 0.1), 0.5, 0.4); C('hk_mane', (0.95, 0.75, 0.3), 0.3, 0.5)
    pts = humanoid(ch, 'hk_skin', bulk=1.2, chest='bare',
                   armR=(R(-0.8, -0.1, 1.95), R(-1.05, -0.3, 1.75)), armL=(R(0.8, -0.1, 1.95), R(1.05, -0.3, 1.75)))
    cape(ch, 'hk_cloth', 'gold_dk', w0=0.55, w1=1.25, n=9, flare=0.55)
    robe(ch, ['hk_cloth', 'gold', 'hk_cloth'], z0=1.58, r0=0.36, r1=0.85, n=16, jag=0.25)
    skirt(ch, ['red_cloth'], z0=1.56, z1=0.3, r0=0.3, r1=0.36, n=0, front='red_cloth', front_len=0.25, front_w=0.26)
    h = head(ch, 'hk_skin', eyes='eye_gold')
    hair_mane(ch, h, 0.2, 'hk_mane', n=22, length=0.65, spread=1.5, up=0.5, rad=0.1)
    crown(ch, h + V((0, 0, 0.13)), 0.2, n=9, h=0.25, tall=1.8)
    return ch


# ---------------------------------------------------------------- I Indrajit (archer)
def build_I():
    ch = Char('I', 'Indrajit')
    C('indra_skin', (0.25, 0.3, 0.6)); C('indra_cloth', (0.08, 0.15, 0.45)); C('arrow_glow', (0.3, 0.8, 1.0), 0, 0.3, 1.0)
    pts = humanoid(ch, 'indra_skin', bulk=0.95, chest='plate', plate='indra_cloth', stance=0.12,
                   armR=(R(-0.55, 0.15, 2.15), R(-0.25, 0.1, 2.25)), armL=(R(0.85, -0.25, 2.25), R(1.2, -0.45, 2.28)))
    robe(ch, ['indra_cloth', 'indra_skin', 'indra_cloth'], z0=1.58, r0=0.32, r1=0.62, n=14, jag=0.45, z1=0.4)
    skirt(ch, ['red_cloth'], z0=1.56, z1=0.4, r0=0.3, r1=0.33, n=0, front='indra_cloth', front_len=0.35, front_w=0.24)
    h = head(ch, 'indra_skin', eyes='arrow_glow')
    crown(ch, h + V((0, 0, 0.12)), 0.17, n=7, h=0.22, gem='arrow_glow', tall=2.0)
    hair_mane(ch, h, 0.17, 'black', n=8, length=0.45, rad=0.05)
    # bow in left hand (vertical arc)
    hl = pts['handL']
    arc = [hl + V((0.05 * math.sin(t * math.pi), -0.18 * math.sin(t * math.pi) + 0.05, (t - 0.5) * 1.6)) for t in [i / 8 for i in range(9)]]
    ch.tube(arc, [0.02, 0.03, 0.035, 0.04, 0.045, 0.04, 0.035, 0.03, 0.02], 'gold', 'armL', seg=6)
    hr = pts['handR']
    ch.limb(arc[0], hr, 0.006, 0.006, 'white', 'armL', seg=3, joint=False)
    ch.limb(hr, arc[-1], 0.006, 0.006, 'white', 'armL', seg=3, joint=False)
    ch.limb(hr, hl + V((0.45, -0.25, 0)), 0.012, 0.012, 'gold', 'armR', seg=4, joint=False)
    ch.cone(hl + V((0.45, -0.25, 0)), hl + V((0.62, -0.35, 0)), 0.04, 'arrow_glow', 'armR', seg=4)
    ch.lightning(hl + V((0.5, -0.28, 0)), hl + V((1.0, -0.55, 0.05)), 'arrow_glow', 'armR', n=4, jitter=0.07, r=0.015)
    return ch


# ---------------------------------------------------------------- J Jalandhara (ocean lord)
def build_J():
    ch = Char('J', 'Jalandhara')
    C('jal_skin', (0.15, 0.5, 0.5)); C('jal_cloth', (0.05, 0.3, 0.35)); C('sea_glow', (0.4, 1.0, 0.9), 0, 0.3, 0.8); C('sea_foam', (0.75, 0.95, 0.95), 0, 0.3, 0.2)
    pts = humanoid(ch, 'jal_skin', bulk=1.05, chest='bare',
                   armR=(R(-0.65, -0.05, 2.0), R(-0.68, -0.25, 2.2)), armL=(R(0.66, 0.0, 1.8), R(0.75, -0.12, 1.45)))
    robe(ch, ['jal_cloth', 'jal_skin', 'jal_cloth'], z0=1.58, r0=0.34, r1=0.75, n=16, jag=0.3)
    ch.waves((0, 0.1, 0), 1.2, 0.7, ['jal_skin', 'sea_foam', 'jal_cloth'], n=8, seed=21)
    h = head(ch, 'jal_skin', eyes='sea_glow')
    for k in range(9):   # coral crown
        a = -math.pi / 2 + (k - 4) * 0.33
        p = h + V((math.cos(a) * 0.16, math.sin(a) * 0.16, 0.12))
        ch.cone(p, p + V((math.cos(a) * 0.12, math.sin(a) * 0.08, 0.22 + (4 - abs(k - 4)) * 0.04)), 0.035, 'sea_glow', seg=4)
    hair_mane(ch, h, 0.18, 'jal_cloth', n=12, length=0.6, rad=0.06)
    hr = pts['handR']
    trident(ch, hr + V((0, 0, -1.9)), hr + V((0, 0, 1.0)), 'gold', 'gold', 'armR', glow='sea_glow')
    return ch


# ---------------------------------------------------------------- K Kumbhakarna (sleeping giant)
def build_K():
    ch = Char('K', 'Kumbhakarna')
    C('kumbha', (0.38, 0.33, 0.3)); C('kumbha_cl', (0.4, 0.12, 0.3)); C('beard', (0.1, 0.08, 0.07))
    pts = humanoid(ch, 'kumbha', bulk=1.55, stance=0.15, chest='bare', gut=0.6, arm_bulk=1.2, claws=False,
                   armR=(R(-1.0, 0.0, 1.75), R(-1.1, -0.15, 1.3)), armL=(R(1.0, 0.0, 1.8), R(1.1, -0.12, 1.4)))
    skirt(ch, ['kumbha_cl', 'red_dk', 'kumbha_cl'], z0=1.5, z1=0.65, r0=0.55, r1=0.7, n=14, front='red_cloth', front_len=0.45, front_w=0.3)
    h = head(ch, 'kumbha', eyes='eye_gold', r=0.2)
    hair_mane(ch, h, 0.2, 'beard', n=12, length=0.5, rad=0.07)
    for k in range(9):
        a = -math.pi / 2 + (k - 4) * 0.22
        p0 = h + V((math.cos(a) * 0.14, math.sin(a) * 0.14, -0.12))
        ch.tube(bez(p0, p0 + V((0, -0.06, -0.2)), p0 + V((0, -0.02, -0.38)), 4), [0.06, 0.05, 0.04, 0], 'beard', seg=5)
    ch.lathe(h + V((0, 0, 0.12)), [(0, 0.17), (0.08, 0.18)], 'gold', seg=10)
    # giant drum-mace resting on the ground by the right hand
    hr = pts['handR']
    drum = V((hr.x - 0.25, hr.y - 0.25, 0.45))
    ch.lathe(drum, [(-0.4, 0.38), (-0.3, 0.45), (0, 0.48), (0.3, 0.45), (0.4, 0.38)], 'gold_dk', 'armR', seg=12, rot=Matrix.Rotation(math.pi / 2, 3, 'Y'))
    for s in (-1, 0, 1):
        ch.lathe(drum + V((s * 0.3, 0, 0)), [(-0.04, 0.47), (0.04, 0.47)], 'gold', 'armR', seg=12, rot=Matrix.Rotation(math.pi / 2, 3, 'Y'))
    ch.limb(hr, drum + V((0, 0, 0.4)), 0.06, 0.06, 'gold', 'armR', seg=6, joint=False)
    return ch


# ---------------------------------------------------------------- L Lavanasura (trident)
def build_L():
    ch = Char('L', 'Lavanasura')
    C('lav', (0.5, 0.35, 0.65)); C('lav_cl', (0.3, 0.1, 0.45)); C('lav_glow', (0.8, 0.4, 1), 0, 0.3, 1.0)
    pts = humanoid(ch, 'lav', bulk=1.0, chest='bare',
                   armR=(R(-0.68, -0.05, 1.95), R(-0.72, -0.25, 2.15)), armL=(R(0.65, 0.0, 1.8), R(0.75, -0.12, 1.45)))
    robe(ch, ['lav_cl', 'black', 'lav_cl'], z0=1.58, r0=0.33, r1=0.75, n=16, jag=0.35)
    h = head(ch, 'lav', eyes='lav_glow')
    hair_mane(ch, h, 0.18, 'white', n=16, length=0.7, rad=0.06)
    crown(ch, h + V((0, 0, 0.12)), 0.18, n=7, h=0.18, gem='lav_glow')
    hr = pts['handR']
    trident(ch, hr + V((0, 0, -1.9)), hr + V((0, 0, 1.05)), 'lav_cl', 'lav_glow', 'armR', glow='lav_glow')
    return ch


# ---------------------------------------------------------------- M Mahishasura (buffalo + axe)
def build_M():
    ch = Char('M', 'Mahishasura')
    C('buff', (0.12, 0.1, 0.1)); C('buff_red', (0.45, 0.06, 0.06))
    pts = humanoid(ch, 'buff', bulk=1.3, stance=0.14, legs='hoof', chest='bare', arm_bulk=1.1,
                   armR=(R(-0.85, -0.1, 1.9), R(-1.0, -0.35, 1.7)), armL=(R(0.8, 0.0, 1.8), R(0.9, -0.12, 1.45)))
    skirt(ch, ['buff_red', 'black', 'red_dk'], z0=1.55, z1=0.65, r0=0.42, r1=0.6, n=14, jag=0.3, front='buff_red', front_len=0.5)
    hc = V((0, -0.08, 2.65))
    ch.ell(hc, (0.25, 0.25, 0.25), 'buff')
    ch.ell(hc + V((0, -0.25, -0.08)), (0.17, 0.16, 0.14), 'buff', seg=8, rings=5)
    ch.ell(hc + V((0, -0.36, -0.1)), (0.13, 0.06, 0.09), 'buff_red', seg=8, rings=4)
    for s in (-1, 1):
        ch.ell(hc + V((s * 0.13, -0.2, 0.08)), 0.035, 'eye_red', seg=5, rings=3)
    horns(ch, hc + V((0, 0, 0.12)), 'bone', span=0.75, rise=0.4, curl=0.25, r=0.09, n=7)
    # great axe
    hr = pts['handR']
    top = hr + V((-0.35, -0.25, 0.3))
    ch.limb(hr + V((0.25, 0.2, -0.3)), top, 0.04, 0.04, 'leather', 'armR', seg=6, joint=False)
    for s in (-1, 1):
        c = top + V((0, 0, 0.05)) + V((s * 0.0, 0, 0))
        blade = [c, c + V((-0.45, -0.1, s * 0.3)), c + V((-0.6, -0.12, s * 0.05)), c + V((-0.55, -0.12, -s * 0.25 if False else s * -0.0))]
    ch.ribbon(bez(top + V((0, 0, 0.45)), top + V((-0.75, -0.15, 0.2)), top + V((0, 0, -0.45)), 7), [0.05, 0.25, 0.35, 0.38, 0.35, 0.25, 0.05], V((-1, -0.2, 0)), 'iron', 'armR', thick=0.04)
    ch.ribbon(bez(top + V((0, 0, 0.42)), top + V((-0.92, -0.18, 0.2)), top + V((0, 0, -0.42)), 7), [0.02, 0.06, 0.07, 0.07, 0.07, 0.06, 0.02], V((-1, -0.2, 0)), 'buff_red', 'armR', thick=0.045)
    ch.ell(top, 0.08, 'gold', 'armR', seg=6, rings=4)
    return ch


# ---------------------------------------------------------------- N Narakasura (red king)
def build_N():
    ch = Char('N', 'Narakasura')
    C('naraka', (0.6, 0.15, 0.1)); C('pink_glow', (1.0, 0.3, 0.7), 0, 0.3, 1.0)
    pts = humanoid(ch, 'naraka', bulk=1.1, chest='bare',
                   armR=(R(-0.72, -0.05, 1.85), R(-0.88, -0.2, 1.55)), armL=(R(0.72, -0.05, 1.85), R(0.88, -0.2, 1.55)))
    cape(ch, 'red_cloth', 'red_dk', w0=0.55, w1=1.2, n=9, flare=0.6)
    skirt(ch, ['red_cloth', 'black', 'red_dk'], z0=1.55, z1=0.65, r0=0.34, r1=0.55, n=14, front='red_cloth', front_len=0.4)
    h = head(ch, 'naraka', eyes='pink_glow')
    crown(ch, h + V((0, 0, 0.12)), 0.19, n=9, h=0.28, tall=1.7, gem='pink_glow')
    for k in ('handR', 'handL'):
        ch.flames(pts[k], 0.18, 'fire' if 'fire' in PAL else C('fire', (1, 0.35, 0.05), 0, 0.4, 1.0), 'armR' if k == 'handR' else 'armL', n=4)
    return ch


# ---------------------------------------------------------------- O Oghasura (flood beast)
def build_O():
    ch = Char('O', 'Oghasura')
    C('ogha', (0.1, 0.55, 0.7), 0.1, 0.3); C('ogha_dk', (0.03, 0.25, 0.4)); C('ogha_glow', (0.4, 0.95, 1), 0, 0.3, 0.9)
    pts = humanoid(ch, 'ogha', bulk=1.15, chest='bare', greaves=False, stance=0.1,
                   armR=(R(-0.75, -0.1, 1.85), R(-0.9, -0.3, 1.6)), armL=(R(0.75, -0.1, 1.85), R(0.9, -0.3, 1.6)))
    ch.waves((0, 0, 0), 1.1, 0.75, ['ogha_glow', 'ogha', 'ogha_dk'], n=10, seed=31)
    skirt(ch, ['ogha_dk', 'ogha'], z0=1.55, z1=0.8, r0=0.35, r1=0.5, n=12)
    # dragon-fish head
    hc = V((0, -0.15, 2.62))
    ch.ell(hc, (0.22, 0.28, 0.2), 'ogha')
    ch.ell(hc + V((0, -0.3, -0.05)), (0.16, 0.22, 0.09), 'ogha', seg=8, rings=5)
    ch.ell(hc + V((0, -0.3, -0.16)), (0.15, 0.2, 0.06), 'ogha_dk', seg=8, rings=4)
    for k in range(6):
        for s in (-1, 1):
            ch.cone(hc + V((s * 0.08, -0.45 + k * 0.06, -0.1)), hc + V((s * 0.08, -0.45 + k * 0.06, -0.02)), 0.015, 'bone', seg=3)
    for s in (-1, 1):
        ch.ell(hc + V((s * 0.14, -0.2, 0.1)), 0.04, 'ogha_glow', seg=5, rings=3)
    # dorsal fin spikes along head and back
    for k in range(9):
        p = V((0, -0.05 + k * 0.08, 2.75 - k * 0.12))
        ch.ribbon([p, p + V((0, 0.12, 0.35 - k * 0.02))], [0.15, 0.0], (0, 1, 0), 'ogha_glow', thick=0.02)
    for s in (-1, 1):
        for k in range(4):
            p = hc + V((s * 0.2, 0.05, 0.0 - k * 0.05))
            ch.ribbon([p, p + V((s * 0.35, 0.15, 0.15 - k * 0.12))], [0.1, 0], (0, 0, 1), 'ogha_glow', thick=0.015)
    return ch


# ---------------------------------------------------------------- P Putana (poison witch)
def build_P():
    ch = Char('P', 'Putana')
    C('putana', (0.55, 0.57, 0.5)); C('put_cl', (0.12, 0.13, 0.1)); C('poison', (0.6, 1, 0.1), 0, 0.4, 1.0)
    pts = humanoid(ch, 'putana', bulk=0.82, chest='bare', pauldrons=False, greaves=False, claws=True,
                   armR=(R(-0.55, 0.0, 1.85), R(-0.62, -0.15, 1.55)), armL=(R(0.6, -0.1, 2.0), R(0.75, -0.3, 2.15)))
    for s in (-1, 1):
        ch.ell(V((s * 0.13, -0.18, 2.05)), (0.12, 0.1, 0.11), 'putana')
    ch.ribbon([V((-0.3, -0.2, 2.15)), V((0, -0.27, 2.02)), V((0.3, -0.2, 2.15))], 0.08, (0, 0, 1), 'gold', thick=0.03)
    robe(ch, ['put_cl', 'black', 'put_cl', 'poison'], z0=1.58, r0=0.3, r1=0.8, n=18, jag=0.4)
    h = head(ch, 'putana', eyes='poison', r=0.15, brow=False)
    hair_mane(ch, h, 0.16, 'black', n=20, length=0.9, spread=1.4, up=0.4, rad=0.05)
    for k, g in (('handL', 'armL'), ('handR', 'armR')):
        ch.ell(pts[k], 0.1, 'poison', g, seg=8, rings=5)
        ch.flames(pts[k], 0.25, 'poison', g, n=5, seed=len(k) + 3)
    ch.wisps((0, 0, 0.02), 0.8, 0.5, 'poison', n=7, seed=12)
    return ch


# ---------------------------------------------------------------- Q Qalasura (time wraith)
def build_Q():
    ch = Char('Q', 'Qalasura')
    C('q_cl', (0.2, 0.1, 0.32)); C('q_cl2', (0.35, 0.18, 0.5)); C('q_glow', (0.75, 0.5, 1), 0, 0.3, 1.0); C('sand', (1.0, 0.75, 0.4), 0, 0.5, 0.8)
    pts = humanoid(ch, 'q_cl', bulk=0.95, chest='plate', plate='q_cl2', skin2='black',
                   armR=(R(-0.62, 0.0, 1.85), R(-0.72, -0.15, 1.5)), armL=(R(0.66, -0.05, 1.85), R(0.8, -0.25, 1.65)))
    robe(ch, ['q_cl', 'q_cl2', 'black'], z0=1.6, r0=0.35, r1=0.9, n=18, jag=0.35)
    cape(ch, 'q_cl', 'q_cl2', w0=0.5, w1=1.1, n=8)
    h = V((0, -0.03, 2.62))
    ch.ell(h, (0.2, 0.2, 0.24), 'black')
    ch.ell(h + V((0, 0.04, 0.05)), (0.26, 0.26, 0.32), 'q_cl')
    ch.cone(h + V((0, 0.02, 0.28)), h + V((0, 0.15, 0.5)), 0.15, 'q_cl', seg=8)
    for s in (-1, 1):
        ch.ell(h + V((s * 0.07, -0.2, 0.02)), 0.03, 'q_glow', seg=5, rings=3)
    # clock ring behind
    cc = V((0, 0.45, 2.75))
    ring = [cc + V((math.cos(a) * 0.95, 0, math.sin(a) * 0.95)) for a in [TAU * i / 24 for i in range(25)]]
    ch.tube(ring, 0.035, 'q_glow', seg=5)
    ring2 = [cc + V((math.cos(a) * 0.8, 0, math.sin(a) * 0.8)) for a in [TAU * i / 24 for i in range(25)]]
    ch.tube(ring2, 0.02, 'q_glow', seg=4)
    for k in range(12):
        a = TAU * k / 12
        ch.box(cc + V((math.cos(a) * 0.875, -0.01, math.sin(a) * 0.875)), (0.04, 0.02, 0.12), 'q_glow', rot=Matrix.Rotation(-a + math.pi / 2, 3, 'Y'))
    ch.limb(cc, cc + V((0.0, -0.01, 0.6)), 0.025, 0.01, 'q_glow', seg=4, joint=False)
    ch.limb(cc, cc + V((0.45, -0.01, 0.0)), 0.025, 0.01, 'q_glow', seg=4, joint=False)
    # hourglass in left hand
    hg = pts['handL'] + V((0, -0.05, -0.12))
    ch.lathe(hg, [(-0.18, 0.1), (-0.16, 0.1), (-0.15, 0.08), (0, 0.015), (0.15, 0.08), (0.16, 0.1), (0.18, 0.1)], 'q_glow', 'armL', seg=8)
    ch.lathe(hg, [(-0.14, 0.06), (-0.05, 0.03), (0, 0.0)], 'sand', 'armL', seg=6)
    ch.wisps((0, 0, 0.02), 0.9, 0.6, 'q_glow', n=8, seed=13)
    return ch


# ---------------------------------------------------------------- R Raktabija (blood seed)
def build_R():
    ch = Char('R', 'Raktabija')
    C('rakta', (0.6, 0.04, 0.05)); C('blood', (0.85, 0.02, 0.03), 0.1, 0.2, 0.35)
    pts = humanoid(ch, 'rakta', bulk=1.1, chest='bare', stance=0.1,
                   armR=(R(-0.72, -0.05, 1.85), R(-0.85, -0.2, 1.55)), armL=(R(0.72, -0.05, 1.85), R(0.85, -0.2, 1.55)))
    skirt(ch, ['red_dk', 'blood', 'rakta'], z0=1.55, z1=0.4, r0=0.34, r1=0.6, n=16, jag=0.35)
    h = head(ch, 'rakta', eyes='eye_gold')
    crown(ch, h + V((0, 0, 0.12)), 0.18, n=9, h=0.3, color='rakta', gem='blood')
    rng = random.Random(77)
    for i in range(26):   # dripping streams and splashes
        a = rng.random() * TAU
        r0 = rng.uniform(0.25, 0.5)
        z0 = rng.uniform(0.6, 2.3)
        p0 = V((math.cos(a) * r0, math.sin(a) * r0 * 0.7, z0))
        p1 = p0 + V((math.cos(a) * 0.15, math.sin(a) * 0.1, -rng.uniform(0.2, 0.6)))
        ch.tube([p0, p0.lerp(p1, 0.5) + V((0, 0, 0.03)), p1], [0.035, 0.03, 0.0], 'blood', seg=4)
    for i in range(12):
        a = TAU * i / 12 + rng.random()
        r = rng.uniform(0.4, 1.1)
        ch.ell(V((math.cos(a) * r, math.sin(a) * r, 0.01)), (rng.uniform(0.12, 0.3), rng.uniform(0.1, 0.25), 0.02), 'blood', seg=8, rings=3)
    return ch


# ---------------------------------------------------------------- S Shumbha (golden general)
def build_S():
    ch = Char('S', 'Shumbha')
    C('shumbha', (0.62, 0.42, 0.25))
    pts = humanoid(ch, 'shumbha', bulk=1.15, chest='bare',
                   armR=(R(-0.8, -0.1, 1.95), R(-1.05, -0.3, 1.85)), armL=(R(0.8, -0.1, 1.95), R(1.05, -0.3, 1.85)))
    cape(ch, 'red_cloth', 'red_dk', w0=0.55, w1=1.3, n=9, flare=0.65)
    skirt(ch, ['red_cloth', 'gold_dk', 'red_dk'], z0=1.55, z1=0.6, r0=0.34, r1=0.55, n=14, front='red_cloth', front_len=0.35)
    h = head(ch, 'shumbha', eyes='eye_gold')
    ch.ell(h + V((0, 0.02, 0.08)), (0.19, 0.2, 0.17), 'gold')   # helm
    horns(ch, h + V((0, 0, 0.14)), 'gold', span=0.4, rise=0.35, curl=0.12, r=0.06)
    hair_mane(ch, h, 0.17, 'gold_dk', n=8, length=0.4, rad=0.05)
    return ch


# ---------------------------------------------------------------- T Tadaka (forest ogress)
def build_T():
    ch = Char('T', 'Tadaka')
    C('tadaka', (0.32, 0.45, 0.25)); C('bark', (0.25, 0.18, 0.1)); C('moss', (0.18, 0.28, 0.1))
    pts = humanoid(ch, 'tadaka', bulk=1.2, chest='bare', stance=0.14, arm_bulk=1.15, pauldrons=False,
                   armR=(R(-0.8, -0.05, 1.8), R(-0.95, -0.2, 1.45)), armL=(R(0.8, -0.05, 1.8), R(0.95, -0.2, 1.45)))
    skirt(ch, ['bark', 'moss', 'black'], z0=1.55, z1=0.55, r0=0.38, r1=0.6, n=16, jag=0.35)
    for k in range(6):   # skull belt
        a = -math.pi / 2 + (k - 2.5) * 0.4
        p = V((math.cos(a) * 0.4, math.sin(a) * 0.32, 1.55))
        ch.ell(p, (0.07, 0.07, 0.08), 'bone', seg=6, rings=4)
        for s in (-1, 1):
            ch.ell(p + V((s * 0.025, -0.06, 0.01)), 0.015, 'black', seg=4, rings=3)
    h = head(ch, 'tadaka', eyes='eye_gold', r=0.18)
    hair_mane(ch, h, 0.2, 'black', n=24, length=0.8, spread=1.6, up=0.8, rad=0.07)
    rng = random.Random(5)
    for k in range(8):   # branches on the shoulders and back
        s = -1 if k % 2 else 1
        p0 = V((s * rng.uniform(0.2, 0.45), 0.15, 2.25))
        p1 = p0 + V((s * rng.uniform(0.1, 0.4), rng.uniform(0.1, 0.3), rng.uniform(0.4, 0.8)))
        ch.limb(p0, p1, 0.04, 0.012, 'bark', seg=5, joint=False)
        ch.limb(p0.lerp(p1, 0.6), p1 + V((s * 0.2, 0, 0.05)), 0.02, 0.005, 'bark', seg=4, joint=False)
    # crawling root-beast at the feet (simple quadruped)
    base = V((0.75, -0.2, 0))
    ch.ell(base + V((0, 0, 0.45)), (0.25, 0.45, 0.22), 'moss', seg=8, rings=5)
    ch.ell(base + V((0, -0.5, 0.5)), (0.15, 0.2, 0.14), 'moss', seg=8, rings=5)
    for sx in (-1, 1):
        for sy in (-1, 1):
            ch.limb(base + V((sx * 0.15, sy * 0.3, 0.4)), base + V((sx * 0.25, sy * 0.35, 0.0)), 0.06, 0.04, 'bark', seg=5)
    return ch


# ---------------------------------------------------------------- U Upasunda (mace brother)
def build_U():
    ch = Char('U', 'Upasunda')
    C('upa', (0.48, 0.3, 0.2))
    pts = humanoid(ch, 'upa', bulk=1.15, chest='bare', stance=0.14,
                   armR=(R(-0.8, -0.05, 1.85), R(-0.95, -0.2, 1.5)), armL=(R(0.72, -0.05, 1.85), R(0.85, -0.2, 1.5)))
    skirt(ch, ['red_cloth', 'red_dk', 'gold_dk'], z0=1.55, z1=0.6, r0=0.36, r1=0.55, n=14, front='red_cloth', front_len=0.45)
    h = head(ch, 'upa', eyes='eye_gold')
    hair_mane(ch, h, 0.18, 'black', n=18, length=0.8, rad=0.08)
    hr = pts['handR']
    ball = V((hr.x - 0.45, hr.y - 0.2, 0.42))
    ch.limb(hr, ball, 0.04, 0.04, 'gold', 'armR', seg=6, joint=False)
    ch.ell(ball, 0.42, 'gold', 'armR', seg=12, rings=8)
    for d in fib_dirs(22):
        ch.cone(ball + d * 0.38, ball + d * 0.58, 0.07, 'gold_dk', 'armR', seg=4)
    return ch


# ---------------------------------------------------------------- V Vritra (drought dragon)
def build_V():
    ch = Char('V', 'Vritra')
    C('vritra', (0.08, 0.17, 0.42), 0.3, 0.4); C('vritra_belly', (0.75, 0.6, 0.25), 0.6, 0.4); C('volt', (0.5, 0.7, 1), 0, 0.3, 1.0)
    path = []
    for i in range(34):
        t = i / 33
        a = t * TAU * 1.6
        rr = 1.0 - 0.35 * t
        z = 0.25 + max(0, t - 0.62) * 6.5
        path.append(V((math.cos(a) * rr, math.sin(a) * rr * 0.8 + 0.2, z)))
    path.append(path[-1] + V((0, -0.3, 0.25)))
    rad = [0.05 + 0.3 * math.sin(math.pi * min(1, i / 30)) ** 0.5 for i in range(len(path))]
    rad[-1] = 0.22; rad[-2] = 0.26
    SPLIT = 22   # coil on the ground = static body; the rising neck + head sway on their own pivot
    belly = [p + V((0, 0, -r * 0.35)) for p, r in zip(path, rad)]
    ch.tube(path[:SPLIT + 1], rad[:SPLIT + 1], 'vritra', seg=10)
    ch.tube(belly[6:SPLIT + 1], [r * 0.7 for r in rad[6:SPLIT + 1]], 'vritra_belly', seg=8)
    for i in range(3, SPLIT, 2):   # dorsal spines
        p = path[i]
        ch.cone(p + V((0, 0, rad[i] * 0.8)), p + V((0, 0, rad[i] + 0.28)), 0.06, 'gold', seg=4)
    ch.body_group = 'upper'
    ch.pivots['upper'] = path[SPLIT].copy()
    ch.tube(path[SPLIT - 1:], rad[SPLIT - 1:], 'vritra', seg=10)
    ch.tube(belly[SPLIT - 1:], [r * 0.7 for r in rad[SPLIT - 1:]], 'vritra_belly', seg=8)
    for i in range(SPLIT + 1 if SPLIT % 2 == 0 else SPLIT, len(path) - 2, 2):
        p = path[i]
        ch.cone(p + V((0, 0, rad[i] * 0.8)), p + V((0, 0, rad[i] + 0.28)), 0.06, 'gold', seg=4)
    hd = path[-1]
    ch.ell(hd + V((0, -0.2, 0.0)), (0.22, 0.4, 0.18), 'vritra', seg=10, rings=6)
    ch.ell(hd + V((0, -0.45, -0.12)), (0.17, 0.3, 0.07), 'vritra_belly', seg=8, rings=4)
    for k in range(5):
        for s in (-1, 1):
            ch.cone(hd + V((s * 0.1, -0.55 + k * 0.08, -0.1)), hd + V((s * 0.1, -0.55 + k * 0.08, -0.22)), 0.02, 'bone', seg=3)
    for s in (-1, 1):
        ch.ell(hd + V((s * 0.14, -0.3, 0.1)), 0.04, 'volt', seg=5, rings=3)
        ch.tube(bez(hd + V((s * 0.12, 0.05, 0.12)), hd + V((s * 0.3, 0.35, 0.4)), hd + V((s * 0.25, 0.7, 0.35)), 5), [0.05, 0.045, 0.035, 0.02, 0], 'gold', seg=5)
        ch.tube(bez(hd + V((s * 0.18, -0.55, -0.08)), hd + V((s * 0.45, -0.65, -0.2)), hd + V((s * 0.6, -0.5, -0.5)), 5), [0.02, 0.018, 0.015, 0.01, 0], 'gold', seg=4)
    ch.body_group = 'body'
    for k in range(6):
        a = TAU * k / 6
        ch.lightning(V((math.cos(a) * 0.7, math.sin(a) * 0.6, 0.3)), V((math.cos(a) * 1.3, math.sin(a) * 1.1, 1.5 + (k % 3) * 0.4)), 'volt', n=5, jitter=0.15, seed=k, r=0.02)
    return ch


# ---------------------------------------------------------------- W Wyala (lion-serpent)
def build_W():
    ch = Char('W', 'Wyala')
    C('lion', (0.8, 0.55, 0.2), 0.3, 0.5); C('lion_mane', (0.95, 0.68, 0.15), 0.2, 0.6)
    pts = humanoid(ch, 'lion', bulk=1.15, legs='lion', chest='plate', plate='gold_dk', stance=0.15,
                   armR=(R(-0.8, -0.1, 1.85), R(-0.92, -0.35, 1.6)), armL=(R(0.8, -0.1, 1.85), R(0.92, -0.35, 1.6)))
    skirt(ch, ['gold_dk', 'lion', 'gold'], z0=1.55, z1=0.8, r0=0.36, r1=0.5, n=12)
    hc = V((0, -0.1, 2.65))
    ch.ell(hc, (0.24, 0.25, 0.24), 'lion')
    ch.ell(hc + V((0, -0.22, -0.08)), (0.16, 0.14, 0.13), 'lion', seg=8, rings=5)
    ch.ell(hc + V((0, -0.3, -0.18)), (0.13, 0.1, 0.06), 'mouth', seg=8, rings=4)
    for s in (-1, 1):
        ch.ell(hc + V((s * 0.12, -0.22, 0.08)), 0.035, 'arrow_glow' if 'arrow_glow' in PAL else 'eye_gold', seg=5, rings=3)
        ch.cone(hc + V((s * 0.07, -0.34, -0.12)), hc + V((s * 0.07, -0.35, -0.24)), 0.025, 'bone', seg=3)
    for i in range(26):   # big mane
        a = TAU * i / 26
        d = V((math.cos(a), 0.4, math.sin(a))).normalized()
        p0 = hc + V((math.cos(a) * 0.18, 0.05, math.sin(a) * 0.2))
        ch.cone(p0, p0 + d * (0.45 + (i % 3) * 0.1) + V((0, 0.1, 0)), 0.09, 'lion_mane', seg=5, smooth=True)
    # serpent tail curling forward on the right
    tail = bez(V((0, 0.3, 1.4)), V((-0.9, 0.8, 0.2)), V((-1.1, -0.2, 0.25)), 9, V((-0.75, -0.25, 0.8)))
    ch.tube(tail, [0.14 - 0.012 * i for i in range(9)], 'lion', seg=8)
    for p in tail[1:-1]:
        ch.cone(p + V((0, 0, 0.08)), p + V((0, 0, 0.22)), 0.04, 'gold', seg=4)
    return ch


# ---------------------------------------------------------------- X Akshasura (many heads)
def build_X():
    ch = Char('X', 'Akshasura')
    C('aksha', (0.45, 0.52, 0.68)); C('aksha_cl', (0.18, 0.22, 0.42)); C('ghost', (0.6, 0.8, 1.0), 0, 0.4, 0.6)
    pts = humanoid(ch, 'aksha', bulk=1.05, chest='bare',
                   armR=(R(-0.8, -0.1, 2.0), R(-1.05, -0.25, 1.95)), armL=(R(0.8, -0.1, 2.0), R(1.05, -0.25, 1.95)))
    cape(ch, 'aksha_cl', 'black', w0=0.5, w1=1.25, n=9, flare=0.6)
    robe(ch, ['aksha_cl', 'aksha', 'aksha_cl'], z0=1.58, r0=0.33, r1=0.7, n=16, jag=0.3)
    h = head(ch, 'aksha', eyes='ghost')
    crown(ch, h + V((0, 0, 0.12)), 0.17, n=7, h=0.15, gem='ghost')
    for k in range(6):   # spectral heads arcing behind
        a = math.pi * (0.15 + 0.7 * k / 5)
        p = V((math.cos(a) * 0.62, 0.25, 2.6 + math.sin(a) * 0.45))
        ch.limb(V((math.cos(a) * 0.25, 0.15, 2.3)), p, 0.06, 0.06, 'aksha', seg=6, joint=False)
        ch.ell(p, (0.13, 0.13, 0.15), 'ghost', seg=8, rings=5)
        for s in (-1, 1):
            ch.ell(p + V((s * 0.05, -0.12, 0.02)), 0.022, 'eye_red', seg=4, rings=3)
        crown(ch, p + V((0, 0, 0.1)), 0.11, n=5, h=0.1, gem='ghost')
    return ch


# ---------------------------------------------------------------- Y Yatudhana (night rakshasa)
def build_Y():
    ch = Char('Y', 'Yatudhana')
    C('yatu', (0.16, 0.08, 0.2)); C('yatu_cl', (0.08, 0.03, 0.1)); C('violet', (0.7, 0.25, 1), 0, 0.3, 1.0)
    pts = humanoid(ch, 'yatu', bulk=1.15, chest='bare', stance=0.15, plate='yatu_cl',
                   armR=(R(-0.8, -0.05, 1.8), R(-0.95, -0.2, 1.45)), armL=(R(0.8, -0.05, 1.8), R(0.95, -0.2, 1.45)))
    skirt(ch, ['yatu_cl', 'black', 'yatu'], z0=1.55, z1=0.5, r0=0.36, r1=0.62, n=16, jag=0.35, front='yatu_cl', front_len=0.4)
    h = head(ch, 'yatu', eyes='violet')
    horns(ch, h + V((0, 0, 0.12)), 'yatu', span=0.35, rise=0.42, curl=0.12, r=0.06)
    hair_mane(ch, h, 0.18, 'black', n=14, length=0.6, rad=0.06)
    for k, g in (('handR', 'armR'), ('handL', 'armL')):
        ch.flames(pts[k], 0.22, 'violet', g, n=5, seed=len(k) + 7)
    ch.wisps((0, 0, 0.02), 1.0, 0.9, 'violet', n=10, seed=14, width=0.14)
    ch.wisps((0, 0.1, 1.9), 0.55, 0.7, 'violet', n=6, seed=15, width=0.1)
    return ch


BUILDERS = [build_A, build_B, build_C, build_D, build_E, build_F, build_G, build_H, build_I, build_J,
            build_K, build_L, build_M, build_N, build_O, build_P, build_Q, build_R, build_S, build_T,
            build_U, build_V, build_W, build_X, build_Y]
