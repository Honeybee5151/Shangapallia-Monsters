"""Makes Cochlea biloricata, for the bestiary (models/cochlea_biloricata.bbmodel). Run from anywhere:

    python models/make_cochlea_biloricata.py

A great snail, doubly armoured: a bright green shell, coiled in a whorl on its back, and on the top of its
body's front a dark green helmet of horn, thick at the brow, which in its rage it drives into the ground to make
the ground shake. Its body turquoise and wet, its piercing yellow eyes on short stalks under the helmet's brim
(it sees little with them); its poisonous goo at its mouth.

Animations: idle, walk, attack (it rears and strikes the ground: at 0.7s), hide (it folds into its shell).
Front is -z. The texture has two pixels to a model pixel, and is in the model.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bestiary import *

# ---- its stuff ------------------------------------------------------------------------------------
SHELL, SHELL_DK, SHELL_LT = (96, 200, 70), (52, 128, 44), (150, 228, 110)
BODY, BODY_DK, BODY_LT = (64, 196, 188), (40, 140, 140), (120, 226, 216)
HELM, HELM_DK = (34, 82, 44), (20, 52, 28)
striped('shell', SHELL, SHELL_DK, 5)
flat('shell_rim', SHELL_DK, [shade(SHELL_DK, -10), shade(SHELL_DK, 12)], 3, 200)
blotched('body', BODY, [BODY_LT, BODY_DK], 4, 16, (1.2, 3))
flat('foot', (110, 214, 204), [(94, 198, 190), (130, 228, 218)], 3, 200)
blotched('helmet', HELM, [HELM_DK, shade(HELM, 14)], 3, 18, (1.5, 3.5))
flat('helmet_edge', HELM_DK, [(14, 38, 20), (30, 64, 36)], 3, 120)
flat('goo', (190, 240, 120), [(170, 226, 100), (214, 250, 160)], 3, 80)
flat('mouth', (24, 60, 62), [(16, 44, 46)], 2, 40)
# its eyes: yellow, piercing, a black slit down each
Y, YD, K = (250, 214, 40), (210, 160, 20), (10, 10, 10)
face('face_eye', Y, 2, 2, [(0, 0, 3, 3, Y), (0, 3, 3, 3, YD), (1, 0, 2, 3, K), (0, 0, 0, 0, (255, 246, 180))])

# its shell's side: a whorl, round and round from the middle, on 16 by 16 model pixels
def whorl(name):
    r = random.Random(name); ox, oy = patch(name)
    n = 32; c = (n - 1) / 2
    for y in range(P):
        for x in range(P): px[ox + x, oy + y] = jit(SHELL_DK, 3, r)
    for y in range(n):
        for x in range(n):
            dx, dy = x - c, y - c; d = math.hypot(dx, dy)
            if d > 15.6: continue
            a = math.atan2(dy, dx)
            # (the whorl: a line that goes out 5 pixels each time round)
            t = (d - 5 * (a / (2 * math.pi))) % 5
            col = SHELL_DK if t < 1.3 else shade(SHELL, int(18 - d * 1.2 - (dx + dy) * 0.6))
            if d > 14.4: col = shade(SHELL_DK, -8)
            px[ox + x, oy + y] = jit(col, 3, r)
whorl('face_whorl')

# ---- the snail ------------------------------------------------------------------------------------
m = Model('cochlea_biloricata')
m.bone('root', None, (0, 0, 0))
m.bone('body', 'root', (0, 0, 0))
# its foot: long, low, flared at the edge; its body on it
m.cube('body', 'foot', (-4.6, 0, -12), (4.6, 1.6, 12), 'foot')
for s in (1, -1):
    m.cube('body', 'skirt', (s * 4.4, 0, -10), (s * 5.4, 1.0, 10), 'foot')
m.cube('body', 'mantle', (-3.8, 1.5, -11), (3.8, 5.6, 9), 'body')
m.cube('body', 'mantle_top', (-3.2, 5.4, -8), (3.2, 6.6, 6), 'body')
m.bone('tail', 'body', (0, 0, 12))
m.cube('tail', 'tail', (-3.4, 0, 12), (3.4, 2.4, 17), 'body')
m.cube('tail', 'tail_tip', (-2.2, 0, 16.6), (2.2, 1.4, 21), 'foot')
m.cube('tail', 'tail_end', (-1.1, 0, 20.6), (1.1, 0.8, 23.4), 'foot')

# its shell: a great round whorl on its back, as wide as its body
m.bone('shell', 'body', (0, 5, 4))
SZ, SY, R = 4.5, 13.2, 8            # (the whorl's middle, along and up, and its radius)
for half_z, half_y in ((8, 4.6), (7.2, 6.4), (6.2, 7.4), (4.4, 8)):
    m.cube('shell', 'shell', (-3.6, SY - half_y, SZ - half_z), (3.6, SY + half_y, SZ + half_z), 'shell',
           sides='face_whorl', at=(R - half_z, R - half_y))
m.cube('shell', 'shell_crown', (-2.6, SY + 7.6, SZ - 3.4), (2.6, SY + 8.6, SZ + 3.4), 'shell_rim')
m.cube('shell', 'shell_lip', (-4.2, 5.2, SZ - 7.6), (4.2, 7.4, SZ - 3.0), 'shell_rim')

# its neck rising at the front, and its head: low, wet, its feelers before it
m.bone('neck', 'body', (0, 3, -9), (16, 0, 0))
m.cube('neck', 'neck', (-3.3, 1.4, -16), (3.3, 7.0, -8.5), 'body')
m.cube('body', 'neck_foot', (-4.0, 0, -17), (4.0, 1.6, -11), 'foot')
m.bone('head', 'neck', (0, 5, -15.5), (-8, 0, 0))
m.cube('head', 'head', (-3.6, 2.2, -21.5), (3.6, 9.0, -15), 'body')
m.cube('head', 'snout', (-3.0, 1.6, -22.8), (3.0, 5.4, -21.2), 'body')
m.cube('head', 'mouth', (-1.9, 2.0, -23.0), (1.9, 3.0, -22.6), 'mouth')
m.cube('head', 'goo', (-1.2, 0.8, -23.0), (-0.4, 2.2, -22.4), 'goo')
m.cube('head', 'goo', (0.7, 1.2, -22.9), (1.3, 2.2, -22.5), 'goo')
for s in (1, -1):
    m.bone('feeler_' + ('r' if s > 0 else 'l'), 'head', (s * 2.4, 2.6, -22.4), (20, s * -18, 0))
    m.cube('feeler_' + ('r' if s > 0 else 'l'), 'feeler', (s * 2.4 - 0.45, 2.2, -25.6), (s * 2.4 + 0.45, 3.0, -22.2), 'foot')
# its eyes, on short stalks out from under the helmet's brim
for s in (1, -1):
    side = 'r' if s > 0 else 'l'
    m.bone('eye_' + side, 'head', (s * 2.0, 7.0, -21), (28, s * -22, 0))
    m.cube('eye_' + side, 'stalk', (s * 2.0 - 0.5, 6.6, -25.6), (s * 2.0 + 0.5, 7.4, -20.8), 'body')
    m.cube('eye_' + side, 'eye', (s * 2.0 - 1.0, 6.0, -27.4), (s * 2.0 + 1.0, 8.0, -25.4), 'body', front='face_eye')

# its helmet: a dome of dark green horn over the top of its head and the front of its neck, thick at the
# front, where it strikes the ground
m.bone('helmet', 'head', (0, 9, -18))
m.cube('helmet', 'helm', (-4.6, 8.4, -22.6), (4.6, 10.6, -13.6), 'helmet')
m.cube('helmet', 'helm_dome', (-3.8, 10.4, -21.6), (3.8, 12.0, -14.6), 'helmet')
m.cube('helmet', 'helm_top', (-2.6, 11.8, -20.4), (2.6, 12.8, -15.6), 'helmet')
m.cube('helmet', 'helm_ridge', (-0.7, 12.6, -21.2), (0.7, 13.4, -14.4), 'helmet_edge')
m.cube('helmet', 'helm_brow', (-4.4, 7.6, -23.6), (4.4, 9.8, -22.0), 'helmet_edge')
for s in (1, -1):
    m.cube('helmet', 'helm_cheek', (s * 3.7, 5.2, -21.6), (s * 4.7, 9.0, -15.0), 'helmet')
m.cube('helmet', 'helm_nape', (-4.0, 7.4, -14.2), (4.0, 9.6, -11.2), 'helmet')

# ---- its scenes ---------------------------------------------------------------------------------------
def merge(*dicts):
    out = {}
    for d in dicts:
        for k, v in d.items(): out.setdefault(k, []).extend(v)
    for k in out: out[k].sort(key=lambda kv: kv[0])
    return out
EYES_REST = {'eye_r': (28, -22, 0), 'eye_l': (28, 22, 0)}
MOUTH = (0, 2.4, -23.0)                       # (the front of its mouth, on the head bone)
# (its slam: the neck brought down until the helmet's brow is on the ground)
SLAM_N = min(range(-40, 30), key=lambda n: abs(where(m, 'head', (0, 7.6, -23.6), {'neck': ((n, 0, 0), (0, 0, 0)), 'head': ((-34, 0, 0), (0, 0, 0))})[1]))
SLAM = {'neck': ((SLAM_N, 0, 0), (0, 0, 0)), 'head': ((-34, 0, 0), (0, 0, 0))}
SLAM_AT = where(m, 'head', MOUTH, SLAM)
material('dust', lambda: flat('dust', (150, 132, 104), [(126, 110, 86), (176, 160, 130)], 3, 100))
material('goo_bit', lambda: flat('goo_bit', (190, 240, 120), [(170, 226, 100)], 2, 40))
def fly(bits_, t0, t1, out=1.6, up=4, drop=None):
    """Each bit thrown out from where it is, from t0 to t1, and down to the ground after (drop: when)."""
    tr = {}
    for b, (dx, dy, dz) in bits_:
        k = [(0, (0, 0, 0)), (t0, (0, 0, 0)), ((t0 + t1) / 2, (dx * out * 0.6, up, dz * out * 0.6)), (t1, (dx * out, -dy, dz * out))]
        tr[b + '@'] = k
    return tr
def shake(t0, n=6, amp=0.6, step=0.05):
    return [(t0 + k * step, (amp * (1 if k % 2 else -1), 0, amp * (0.5 if k % 3 else -0.5))) for k in range(n)] + [(t0 + n * step, (0, 0, 0))]

# -- creeps along ----------------------------------------------------------------------------------------
CREEP = 4.8
creep = {'body@': keys(0, (0, 0, 0), CREEP, (0, 0, -14)),
         'tail@': [(k * 0.4, (0, 0, -0.8 if k % 2 else 0)) for k in range(13)],
         'shell': [(k * 0.4, (2 if k % 2 else 0, 0, 0)) for k in range(13)],
         'neck': [(k * 0.8, (20 if k % 2 else 16, 0, 0)) for k in range(7)],
         'eye_r': keys(0, EYES_REST['eye_r'], 1.6, (34, -36, 0), 3.2, (22, -8, 0), CREEP, EYES_REST['eye_r']),
         'eye_l': keys(0, EYES_REST['eye_l'], 1.6, (22, 10, 0), 3.2, (34, 34, 0), CREEP, EYES_REST['eye_l'])}

# -- the tremor, and the bats of its cave ------------------------------------------------------------------
BATS = [((-10, 30, -8), 0.0), ((9, 36, 2), 1.3), ((2, 26, -24), 2.6)]
FELL = []
TREMOR = 7.0
tremor = {}
for i, (at, ph) in enumerate(BATS):
    name = 'bat%d' % i; b = bat(m, name, at, yaw=ph * 60)
    # (they fly round in the dark of the cave; the tremor's sound overwhelms them: they drop)
    ring = [(k * 0.3, (5 * math.cos(ph + k * 0.5), 1.5 * math.sin(ph + k * 1.1), 5 * math.sin(ph + k * 0.5))) for k in range(8)]
    land = (SLAM_AT[0] - at[0] + (i * 2 - 3) * 7, -at[1] + 1.2, SLAM_AT[2] - at[2] - 9 + i * 2) if i else (SLAM_AT[0] - at[0], -at[1] + 1.2, SLAM_AT[2] - at[2])
    tremor.update({
        b + '#': shown((0, 5.0 if i == 0 else TREMOR), length=TREMOR),
        b + '@': ring + keys(2.25, ring[-1][1], 2.9, land, TREMOR, land),
        b: keys(0, (0, ph * 60, 0), 2.25, (0, ph * 60 + 90, 0), 2.9, (0, ph * 60 + 90, 170), TREMOR, (0, ph * 60 + 90, 170)),
        b + '_wing_r': [(k * 0.1, (0, 0, -40 if k % 2 else 30)) for k in range(23)] + keys(2.4, (0, 0, -10), TREMOR, (0, 0, -10)),
        b + '_wing_l': [(k * 0.1, (0, 0, 40 if k % 2 else -30)) for k in range(23)] + keys(2.4, (0, 0, 10), TREMOR, (0, 0, 10))})
_, DUST = bits(m, 'dust', 'dust', (SLAM_AT[0], 0.6, SLAM_AT[2]), 10, 1.0, 4.0)
tremor = merge(tremor, {
    'neck': keys(0, (16, 0, 0), 1.0, (16, 0, 0), 1.8, (56, 0, 0), 2.15, (SLAM_N, 0, 0), 2.6, (SLAM_N, 0, 0), 3.2, (16, 0, 0),
                 4.2, (16, 0, 0), 4.6, (SLAM_N, 0, 0), 5.0, (SLAM_N, 0, 0), 5.6, (16, 0, 0)),
    'head': keys(0, (-8, 0, 0), 1.0, (-8, 0, 0), 1.8, (10, 0, 0), 2.15, (-34, 0, 0), 2.6, (-34, 0, 0), 3.2, (-8, 0, 0),
                 4.2, (-8, 0, 0), 4.6, (-34, 0, 0), 5.0, (-34, 0, 0), 5.6, (-8, 0, 0)),
    'shell': keys(0, (0, 0, 0), 1.8, (-6, 0, 0), 2.15, (4, 0, 0), 2.6, (0, 0, 0)),
    'root@': keys(0, (0, 0, 0), 2.14, (0, 0, 0)) + shake(2.15, 8, 0.8),
    'prop_dust#': shown((2.15, 3.4), length=TREMOR)}, fly(DUST, 2.15, 3.2, 2.2, 5))

# -- unseen: one walks past it, and it does not see them ---------------------------------------------------
UNSEEN = 6.0
person(m, 'passer', (34, 0, -40), yaw=90)
unseen = {'prop_passer#': shown((0, UNSEEN), length=UNSEEN), 'prop_passer@': keys(0, (0, 0, 0), UNSEEN, (-68, 0, 0)),
          'prop_passer_leg_r': [(k * 0.35, 28 if k % 2 else -28) for k in range(18)],
          'prop_passer_leg_l': [(k * 0.35, -28 if k % 2 else 28) for k in range(18)],
          'prop_passer_arm_r': [(k * 0.35, -20 if k % 2 else 20) for k in range(18)],
          'prop_passer_arm_l': [(k * 0.35, 20 if k % 2 else -20) for k in range(18)],
          'prop_passer_head': keys(0, 0, 2.4, 0, 2.8, (0, -50, 0), 3.6, (0, -50, 0), 4.0, 0),
          # (its eyes go the other way, and its head with them: it sees little)
          'eye_r': keys(0, EYES_REST['eye_r'], 1.2, (30, 30, 0), 3.0, (22, 50, 0), 4.6, (34, 10, 0), UNSEEN, EYES_REST['eye_r']),
          'eye_l': keys(0, EYES_REST['eye_l'], 1.2, (30, 60, 0), 3.0, (24, 70, 0), 4.6, (30, 40, 0), UNSEEN, EYES_REST['eye_l']),
          'neck': keys(0, (16, 0, 0), 1.5, (16, 24, 0), 4.5, (16, 30, 0), UNSEEN, (16, 0, 0))}

# -- smothers: it rears up over one who comes too near, and falls on them --------------------------------------
SMOTHER = 7.0
person(m, 'victim', (0, 0, -60), yaw=180)
_, GOO = bits(m, 'goo', 'goo_bit', (0, 1, -44), 8, 0.9, 3.0)
smother = merge({
    'prop_victim#': shown((0, SMOTHER), length=SMOTHER),
    'prop_victim@': keys(0, (0, 0, 0), 1.6, (0, 0, 20), 2.9, (0, 0, 20)),
    'prop_victim_leg_r': keys(0, 0, 0.4, 28, 0.8, -28, 1.2, 28, 1.6, 0), 'prop_victim_leg_l': keys(0, 0, 0.4, -28, 0.8, 28, 1.2, -28, 1.6, 0),
    'prop_victim': keys(0, (0, 180, 0), 2.9, (0, 180, 0), 3.3, (86, 180, 0), SMOTHER, (86, 180, 0)),
    'prop_victim_arm_r': keys(0, 0, 2.6, 0, 2.9, 150, 3.6, 120, 4.0, 160, 4.4, 110, 5.2, 40, SMOTHER, 40),
    'prop_victim_arm_l': keys(0, 0, 2.6, 0, 2.9, 150, 3.8, 110, 4.2, 150, 4.6, 120, 5.4, 30, SMOTHER, 30),
    'prop_victim_head': keys(0, 0, 2.0, (-20, 0, 0), 2.9, (-30, 0, 0), 4.0, (0, 30, 0), 4.4, (0, -30, 0), 5.4, 0),
    'body@': keys(0, (0, 0, 0), 2.0, (0, 0, 0), 3.1, (0, 0, -12), 3.6, (0, 0, -26), SMOTHER, (0, 0, -26)),
    # (it rears up, all its front off the ground, high over them)
    'neck': keys(0, (16, 0, 0), 1.6, (16, 0, 0), 2.6, (62, 0, 0), 3.1, (-6, 0, 0), 3.6, (-14, 0, 0), SMOTHER, (-14, 0, 0)),
    'head': keys(0, (-8, 0, 0), 2.6, (34, 0, 0), 3.1, (-20, 0, 0), 3.6, (-24, 0, 0), SMOTHER, (-24, 0, 0)),
    'body': keys(0, (0, 0, 0), 1.6, (0, 0, 0), 2.6, (24, 0, 0), 3.1, (0, 0, 0)),
    'shell': keys(0, (0, 0, 0), 2.6, (-8, 0, 0), 3.4, (6, 0, 0), 4.0, (0, 0, 0)),
    'tail@': [(4.0 + k * 0.5, (0, 0, -0.8 if k % 2 else 0)) for k in range(7)],
    'prop_goo#': shown((3.6, SMOTHER), length=SMOTHER)}, fly(GOO, 3.6, 4.2, 1.2, 2))

# -- its shell broken: it folds in when struck, but struck and struck again the shell breaks ------------------
SHELL = 6.4
person(m, 'fighter', (-30, 0, 4), yaw=-90)
sword(m, 'sword', 'prop_fighter_arm_r', (-30, 12, 10))
_, SHARDS = bits(m, 'shards', 'shell', (0, 15, 4.5), 10, 2.2, 6.0)
_, CRACKS = bits(m, 'chips', 'shell_rim', (-3.6, 15, 4.5), 5, 0.8, 2.0)
_, SPLAT = bits(m, 'splat', 'goo_bit', (0, 7, 4), 7, 0.9, 3.0)
HITS = (1.0, 2.2, 2.9, 3.6, 4.3)
arm = keys(0, 0, 0.6, 0)
for h in HITS: arm += keys(h - 0.35, 190, h, 40, h + 0.2, 40)
arm += keys(5.2, 190, 5.5, 30, SHELL, 30)
wob = keys(0, (0, 0, 0))
for h in HITS[1:]: wob += keys(h, (0, 0, 0), h + 0.05, (0, 0, -6), h + 0.15, (0, 0, 4), h + 0.25, (0, 0, 0))
shell_broken = merge({
    'prop_fighter#': shown((0, SHELL), length=SHELL), 'prop_sword#': shown((0, SHELL), length=SHELL),
    'prop_fighter@': keys(0, (0, 0, 0), 0.6, (8, 0, 0)),
    'prop_fighter_leg_r': keys(0, 0, 0.3, 26, 0.6, 0), 'prop_fighter_leg_l': keys(0, 0, 0.3, -26, 0.6, 0),
    'prop_fighter_arm_r': arm, 'prop_fighter_arm_l': keys(0, 0, 0.6, (30, 0, -20), SHELL, (30, 0, -20)),
    # (struck once, it folds into its shell)
    'neck@': keys(0, (0, 0, 0), 1.1, (0, 0, 0), 1.6, (0, -1, 6), 4.4, (0, -1, 6), 5.0, (0, -1, 4)),
    'neck': keys(0, (16, 0, 0), 1.1, (16, 0, 0), 1.6, (-8, 0, 0), 4.4, (-8, 0, 0), 5.0, (24, 0, 0), 5.5, (-30, 0, 0), SHELL, (-30, 0, 0)),
    'eye_r': keys(0, EYES_REST['eye_r'], 1.1, EYES_REST['eye_r'], 1.4, (-30, -22, 0), 4.4, (-30, -22, 0), 5.0, (40, -40, 0), 5.6, (-20, -22, 0)),
    'eye_l': keys(0, EYES_REST['eye_l'], 1.1, EYES_REST['eye_l'], 1.4, (-30, 22, 0), 4.4, (-30, 22, 0), 5.0, (40, 40, 0), 5.6, (-20, 22, 0)),
    'shell': wob, 'shell#': shown((0, 4.3), length=SHELL),
    'prop_chips#': shown((2.9, 4.3), length=SHELL), 'prop_shards#': shown((4.3, SHELL), length=SHELL),
    'prop_splat#': shown((5.5, SHELL), length=SHELL),
    'body@': keys(0, (0, 0, 0), 5.5, (0, 0, 0), 5.8, (0, -0.8, 0))},
    fly(CRACKS, 2.9, 3.3, 1.4, 2), fly(SHARDS, 4.3, 4.9, 1.8, 6), fly(SPLAT, 5.5, 5.9, 1.3, 2))

m.save({
    # it breathes; its eyes look about, slowly, as it sees little
    'idle': ('loop', 3.0, {
        'neck': [(0, (16, 0, 0)), (1.5, (13, 0, 0)), (3.0, (16, 0, 0))],
        'eye_r': [(0, (28, -22, 0)), (1.0, (34, -36, 0)), (2.0, (22, -10, 0)), (3.0, (28, -22, 0))],
        'eye_l': [(0, (28, 22, 0)), (1.2, (22, 10, 0)), (2.2, (34, 34, 0)), (3.0, (28, 22, 0))],
        'shell@': [(0, (0, 0, 0)), (1.5, (0, 0.2, 0)), (3.0, (0, 0, 0))]}),
    'creep': ('loop', CREEP, creep), 'tremor': ('loop', TREMOR, tremor), 'unseen': ('loop', UNSEEN, unseen),
    'smother': ('loop', SMOTHER, smother), 'shell_broken': ('loop', SHELL, shell_broken)})
if os.environ.get('SHOW'): print('slam at', SLAM_AT, SLAM_N)
print('Made', ['cochlea_biloricata'])
