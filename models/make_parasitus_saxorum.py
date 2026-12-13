"""Makes Parasitus saxorum, for the bestiary (models/parasitus_saxorum.bbmodel). Run from anywhere:

    python models/make_parasitus_saxorum.py

A thin worm of no bones, dark red and wet, black eyed, its round mouth ringed with sharp teeth: out of the hole
it has bored and hollowed in a mossy rock, in a long S, tasting the air. The rock is its home; it is drawn far
larger than it is (10 to 15 cm full grown), so that it can be seen.

Animations: idle (it sways, its jaws working now and then), attack (it strikes, its mouth wide: at 0.35s).
Front is -z. The texture has two pixels to a model pixel, and is in the model.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bestiary import *

def rings(name, base, line, every=4, gloss=None):
    """A worm's skin: rings round it, and a wet shine along it."""
    flat(name, base, [shade(base, -12), shade(base, 10)], 3, 260)
    r = random.Random(name + 'rings'); ox, oy = ORIGIN[name]
    for y in range(P):
        for x in range(P):
            if x % every == 0: px[ox + x, oy + y] = jit(line, 3, r)
            elif gloss and y % 16 in (5, 6) and r.random() < 0.7: px[ox + x, oy + y] = jit(gloss, 4, r)

# ---- its stuff: the rock it has hollowed out, and itself, dark red and wet ---------------------------
flat('stone', (112, 110, 106), [(92, 90, 88), (132, 130, 126), (80, 78, 76), (122, 118, 108)], 4, 420)
flat('stone_dark', (88, 86, 84), [(70, 68, 66), (104, 102, 98)], 4, 300)
flat('moss', (72, 104, 52), [(56, 86, 40), (92, 124, 64), (64, 92, 44)], 5, 400)
flat('hole', (16, 12, 12), [(26, 20, 20), (8, 6, 6)], 2, 80)
rings('worm', (112, 22, 30), (70, 12, 18), 4, (170, 70, 76))
veins('worm', (86, 14, 22), 6, 30)
rings('worm_pale', (140, 44, 50), (100, 26, 32), 4)
flat('tooth', (226, 218, 196), [(200, 192, 170), (240, 236, 220)])
flat('eye', (8, 6, 8), [(30, 26, 30)], 2, 30)
flat('dirt', (82, 64, 46), [(66, 50, 36), (98, 78, 56)], 4, 300)

# its mouth: round, the teeth in a ring round the dark of it
MAW, T = (60, 8, 14), (232, 224, 204)
face('face_worm', (112, 22, 30), 4, 4, [(0, 0, 3, 3, (92, 16, 24)), (1, 1, 2, 2, (14, 4, 6)), (0, 0, 0, 0, T), (3, 0, 3, 0, T), (0, 3, 0, 3, T), (3, 3, 3, 3, T)])

# ---- the rock -------------------------------------------------------------------------------------
m = Model('parasitus_saxorum')
m.bone('root', None, (0, 0, 0))
m.bone('rock_home', 'root', (0, 0, 0))
# (the ground it lies on: its own bone, so that the rock lifts off it and leaves it)
m.bone('rock_ground', 'root', (0, 0, 0))
m.cube('rock_ground', 'dirt', (-8, 0, -7.4), (8.6, 0.5, 7.4), 'dirt')
for lo, hi, stuff in (((-7, 0, -6), (7, 6, 6), 'stone'), ((-6, 6, -5), (6.4, 9, 5.4), 'stone'), ((-4.2, 9, -3.6), (4.6, 11, 4), 'stone'),
                      ((-8.2, 0.6, -3.4), (-7, 6.6, 3.8), 'stone_dark'), ((7, 0.4, -4.2), (8.4, 5.6, 2.6), 'stone_dark'),
                      ((-5, 0.4, 6), (4.4, 5.4, 7.2), 'stone_dark'), ((-6.2, 0, -7), (-2.2, 3.4, -6), 'stone'), ((2.6, 0, -6.9), (6.4, 4.2, -6), 'stone_dark'),
                      ((-2.4, 6, -5.8), (3.4, 8.4, -5), 'stone')):
    m.cube('rock_home', 'rock', lo, hi, stuff)
for lo, hi in (((-4.4, 10.8, -3.8), (0.6, 11.6, 1.2)), ((1.4, 10.8, 0.2), (4.8, 11.4, 4.2)), ((-6.6, 8.8, 1), (-3, 9.4, 5.6)),
               ((4, 8.8, -5.2), (6.6, 9.4, -1.6)), ((-8.4, 6.4, -1), (-6.8, 7, 3))):
    m.cube('rock_home', 'moss', lo, hi, 'moss')
# the hole it has made: dark in the rock's face, its edge worn smooth
m.cube('rock_home', 'hole', (-1.6, 2.6, -6.25), (1.6, 5.8, -6.05), 'hole')
for lo, hi in (((-2.2, 5.8, -6.4), (2.2, 6.4, -6.0)), ((-2.2, 2.0, -6.4), (2.2, 2.6, -6.0)), ((-2.2, 2.6, -6.4), (-1.6, 5.8, -6.0)), ((1.6, 2.6, -6.4), (2.2, 5.8, -6.0))):
    m.cube('rock_home', 'rim', lo, hi, 'stone_dark')

# ---- it: out of its hole in a long S, ten soft segments and its head ----------------------------------
# (each segment's turn up and its turn aside, from the one in the hole outward; they add up along it)
SEGS = ((4, 10), (14, 18), (16, 8), (10, -14), (2, -26), (-6, -24), (-12, -6), (-10, 18), (-8, 26), (-6, 18))
SEG_L = 1.9
# (it is on bones of its own, not the rock's, so that the two can be parted: worm_carry, at the rock's pivot,
# goes with the rock when the rock is lifted, and worm, at the hole, moves it in and out)
m.bone('worm_carry', 'root', (0, 0, 0))
# (and worm_roll, at the middle of the ring it curls itself into, to roll away on)
m.bone('worm_roll', 'worm_carry', (0, 4.2, -5.2))
m.bone('worm', 'worm_roll', (0, 4.2, -5.2))
z, parent = -5.2, 'worm'
for i, (up, aside) in enumerate(SEGS):
    name = 'seg%d' % (i + 1)
    w = 0.62 + 0.36 * i / (len(SEGS) - 1)            # (thin where it goes into the rock, thicker towards the head)
    m.bone(name, parent, (0, 4.2, z), (up, aside, 0))
    m.cube(name, 'segment', (-w, 4.2 - w, z - SEG_L - 0.15), (w, 4.2 + w, z), 'worm')
    m.cube(name, 'belly', (-w + 0.2, 4.2 - w - 0.12, z - SEG_L), (w - 0.2, 4.2 - w + 0.3, z - 0.1), 'worm_pale')
    parent, z = name, z - SEG_L
# its head: a little swollen, black eyed, its mouth open on the ring of its teeth
m.bone('head', parent, (0, 4.2, z), (10, 8, 0))
m.cube('head', 'head', (-1.25, 3.0, z - 2.0), (1.25, 5.4, z + 0.1), 'worm')
m.cube('head', 'neck_ring', (-1.1, 3.15, z - 0.5), (1.1, 5.25, z + 0.3), 'worm_pale')
m.bone('eyes', 'head', (0, 4.9, z - 1.4))        # (its eyes on a bone of their own: by day they are not seen)
for s in (1, -1):   # (its eyes: small, black, wet, set to the sides)
    m.cube('eyes', 'eye', (s * 1.05 - 0.3, 4.6, z - 1.7), (s * 1.05 + 0.3, 5.15, z - 1.1), 'eye')
m.cube('head', 'throat', (-0.7, 3.6, z - 2.15), (0.7, 4.8, z - 1.95), 'hole')
m.bone('jaw_top', 'head', (0, 4.6, z - 1.9), (-32, 0, 0))
m.bone('jaw_bot', 'head', (0, 3.8, z - 1.9), (36, 0, 0))
m.cube('jaw_top', 'lip', (-1.25, 4.6, z - 2.9), (1.25, 5.4, z - 1.9), 'worm')
m.cube('jaw_bot', 'lip', (-1.25, 3.0, z - 2.9), (1.25, 3.8, z - 1.9), 'worm')
for x in (-0.85, -0.3, 0.3, 0.85):
    m.cube('jaw_top', 'tooth', (x - 0.14, 4.0, z - 2.8), (x + 0.14, 4.65, z - 2.5), 'tooth')
    m.cube('jaw_bot', 'tooth', (x - 0.14, 3.75, z - 2.8), (x + 0.14, 4.4, z - 2.5), 'tooth')
for s in (1, -1):
    for y in (3.9, 4.5):
        m.cube('jaw_top' if y > 4.2 else 'jaw_bot', 'tooth', (s * 1.0 - 0.13, y - 0.14, z - 2.75), (s * 1.0 + 0.13, y + 0.14, z - 2.3), 'tooth')

# ---- what its scenes need besides it --------------------------------------------------------------------
N = len(SEGS)
LIPS = (0, 4.2, z - 2.9)                       # (the front of its mouth, on the head bone)
REST = {('seg%d' % (i + 1)): (SEGS[i][0], SEGS[i][1], 0) for i in range(N)}
REST['head'] = (10, 8, 0)

def pose_of(turns, moves=None):
    """A pose for where(): the segments' and head's turns (whole), and bones moved."""
    out = {b: (t, (0, 0, 0)) for b, t in turns.items()}
    for b, mv in (moves or {}).items():
        out[b] = (out.get(b, (tuple(m.groups[b]['rotation']), None))[0], mv)
    return out

def segs_at(t_turns):
    """Tracks for the segments and head from [(t, {bone: turn})]: each bone keyed at every time given."""
    out = {}
    for t, turns in t_turns:
        for b, v in turns.items(): out.setdefault(b, []).append((t, v))
    return out

def merge(*dicts):
    out = {}
    for d in dicts:
        for k, v in d.items(): out.setdefault(k, []).extend(v)
    for k in out: out[k].sort(key=lambda kv: kv[0])
    return out

STRAIGHT = {b: (0, 0, 0) for b in REST}
def wiggle(phase, amp=14, up=0):
    """The worm flat, a wave of turns aside going down it."""
    t = {('seg%d' % (i + 1)): (up if i < 2 else 0, amp * math.sin(phase - i * 0.9), 0) for i in range(N)}
    t['head'] = (6, -amp * 0.5 * math.sin(phase - N * 0.9), 0); return t

# -- the hunt: a beetle comes by; it strikes, takes it, and goes in with it -------------------------------
def strike_pose(a, b):
    """Out along the ground from its hole (its first half turned a up), and down on the bug (the rest b down)."""
    t = {('seg%d' % (i + 1)): ((a if i < 5 else -b), SEGS[i][1] * 0.3, 0) for i in range(N)}
    t['head'] = (-30, 0, 0); return t
# (the bite on the ground, 13 pixels out from the rock's face: clear of it)
a, d = min(((a, b) for a in range(-10, 30, 2) for b in range(0, 40, 2)),
           key=lambda ab: abs(where(m, 'head', LIPS, pose_of(strike_pose(*ab)))[1] - 1.2) + abs(where(m, 'head', LIPS, pose_of(strike_pose(*ab)))[2] + 19))
STRIKE = strike_pose(a, d); BITE = where(m, 'head', LIPS, pose_of(STRIKE))
beetle(m, 'bug', (BITE[0] + 13, 0, BITE[2] - 0.5), yaw=90)
beetle(m, 'bug_caught', (0, 3.6, z - 3.2), yaw=0, parent='jaw_bot')
REAR = {b: (v[0] + 10, v[1] * 0.6, 0) for b, v in REST.items()}; REAR['head'] = (20, 0, 0)
HUNT = 6.4
hunt = merge(
    segs_at([(0, REST), (1.2, {b: (v[0], v[1] * 0.7, 0) for b, v in REST.items()}), (2.4, REAR), (2.75, STRIKE), (2.95, STRIKE),
             (3.6, REST), (4.0, STRAIGHT), (5.2, STRAIGHT), (6.0, REST), (HUNT, REST)]),
    {'jaw_top': keys(0, -10, 2.4, -50, 2.75, -50, 2.85, -12, 4.4, -12, 6.0, -32), 'jaw_bot': keys(0, 10, 2.4, 54, 2.75, 54, 2.85, 14, 4.4, 14, 6.0, 36),
     'worm@': keys(0, (0, 0, 0), 4.0, (0, 0, 0), 4.6, (0, 0, 24), 5.2, (0, 0, 24), 5.8, (0, 0, 0)),
     'prop_bug#': shown((0, 2.85), length=HUNT), 'prop_bug@': keys(0, (0, 0, 0), 2.6, (-12.5, 0, 0)),
     'prop_bug_legs': [(t / 10, (0, 18 if i % 2 else -18, 0)) for i, t in enumerate(range(0, 27, 1))],
     'prop_bug_caught#': shown((2.85, 4.5), length=HUNT)})

# -- by day: it keeps to its rock -------------------------------------------------------------------------
DAY = 5.0
# (when it looks out, its mouth shut and its head bowed: only the round top of its head is seen in the hole)
PEEK = dict(STRAIGHT); PEEK['head'] = (-85, 0, 0)
day = merge(
    segs_at([(0, REST), (0.5, PEEK), (4.4, PEEK), (DAY, REST)]),
    {'worm@': keys(0, (0, 0, 0), 0.5, (0, 0, 0), 1.1, (0, 0, 24), 2.0, (0, 0, 24), 2.4, (0, 0, 18.6), 2.6, (0, 0, 19.0),
                   2.8, (0, 0, 18.4), 3.0, (0, 0, 24), 4.2, (0, 0, 24), 4.8, (0, 0, 0)),
     'jaw_top': keys(0, -32, 0.5, 0, 4.4, 0, DAY, -32), 'jaw_bot': keys(0, 36, 0.5, 0, 4.4, 0, DAY, 36),
     'eyes#': keys(0, 1, 0.4, 0, 4.6, 0, DAY, 1)})

# -- by night: it creeps out to one asleep on the grass, and bites -----------------------------------------
FEET = (-18, 2, -46)
person(m, 'sleeper', FEET, yaw=90)
m.groups['prop_sleeper']['rotation'] = [90, 90, 0]          # (on its back, its head to +x)
HAND = where(m, 'prop_sleeper_arm_l', (FEET[0] - 6, FEET[1] + 13, FEET[2]))
FLAT0 = wiggle(0)
TIP0 = where(m, 'head', LIPS, pose_of(FLAT0, {'worm': (0, -3.4, 0)}))
OUT = (HAND[0] - TIP0[0], -3.4, HAND[2] - TIP0[2] + 1.5)      # (how far it creeps: to just short of the hand)
NIGHT = 8.0
creep = [(0.6 + k * 0.25, wiggle(k * 1.1)) for k in range(int((4.2 - 0.6) / 0.25) + 1)]
BITE_UP = dict(creep[-1][1]); BITE_UP.update({'seg9': (24, 0, 0), 'seg10': (20, 0, 0), 'head': (30, 0, 0)})
BITE_DN = dict(creep[-1][1]); BITE_DN.update({'seg9': (-10, 0, 0), 'seg10': (-14, 0, 0), 'head': (-30, 0, 0)})
night = merge(
    segs_at([(0, REST), (0.6, wiggle(0))] + creep + [(4.4, BITE_UP), (4.6, BITE_DN), (4.8, BITE_DN)]),
    {'worm@': keys(0, (0, 0, 0), 0.6, (0, -3.4, 0), 4.2, OUT, 5.25, OUT, 5.26, (0, 0, 0), NIGHT, (0, 0, 0)),
     'jaw_top': keys(0, -32, 0.6, -14, 4.4, -50, 4.6, -6, NIGHT, -6), 'jaw_bot': keys(0, 36, 0.6, 16, 4.4, 54, 4.6, 8, NIGHT, 8),
     'prop_sleeper#': shown((0, NIGHT), length=NIGHT),
     # (it breathes, asleep; bitten, it sits up, bending at the hips)
     'prop_sleeper_body': keys(0, 0, 1.0, (2, 0, 0), 2.0, 0, 3.0, (2, 0, 0), 4.0, 0, 4.7, 0, 5.1, (-70, 0, 0), NIGHT, (-70, 0, 0)),
     'prop_sleeper_arm_l': keys(0, 0, 4.7, 0, 4.9, (150, 0, -30), 5.4, (60, 0, 40), NIGHT, (60, 0, 40)),
     'prop_sleeper_arm_r': keys(0, 0, 5.1, 0, 5.5, (50, 0, -30), NIGHT, (50, 0, -30)),
     'prop_sleeper_head': keys(0, 0, 4.7, 0, 5.0, (-20, 0, 0), 5.6, (10, -30, 0), NIGHT, (10, -30, 0))})

# -- shaken out: one lifts its rock and shakes it till it falls out, stunned, and cuts it in two --------------
person(m, 'hunter', (0, 0, -30), yaw=180)
sword(m, 'blade', 'prop_hunter_arm_r', (6, 12, -30))
material('blood', lambda: flat('blood', (120, 14, 24), [(90, 8, 16), (150, 30, 40)], 3, 80))
_, CUT_BITS = bits(m, 'cut', 'blood', (-24, 1, 0), 6, 0.8, 2.0)
SHAKE = 8.2
LIFT = (0, 14, -5)
shakes = [(1.9 + k * 0.12, (0, 0, 18 if k % 2 else -18)) for k in range(10)]
carry = keys(0, (0, 0, 0), 1.3, (0, 0, 0), 1.9, LIFT, 3.1, LIFT)
fallen = {('seg%d' % (i + 1)): (0, 0, 0) for i in range(N)}; fallen['head'] = (0, 0, 0)
cut = dict(fallen); cut.update({'seg6': (0, 40, 0), 'seg8': (0, -20, 0), 'head': (0, 30, 0)})
shaken = merge(
    segs_at([(0, REST), (1.3, REST), (1.9, STRAIGHT), (3.1, STRAIGHT), (3.5, fallen), (5.75, fallen), (5.85, cut), (SHAKE, cut)]),
    {'rock_home@': carry + keys(3.6, LIFT, 4.1, (16, 0, 6)),
     'rock_home': keys(0, 0, 1.9, 0) + shakes + keys(3.2, 0, 3.6, 0, 4.1, (0, -30, 0), SHAKE, (0, -30, 0)),
     'worm_carry@': carry + keys(3.5, (0, 0, 0)),
     'worm_carry': keys(0, 0, 1.9, 0) + shakes + keys(3.2, 0, 3.3, (0, 90, 0), SHAKE, (0, 90, 0)),
     # (frightened, it draws itself in, all of it inside, while the rock is lifted and shaken: then it drops out)
     'worm@': keys(0, (0, 0, 0), 3.1, (0, 0, 0), 3.5, (0, -3.4, -6)),
     'worm#': keys(0, 0, 3.1, 0, 3.12, 1),
     'jaw_top': keys(0, -32, 3.1, -32, 3.5, -4), 'jaw_bot': keys(0, 36, 3.1, 36, 3.5, 4),
     'prop_hunter#': shown((0, SHAKE), length=SHAKE),
     'prop_hunter@': keys(0, (0, 0, 0), 1.3, (0, 0, 13), 3.7, (0, 0, 13), 4.6, (-24, 0, 20), SHAKE, (-24, 0, 20)),
     'prop_hunter_leg_r': keys(0, 0, 0.3, 30, 0.65, -30, 1.0, 30, 1.3, 0, 3.7, 0, 3.95, 30, 4.3, -30, 4.6, 0),
     'prop_hunter_leg_l': keys(0, 0, 0.3, -30, 0.65, 30, 1.0, -30, 1.3, 0, 3.7, 0, 3.95, -30, 4.3, 30, 4.6, 0),
     'prop_hunter_arm_r': keys(0, 0, 1.3, 0, 1.9, 80, 3.6, 80, 4.1, 0, 4.8, 0, 5.4, 190, 5.75, 40, SHAKE, 40),
     'prop_hunter_arm_l': keys(0, 0, 1.3, 0, 1.9, 80, 3.6, 80, 4.1, 0),
     'prop_blade#': shown((4.8, SHAKE), length=SHAKE),
     'prop_cut#': shown((5.75, SHAKE), length=SHAKE)},
    {b: keys(0, (0, 0, 0), 5.75, (0, 0, 0), 6.1, (d[0] * 1.5, 2.5, d[2] * 1.5), 6.5, (d[0] * 2, -d[1], d[2] * 2)) for b, d in [(b + '@', d) for b, d in CUT_BITS]})

# -- rolls away: shaken out, stunned, and too slowly come for, it curls into a ring and rolls off like a tumbleweed --
CURL = {('seg%d' % (i + 1)): (36, 0, 0) for i in range(N)}; CURL['head'] = (36, 0, 0)
ring = [where(m, 'seg%d' % (i + 1), m.groups['seg%d' % (i + 1)]['origin'], pose_of(CURL)) for i in range(N)]
CENTRE = tuple(sum(p[k] for p in ring) / N for k in range(3))
R = sum(math.dist(p, CENTRE) for p in ring) / N
m.groups['worm_roll']['origin'] = [round(v, 3) for v in CENTRE]
DOWN_ = 0.9 + R + 1.0 - CENTRE[1]                  # (how far the ring is let down to stand on the ground)
FALL = (0, -3.4, -6)
ROLL = 16.0                                         # (how far it rolls: back towards its rock)
TUMBLE = 9.0
tumble = merge(
    segs_at([(0, REST), (1.3, REST), (1.9, STRAIGHT), (3.1, STRAIGHT), (3.5, fallen), (4.4, fallen), (4.9, CURL), (TUMBLE, CURL)]),
    {'rock_home@': carry + keys(3.6, LIFT, 4.1, (16, 0, 6)),
     'rock_home': keys(0, 0, 1.9, 0) + shakes + keys(3.2, 0, 3.6, 0, 4.1, (0, -30, 0), TUMBLE, (0, -30, 0)),
     'worm_carry@': carry + keys(3.5, (0, 0, 0)),
     'worm_carry': keys(0, 0, 1.9, 0) + shakes + keys(3.2, 0, 3.3, (0, 90, 0), TUMBLE, (0, 90, 0)),
     'worm#': keys(0, 0, 3.1, 0, 3.12, 1),
     # (it wobbles, then off it goes as the blow falls: bouncing, faster and faster, tilting this way and that, out of sight)
     'worm_roll@': keys(0, (0, 0, 0), 3.1, (0, 0, 0), 3.5, FALL, 4.4, FALL, 4.9, (0, FALL[1] + DOWN_ + 3.4, FALL[2]), 5.15, (0, FALL[1] + DOWN_ + 3.4, FALL[2]),
                        5.45, (0, FALL[1] + DOWN_ + 3.4 + 2.0, FALL[2] - 3), 5.7, (0, FALL[1] + DOWN_ + 3.4, FALL[2] - 6), 6.0, (0, FALL[1] + DOWN_ + 3.4 + 3.5, FALL[2] - 11),
                        6.3, (0, FALL[1] + DOWN_ + 3.4, FALL[2] - 17), 6.55, (0, FALL[1] + DOWN_ + 3.4 + 4.5, FALL[2] - 24), 6.8, (0, FALL[1] + DOWN_ + 3.4, FALL[2] - 31),
                        7.0, (0, FALL[1] + DOWN_ + 3.4 + 5.5, FALL[2] - 39), 7.2, (0, FALL[1] + DOWN_ + 3.4, FALL[2] - 47), 7.4, (0, FALL[1] + DOWN_ + 3.4 + 4, FALL[2] - 56),
                        7.6, (0, FALL[1] + DOWN_ + 3.4, FALL[2] - 65), TUMBLE, (0, FALL[1] + DOWN_ + 3.4, FALL[2] - 65)),
     'worm_roll': keys(0, 0, 4.9, 0, 4.98, (0, 0, 14), 5.06, (0, 0, -14), 5.15, (0, 0, 0),
                       5.7, (-math.degrees(6 / R), 0, 18), 6.3, (-math.degrees(17 / R), 0, -22), 6.8, (-math.degrees(31 / R), 0, 20),
                       7.2, (-math.degrees(47 / R), 0, -24), 7.6, (-math.degrees(65 / R), 0, 16), TUMBLE, (-math.degrees(65 / R), 0, 16)),
     'jaw_top': keys(0, -32, 3.1, -32, 3.5, -4), 'jaw_bot': keys(0, 36, 3.1, 36, 3.5, 4),
     'prop_hunter#': shown((0, TUMBLE), length=TUMBLE), 'prop_blade#': shown((5.0, TUMBLE), length=TUMBLE),
     # (they are slow: the rock thrown aside, they draw and come at it, and strike where it was; then they stand and
     # watch it go, and shrug)
     'prop_hunter@': keys(0, (0, 0, 0), 1.3, (0, 0, 13), 3.7, (0, 0, 13), 5.0, (-12, 0, 20), TUMBLE, (-12, 0, 20)),
     'prop_hunter': keys(0, (0, 180, 0), 5.6, (0, 180, 0), 6.0, (0, 220, 0), TUMBLE, (0, 220, 0)),
     'prop_hunter_leg_r': keys(0, 0, 0.3, 30, 0.65, -30, 1.0, 30, 1.3, 0, 3.7, 0, 4.0, 30, 4.35, -30, 4.7, 30, 5.0, 0),
     'prop_hunter_leg_l': keys(0, 0, 0.3, -30, 0.65, 30, 1.0, -30, 1.3, 0, 3.7, 0, 4.0, -30, 4.35, 30, 4.7, -30, 5.0, 0),
     'prop_hunter_arm_r': keys(0, 0, 1.3, 0, 1.9, 80, 3.6, 80, 4.1, 0, 4.9, 0, 5.15, 190, 5.4, 40, 5.6, 60, 6.6, 60, 7.0, 10, TUMBLE, 10),
     'prop_hunter_arm_l': keys(0, 0, 1.3, 0, 1.9, 80, 3.6, 80, 4.1, 0, 7.2, 0, 7.45, (40, 0, -30), 7.9, (40, 0, -30), 8.2, 0),
     'prop_hunter_head': keys(0, 0, 5.5, 0, 6.4, (0, 30, 0), 7.2, (0, 50, 0), 7.45, (0, 50, 10), 7.7, (0, 50, -10), 7.95, (0, 50, 10), 8.2, (0, 50, 0), TUMBLE, (0, 50, 0))})

# -- by night, after its bite: it curls up and rolls away into the dark, past its rock ---------------------------
# (curled where it bit; then its roll is handed from worm to worm_roll, whose turning is about the ring's middle)
GO = 58.0
night_roll = merge(segs_at([(4.8, BITE_DN), (5.2, CURL), (NIGHT, CURL)]), {
    'worm_roll@': keys(0, (0, 0, 0), 4.8, (0, 0, 0), 5.2, (0, DOWN_ + 3.4, 0), 5.25, (0, DOWN_ + 3.4, 0),
                       5.26, (OUT[0], DOWN_, OUT[2]), 5.5, (OUT[0], DOWN_, OUT[2]),
                       5.85, (OUT[0], DOWN_ + 2.5, OUT[2] + 6), 6.15, (OUT[0], DOWN_, OUT[2] + 12),
                       6.5, (OUT[0], DOWN_ + 3.5, OUT[2] + 21), 6.8, (OUT[0], DOWN_, OUT[2] + 31),
                       7.1, (OUT[0], DOWN_ + 4, OUT[2] + 43), 7.4, (OUT[0], DOWN_, OUT[2] + GO), NIGHT, (OUT[0], DOWN_, OUT[2] + GO)),
    'worm_roll': keys(0, 0, 5.5, 0, 5.6, (0, 0, 12), 5.7, (0, 0, -12), 5.8, (0, 0, 0),
                      6.15, (math.degrees(12 / R), 0, -16), 6.8, (math.degrees(31 / R), 0, 20), 7.4, (math.degrees(GO / R), 0, -14),
                      NIGHT, (math.degrees(GO / R), 0, -14))})
night = merge(night, night_roll)

m.save({
    # out of its hole, it sways, tasting the air; its jaws work
    'idle': ('loop', 3.0, merge(segs_at([(0, REST), (0.75, {b: (v[0] + 2, v[1] + 5 * (-1) ** k, 0) for k, (b, v) in enumerate(REST.items())}),
                                          (1.5, REST), (2.25, {b: (v[0] - 2, v[1] - 5 * (-1) ** k, 0) for k, (b, v) in enumerate(REST.items())}), (3.0, REST)]),
                                 {'jaw_top': keys(0, -32, 1.0, -32, 1.1, -44, 1.2, -18, 3.0, -32), 'jaw_bot': keys(0, 36, 1.0, 36, 1.1, 48, 1.2, 20, 3.0, 36)})),
    'hunt': ('loop', HUNT, hunt), 'day': ('loop', DAY, day), 'night': ('loop', NIGHT, night), 'shaken': ('loop', SHAKE, shaken), 'tumble': ('loop', TUMBLE, tumble)})

if os.environ.get('SHOW'):
    print('ring', CENTRE, R, 'rolls to', where(m, 'worm_roll', CENTRE, {'worm_carry': ((0, 90, 0), (0, 0, 0)), 'worm_roll': ((0, 0, 0), (0, FALL[1] + DOWN_ + 3.4, FALL[2] + ROLL))}))
    print('bite at', BITE, 'strike drop', d, '| hand', HAND, 'tip', TIP0, 'creeps', OUT)
print('Made', ['parasitus_saxorum'])
