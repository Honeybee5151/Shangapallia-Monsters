"""Makes Sevgi's cave bat, for the Creatures book (models/cave_bat.bbmodel). Run from anywhere:

    python models/make_cave_bat.py

A bat-like creature of caves, of great caverns and lush caves: dark grey fur, big ears, wide wings, and small
glowing blue markings on its body and wings. It finds its way, its food and its kin by echolocation; by day it
hangs upside down from the cave's ceiling, its young clinging to it; it is peaceful and curious, and fed glow
berries it comes to trust you and follows you about.

Animations: idle (it hovers, flapping), hang (by day, upside down from the ceiling, its baby on it), echo (it
calls, and its calls go out before it in rings), berries (it eats glow berries from one's hand, and then follows
them about). Front is -z. The texture has two pixels to a model pixel, and is in the model.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bestiary import *

# ---- its stuff ------------------------------------------------------------------------------------
FUR, FUR_DK, FUR_LT = (66, 64, 70), (46, 44, 50), (88, 86, 94)
blotched('fur', FUR, [FUR_DK, FUR_LT], 4, 18, (1.2, 2.6))
blotched('fur_dark', FUR_DK, [(36, 34, 40), FUR], 3, 14, (1.0, 2.2))
blotched('fur_baby', (104, 102, 110), [(124, 122, 130), (86, 84, 92)], 5, 22, (1.0, 2.0))
flat('membrane', (84, 70, 88), [(72, 60, 76), (96, 82, 100)], 3, 90)
flat('strut', (34, 32, 38), [(28, 26, 32)], 2, 40)
flat('ear_in', (112, 86, 98), [(96, 72, 84), (126, 100, 112)], 3, 60)
flat('glow', (96, 222, 255), [(150, 240, 255), (70, 196, 240)], 3, 60)
flat('nose', (30, 28, 34), [(22, 20, 26)], 2, 30)
flat('claw', (182, 176, 168), [(160, 154, 146)], 2, 30)
# its eyes: small and black, a blue glint in each
K, G = (12, 12, 16), (150, 236, 255)
face('face_eye', K, 2, 2, [(0, 0, 0, 0, G)])

m = Model('cave_bat')
m.bone('root', None, (0, 0, 0))
m.bone('body', 'root', (0, 8, 0))
m.cube('body', 'body', (-2.5, 5, -2), (2.5, 10, 2), 'fur')
m.cube('body', 'chest', (-1.9, 5.6, -2.3), (1.9, 9.4, -1.8), 'fur_dark')
m.cube('body', 'ruff', (-2.8, 9.0, -2.3), (2.8, 10.4, 2.3), 'fur')
# its markings: small, glowing blue, on its back and its chest
for lo, hi in (((-1.6, 7.6, 2.0), (-0.6, 8.2, 2.25)), ((0.6, 7.6, 2.0), (1.6, 8.2, 2.25)), ((-0.4, 6.2, 2.0), (0.4, 6.8, 2.25)),
               ((-0.7, 8.4, -2.45), (0.7, 8.8, -2.25))):
    m.cube('body', 'mark', lo, hi, 'glow')
m.bone('feet', 'body', (0, 5, 0))
for s in (1, -1):
    m.cube('feet', 'leg', (s * 1.2 - 0.4, 3.9, -0.4), (s * 1.2 + 0.4, 5.1, 0.4), 'fur_dark')
    m.cube('feet', 'claw', (s * 1.2 - 0.5, 3.4, -0.9), (s * 1.2 + 0.5, 3.9, 0.3), 'claw')

# its head: round, a short snout, and its great ears
m.bone('head', 'body', (0, 10, -0.5))
m.cube('head', 'head', (-2.4, 10, -4), (2.4, 14, 0.8), 'fur')
m.cube('head', 'snout', (-1.2, 10.4, -4.8), (1.2, 12.2, -3.9), 'fur')
m.cube('head', 'nose', (-0.5, 11.5, -5.0), (0.5, 12.1, -4.75), 'nose')
for s in (1, -1):
    m.cube('head', 'eye', (s * 1.3 - 0.45, 12.4, -4.15), (s * 1.3 + 0.45, 13.3, -3.95), 'nose', front='face_eye')
    m.cube('head', 'fang', (s * 0.5 - 0.15, 10.0, -4.85), (s * 0.5 + 0.15, 10.5, -4.7), 'claw')
    m.cube('head', 'mark', (s * 1.8 - 0.3, 13.0, -4.1), (s * 1.8 + 0.3, 13.4, -3.95), 'glow')
    e = 'ear_' + ('r' if s > 0 else 'l')
    m.bone(e, 'head', (s * 1.6, 14, -1.6), (0, 0, s * -14))
    m.cube(e, 'ear', (s * 1.6 - 0.9, 13.8, -2.3), (s * 1.6 + 0.9, 18.6, -1.0), 'fur')
    m.cube(e, 'ear_tip', (s * 1.6 - 0.5, 18.6, -2.1), (s * 1.6 + 0.5, 19.6, -1.2), 'fur')
    m.cube(e, 'ear_in', (s * 1.6 - 0.5, 14.4, -2.4), (s * 1.6 + 0.5, 18.2, -2.25), 'ear_in')

# its wings: wide, of thin skin between long fingers, spread out to the sides, a mark or two glowing on each;
# in two, to fold
for s_ in (1, -1):
    w = 'wing_' + ('r' if s_ > 0 else 'l'); t = 'wingtip_' + ('r' if s_ > 0 else 'l')
    m.bone(w, 'body', (s_ * 2.4, 9.5, 0.2))
    m.cube(w, 'arm', (s_ * 2.4, 9.1, -0.2), (s_ * 8.2, 9.9, 0.6), 'strut')
    m.cube(w, 'membrane', (s_ * 2.4, 5.4, 0.1), (s_ * 8.0, 9.2, 0.35), 'membrane')
    m.cube(w, 'membrane', (s_ * 2.4, 4.6, 0.1), (s_ * 5.0, 5.4, 0.35), 'membrane')
    m.cube(w, 'finger', (s_ * 5.6, 5.0, -0.0), (s_ * 6.0, 9.2, 0.45), 'strut')
    for z0, z1 in ((-0.05, 0.1), (0.35, 0.5)):
        m.cube(w, 'mark', (s_ * 3.4, 7.2, z0), (s_ * 4.4, 8.0, z1), 'glow')
    m.bone(t, w, (s_ * 8.0, 9.5, 0.2))
    m.cube(t, 'finger', (s_ * 8.0, 9.1, -0.1), (s_ * 13.8, 9.8, 0.55), 'strut')
    m.cube(t, 'membrane', (s_ * 8.0, 6.0, 0.1), (s_ * 13.4, 9.1, 0.35), 'membrane')
    m.cube(t, 'membrane', (s_ * 8.0, 5.0, 0.1), (s_ * 11.0, 6.0, 0.35), 'membrane')
    m.cube(t, 'finger', (s_ * 10.4, 5.6, -0.0), (s_ * 10.8, 9.1, 0.45), 'strut')
    m.cube(t, 'thumb', (s_ * 7.6, 9.8, -0.3), (s_ * 8.4, 10.6, 0.5), 'claw')
    for z0, z1 in ((-0.05, 0.1), (0.35, 0.5)):
        m.cube(t, 'mark', (s_ * 11.6, 7.4, z0), (s_ * 12.4, 8.2, z1), 'glow')
    m.cube(t, 'mark', (s_ * 8.8, 6.2, -0.05), (s_ * 9.4, 6.8, 0.1), 'glow')

# ---- the things of its scenes -------------------------------------------------------------------------
# its baby: smaller and fluffier, clinging to its mother's chest (on her, and so hidden till a scene shows it)
m.bone('prop_baby', 'body', (0, 7, -2.6))
m.cube('prop_baby', 'body', (-1.4, 5.0, -4.1), (1.4, 7.8, -2.1), 'fur_baby')
m.cube('prop_baby', 'fluff', (-1.7, 6.6, -4.3), (1.7, 7.9, -1.9), 'fur_baby')
m.cube('prop_baby', 'head', (-1.5, 7.8, -4.4), (1.5, 10.2, -2.0), 'fur_baby')
m.cube('prop_baby', 'nose', (-0.3, 8.6, -4.55), (0.3, 9.0, -4.35), 'nose')
for s in (1, -1):
    m.cube('prop_baby', 'eye', (s * 0.8 - 0.3, 9.1, -4.55), (s * 0.8 + 0.3, 9.6, -4.4), 'nose', front='face_eye')
    m.cube('prop_baby', 'ear', (s * 1.0 - 0.45, 10.0, -3.6), (s * 1.0 + 0.45, 11.8, -2.9), 'fur_baby')
    m.cube('prop_baby', 'wing', (s * 1.4, 5.6, -3.8), (s * 1.9, 7.6, -2.4), 'membrane')
blotched('stone', (92, 90, 88), [(76, 74, 72), (110, 108, 104)], 3, 16, (1.5, 3))
flat('berry', (255, 186, 56), [(255, 226, 120), (236, 150, 30)], 3, 40)
flat('leaf', (70, 140, 52), [(52, 112, 40), (96, 168, 70)], 3, 40)
flat('echo', (170, 236, 255), [(200, 246, 255)], 2, 20)

# -- it hovers -------------------------------------------------------------------------------------------
def flap(t0, t1, every=0.5, up=38, down=-30, bob=0.8):
    """Its wings beating, from t0 to t1, and it rising and falling with them."""
    n = int(round((t1 - t0) / every))
    tr = {'wing_r': [], 'wing_l': [], 'wingtip_r': [], 'wingtip_l': [], 'body@': []}
    for k in range(n + 1):
        t = t0 + k * every
        tr['wing_r'] += [(t, (0, 0, up)), (t + every / 2, (0, 0, down))] if k < n else [(t, (0, 0, up))]
        tr['wing_l'] += [(t, (0, 0, -up)), (t + every / 2, (0, 0, -down))] if k < n else [(t, (0, 0, -up))]
        tr['wingtip_r'] += [(t + every * 0.1, (0, 0, 16)), (t + every * 0.6, (0, 0, -22))] if k < n else []
        tr['wingtip_l'] += [(t + every * 0.1, (0, 0, -16)), (t + every * 0.6, (0, 0, 22))] if k < n else []
        tr['body@'] += [(t, (0, -bob / 2, 0)), (t + every / 2, (0, bob / 2, 0))] if k < n else [(t, (0, -bob / 2, 0))]
    return tr
def merge(*dicts):
    out = {}
    for d in dicts:
        for k, v in d.items(): out.setdefault(k, []).extend(v)
    for k in out: out[k].sort(key=lambda kv: kv[0])
    return out
IDLE = 2.0
idle = merge(flap(0, IDLE), {
    'body': keys(0, (14, 0, 0), IDLE, (14, 0, 0)),                     # (leaning into its flight)
    'head': keys(0, (-12, 0, 0), 1.0, (-12, 10, 0), IDLE, (-12, 0, 0)),
    'ear_r': keys(0, (0, 0, -14), 0.6, (6, 0, -18), 1.4, (0, 0, -14)), 'ear_l': keys(0, (0, 0, 14), 0.8, (6, 0, 18), 1.6, (0, 0, 14))})

# -- by day it hangs upside down from the ceiling, its baby clinging to it ----------------------------------
HANG = 6.0
UP = 24.0                                        # (how high it is lifted, turned over, to hang from the ceiling)
m.bone('prop_ceiling', None, (0, UP - 4, 0))
for lo, hi in (((-9, UP - 4.2, -6), (9, UP, 6)), ((-8, UP - 5.2, -5), (-4, UP - 4.0, -1)), ((4, UP - 5.6, 1), (8, UP - 4.0, 5))):
    m.cube('prop_ceiling', 'rock', lo, hi, 'stone')
FOLD_R, FOLD_L = (0, -20, -96), (0, 20, 96)        # (its wings folded down about it)
TIP_R, TIP_L = (0, 0, -160), (0, 0, 160)
hang = {
    'prop_ceiling#': shown((0, HANG), length=HANG), 'prop_baby#': shown((0, HANG), length=HANG),
    'root': keys(0, (0, 0, 180), 1.5, (0, 0, 176), 3.0, (0, 0, 180), 4.5, (0, 0, 184), HANG, (0, 0, 180)),
    'root@': keys(0, (0, UP - 0.9, 0), HANG, (0, UP - 0.9, 0)),
    'wing_r': keys(0, FOLD_R, 3.4, FOLD_R, 3.7, (0, 0, -40), 4.3, (0, 0, -40), 4.6, FOLD_R, HANG, FOLD_R),
    'wing_l': keys(0, FOLD_L, HANG, FOLD_L),
    'wingtip_r': keys(0, TIP_R, 3.4, TIP_R, 3.7, (0, 0, -10), 4.3, (0, 0, -10), 4.6, TIP_R, HANG, TIP_R),
    'wingtip_l': keys(0, TIP_L, HANG, TIP_L),
    # (it lifts its head to look about, its ears turning; its baby nuzzles it)
    'head': keys(0, (0, 0, 0), 1.2, (-24, 0, 0), 2.0, (-24, 30, 0), 2.8, (-24, -30, 0), 3.4, (0, 0, 0)),
    'ear_r': keys(0, (0, 0, -14), 2.0, (10, 0, -20), 2.8, (0, 0, -14), 5.0, (0, 0, -14), 5.15, (14, 0, -14), 5.3, (0, 0, -14)),
    'ear_l': keys(0, (0, 0, 14), 2.0, (0, 0, 14), 2.8, (10, 0, 20), 3.6, (0, 0, 14)),
    'prop_baby': keys(0, (0, 0, 0), 4.6, (0, 0, 0), 4.9, (-14, 0, 6), 5.2, (-14, 0, -6), 5.5, (0, 0, 0))}

# -- it calls, and its calls go out before it in rings, and come back to it -----------------------------------
ECHO = 3.0
MOUTH = (0, 11.0, -5.2)
RINGS = []
for i in range(3):
    b = 'prop_ring%d' % i
    m.bone(b, 'root', MOUTH)
    x, y, z = MOUTH; h, th = 1.0, 0.12
    for lo, hi in (((x - h, y + h - th, z), (x + h, y + h, z + 0.1)), ((x - h, y - h, z), (x + h, y - h + th, z + 0.1)),
                   ((x - h, y - h, z), (x - h + th, y + h, z + 0.1)), ((x + h - th, y - h, z), (x + h, y + h, z + 0.1))):
        m.cube(b, 'ring', lo, hi, 'echo')
    RINGS.append(b)
echo = merge(flap(0, ECHO, every=0.6, up=30, down=-24, bob=0.6), {
    'body': keys(0, (10, 0, 0), ECHO, (10, 0, 0)),
    'head': keys(0, (-10, 0, 0), ECHO, (-10, 0, 0)),
    # (its ears pricked forward the while, to hear its calls come back)
    'ear_r': keys(0, (24, 0, -6), ECHO, (24, 0, -6)), 'ear_l': keys(0, (24, 0, 6), ECHO, (24, 0, 6))})
for i, b in enumerate(RINGS):
    t0 = i * 0.5
    echo[b + '#'] = keys(0, 0, t0, 0, t0 + 0.02, 0.6, t0 + 1.4, 3.2, t0 + 1.42, 0, ECHO, 0)
    echo[b + '@'] = keys(0, (0, 0, 0), t0, (0, 0, 0), t0 + 1.4, (0, 0, -20), t0 + 1.42, (0, 0, 0))
# (its jaw: a little open, for each call)
echo['head'] = merge(echo, {'head': [(i * 0.5, (-16, 0, 0)) for i in range(3)] + [(i * 0.5 + 0.15, (-10, 0, 0)) for i in range(3)]})['head']

# -- glow berries: one holds them out; it comes and eats from their hand, and then keeps by them -----------------
BERRIES = 9.0
person(m, 'friend', (0, 0, -40), yaw=180, parent=None)          # (not on the bat: it does not go where it goes)
m.bone('prop_berries', 'prop_friend_arm_r', (6, 11.4, -40))
for lo, hi, mat in (((5.3, 10.6, -40.6), (6.5, 11.8, -39.4), 'berry'), ((6.3, 10.2, -40.0), (7.3, 11.2, -39.0), 'berry'),
                    ((5.5, 9.8, -39.6), (6.5, 10.8, -38.6), 'berry'), ((5.9, 11.6, -40.2), (6.4, 12.4, -39.7), 'leaf')):
    m.cube('prop_berries', 'berry', lo, hi, mat)
# (where the berries are, their hand held out before them; and where it must be to eat them)
BX, BY, BZ = where(m, 'prop_berries', (6, 10.8, -39.6), {'prop_friend_arm_r': ((90, 0, 0), (0, 0, 0))})
AT_HAND = (BX - MOUTH[0], BY - MOUTH[1], BZ - MOUTH[2] + 1.4)
START = (16, 12, 10)
BY_THEM = (-12, 16, -38)                          # (by their shoulder, facing the way they face)
berries = merge(flap(0, BERRIES, every=0.5, up=36, down=-28), {
    'prop_friend#': shown((0, BERRIES), length=BERRIES),
    'prop_berries#': keys(0, 1, 2.0, 1, 2.6, 0.7, 3.2, 0.35, 3.5, 0, BERRIES - 0.3, 0, BERRIES, 1),
    # (they hold out their hand, and lower it when it has eaten; and look round at it by their shoulder)
    'prop_friend_arm_r': keys(0, 0, 0.6, 90, 3.6, 90, 4.2, 0, BERRIES - 0.6, 0, BERRIES, 0),
    'prop_friend_head': keys(0, 0, 4.6, 0, 5.2, (10, 50, 0), 7.4, (10, 50, 0), 8.0, 0),
    # (it comes from away, curious, slowly, stopping to look; eats; then flies round to keep by them)
    'root@': keys(0, START, 0.8, (10, 13, 0), 1.0, (10, 13, 0), 1.8, AT_HAND, 3.6, AT_HAND, 4.6, (-14, 15, -24),
                  5.2, BY_THEM, 7.6, BY_THEM, BERRIES, START),
    'root': keys(0, (0, 0, 0), 0.8, (0, 20, 0), 1.0, (0, -20, 0), 1.4, (0, 0, 0), 3.6, (0, 0, 0), 4.6, (0, 90, 0),
                 5.2, (0, 180, 0), 7.6, (0, 180, 0), 8.2, (0, 90, 0), BERRIES, (0, 0, 0)),
    'head': keys(0, (-12, 0, 0), 1.0, (-12, 0, 0), 1.2, (-12, 0, 24), 1.4, (-12, 0, 0), 2.0, (-12, 0, 0),
                 2.2, (14, 0, 0), 2.4, (-6, 0, 0), 2.6, (14, 0, 0), 2.8, (-6, 0, 0), 3.0, (14, 0, 0), 3.2, (-6, 0, 0),
                 3.6, (-12, 0, 0), 5.6, (-12, 0, 0), 6.0, (-12, -40, 0), 6.6, (-12, -40, 0), 7.0, (-12, 0, 0), BERRIES, (-12, 0, 0)),
    'body': keys(0, (14, 0, 0), BERRIES, (14, 0, 0))})

m.save({'idle': ('loop', IDLE, idle), 'hang': ('loop', HANG, hang), 'echo': ('loop', ECHO, echo), 'berries': ('loop', BERRIES, berries)})
print('Made', ['cave_bat'])
