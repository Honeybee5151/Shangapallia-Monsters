"""Makes the banana-headed monster (its name a placeholder for now): models/banana_legs.bbmodel. Run from anywhere:

    python models/make_banana_legs.py

An E rank monster, as simple as this: two long sprawly black stick legs, and a banana for a head. Come near it, big
enough to frighten it, and it staggers away on its stick legs; the only way to have it is from far off.

Animations: walk (it wanders, tottering on its sticks), flee (one comes near; it startles, turns and staggers off),
shot (an archer, far off, shoots it; it totters, and falls on its back, its legs in the air).
Front is -z. The texture has two pixels to a model pixel, and is in the model.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bestiary import *

# ---- its stuff ------------------------------------------------------------------------------------
YELLOW = (238, 206, 72)
blotched('banana', YELLOW, [(196, 156, 52), (150, 110, 40), (246, 222, 110)], 3, 10, (0.8, 1.8))
flat('banana_tip', (78, 56, 30), [(60, 42, 22)], 3, 40)
flat('banana_stem', (128, 136, 62), [(104, 112, 48), (150, 150, 74)], 3, 60)
flat('stick', (26, 24, 24), [(18, 16, 16), (36, 34, 32)], 2, 50)

m = Model('banana_legs')
m.bone('root', None, (0, 0, 0))
HIP = 24.4
m.bone('head', 'root', (0, HIP + 1.2, 0))
# its head: a banana lying across, curved up at both ends, as a smile is (on its own bone, so that it can be
# swapped for the same banana in two halves when it eats)
m.bone('banana', 'head', (0, HIP + 1.2, 0))
SEGS = [(k * 3.0, 26.2 + 0.36 * k * k, 1.9 - 0.18 * abs(k)) for k in range(-3, 4)]
def banana(bone, z0=None, z1=None):
    """The banana's parts on a bone: all of it, or only what lies between z0 and z1 (one half of it)."""
    for x, y, h in SEGS:
        lo, hi = -h if z0 is None else max(-h, z0), h if z1 is None else min(h, z1)
        m.cube(bone, 'banana', (x - 1.7, y - h, lo), (x + 1.7, y + h, hi), 'banana')
    for name, a, b, mat in (('tip', (-11.4, 29.0, -0.7), (-10.2, 30.2, 0.7), 'banana_tip'),
                            ('stem', (10.2, 29.4, -0.6), (12.8, 30.6, 0.6), 'banana_stem'),
                            ('stem_end', (12.6, 29.2, -0.8), (13.4, 30.8, 0.8), 'banana_tip')):
        lo, hi = a[2] if z0 is None else max(a[2], z0), b[2] if z1 is None else min(b[2], z1)
        m.cube(bone, name, (a[0], a[1], lo), (b[0], b[1], hi), mat)
banana('banana')
flat('flesh', (255, 250, 222), [(250, 240, 200), (255, 255, 236)], 2, 60)
HINGE = (0, 24.6, 0)
for half, z0, z1, fz in (('f', None, 0, (-0.3, 0.03)), ('b', 0, None, (-0.03, 0.3))):
    m.bone('prop_peel_' + half, 'head', HINGE)
    banana('prop_peel_' + half, z0, z1)
    for x, y, h in SEGS:                       # (its inside, pale, seen when it opens)
        m.cube('prop_peel_' + half, 'flesh', (x - 1.5, y - h + 0.35, fz[0]), (x + 1.5, y + h - 0.35, fz[1]), 'flesh')
# its legs: long black sticks, splayed, each with a knee
LEG = {'r': 14, 'l': -14}
KNEE = {'r': -7, 'l': 7}
for side, s in (('r', 1), ('l', -1)):
    m.bone('leg_' + side, 'root', (s * 1.2, HIP, 0), (0, 0, LEG[side]))
    m.cube('leg_' + side, 'thigh', (s * 1.2 - 0.5, 12.4, -0.5), (s * 1.2 + 0.5, HIP + 0.6, 0.5), 'stick')
    m.bone('shin_' + side, 'leg_' + side, (s * 1.2, 12.4, 0), (0, 0, KNEE[side]))
    m.cube('shin_' + side, 'shin', (s * 1.2 - 0.45, 0.9, -0.45), (s * 1.2 + 0.45, 12.6, 0.45), 'stick')
    m.cube('shin_' + side, 'foot', (s * 1.2 - 0.7, 0.3, -1.4), (s * 1.2 + 0.7, 0.9, 0.6), 'stick')

def leg(side, x=0, knee=0):
    """A leg's turn: swung x degrees forward (and its shin bent knee degrees back), splayed as at rest."""
    return {'leg_' + side: (x, 0, LEG[side]), 'shin_' + side: (-knee, 0, KNEE[side])}
def merge(*dicts):
    out = {}
    for d in dicts:
        for k, v in d.items(): out.setdefault(k, []).extend(v)
    for k in out: out[k].sort(key=lambda kv: kv[0])
    return out
def totter(t0, t1, step=0.6, swing=20, bob=0.8, roll=6, sway=8):
    """It walks on its sticks from t0 to t1: one leg and then the other, its knee bent as it comes forward,
    rising and falling, and rolling and swaying from side to side as it goes."""
    tr = {}
    n = int(round((t1 - t0) / step))
    for k in range(n + 1):
        t = t0 + k * step
        a = swing if k % 2 == 0 else -swing
        for side, sgn in (('r', 1), ('l', -1)):
            p = leg(side, a * sgn)
            mid = leg(side, 0, 28 if a * sgn < 0 else 0)          # (the leg coming forward bends its knee)
            for b, v in p.items(): tr.setdefault(b, []).append((t, v))
            if k < n:
                for b, v in mid.items(): tr.setdefault(b, []).append((t + step / 2, v))
        tr.setdefault('root@', []).append((t, (0, -bob, 0)))
        tr.setdefault('head', []).append((t, (0, 0, sway if k % 2 else -sway)))
        if k < n:
            tr['root@'].append((t + step / 2, (0, 0, 0)))
    return tr

# -- it wanders, tottering -----------------------------------------------------------------------------
WALK = 2.4
walk = totter(0, WALK)
walk['root'] = keys(0, (0, 0, 4), 0.6, (0, 0, -5), 1.2, (0, 0, 3), 1.8, (0, 0, -6), WALK, (0, 0, 4))

# -- one comes near; it startles, turns and staggers off --------------------------------------------------
FLEE = 7.0
person(m, 'near', (0, 0, -46), yaw=180, parent=None)
STEP = 0.35
near_legs = [(0, 0)]
for k in range(1, 8):
    near_legs += [(k * STEP, 28 if k % 2 else -28)]
near_legs += [(8 * STEP, 0), (FLEE, 0)]
flee = merge(totter(0, 1.8), {
    'prop_near#': shown((0, FLEE), length=FLEE),
    'prop_near@': keys(0, (0, 0, 0), 8 * STEP, (0, 0, 18), FLEE, (0, 0, 18)),
    'prop_near_leg_r': near_legs, 'prop_near_leg_l': [(t, -v) for t, v in near_legs],
    'prop_near_arm_r': [(t, -v * 0.6) for t, v in near_legs], 'prop_near_arm_l': [(t, v * 0.6) for t, v in near_legs],
    # (it sees them, and stands rooted, shaking; then turns about, and staggers off as fast as its sticks go)
    'head': keys(1.8, (0, 0, 0), 2.0, (-18, 0, 0), 2.15, (-18, 0, 12), 2.3, (-18, 0, -12), 2.45, (-18, 0, 12),
                 2.6, (-18, 0, -12), 2.8, (-8, 0, 0)),
    **{b: [(1.8, v)] for b, v in leg('r', 0).items()}})
for b, v in leg('l', 0).items(): flee[b] = flee.get(b, []) + [(1.8, v)]
# (its legs knock together, standing; then, turned about, it runs)
for side in ('r', 'l'):
    for t, kn in ((2.0, 14), (2.2, 0), (2.4, 14), (2.6, 0), (2.8, 6), (3.3, 6)):
        for b, v in leg(side, 0, kn).items(): flee[b].append((t, v))
run = totter(3.3, 6.5, step=0.4, swing=30, bob=1.2, roll=8, sway=14)
flee = merge(flee, {k: v for k, v in run.items() if k != 'root@'})
for side in ('r', 'l'):
    for b, v in leg(side, 0).items(): flee[b].append((FLEE, v))
flee['root@'] = (totter(0, 1.8)['root@'] + [(2.8, (0, 0, 0)), (3.3, (0, 0, 0))]
                 + [(t, (0, y, (t - 3.3) / 3.2 * 34)) for t, (x, y, z) in run['root@']] + [(FLEE, (0, 0, 34))])
flee['root'] = keys(0, (0, 0, 4), 0.6, (0, 0, -5), 1.2, (0, 0, 3), 1.8, (0, 0, 0), 2.8, (0, 0, 0), 3.3, (0, 180, 0),
                    3.7, (0, 180, 8), 4.1, (0, 180, -8), 4.5, (0, 180, 9), 4.9, (0, 180, -7), 5.3, (0, 180, 8),
                    5.7, (0, 180, -9), 6.1, (0, 180, 7), 6.5, (0, 180, -6), FLEE, (0, 180, 0))
flee['head'] = sorted(flee['head'] + [(FLEE, (0, 0, 0))], key=lambda kv: kv[0])

# -- an archer, far off, shoots it; it totters, and falls on its back -----------------------------------------
SHOT = 6.0
FAR = -76
person(m, 'archer', (0, 0, FAR), yaw=180, parent=None)
# (the bow, in their left hand: a stave the length of their arm, curved away, its string to the hand)
m.bone('prop_bow', 'prop_archer_arm_l', (-6, 11, FAR))
m.cube('prop_bow', 'stave', (-6.4, 10.0, FAR - 3), (-5.6, 10.8, FAR + 3), 'banana_tip')
m.cube('prop_bow', 'stave', (-6.4, 10.6, FAR - 6), (-5.6, 11.4, FAR - 3), 'banana_tip')
m.cube('prop_bow', 'stave', (-6.4, 10.6, FAR + 3), (-5.6, 11.4, FAR + 6), 'banana_tip')
m.cube('prop_bow', 'string', (-6.1, 12.0, FAR - 5.8), (-5.9, 12.15, FAR + 5.8), 'banana_stem')
AIM = {'prop_archer_arm_l': ((90, 0, 0), (0, 0, 0))}
NOCK = where(m, 'prop_bow', (-6, 12.0, FAR), AIM)          # (where the arrow lies on the string, aimed)
# (the arrow in flight: its own, not on the archer; pointing at the monster)
m.bone('prop_arrow', None, NOCK)
def arrow(bone, at):
    x, y, z = at
    m.cube(bone, 'shaft', (x - 0.25, y - 0.25, z), (x + 0.25, y + 0.25, z + 9), 'stick')
    m.cube(bone, 'head', (x - 0.5, y - 0.5, z + 9), (x + 0.5, y + 0.5, z + 10), 'claw' if 'claw' in ORIGIN else 'stick')
    m.cube(bone, 'fletch', (x - 0.05, y - 0.9, z - 0.2), (x + 0.05, y + 0.9, z + 1.8), 'banana_stem')
arrow('prop_arrow', NOCK)
HIT = (0.6, 26.4, -0.4)                                   # (where its head goes in: the front of the banana)
GO = (HIT[0] - NOCK[0], HIT[1] - NOCK[1], HIT[2] - (NOCK[2] + 10))
FLY0, FLY1 = 2.2, 2.6
# (the arrow, stuck in it, from the moment it strikes: on its head, so that it falls with it)
m.bone('prop_stuck', 'head', HIT)
arrow('prop_stuck', (NOCK[0] + GO[0], NOCK[1] + GO[1], NOCK[2] + GO[2] + 2.5))
shot = merge(totter(0, 1.8, step=0.6, swing=12, bob=0.5, roll=3, sway=5), {
    'prop_archer#': shown((0, SHOT), length=SHOT),
    'prop_bow#': shown((0, SHOT), length=SHOT),
    'prop_arrow#': shown((0.9, FLY1), length=SHOT),
    'prop_stuck#': shown((FLY1, SHOT), length=SHOT),
    'prop_arrow@': keys(0, (0, 0, 0), FLY0, (0, 0, 0), (FLY0 + FLY1) / 2, (GO[0] / 2, GO[1] / 2 + 3, GO[2] / 2), FLY1, GO),
    # (they raise the bow, draw, hold, loose; and lower it when it has fallen)
    'prop_archer_arm_l': keys(0, 0, 0.8, 90, 4.6, 90, 5.2, 0, SHOT, 0),
    'prop_archer_arm_r': keys(0, 0, 0.9, 80, 1.6, (80, 30, 0), FLY0, (80, 30, 0), FLY0 + 0.1, (70, -20, 0), 2.8, 0, SHOT, 0),
    'prop_archer_head': keys(0, 0, SHOT, 0)})
# (it stands still as it is struck; jolts back; totters; its knees give; and over it goes, its legs in the air)
for side, sgn in (('r', 1), ('l', -1)):
    for t, x, kn in ((1.8, 0, 0), (FLY1, 0, 0), (2.8, -14 * sgn, 0), (3.1, 12 * sgn, 10), (3.4, -8 * sgn, 30),
                     (3.9, 30, 50), (4.4, 70, 10), (4.7, 50, 30), (5.0, 66, 14), (5.4, 58, 22), (SHOT, 58, 22)):
        for b, v in leg(side, x, kn).items(): shot[b].append((t, v))
shot['root'] = keys(0, (0, 0, 3), 0.6, (0, 0, -3), 1.2, (0, 0, 2), 1.8, (0, 0, 0), FLY1, (0, 0, 0), 2.75, (14, 0, 0),
                    3.0, (4, 0, -10), 3.3, (8, 0, 10), 3.6, (18, 0, 0), 4.2, (86, 0, 4), 4.4, (78, 0, 4), 4.6, (84, 0, 4),
                    SHOT, (84, 0, 4))
shot['root@'] = shot['root@'] + [(FLY1, (0, 0, 0)), (3.6, (0, -2, 0)), (4.2, (0, 1.2, 0)), (SHOT, (0, 1.2, 0))]
shot['head'] = shot['head'] + [(FLY1, (0, 0, 0)), (2.75, (-10, 0, 6)), (3.3, (0, 0, -6)), (4.2, (0, 0, 0)), (SHOT, (0, 0, 0))]
for k in shot: shot[k].sort(key=lambda kv: kv[0])

def tidy(anim):
    """(of two keys at one time on a track, the one put in last stands)"""
    for k, v in anim.items():
        last = {}
        for t, val in v: last[round(t, 4)] = val
        anim[k] = sorted(last.items())
    return anim
# ---- a fly: a bug for it --------------------------------------------------------------------------------
flat('fly', (40, 52, 40), [(28, 38, 28), (60, 76, 52)], 3, 40)
flat('wing', (200, 210, 214), [(180, 190, 196)], 3, 30)
def fly(name, at):
    """A fly at the spot given: its own bone (prop_<name>, not on the monster), its wings on prop_<name>_wings."""
    x, y, z = at; b = 'prop_' + name
    m.bone(b, None, at)
    m.cube(b, 'body', (x - 0.5, y - 0.4, z - 0.8), (x + 0.5, y + 0.4, z + 0.8), 'fly')
    m.cube(b, 'head', (x - 0.4, y - 0.3, z - 1.2), (x + 0.4, y + 0.3, z - 0.8), 'fly')
    m.bone(b + '_wings', b, (x, y + 0.4, z))
    for s_ in (1, -1):
        m.cube(b + '_wings', 'wing', (x + s_ * 0.2, y + 0.4, z - 0.4), (x + s_ * 1.6, y + 0.5, z + 0.9), 'wing')
    return b
def buzz(b, t0, t1):
    """Its wings beating, fast, from t0 to t1."""
    out, t, k = [], t0, 0
    while t < t1:
        out.append((round(t, 3), (0, 0, 30 if k % 2 else -30))); t += 0.06; k += 1
    return {b + '_wings': out + [(t1, (0, 0, 0))]}

# -- it sits in a tree, its legs out among the branches as twigs; bugs come to it ------------------------------
TREE = 8.0
BRANCH = 34.0
flat('bark', (46, 38, 32), [(34, 28, 24), (58, 48, 40)], 3, 120)
blotched('leaves', (64, 112, 48), [(48, 92, 36), (84, 134, 60)], 3, 16, (1.5, 3))
m.bone('prop_tree', None, (-14, 0, 0))
m.cube('prop_tree', 'trunk', (-17, 0, -2.5), (-11, 46, 2.5), 'bark')
m.cube('prop_tree', 'branch', (-11, BRANCH - 1.4, -1), (16, BRANCH, 1), 'bark')
# (its own twigs: thin and dark as its legs are, out of the branch at angles)
for k, (x, rz, l) in enumerate(((8, 55, 9), (-6, -60, 8), (14, -40, 7), (2, 120, 8))):
    tb = 'prop_tree_twig%d' % k
    m.bone(tb, 'prop_tree', (x, BRANCH - 0.6, 0), (0, 0, rz))
    m.cube(tb, 'twig', (x - 0.45, BRANCH - 0.6, -0.45), (x + 0.45, BRANCH - 0.6 + l, 0.45), 'stick')
for lo, hi in (((-24, 44, -6), (-4, 52, 6)), ((-8, 40, -5), (6, 47, 5)), ((8, 43, -4), (20, 49, 4)), ((-20, 50, -4), (-8, 56, 4))):
    m.cube('prop_tree', 'leaves', lo, hi, 'leaves')
SIT = BRANCH - SEGS[3][1] + SEGS[3][2]          # (how high it is lifted: the banana's underside on the branch)
TWIG_R, TWIG_L = {'leg_r': (0, 0, 78), 'shin_r': (0, 0, -40)}, {'leg_l': (0, 0, -78), 'shin_l': (0, 0, 40)}
flies = [fly('bug%d' % i, (0, 0, 0)) for i in range(4)]
tree = {'prop_tree#': shown((0, TREE), length=TREE),
        'root@': keys(0, (0, SIT, 0), TREE, (0, SIT, 0)),
        **{b: [(0, v), (TREE, v)] for b, v in {**TWIG_R, **TWIG_L}.items()},
        'head': keys(0, (0, 0, 0), 2.0, (0, 0, 3), 4.0, (0, 0, -3), 6.0, (0, 0, 2), TREE, (0, 0, 0))}
# (the bugs: coming in from all about, one after another, and circling it, nearer and nearer)
for i, b in enumerate(flies):
    tree[b + '#'] = shown((0, TREE), length=TREE)
    a0 = i * math.pi / 2
    path = []
    for k in range(17):
        t = k * TREE / 16
        r = max(4.0, 26 - 1.6 * k - 2 * i)
        a = a0 + k * 0.7 * (1 if i % 2 else -1)
        path.append((t, (r * math.cos(a), BRANCH + 4 + 2.5 * math.sin(k * 1.3 + i) + (i % 2) * 2, r * math.sin(a))))
    path[-1] = (TREE, path[0][1])
    tree[b + '@'] = path
    tree.update(buzz(b, 0, TREE))

# -- it eats: it draws a fly to it, and when the fly is on it, it opens, and folds itself shut on it ---------------
EAT = 6.6
BUG = fly('prey', (12, 33, -8))
TOP = (0 - 12, SEGS[3][1] + SEGS[3][2] + 0.4 - 33, 0 + 8)      # (on top of it)
IN = (0 - 12, SEGS[3][1] - 33, 0 + 8)                          # (in it)
eat = merge(totter(0, 1.2, step=0.6, swing=12, bob=0.5, roll=3, sway=5), {
    'prop_prey#': shown((0, 3.5), length=EAT),
    'prop_prey@': keys(0, (0, 0, 0), 0.6, (-8, 2, -2), 1.2, (-14, 0, 4), 1.6, (-10, -2, 2), 2.0, TOP, 2.9, TOP, 3.2, IN),
    **buzz('prop_prey', 0, 2.0),
    'banana#': keys(0, 1, 2.0, 1, 2.001, 0, 5.6, 0, 5.601, 1, EAT, 1),
    'prop_peel_f#': shown((2.0, 5.6), length=EAT), 'prop_peel_b#': shown((2.0, 5.6), length=EAT),
    # (it opens, its halves folding out; the bug goes down into it; it folds itself shut; and chews)
    'prop_peel_f': keys(2.0, (0, 0, 0), 2.2, (0, 0, 0), 2.7, (-90, 0, 0), 3.2, (-90, 0, 0), 3.45, (0, 0, 0),
                        3.9, (0, 0, 0), 4.05, (-8, 0, 0), 4.2, (0, 0, 0), 4.4, (-8, 0, 0), 4.55, (0, 0, 0), 4.75, (-8, 0, 0), 4.9, (0, 0, 0)),
    'prop_peel_b': keys(2.0, (0, 0, 0), 2.2, (0, 0, 0), 2.7, (90, 0, 0), 3.2, (90, 0, 0), 3.45, (0, 0, 0),
                        3.9, (0, 0, 0), 4.05, (8, 0, 0), 4.2, (0, 0, 0), 4.4, (8, 0, 0), 4.55, (0, 0, 0), 4.75, (8, 0, 0), 4.9, (0, 0, 0)),
    # (it watches the fly go round it, and come down onto it)
    'head': keys(1.2, (0, 0, 0), 1.5, (0, -30, 0), 1.75, (0, 25, 0), 2.0, (0, 0, 0), 3.9, (0, 0, 0), 4.2, (6, 0, 0),
                 4.5, (0, 0, 0), 4.8, (6, 0, 0), 5.1, (0, 0, 0), EAT, (0, 0, 0)),
    'root': keys(0, (0, 0, 3), 0.6, (0, 0, -3), 1.2, (0, 0, 0), EAT, (0, 0, 0))})
for side in ('r', 'l'):
    for t in (1.2, EAT):
        for b, v in leg(side, 0).items(): eat[b].append((t, v))
eat['root@'] = eat['root@'] + [(EAT, (0, 0, 0))]

for a in (walk, flee, shot, tree, eat): tidy(a)
m.save({'walk': ('loop', WALK, walk), 'flee': ('loop', FLEE, flee), 'shot': ('loop', SHOT, shot),
        'tree': ('loop', TREE, tree), 'eat': ('loop', EAT, eat)})
print('Made', ['banana_legs'])
