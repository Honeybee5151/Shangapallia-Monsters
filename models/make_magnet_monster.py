"""Makes the magnet monster (its name a placeholder for now): models/magnet_monster.bbmodel. Run from anywhere:

    python models/make_magnet_monster.py

Two magnets, far too big for the rest of it, on the ends of two branches that go out and up from a small square
body of dark metal, as one stands with arms out (a t-pose), and bent forward at their ends; on two legs of the same
metal; body and legs scarred all over with x-marks, in no order, wrapping round them. Now the magnets are of opposite charges, and now of the same: it turns their charge as it
wills, and so presses one down. It has no head; but when its magnets come together, standing up over it edge to
edge, they look very like one, far too big. Apart, it is spiky between them: rows of steel spikes along the sides
of them that meet; and those make its bite deadly. Its magnets are out before its body, as a snapping turtle's jaws
are: it snaps them shut on one, crushing them and piercing them with its spikes at once.

Its magnets: the right one red, the left one blue, each with its pole of bare steel inward; and on each an eye, of
the other charge than its magnet's: on the red, a blue eye; on the blue, a red one. Each magnet is on a bone of its
own (magnet_r, magnet_l), and over each, on bones of their own (charge_r, charge_l), the same magnet in the other
colour, its eye in the other colour too: shown, it is that magnet's charge turned, and its eye with it.

Animations: idle (it stands, humming; it turns a charge, and its magnets fly apart, the same; turns it back, and
they snap together, opposite, into its head), walk, press (it comes up to one, turns its charge, and presses them
down to their knees; leans over them, its magnets open about their head, spikes and all, and snaps them shut; and
stands over them, its head made).
Front is -z. The texture has two pixels to a model pixel, and is in the model.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bestiary import *

# ---- its stuff: dark metal, scarred all over with x-marks; the magnets red and blue, their poles bare steel -------
def scars(name, colour, n=16):
    """x-marks on it, no two alike and in no order, as scars are: some small, some long, some lopsided, an arm of one
    longer than the other; some running off its edge, as if they went on round it; a darker line beside each."""
    r = random.Random(name + 'scars'); ox, oy = ORIGIN[name]
    dark = shade(colour, -46)
    def line(x0, y0, dx, dy, n_):
        for i in range(n_):
            x, y = (x0 + dx * i) % P, y0 + dy * i + (1 if r.random() < 0.15 else 0)
            if 0 <= y < P:
                px[ox + x, oy + y] = jit(colour, 6, r)
                if 0 <= y + 1 < P and r.random() < 0.6: px[ox + x, oy + y + 1] = jit(dark, 3, r)
    for _ in range(n):
        x, y = r.randrange(P), r.randrange(-4, P - 4)
        a1, a2 = r.randint(3, 11), r.randint(3, 11)          # (each arm its own length)
        line(x, y, 1, 1, a1)
        line(x + a1 - 1 + r.randint(-1, 1), y + (a1 - a2) // 2, -1, 1, a2)

METAL = (64, 66, 72)                                    # (dark metal)
flat('metal', METAL, [shade(METAL, -10), shade(METAL, 10)], 3, 160); scars('metal', (128, 124, 126))
flat('metal_dark', (42, 44, 48), [(34, 36, 40), (54, 56, 60)], 3, 120); scars('metal_dark', (100, 96, 98), 8)
RED, BLUE = (196, 40, 38), (44, 82, 196)
flat('red', RED, [shade(RED, -22), shade(RED, 16)], 4, 120)
flat('blue', BLUE, [shade(BLUE, -22), shade(BLUE, 18)], 4, 120)
flat('steel', (176, 180, 186), [(150, 154, 160), (204, 206, 210)], 3, 120)
flat('pole', (58, 60, 64), [(44, 46, 50), (74, 76, 80)], 3, 80)
flat('eye_white', (226, 224, 214), [(206, 204, 196)], 2, 40)
flat('iris_red', (236, 64, 52), [(255, 120, 100), (176, 30, 28)], 3, 60)
flat('iris_blue', (64, 120, 250), [(130, 176, 255), (36, 70, 180)], 3, 60)
flat('pupil', (16, 14, 18), [(30, 28, 34)], 2, 20)

m = Model('magnet_monster')
m.bone('root', None, (0, 0, 0))
HIP, SHOULDER = 12.0, 23.0
# its body: a small square of metal, a darker band about its middle, its neck a stub between the magnets
m.bone('body', 'root', (0, HIP, 0))
m.cube('body', 'body', (-3.5, HIP, -2), (3.5, SHOULDER, 2), 'metal')
m.cube('body', 'band', (-3.7, HIP + 4, -2.2), (3.7, HIP + 5.4, 2.2), 'metal_dark')
m.cube('body', 'hips', (-3.2, HIP - 0.6, -1.6), (3.2, HIP + 0.4, 1.6), 'metal_dark')
# its branches: two, out of its shoulders and up, as one stands with arms out (a t-pose), and at the end of each
# bent forward, out before its body, as a snapping turtle's jaws are. Its magnets on their ends: far bigger than the
# body they are set on, the coloured body of each outward, a bare steel pole inward; and along the side of each that
# meets the other's (its top, at rest), a row of steel spikes. Each turns on its branch's end so that, swung up, the
# two stand side by side, edge to edge: a head.
SIDE = {'r': 1, 'l': -1}
COLOUR = {'r': 'red', 'l': 'blue'}
OTHER = {'r': 'blue', 'l': 'red'}
BX = 7.0                                            # (how far out each branch's end is from its middle)
MS = SHOULDER + 3.0                                 # (how high: its magnets' undersides a pixel below)
DX = BX - 3.2                                       # (all of a magnet, so far out from where it would sit at a shoulder)
TOP = MS + 6.5                                      # (the magnets' tops: the sides that meet)
PIVOT_Y = TOP - BX                                  # (as far below their tops as the branches' ends are from the
                                                    # middle: so that, swung straight up, their tops meet in the middle)
MAG = {'r': (0, 0, 8), 'l': (0, 0, -8)}             # (at rest: each tipped up a little outward)
FZ = -7.5                                           # (out before its body: their middle so far forward of its body's)
def magnet(bone, side, mat):
    s = SIDE[side]
    def box(name, x0, y0, x1, y1, z, material):
        m.cube(bone, name, (s * (x0 + DX), y0, FZ - z), (s * (x1 + DX), y1, FZ + z), material)
    box('magnet', 4.6, MS - 1, 17, TOP, 3.4, mat)                               # (the coloured body of it)
    box('cap', 16.6, MS - 1.4, 17.6, TOP, 3.8, mat)                             # (its outer end, a lip)
    box('pole', 2.6, MS - 0.6, 4.8, TOP - 0.3, 3.0, 'steel')                   # (its pole, bare steel)
def spikes(bone, side):
    """A row of steel spikes along its top, each a little pyramid; the two rows set between each other, so that
    when the magnets meet, each one's spikes go home in the other."""
    s = SIDE[side]
    for k, x in enumerate((5.6, 8.4, 11.2, 14.0, 16.2)):
        z = 1.6 if (k % 2 == 0) == (side == 'r') else -1.6
        z += FZ; x += DX
        m.cube(bone, 'spike', (s * (x - 0.9), TOP, z - 0.9), (s * (x + 0.9), TOP + 1.1, z + 0.9), 'steel')
        m.cube(bone, 'spike', (s * (x - 0.5), TOP + 1.1, z - 0.5), (s * (x + 0.5), TOP + 2.2, z + 0.5), 'steel')
        m.cube(bone, 'spike_tip', (s * (x - 0.2), TOP + 2.2, z - 0.2), (s * (x + 0.2), TOP + 3.0, z + 0.2), 'pole')
def eye(bone, side, iris, z0):
    """Its eye, on the front of the magnet, toward its pole: white, the iris of the other charge, a black pupil."""
    s = SIDE[side]; z0 += FZ; d = DX
    m.cube(bone, 'eye', (s * (6.0 + d), MS + 0.6, z0 - 0.12), (s * (11.0 + d), MS + 5.0, z0), 'eye_white')
    m.cube(bone, 'iris', (s * (7.0 + d), MS + 1.2, z0 - 0.2), (s * (10.0 + d), MS + 4.4, z0 - 0.1), iris)
    m.cube(bone, 'pupil', (s * (7.9 + d), MS + 2.0, z0 - 0.28), (s * (9.1 + d), MS + 3.6, z0 - 0.18), 'pupil')
RISE = math.degrees(math.atan2(PIVOT_Y - SHOULDER + 0.6, BX - 3.4))     # (how steeply each branch goes up)
BRANCH = math.hypot(PIVOT_Y - SHOULDER + 0.6, BX - 3.4)                 # (and how long it is)
for side, s in SIDE.items():
    m.cube('body', 'shoulder', (s * 3.6, SHOULDER - 1.6, -1.8), (s * 2.0, SHOULDER + 0.8, 1.8), 'metal_dark')
    # (its branch: a rod of its dark metal, out of the shoulder and up; then, at its end, forward to the magnet)
    m.bone('branch_' + side, 'body', (s * 3.4, SHOULDER - 0.6, 0), (0, 0, s * RISE))
    m.cube('branch_' + side, 'branch', (s * 3.0, SHOULDER - 1.4, -0.8), (s * (3.4 + BRANCH + 0.6), SHOULDER + 0.2, 0.8), 'metal')
    m.cube('body', 'branch_fore', (s * (BX - 0.8), PIVOT_Y - 0.8, FZ + 3.2), (s * (BX + 0.8), PIVOT_Y + 0.8, 0.6), 'metal')
    m.cube('body', 'hinge', (s * (BX - 1.1), PIVOT_Y - 1.1, FZ + 2.6), (s * (BX + 1.1), PIVOT_Y + 1.1, FZ + 3.6), 'metal_dark')
    m.bone('magnet_' + side, 'body', (s * BX, PIVOT_Y, FZ), MAG[side])
    magnet('magnet_' + side, side, COLOUR[side])
    spikes('magnet_' + side, side)
    eye('magnet_' + side, side, 'iris_' + OTHER[side], -3.42)
    # (its charge turned: the same magnet in the other colour over it, hidden until then)
    m.bone('charge_' + side, 'magnet_' + side, (s * BX, PIVOT_Y, FZ))
    m.cube('charge_' + side, 'turned', (s * (4.5 + DX), MS - 1.1, FZ - 3.5), (s * (17.1 + DX), TOP, FZ + 3.5), OTHER[side])
    m.cube('charge_' + side, 'turned_cap', (s * (16.5 + DX), MS - 1.5, FZ - 3.9), (s * (17.7 + DX), TOP, FZ + 3.9), OTHER[side])
    eye('charge_' + side, side, 'iris_' + COLOUR[side], -3.8)
# its legs: two of metal, straight and thin, marked as it is, a foot of darker metal under each
for side, s in SIDE.items():
    m.bone('leg_' + side, 'root', (s * 1.8, HIP, 0))
    m.cube('leg_' + side, 'leg', (s * 0.8, 1.2, -1), (s * 2.8, HIP, 1), 'metal')
    m.cube('leg_' + side, 'knee', (s * 0.6, 6, -1.2), (s * 3.0, 7.2, 1.2), 'metal_dark')
    m.cube('leg_' + side, 'foot', (s * 0.4, 0, -2.4), (s * 3.2, 1.2, 1.4), 'metal_dark')

def tidy(anim):
    """(of two keys at one time on a track, the one put in last stands; and in time's order)"""
    for k, v in anim.items():
        last = {}
        for t, val in v: last[round(t, 4)] = val
        anim[k] = sorted(last.items())
    return anim
def mag(side, z=0, y=0, x=0):
    """A magnet's turn: from rest, tipped z degrees down and outward (negative: up, toward the other), swung y
    degrees forward, and x about its length."""
    s = SIDE[side]
    return (x, s * y, MAG[side][2] - s * z)
APART = 22          # (the same charge: pushed off each other, down and out)
OPEN = -42          # (open wide, raised: its spikes bared between)
JOIN = -82          # (swung straight up, edge to edge: its head)
def charge(*spans, length):
    """A magnet's charge, turned through each (start, end) span: the other colour shown over it."""
    return shown(*spans, length=length) if spans else [(0, 0), (length, 0)]
def hum(t0, t1, by=0.25, step=0.1, at=(0, 0, 0)):
    """It hums: the whole of it trembling a hair, side to side."""
    out, t, k = [], t0, 0
    while t < t1 - 1e-6:
        out.append((round(t, 3), (at[0] + (by if k % 2 else -by), at[1], at[2]))); t += step; k += 1
    return out + [(t1, at)]
def steps(tracks, times, swing=24):
    """Its legs, stepping stiffly at each of those times (the first and last standing)."""
    for k, t in enumerate(times):
        a = 0 if k in (0, len(times) - 1) else (swing if k % 2 else -swing)
        tracks.setdefault('leg_r', []).append((t, (a, 0, 0))); tracks.setdefault('leg_l', []).append((t, (-a, 0, 0)))

# -- it stands, humming; it turns a charge, and its magnets fly apart; turns it back, and they snap into its head ----
IDLE = 5.6
idle = {'root@': hum(0, IDLE),
        'charge_l#': charge((1.2, 2.4), length=IDLE),          # (both red: the same; they push each other off)
        'charge_r#': charge((4.2, 5.0), length=IDLE),          # (both blue)
        'body': keys(0, (0, 0, 0), 1.2, (0, 0, 0), 1.35, (-6, 0, 0), 1.6, (0, 0, 0), 2.4, (0, 0, 0), 2.55, (5, 0, 0),
                     2.75, (0, 0, 0), IDLE, (0, 0, 0))}
for side in SIDE:
    idle['magnet_' + side] = keys(0, mag(side), 1.2, mag(side), 1.32, mag(side, APART + 4), 1.5, mag(side, APART),
                                  2.4, mag(side, APART), 2.55, mag(side, JOIN - 3), 2.7, mag(side, JOIN),      # (snap: a head)
                                  3.8, mag(side, JOIN), 4.2, mag(side, JOIN), 4.32, mag(side, APART + 4),
                                  4.5, mag(side, APART), 5.0, mag(side, APART), 5.3, mag(side), IDLE, mag(side))

# -- it walks: stiffly, its legs straight, its great magnets rocking as it goes --------------------------------------
WALK = 1.6
walk = {'root@': [], 'body': []}
for k in range(5):
    t = k * WALK / 4; a = 24 if k % 2 == 0 else -24
    walk.setdefault('leg_r', []).append((t, (a, 0, 0))); walk.setdefault('leg_l', []).append((t, (-a, 0, 0)))
    walk['root@'].append((t, (0, 0, 0)))
    walk['body'].append((t, (0, 0, 5 if k % 2 else -5)))
    if k < 4: walk['root@'].append((t + WALK / 8, (0, 0.8, 0)))
for side in SIDE:
    walk['magnet_' + side] = [(k * WALK / 4, mag(side, 4 if (k % 2) == (side == 'r') else -4)) for k in range(5)]

# -- it comes up to one, presses them to their knees, leans over them and snaps its magnets shut on their head ---------
PRESS = 9.6
AT = -26                                   # (where they stand: before it)
person(m, 'pressed', (0, 0, AT), yaw=180, parent=None)
NEAR = -4                                 # (where it stops: before them)
LEAN = -54                                 # (how far it bends over them, its magnets about their head)
press = {'prop_pressed#': shown((0, PRESS), length=PRESS)}
steps(press, (0, 0.4, 0.8, 1.2, 1.6))
steps(press, (8.2, 8.55, 8.9, 9.25, PRESS), swing=-20)
press["root@"] = keys(0, (0, 0, 0), 1.6, (0, 0, NEAR), 8.2, (0, 0, NEAR), PRESS, (0, 0, 0))
# (it bends at its hips, its feet where they stand; and jolts as its magnets shut)
press['body'] = keys(0, (0, 0, 0), 3.6, (0, 0, 0), 4.3, (LEAN, 0, 0), 4.4, (LEAN, 0, 0), 4.5, (LEAN - 8, 0, 0),
                     4.7, (LEAN, 0, 0), 5.4, (LEAN, 0, 0), 6.0, (0, 0, 0), PRESS, (0, 0, 0))
# (its charges: the same, pressing them down; opposite again, and its magnets snap together on them)
press['charge_l#'] = charge((2.4, 4.4), length=PRESS)
for side in SIDE:
    press['magnet_' + side] = keys(0, mag(side), 1.6, mag(side), 2.2, mag(side, OPEN), 2.4, mag(side, OPEN),
                                   2.5, mag(side, OPEN + 8), 2.6, mag(side, OPEN), 3.0, mag(side, OPEN + 8),
                                   3.1, mag(side, OPEN), 4.4, mag(side, OPEN), 4.55, mag(side, JOIN),       # (snap)
                                   7.6, mag(side, JOIN), 8.2, mag(side), PRESS, mag(side))
# (they: see it come, and back a step; pressed down, their hands up against it, to their knees; its magnets shut on
# their head, and they go limp; let go, they fall back, and lie there)
press.update({
    'prop_pressed_head': keys(0, 0, 1.0, -16, 2.4, -16, 3.0, 12, 4.4, 12, 4.6, 30, PRESS, 30),
    'prop_pressed_arm_r': keys(0, 0, 1.0, -30, 2.4, -30, 2.8, 170, 4.4, 160, 4.7, 40, 5.4, 10, 6.2, 150, PRESS, 150),
    'prop_pressed_arm_l': keys(0, 0, 1.0, -30, 2.4, -30, 2.8, 170, 4.4, 160, 4.7, 40, 5.4, 10, 6.2, 150, PRESS, 150),
    'prop_pressed_leg_r': keys(0, 0, 2.8, 0, 3.4, -90, 5.4, -90, 6.2, 0, PRESS, 0),
    'prop_pressed_leg_l': keys(0, 0, 2.8, 0, 3.4, -90, 5.4, -90, 6.2, 0, PRESS, 0),
    'prop_pressed_body': keys(0, 0, 2.8, 0, 3.4, 8, 5.4, 8, 6.2, 0, PRESS, 0),
    'prop_pressed': keys(0, (0, 180, 0), 5.4, (0, 180, 0), 6.2, (88, 180, 0), PRESS, (88, 180, 0)),
    # (on their knees: all of them lower by their legs' length, their legs folded back under them)
    'prop_pressed@': keys(0, (0, 0, 0), 1.0, (0, 0, -3), 2.8, (0, 0, -3), 3.4, (0, -9, -3), 5.4, (0, -9, -3),
                          6.2, (0, 2, -3), PRESS, (0, 2, -3))})

# (a charge turned only where an animation says so: else each magnet its own colour, its turned self hidden)
for a, length in ((idle, IDLE), (walk, WALK), (press, PRESS)):
    for side in SIDE: a.setdefault('charge_' + side + '#', charge(length=length))
for a in (idle, walk, press): tidy(a)
m.save({'idle': ('loop', IDLE, idle), 'walk': ('loop', WALK, walk), 'press': ('loop', PRESS, press)})
print('Made', ['magnet_monster'])
