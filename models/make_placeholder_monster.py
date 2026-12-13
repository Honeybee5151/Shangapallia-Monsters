"""Makes Utriculus sanguinis, page 3 of the bestiary (models/placeholder_monster.bbmodel). Run from anywhere:

    python models/make_placeholder_monster.py

The first D-rank monster, a dweller of the dungeons: a child's nightmare, long and slender and bowed far over,
no face but a round sucking mouth, two short snappers for hands, all of one dark grey, leathery and stringy;
on its back the bladder in which it keeps the blood of its prey, which it turns into a fluid that heals it, and
the blood to be seen in its veins. (The model is the one made for Fantasy 48, blockbench/placeholder, with its
scenes for the bestiary.)

Its scenes: idle, walk (seeking), feed (it lunges, its snappers shut on one, and it drinks), monstrivore (it
drinks a lesser monster dry), sea (the sea's water is poison to it: it comes apart), slain (struck, it heals
itself from its bladder; struck again, it dies, and drops a potion of healing).
Front is -z. The texture has two pixels to a model pixel, and is in the model.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bestiary import *

# ---- its stuff: dark hide, leathery and stringy, all of one grey ---------------------------------
def wrinkles(name, colour, n=60):
    """Leather's creases: short dark lines across it, a little crooked."""
    r = random.Random(name + 'wrinkles'); ox, oy = ORIGIN[name]
    for _ in range(n):
        x, y, l = r.randrange(P), r.randrange(P), r.randint(2, 5)
        for i in range(l):
            yy = y + (1 if r.random() < 0.25 else 0)
            if 0 <= x + i < P and 0 <= yy < P: px[ox + x + i, oy + yy] = jit(colour, 2, r)

HIDE = (50, 48, 52)
wool('hide', HIDE, 3); wrinkles('hide', (34, 32, 36))
wool('hide_dark', (36, 34, 38), 3); wrinkles('hide_dark', (24, 22, 26), 40)
striped('sinew', (62, 58, 62), (40, 38, 42), 2, k=4)                    # (strings of it, stretched lengthwise)
flat('lip', (70, 64, 68), [(56, 50, 54), (84, 78, 80), (48, 44, 48)], 3, 220); wrinkles('lip', (40, 36, 40), 80)
flat('tooth', (150, 146, 140), [(128, 124, 118), (170, 166, 160)])
flat('claw', (64, 60, 66), [(48, 46, 52), (78, 74, 80)])
# the blood it has drunk, seen through it: dark red veins under its hide, and the bladder on its back that holds it
veins('hide', (92, 26, 34), 4, 34); veins('hide_dark', (80, 22, 30), 3, 30)
flat('bladder', (112, 26, 36), [(92, 18, 28), (136, 40, 50), (150, 70, 78)], 3, 260)
veins('bladder', (60, 10, 18), 7, 40); veins('bladder', (168, 74, 82), 3, 24)
flat('bladder_neck', (70, 30, 38), [(54, 22, 30), (86, 40, 48)], 3, 160)

# its face, that is no face: the round of its lips, and in it the teeth, ring within ring, going down into the dark
LIP, GUM, TOOTH, DEEP = (72, 66, 70), (70, 52, 56), (156, 150, 144), (8, 6, 10)
marks = [(0, 0, 9, 9, LIP)]
for i in range(10):
    marks += [(i, 0, i, 0, shade(LIP, -14 if i % 2 else 6)), (i, 9, i, 9, shade(LIP, -14 if i % 2 else 6)),
              (0, i, 0, i, shade(LIP, -14 if i % 2 else 6)), (9, i, 9, i, shade(LIP, -14 if i % 2 else 6))]
marks += [(1, 1, 8, 8, shade(LIP, -22)), (2, 2, 7, 7, GUM)]
for i in range(2, 8):   # (the outer ring of teeth, every other one, all round)
    if i % 2 == 0: marks += [(i, 2, i, 2, TOOTH), (i, 7, i, 7, TOOTH), (2, i, 2, i, TOOTH), (7, i, 7, i, TOOTH)]
marks += [(3, 3, 6, 6, shade(GUM, -20)), (3, 3, 3, 3, TOOTH), (6, 3, 6, 3, TOOTH), (3, 6, 3, 6, TOOTH), (6, 6, 6, 6, TOOTH),
          (4, 4, 5, 5, DEEP)]
face('face_maw', LIP, 10, 10, marks)

# ---- it ------------------------------------------------------------------------------------------
m = Model('placeholder_monster')
STOOP = -40
m.bone('root', None, (0, 0, 0))
m.bone('body', 'root', (0, 20, 0))
# its legs: long and thin, a little bent, the feet long, two dark nails to each
for side, s in (('r', 1), ('l', -1)):
    lx = s * 2.4
    m.bone('leg_' + side, 'body', (lx, 20, 0), (12, 0, 0))
    m.cube('leg_' + side, 'thigh', (lx - 0.9, 11, -0.9), (lx + 0.9, 20.4, 0.9), 'hide')
    m.bone('shin_' + side, 'leg_' + side, (lx, 11, 0), (-22, 0, 0))
    m.cube('shin_' + side, 'shin', (lx - 0.7, 1.4, -0.7), (lx + 0.7, 11.2, 0.7), 'sinew')
    m.bone('foot_' + side, 'shin_' + side, (lx, 1.4, 0), (10, 0, 0))
    m.cube('foot_' + side, 'foot', (lx - 0.9, 0, -3.6), (lx + 0.9, 1.5, 0.9), 'hide_dark')
    for dx in (-0.45, 0.45):
        m.cube('foot_' + side, 'nail', (lx + dx - 0.3, 0, -4.6), (lx + dx + 0.3, 0.7, -3.5), 'claw')
m.cube('body', 'pelvis', (-3.2, 18, -2.0), (3.2, 22, 2.2), 'hide_dark')
# its trunk: the belly drawn in to nothing, the strings of it showing; the chest bowed far over, and the back
# risen into a hump with the knobs of its spine down it, and the bladder low on it
m.bone('torso', 'body', (0, 21, 0))
m.cube('torso', 'belly', (-2.4, 21, -1.6), (2.4, 27.5, 1.8), 'sinew')
m.bone('chest', 'torso', (0, 26.5, 0), (STOOP, 0, 0))
m.cube('chest', 'chest', (-3.8, 26.5, -2.4), (3.8, 35.5, 2.8), 'hide')
m.cube('chest', 'hump', (-3.4, 28, 2.6), (3.4, 37.6, 6.2), 'hide')
m.cube('chest', 'hump_top', (-2.4, 34, 3.4), (2.4, 38.8, 6.0), 'hide_dark')
m.cube('chest', 'shoulders', (-5.0, 32.6, -1.8), (5.0, 35.8, 2.4), 'hide_dark')
for i, y in enumerate((33.6, 35.4, 37.0)):
    w = 0.7 if i == 2 else 0.9
    m.cube('chest', 'spine', (-w, y - 0.8, 6.0), (w, y + 0.6, 7.1), 'hide_dark')
# on its back, low on the hump: the bladder, swollen with the blood of its prey, which it turns to a fluid that
# heals it
m.bone('bladder', 'chest', (0, 30.5, 6.2))
m.cube('bladder', 'bladder_neck', (-2.4, 27.6, 5.8), (2.4, 33.4, 6.8), 'bladder_neck')
m.cube('bladder', 'bladder', (-2.9, 28.0, 6.6), (2.9, 33.0, 9.4), 'bladder')
m.cube('bladder', 'bladder_bulge', (-2.2, 27.4, 7.2), (2.2, 33.6, 10.2), 'bladder')
m.cube('bladder', 'bladder_round', (-1.5, 28.6, 9.8), (1.5, 32.4, 10.9), 'bladder')
for x0 in (-3.2, -1.4, 0.6, 2.4):   # (strings hanging from under its chest)
    m.cube('chest', 'strand', (x0, 24.4 - abs(x0) * 0.3, -2.3), (x0 + 0.3, 26.8, -2.0), 'sinew')
# its neck, thrust forward, and its head: long, smooth, blind, and at its front the round mouth
m.bone('neck', 'chest', (0, 35.5, -0.6), (-8, 0, 0))
m.cube('neck', 'neck', (-1.2, 35, -1.8), (1.2, 40, 0.6), 'sinew')
m.bone('head', 'neck', (0, 40, -0.6), (-STOOP + 8, 0, 0))
m.cube('head', 'head', (-2.5, 39.5, -7), (2.5, 44.5, -4.4), 'hide', front='face_maw')
m.cube('head', 'skull', (-1.9, 40.1, -4.6), (1.9, 43.9, -0.4), 'hide')
m.cube('head', 'skull_back', (-1.4, 40.6, -0.6), (1.4, 43.4, 1.6), 'hide_dark')
m.cube('head', 'brow', (-1.6, 43.7, -4.4), (1.6, 44.3, 0.4), 'hide_dark')
for x0, l in ((-1.6, 2.6), (0.9, 1.8)):
    m.cube('head', 'strand', (x0, 40.1 - l, -3.0), (x0 + 0.3, 40.2, -2.7), 'sinew')
# the lips round its mouth, standing out from it, and the teeth inside them leaning in (it sucks: it does not bite);
# the lips go back into its head a way, so that it can thrust its mouth out, sucking, and no gap show
m.bone('maw', 'head', (0, 42, -7))
m.cube('maw', 'lip_top', (-2.7, 43.5, -8.6), (2.7, 44.7, -5.6), 'lip')
m.cube('maw', 'lip_bottom', (-2.7, 39.3, -8.6), (2.7, 40.5, -5.6), 'lip')
m.pair('maw', 'lip_side', (1.5, 40.5, -8.6), (2.7, 43.5, -5.6), 'lip')
for x in (-1.0, 0.0, 1.0):
    m.cube('maw', 'tooth', (x - 0.2, 42.9, -8.4), (x + 0.2, 43.6, -8.0), 'tooth')
    m.cube('maw', 'tooth', (x - 0.2, 40.4, -8.4), (x + 0.2, 41.1, -8.0), 'tooth')
for y in (41.4, 42.4):
    m.pair('maw', 'tooth', (0.9, y - 0.2, -8.4), (1.6, y + 0.2, -8.0), 'tooth')
# its arms: long, thin, hanging forward of it nearly to its knees; and where the hand should be, two short snappers
for side, s in (('r', 1), ('l', -1)):
    X = s * 5.6
    m.bone('arm_' + side, 'chest', (X, 34.4, 0.2), (36, 0, s * 6))
    m.cube('arm_' + side, 'upper_arm', (X - 0.8, 25, -0.8), (X + 0.8, 35, 0.8), 'hide')
    m.bone('forearm_' + side, 'arm_' + side, (X, 25.2, 0), (-8, 0, 0))
    m.cube('forearm_' + side, 'forearm', (X - 0.65, 15.4, -0.65), (X + 0.65, 25.4, 0.65), 'sinew')
    m.cube('forearm_' + side, 'wrist', (X - 0.95, 14.2, -0.95), (X + 0.95, 15.6, 0.95), 'hide_dark')
    m.cube('forearm_' + side, 'strand', (X - 0.15, 16.5, 0.6), (X + 0.15, 21.0, 0.9), 'sinew')
    for part, z0, z1, tip in (('snap_f_', -1.0, -0.1, (-0.2, 0.5)), ('snap_b_', 0.1, 1.0, (-0.5, 0.2))):
        m.bone(part + side, 'forearm_' + side, (X, 14.4, (z0 + z1) / 2))
        m.cube(part + side, 'snapper', (X - 0.6, 11.2, z0), (X + 0.6, 14.5, z1), 'claw')
        m.cube(part + side, 'snapper_tip', (X - 0.45, 10.5, tip[0]), (X + 0.45, 11.4, tip[1]), 'claw')

OPEN = 26

# ---- its scenes ---------------------------------------------------------------------------------------
def merge(*dicts):
    out = {}
    for d in dicts:
        for k, v in d.items(): out.setdefault(k, []).extend(v)
    for k in out: out[k].sort(key=lambda kv: kv[0])
    return out
def later(tracks, dt):
    """Tracks moved dt seconds later."""
    return {b: [(t + dt, v) for t, v in ks] for b, ks in tracks.items()}
def pulse(b, t0, t1, every=0.5, by=(0, 0, -0.8)):
    return {b + '@': [(t0 + k * every / 2, by if k % 2 else (0, 0, 0)) for k in range(int((t1 - t0) / (every / 2)) + 1)]}
LIPS = (0, 42, -8.6)
ARMS_REST = {'arm_r': (36, 0, 6), 'arm_l': (36, 0, -6)}
def snappers(t, open_):
    return {'snap_f_r': [(t, -open_)], 'snap_b_r': [(t, open_)], 'snap_f_l': [(t, -open_)], 'snap_b_l': [(t, open_)]}
material('crumb', lambda: flat('crumb', (40, 38, 42), [(30, 28, 32), (56, 52, 58)], 3, 80))
material('blood_bit', lambda: flat('blood_bit', (120, 14, 24), [(90, 8, 16), (150, 30, 40)], 3, 80))
def fly(bits_, t0, t1, out=1.6, up=4):
    return {b + '@': [(0, (0, 0, 0)), (t0, (0, 0, 0)), ((t0 + t1) / 2, (dx * out * 0.6, up, dz * out * 0.6)), (t1, (dx * out, -dy, dz * out))]
            for b, (dx, dy, dz) in bits_}

# -- walking, seeking ---------------------------------------------------------------------------------------
WALK = {
    'leg_r': [(0, 32), (0.7, -14), (1.4, 32)], 'leg_l': [(0, -14), (0.7, 32), (1.4, -14)],
    'shin_r': [(0, -22), (0.35, -50), (0.7, -14), (1.05, -22), (1.4, -22)], 'shin_l': [(0, -14), (0.35, -22), (0.7, -22), (1.05, -50), (1.4, -14)],
    'arm_r': [(0, (22, 0, 6)), (0.7, (48, 0, 6)), (1.4, (22, 0, 6))], 'arm_l': [(0, (48, 0, -6)), (0.7, (22, 0, -6)), (1.4, (48, 0, -6))],
    'body@': [(0, (0, 0, 0)), (0.35, (0, 0.6, 0)), (0.7, (0, 0, 0)), (1.05, (0, 0.6, 0)), (1.4, (0, 0, 0))],
    'chest': [(0, (STOOP, 4, 0)), (0.7, (STOOP, -4, 0)), (1.4, (STOOP, 4, 0))],
    'head': [(0, (-STOOP + 8, -4, 0)), (0.7, (-STOOP + 8, 4, 0)), (1.4, (-STOOP + 8, -4, 0))]}

# -- it feeds: one comes near; it lunges, its snappers shut on them, its mouth fastens, and it drinks ---------
# (its lunge: bowed further, thrust forward, the mouth brought down to the height of a person's neck)
LUNGE_MOVE = (0, -1.5, -4)
def lunge_pose(c, n):
    return {'body': ((0, 0, 0), LUNGE_MOVE), 'chest': ((c, 0, 0), (0, 0, 0)), 'neck': ((n, 0, 0), (0, 0, 0)), 'head': ((-STOOP + 8, 0, 0), (0, 0, 0))}
C, NK = min(((c, n) for c in range(-80, -30, 2) for n in range(-30, 30, 2)),
            key=lambda cn: abs(where(m, 'maw', LIPS, lunge_pose(*cn))[1] - 27) + abs(cn[1]) * 0.02)
FASTEN = where(m, 'maw', LIPS, lunge_pose(C, NK))
PREY_Z = FASTEN[2] - 3.2                                  # (its neck's front there)
person(m, 'prey', (0, 0, PREY_Z - 26), yaw=180)
FEED = 9.0
JUMP = 18                                                 # (how far back it starts, and leaps)
feed = merge({
    'prop_prey#': shown((0, FEED), length=FEED),
    'prop_prey@': keys(0, (0, 0, 0), 1.8, (0, 0, 26), 3.0, (0, 0, 26), 6.0, (0, -1.5, 26), 7.5, (0, -5, 26), FEED, (0, -5, 26)),
    'prop_prey_leg_r': keys(0, 0, 0.45, 28, 0.9, -28, 1.35, 28, 1.8, 0, 6.0, 0, 7.5, (60, 0, 0), FEED, (60, 0, 0)),
    'prop_prey_leg_l': keys(0, 0, 0.45, -28, 0.9, 28, 1.35, -28, 1.8, 0, 6.0, 0, 7.5, (30, 0, 0), FEED, (30, 0, 0)),
    # (they put up their hands; the snappers shut on them; then, weak from the blood lost, they sway and sink)
    'prop_prey_arm_r': keys(0, 0, 2.5, 0, 2.85, (70, 0, 10), 3.0, (80, 0, 14), FEED, (60, 0, 20)),
    'prop_prey_arm_l': keys(0, 0, 2.5, 0, 2.85, (70, 0, -10), 3.0, (80, 0, -14), FEED, (60, 0, -20)),
    'prop_prey_body': keys(0, 0, 3.0, 0, 4.0, (0, 0, 6), 5.0, (0, 0, -6), 6.0, (8, 0, 4), 7.5, (16, 0, 0), FEED, (16, 0, 0)),
    'prop_prey_head': keys(0, 0, 3.0, (-30, 0, 0), 5.0, (-20, 0, 10), 7.5, (10, 0, -10), FEED, (10, 0, -10)),
    # it: still, seeking, a leap away; it crouches, and springs with all it has, through the air, its snappers
    # open before it, and lands on them (it fastens at 3.0s); it drinks, the bladder on its back swelling
    'body@': keys(0, (0, 0, JUMP), 2.2, (0, 0, JUMP), 2.6, (0, -4, JUMP + 1.5), 2.68, (0, -4, JUMP + 1.5),
                  2.84, (0, 5, JUMP * 0.45), 3.0, LUNGE_MOVE, 3.15, (0, -3, LUNGE_MOVE[2] - 0.5), 3.5, LUNGE_MOVE,
                  6.0, LUNGE_MOVE, 7.5, (0, -4.5, -4), FEED, (0, -4.5, -4)),
    'chest': keys(0, (STOOP, 0, 0), 2.2, (STOOP, 0, 0), 2.6, (STOOP - 12, 0, 0), 2.68, (STOOP - 12, 0, 0), 2.84, (STOOP + 14, 0, 0),
                  3.0, (C, 0, 0), 6.0, (C, 0, 0), 7.5, (C - 6, 0, 0), FEED, (C - 6, 0, 0)),
    'neck': keys(0, -8, 2.2, -8, 2.6, 6, 2.68, 6, 2.84, -24, 3.0, NK, FEED, NK),
    'head': keys(0, (-STOOP + 8, 0, 0), 1.0, (-STOOP + 8, 12, 0), 2.0, (-STOOP + 8, 0, 0)),
    # (its legs: bent deep, then thrown out straight behind it as it springs, and bent again to take its landing)
    'leg_r': keys(0, 12, 2.2, 12, 2.6, 56, 2.68, 56, 2.84, -34, 3.0, 30, 3.15, 44, 3.5, 22, FEED, 22),
    'leg_l': keys(0, 12, 2.2, 12, 2.6, 50, 2.68, 50, 2.84, -40, 3.0, -6, 3.15, 10, 3.5, 2, FEED, 2),
    'shin_r': keys(0, -22, 2.2, -22, 2.6, -80, 2.68, -80, 2.84, -4, 3.0, -40, 3.15, -64, 3.5, -38, FEED, -38),
    'shin_l': keys(0, -22, 2.2, -22, 2.6, -74, 2.68, -74, 2.84, -8, 3.0, -30, 3.15, -50, 3.5, -26, FEED, -26),
    'arm_r': keys(0, ARMS_REST['arm_r'], 2.2, ARMS_REST['arm_r'], 2.6, (-10, 0, 14), 2.68, (-10, 0, 14), 2.84, (96, 0, 24), 3.0, (78, 0, 8), FEED, (72, 0, 8)),
    'arm_l': keys(0, ARMS_REST['arm_l'], 2.2, ARMS_REST['arm_l'], 2.6, (-10, 0, -14), 2.68, (-10, 0, -14), 2.84, (96, 0, -24), 3.0, (78, 0, -8), FEED, (72, 0, -8)),
    'snap_f_r': keys(0, 0, 2.68, 0, 2.84, -OPEN * 1.4, 2.96, -OPEN * 1.4, 3.02, 0), 'snap_b_r': keys(0, 0, 2.68, 0, 2.84, OPEN * 1.4, 2.96, OPEN * 1.4, 3.02, 0),
    'snap_f_l': keys(0, 0, 2.68, 0, 2.84, -OPEN * 1.4, 2.96, -OPEN * 1.4, 3.02, 0), 'snap_b_l': keys(0, 0, 2.68, 0, 2.84, OPEN * 1.4, 2.96, OPEN * 1.4, 3.02, 0),
    'bladder#': keys(0, 1, 3.2, 1, 7.5, 1.45, FEED, 1.45)}, pulse('maw', 3.2, 7.5, 0.6, (0, 0, -0.9)))

# -- a monstrivore: it drinks a lesser monster dry ------------------------------------------------------------
def stoop_pose(c, n, dy):
    return {'body': ((0, 0, 0), (0, dy, -2)), 'chest': ((c, 0, 0), (0, 0, 0)), 'neck': ((n, 0, 0), (0, 0, 0)), 'head': ((-STOOP + 8, 0, 0), (0, 0, 0)),
            'leg_r': ((40, 0, 0), (0, 0, 0)), 'leg_l': ((40, 0, 0), (0, 0, 0)), 'shin_r': ((-70, 0, 0), (0, 0, 0)), 'shin_l': ((-70, 0, 0), (0, 0, 0))}
C2, N2 = min(((c, n) for c in range(-100, -40, 2) for n in range(-40, 30, 2)),
             key=lambda cn: abs(where(m, 'maw', LIPS, stoop_pose(cn[0], cn[1], -7))[1] - 7.8) + abs(cn[1]) * 0.02)
DOWN = where(m, 'maw', LIPS, stoop_pose(C2, N2, -7))
lesser(m, 'lesser', (DOWN[0] + 34, 0, DOWN[2] - 0.6), yaw=90)
m.groups['prop_lesser']['origin'][1] = 7.5            # (it shrivels up toward the mouth fastened on its top)
MON = 8.0
monstrivore = merge({
    'prop_lesser@': keys(0, (0, 0, 0), 2.4, (-34, 0, 0)),
    'prop_lesser_legs': [(k * 0.12, (0, 0, 14 if k % 2 else -14)) for k in range(21)] + keys(2.6, 0, 3.0, 0, 3.3, (0, 0, 20), 3.6, (0, 0, -20), 3.9, (0, 0, 20), 4.2, 0),
    # (drunk dry: it goes flat and shrivels)
    'prop_lesser#': keys(0, 1, 3.4, 1, 6.0, (1.1, 0.2, 1.1), 6.6, (1.1, 0.2, 1.1), 6.601, 0, MON, 0),
    'body@': keys(0, (0, 0, 0), 2.4, (0, 0, 0), 3.0, (0, -7, -2), 6.2, (0, -7, -2), 7.0, (0, 0, 0)),
    'leg_r': keys(0, 12, 2.4, 12, 3.0, 40, 6.2, 40, 7.0, 12), 'leg_l': keys(0, 12, 2.4, 12, 3.0, 40, 6.2, 40, 7.0, 12),
    'shin_r': keys(0, -22, 2.4, -22, 3.0, -70, 6.2, -70, 7.0, -22), 'shin_l': keys(0, -22, 2.4, -22, 3.0, -70, 6.2, -70, 7.0, -22),
    'chest': keys(0, (STOOP, 0, 0), 2.4, (STOOP, 0, 0), 3.0, (C2, 0, 0), 6.2, (C2, 0, 0), 7.0, (STOOP, 0, 0)),
    'neck': keys(0, -8, 2.4, -8, 3.0, N2, 6.2, N2, 7.0, -8),
    'head': keys(0, (-STOOP + 8, 0, 0), 1.0, (-STOOP + 8, -24, 0), 2.2, (-STOOP + 8, 0, 0)),
    'arm_r': keys(0, ARMS_REST['arm_r'], 2.4, ARMS_REST['arm_r'], 3.0, (60, 0, 20), 6.2, (60, 0, 20), 7.0, ARMS_REST['arm_r']),
    'arm_l': keys(0, ARMS_REST['arm_l'], 2.4, ARMS_REST['arm_l'], 3.0, (60, 0, -20), 6.2, (60, 0, -20), 7.0, ARMS_REST['arm_l']),
    'snap_f_r': keys(0, 0, 2.7, -OPEN, 3.1, 0), 'snap_b_r': keys(0, 0, 2.7, OPEN, 3.1, 0),
    'snap_f_l': keys(0, 0, 2.7, -OPEN, 3.1, 0), 'snap_b_l': keys(0, 0, 2.7, OPEN, 3.1, 0),
    'bladder#': keys(0, 1, 3.2, 1, 6.2, 1.35, 7.4, 1.35, MON, 1)}, pulse('maw', 3.2, 6.2, 0.6, (0, 0, -0.9)))

# -- the sea: its water is poison to it, and it comes apart ---------------------------------------------------
sea(m, 'sea', (0, 0, -4), 26)
_, CRUMBS = bits(m, 'crumbs', 'crumb', (0, 26, 0), 14, 1.4, 8.0)
_, CRUMBS2 = bits(m, 'crumbs_low', 'crumb', (0, 12, 0), 10, 1.2, 6.0, seed=2)
SEA = 7.0
sea_ = merge({
    'prop_sea#': shown((0, SEA), length=SEA),
    'prop_sea@': keys(0, (0, -1, 0), 1.2, (0, 16, 0), 5.4, (0, 16, 0), 6.4, (0, -1, 0)),
    # (it thrashes in it: its head thrown back, its arms up)
    'chest': keys(0, (STOOP, 0, 0), 1.2, (STOOP, 0, 0), 1.6, (STOOP + 30, 12, 0), 2.0, (STOOP + 24, -12, 0), 2.4, (STOOP + 34, 8, 0), 2.8, (STOOP + 20, 0, 0)),
    'head': keys(0, (-STOOP + 8, 0, 0), 1.2, (-STOOP + 8, 0, 0), 1.6, (-STOOP + 40, 20, 0), 2.2, (-STOOP + 40, -20, 0), 2.8, (-STOOP + 30, 0, 0)),
    'arm_r': keys(0, ARMS_REST['arm_r'], 1.2, ARMS_REST['arm_r'], 1.6, (160, 0, 30), 2.0, (120, 0, 10), 2.4, (170, 0, 30)),
    'arm_l': keys(0, ARMS_REST['arm_l'], 1.2, ARMS_REST['arm_l'], 1.8, (150, 0, -30), 2.2, (110, 0, -10), 2.6, (170, 0, -30)),
    # (and comes apart: snappers, arms, head, and the rest of it, crumbling and sinking)
    'snap_f_r#': keys(0, 1, 2.6, 1, 2.8, 0), 'snap_b_r#': keys(0, 1, 2.6, 1, 2.8, 0), 'snap_f_l#': keys(0, 1, 2.7, 1, 2.9, 0), 'snap_b_l#': keys(0, 1, 2.7, 1, 2.9, 0),
    'forearm_r#': keys(0, 1, 2.9, 1, 3.2, 0), 'forearm_l#': keys(0, 1, 3.0, 1, 3.3, 0),
    'arm_r#': keys(0, 1, 3.2, 1, 3.5, 0), 'arm_l#': keys(0, 1, 3.3, 1, 3.6, 0),
    'head#': keys(0, 1, 3.4, 1, 3.8, 0), 'bladder#': keys(0, 1, 3.4, 1, 3.6, 1.2, 3.8, 0),
    'body@': keys(0, (0, 0, 0), 3.4, (0, 0, 0), 4.6, (0, -40, 0), SEA - 0.01, (0, -40, 0)),
    'body#': keys(0, 1, 4.6, 1, 4.601, 0, SEA - 0.01, 0, SEA, 1),
    'prop_crumbs#': shown((2.6, 4.8), length=SEA), 'prop_crumbs_low#': shown((3.2, 5.0), length=SEA)},
    fly(CRUMBS, 2.6, 4.6, 1.5, 3), fly(CRUMBS2, 3.2, 5.0, 1.8, 2))
# (when it is whole again at the end, so is all of it)
for b in ('snap_f_r#', 'snap_b_r#', 'snap_f_l#', 'snap_b_l#', 'forearm_r#', 'forearm_l#', 'arm_r#', 'arm_l#', 'head#', 'bladder#'):
    sea_[b] += [(SEA - 0.01, 0), (SEA, 1)]

# -- slain: struck, it heals itself from its bladder; struck again and again, it dies; and a glass bottle held to
# its body fills from it with a potion of healing ------------------------------------------------------------------
person(m, 'slayer', (0, 0, -30), yaw=180)
sword(m, 'sword', 'prop_slayer_arm_r', (6, 12, -30))
_, BLOOD = bits(m, 'blood', 'blood_bit', (0, 26, -2), 7, 0.9, 3.0)
potion(m, 'potion', (-6, 6.0, -30), parent='prop_slayer_arm_l')     # (in their left hand, hanging from it)
DEATH = {
    'body': [(0, 0), (0.4, 6), (1.2, -70), (1.6, -78)],
    'body@': [(0, (0, 0, 0)), (0.5, (0, -5, 0)), (1.2, (0, -16, -3)), (1.6, (0, -17.5, -3))],
    'leg_r': [(0, 12), (0.5, 60), (1.6, 20)], 'leg_l': [(0, 12), (0.5, 50), (1.6, 14)],
    'shin_r': [(0, -22), (0.5, -90), (1.6, -30)], 'shin_l': [(0, -22), (0.5, -80), (1.6, -24)],
    'arm_r': [(0, (36, 0, 6)), (1.2, (150, 0, 20))], 'arm_l': [(0, (36, 0, -6)), (1.2, (140, 0, -26))],
    'head': [(0, (-STOOP + 8, 0, 0)), (1.6, (-STOOP + 10, 20, 30))],
    'snap_f_r': [(0, 0), (1.0, -OPEN)], 'snap_b_r': [(0, 0), (1.0, OPEN)], 'snap_f_l': [(0, 0), (1.0, -OPEN)], 'snap_b_l': [(0, 0), (1.0, OPEN)]}
SLAIN = 10.0
HITS = (1.2, 4.4, 5.2)
arm = keys(0, 0)
for h in HITS: arm += keys(h - 0.4, 190, h, 40, h + 0.3, 40)
staggers = keys(0, (STOOP, 0, 0), 1.2, (STOOP, 0, 0), 1.35, (STOOP + 16, 0, 0), 1.8, (STOOP + 8, 0, 0), 3.6, (STOOP, 0, 0),
                4.4, (STOOP, 0, 0), 4.55, (STOOP + 16, 0, 0), 5.0, (STOOP + 10, 0, 0))
slain = merge({
    'prop_slayer#': shown((0, SLAIN), length=SLAIN), 'prop_sword#': shown((0, SLAIN), length=SLAIN),
    'prop_slayer_arm_r': arm + keys(6.0, 40, 6.9, 40, 7.3, 10, SLAIN, 10),
    # (it dead, they come back to it, hold an empty bottle to it, and it fills; and they lift it up)
    'prop_slayer_arm_l': keys(0, (20, 0, -10), 6.9, (20, 0, -10), 7.6, (34, 0, -6), 8.9, (34, 0, -6), 9.3, (150, 0, -10), SLAIN, (150, 0, -10)),
    'prop_blood#': shown((1.2, 2.0), (4.4, 5.6), length=SLAIN),
    'chest': staggers + later({'chest': [(0, (STOOP + 10, 0, 0)), (1.6, (STOOP + 10, 0, 0))]}, 5.3)['chest'],
    # (it heals: the bladder shrinks as the blood in it goes into it, and it stands again)
    'bladder#': keys(0, 1.4, 1.8, 1.4, 3.4, 0.9, 3.6, 1.0, 7.8, 1.0, 8.8, 0.6, SLAIN, 0.6),
    'bladder@': [(1.8 + k * 0.2, (0, 0, 0.6 if k % 2 else 0)) for k in range(9)],
    'prop_potion#': shown((6.9, SLAIN), length=SLAIN),
    'prop_potion_drink#': keys(0, 0, 7.8, 0, 8.8, 1, SLAIN, 1),
    'prop_potion': keys(0, 0, 7.6, 0, 7.9, (6, 0, 0), 8.9, (6, 0, 0), 9.3, (-150, 0, 0), SLAIN, (-150, 0, 0)),
    # (the last blow struck, they step back from it as it falls; and come to it again)
    'prop_slayer@': keys(0, (0, 0, 0), 5.5, (0, 0, 0), 6.1, (0, 0, -16), 6.9, (0, 0, -16), 7.6, (0, 0, -4), SLAIN, (0, 0, -4)),
    'prop_slayer_leg_r': keys(0, 0, 5.5, 0, 5.7, -26, 5.9, 26, 6.1, 0, 6.9, 0, 7.1, 26, 7.35, -26, 7.6, 0),
    'prop_slayer_leg_l': keys(0, 0, 5.5, 0, 5.7, 26, 5.9, -26, 6.1, 0, 6.9, 0, 7.1, -26, 7.35, 26, 7.6, 0),
    'prop_slayer_body': keys(0, 0, 7.5, 0, 7.8, (-40, 0, 0), 8.9, (-40, 0, 0), 9.3, 0),
    'arm_r': keys(0, ARMS_REST['arm_r'], 1.2, ARMS_REST['arm_r'], 1.5, (70, 0, 24), 2.4, ARMS_REST['arm_r']),
    'arm_l': keys(0, ARMS_REST['arm_l'], 1.2, ARMS_REST['arm_l'], 1.5, (70, 0, -24), 2.4, ARMS_REST['arm_l'])},
    later({k: v for k, v in DEATH.items()}, 5.3), fly(BLOOD, 1.2, 2.0, 1.3, 2))
slain['chest'] = [kv for kv in slain['chest'] if kv[0] <= 5.3] + [(SLAIN, (STOOP + 10, 0, 0))]
slain['arm_r'] = [kv for kv in slain['arm_r'] if kv[0] < 5.3 or kv[0] >= 5.3]

m.save({
    # it stands, hardly breathing, its blind head going slowly from side to side; its mouth works; its snappers
    # open and shut, now and then, on nothing
    'idle': ('loop', 3.2, {
        'chest': [(0, (STOOP, 0, 0)), (1.6, (STOOP - 3, 0, 0)), (3.2, (STOOP, 0, 0))],
        'bladder@': [(0, (0, 0, 0)), (0.8, (0, 0, 0.3)), (1.6, (0, 0, 0)), (2.4, (0, 0, 0.3)), (3.2, (0, 0, 0))],
        'head': [(0, (-STOOP + 8, 0, 0)), (0.8, (-STOOP + 8, 14, 4)), (2.0, (-STOOP + 8, -12, -4)), (3.2, (-STOOP + 8, 0, 0))],
        'maw@': [(0, (0, 0, 0)), (0.4, (0, 0, -0.5)), (0.8, (0, 0, 0)), (1.2, (0, 0, -0.5)), (1.6, (0, 0, 0)), (3.2, (0, 0, 0))],
        'snap_f_r': [(0, 0), (2.2, 0), (2.35, -OPEN), (2.5, 0), (3.2, 0)], 'snap_b_r': [(0, 0), (2.2, 0), (2.35, OPEN), (2.5, 0), (3.2, 0)],
        'snap_f_l': [(0, 0), (1.0, 0), (1.15, -OPEN), (1.3, 0), (3.2, 0)], 'snap_b_l': [(0, 0), (1.0, 0), (1.15, OPEN), (1.3, 0), (3.2, 0)],
        'arm_r': [(0, (36, 0, 6)), (1.6, (39, 0, 6)), (3.2, (36, 0, 6))], 'arm_l': [(0, (36, 0, -6)), (1.6, (33, 0, -6)), (3.2, (36, 0, -6))]}),
    'walk': ('loop', 1.4, WALK), 'feed': ('loop', FEED, feed), 'monstrivore': ('loop', MON, monstrivore),
    'sea': ('loop', SEA, sea_), 'slain': ('loop', SLAIN, slain)})
if os.environ.get('SHOW'): print('fasten', FASTEN, C, NK, '| down', DOWN, C2, N2)
print('Made', ['placeholder_monster'])
