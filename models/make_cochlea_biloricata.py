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
def whorl(name, R):
    r = random.Random(name); ox, oy = patch(name)
    n = int(2 * R * D); c = (n - 1) / 2; k = n / 32
    for y in range(P):
        for x in range(P): px[ox + x, oy + y] = jit(SHELL_DK, 3, r)
    for y in range(n):
        for x in range(n):
            dx, dy = x - c, y - c; d = math.hypot(dx, dy)
            if d > 15.6 * k: continue
            a = math.atan2(dy, dx)
            # (the whorl: a line that goes out 5 pixels each time round)
            t = (d - 5 * k * (a / (2 * math.pi))) % (5 * k)
            col = SHELL_DK if t < 1.3 * k else shade(SHELL, int(18 - d / k * 1.2 - (dx + dy) / k * 0.6))
            if d > 14.4 * k: col = shade(SHELL_DK, -8)
            px[ox + x, oy + y] = jit(col, 3, r)
R = 11                              # (its shell's radius)
whorl('face_whorl', R)

# ---- the snail ------------------------------------------------------------------------------------
# (lean, and its shell great: all of it goes into the shell)
m = Model('cochlea_biloricata')
m.bone('root', None, (0, 0, 0))
m.bone('snail', 'root', (0, 0, 0))                   # (the whole of it, to move it about)
# its body: the foot, long, low, flared at the edge, and on it the rest; its pivot at the shell's mouth, which it
# folds into
m.bone('body', 'snail', (0, 6, -5))
m.cube('body', 'foot', (-3.0, 0, -11), (3.0, 1.4, 11), 'foot')
for s_ in (1, -1):
    m.cube('body', 'skirt', (s_ * 2.9, 0, -9), (s_ * 3.6, 0.9, 9), 'foot')
m.cube('body', 'mantle', (-2.4, 1.3, -10), (2.4, 4.6, 8), 'body')
m.cube('body', 'mantle_top', (-2.0, 4.4, -7), (2.0, 5.4, 5), 'body')
m.bone('tail', 'body', (0, 0, 11))
m.cube('tail', 'tail', (-2.2, 0, 11), (2.2, 2.0, 15.5), 'body')
m.cube('tail', 'tail_tip', (-1.5, 0, 15.2), (1.5, 1.2, 19), 'foot')
m.cube('tail', 'tail_end', (-0.8, 0, 18.6), (0.8, 0.7, 21), 'foot')

# its shell: a great round whorl on its back, far wider than its body
m.bone('shell', 'snail', (0, 5, 3))
SZ, SY = 3, 15                       # (the whorl's middle, along and up)
for half_z, half_y in ((11, 6.4), (10, 8.8), (8.6, 10.2), (6.2, 11)):
    m.cube('shell', 'shell', (-4.6, SY - half_y, SZ - half_z), (4.6, SY + half_y, SZ + half_z), 'shell',
           sides='face_whorl', at=(R - half_z, R - half_y))
m.cube('shell', 'shell_crown', (-3.4, SY + 10.6, SZ - 4.4), (3.4, SY + 11.6, SZ + 4.4), 'shell_rim')
m.cube('shell', 'shell_lip', (-5.0, 4.0, SZ - 10.4), (5.0, 6.6, SZ - 5.0), 'shell_rim')

# its neck, long and lean, in two, so that it can rear up and bend its head right over; its head small and long,
# its feelers before it
m.bone('neck', 'body', (0, 2.6, -8.5), (16, 0, 0))
m.cube('neck', 'neck', (-1.8, 1.2, -14), (1.8, 5.0, -8), 'body')
m.cube('body', 'neck_foot', (-3.0, 0, -16), (3.0, 1.4, -10), 'foot')
m.bone('neck2', 'neck', (0, 3.1, -14), (-8, 0, 0))
m.cube('neck2', 'neck', (-1.6, 1.4, -19.6), (1.6, 4.8, -13.6), 'body')
m.bone('head', 'neck2', (0, 3.1, -19.5), (-8, 0, 0))
m.cube('head', 'head', (-2.0, 1.4, -25.5), (2.0, 6.0, -19.2), 'body')
m.cube('head', 'snout', (-1.6, 1.2, -26.6), (1.6, 3.8, -25.3), 'body')
m.cube('head', 'mouth', (-1.1, 1.6, -26.8), (1.1, 2.4, -26.5), 'mouth')
m.cube('head', 'goo', (-0.9, 0.5, -26.8), (-0.4, 1.6, -26.4), 'goo')
m.cube('head', 'goo', (0.4, 0.8, -26.7), (0.9, 1.6, -26.4), 'goo')
FEELERS = {}
for s_ in (1, -1):
    f = 'feeler_' + ('r' if s_ > 0 else 'l'); FEELERS[f] = (20, s_ * -18, 0)
    m.bone(f, 'head', (s_ * 1.3, 2.0, -26.4), FEELERS[f])
    m.cube(f, 'feeler', (s_ * 1.3 - 0.3, 1.7, -29.4), (s_ * 1.3 + 0.3, 2.3, -26.2), 'foot')
# its eyes, on short stalks out from under the helmet's brim
for s_ in (1, -1):
    e = 'eye_' + ('r' if s_ > 0 else 'l')
    m.bone(e, 'head', (s_ * 1.2, 4.6, -25), (28, s_ * -22, 0))
    m.cube(e, 'stalk', (s_ * 1.2 - 0.35, 4.25, -28.6), (s_ * 1.2 + 0.35, 4.95, -24.8), 'body')
    m.cube(e, 'eye', (s_ * 1.2 - 0.7, 3.9, -29.8), (s_ * 1.2 + 0.7, 5.3, -28.4), 'body', front='face_eye')

# its helmet: a long dome of dark green horn along the top of its head, thick at the brow; the top of it is what
# it strikes the ground with
m.bone('helmet', 'head', (0, 6, -22))
m.cube('helmet', 'helm', (-2.6, 5.8, -26.4), (2.6, 7.4, -18.4), 'helmet')
m.cube('helmet', 'helm_dome', (-2.1, 7.2, -25.6), (2.1, 8.6, -19.2), 'helmet')
m.cube('helmet', 'helm_top', (-1.5, 8.4, -24.8), (1.5, 9.4, -20.0), 'helmet')
m.cube('helmet', 'helm_ridge', (-0.4, 9.2, -25.2), (0.4, 9.9, -19.4), 'helmet_edge')
m.cube('helmet', 'helm_brow', (-2.6, 5.2, -27.0), (2.6, 7.2, -25.8), 'helmet_edge')
for s_ in (1, -1):
    m.cube('helmet', 'helm_cheek', (s_ * 1.9, 3.8, -25.6), (s_ * 2.5, 6.6, -19.6), 'helmet')
m.cube('helmet', 'helm_nape', (-2.2, 5.0, -19.2), (2.2, 6.8, -16.4), 'helmet')

# ---- its scenes ---------------------------------------------------------------------------------------
def merge(*dicts):
    out = {}
    for d in dicts:
        for k, v in d.items(): out.setdefault(k, []).extend(v)
    for k in out: out[k].sort(key=lambda kv: kv[0])
    return out
EYES_REST = {'eye_r': (28, -22, 0), 'eye_l': (28, 22, 0)}
MOUTH = (0, 2.0, -26.8)                       # (the front of its mouth, on the head bone)
# (its slam: its eyes and feelers drawn in, it rears and bends its long neck right over, so that the top of its
# helmet strikes the ground, and nothing else of it)
# (drawn back into its head, as a snail draws its stalks in)
EYES_FOLD = {'eye_r': (180, 0, 0), 'eye_l': (180, 0, 0), 'feeler_r': (180, 0, 0), 'feeler_l': (180, 0, 0)}
def corners(bones):
    by = {e['uuid']: e for e in m.elements}
    for b in bones:
        for kind, u in m.children[b]:
            if kind != 'cube': continue
            e = by[u]; lo, hi = e['from'], e['to']
            for c in range(8):
                yield b, e['name'], (hi[0] if c & 1 else lo[0], hi[1] if c & 2 else lo[1], hi[2] if c & 4 else lo[2])
HEAD_BITS = [c for c in corners(['head', 'eye_r', 'eye_l', 'feeler_r', 'feeler_l']) if c[1] != 'goo']     # (its drips of goo may touch)
NECK_BITS = list(corners(['neck', 'neck2']))
HELM_BITS = list(corners(['helmet']))
def slam_pose(n, n2, h):
    pose = {'neck': ((n, 0, 0), (0, 0, 0)), 'neck2': ((n2, 0, 0), (0, 0, 0)), 'head': ((h, 0, 0), (0, 0, 0))}
    pose.update({b: (r, (0, 0, 0)) for b, r in EYES_FOLD.items()}); return pose
def slam_score(nh):
    pose = slam_pose(*nh)
    helm = min((where(m, b, p, pose)[1], name) for b, name, p in HELM_BITS)
    rest = min(where(m, b, p, pose)[1] for b, name, p in HEAD_BITS)
    neck = min(where(m, b, p, pose)[1] for b, name, p in NECK_BITS)
    # (the helmet's lowest point on the ground, and it on its dome; the rest of the head clear of it, the neck not
    # in the ground)
    return (abs(helm[0]) * 4 + max(0, 0.8 - rest) * 6 + max(0, -0.3 - neck) * 4
            + (0 if helm[1] in ('helm_top', 'helm_ridge') else 3))
SLAM_N, SLAM_N2, SLAM_H = min(((n, n2, h) for n in range(40, 101, 5) for n2 in range(-100, 1, 5) for h in range(-180, -99, 5)),
                              key=lambda nh: slam_score(nh) + abs(nh[0]) * 0.002)    # (no higher than it need rear)
SLAM = slam_pose(SLAM_N, SLAM_N2, SLAM_H)
SLAM_AT = where(m, 'helmet', (0, 9.9, -22.3), SLAM)      # (where the top of its helmet strikes)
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
creep = {'snail@': keys(0, (0, 0, 0), CREEP, (0, 0, -14)),
         'tail@': [(k * 0.4, (0, 0, -0.8 if k % 2 else 0)) for k in range(13)],
         'shell': [(k * 0.4, (2 if k % 2 else 0, 0, 0)) for k in range(13)],
         'neck': [(k * 0.8, (20 if k % 2 else 16, 0, 0)) for k in range(7)],
         'eye_r': keys(0, EYES_REST['eye_r'], 1.6, (34, -62, 0), 3.2, (20, -34, 0), CREEP, EYES_REST['eye_r']),
         'eye_l': keys(0, EYES_REST['eye_l'], 1.6, (20, 34, 0), 3.2, (34, 62, 0), CREEP, EYES_REST['eye_l'])}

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
def slam(t_up, t_hit, t_back, t_rest):
    """Its rearing (from t_up), its slam (at t_hit), its head held to the ground until t_back, and up again by
    t_rest: neck, head, and its eyes and feelers folded under the brim the while."""
    out = {'neck': keys(t_up, (16, 0, 0), t_hit - 0.35, (56, 0, 0), t_hit, (SLAM_N, 0, 0), t_back, (SLAM_N, 0, 0), t_rest, (16, 0, 0)),
           'neck2': keys(t_up, (-8, 0, 0), t_hit - 0.35, (10, 0, 0), t_hit, (SLAM_N2, 0, 0), t_back, (SLAM_N2, 0, 0), t_rest, (-8, 0, 0)),
           'head': keys(t_up, (-8, 0, 0), t_hit - 0.35, (10, 0, 0), t_hit, (SLAM_H, 0, 0), t_back, (SLAM_H, 0, 0), t_rest, (-8, 0, 0))}
    rest = dict(EYES_REST, **FEELERS)
    for b, r in EYES_FOLD.items():
        out[b] = keys(t_up, rest[b], t_hit - 0.35, r, t_back, r, t_rest, rest[b])
    return out
SLAMS = merge(slam(1.0, 2.15, 2.6, 3.2), slam(4.2, 4.6, 5.0, 5.6))
for b in list(SLAMS):
    SLAMS[b] = [(0, SLAMS[b][0][1])] + SLAMS[b]
tremor = merge(tremor, SLAMS, {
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
          'eye_r': keys(0, EYES_REST['eye_r'], 1.2, (30, -32, 0), 3.0, (22, -30, 0), 4.6, (34, -36, 0), UNSEEN, EYES_REST['eye_r']),
          'eye_l': keys(0, EYES_REST['eye_l'], 1.2, (30, 70, 0), 3.0, (24, 80, 0), 4.6, (30, 62, 0), UNSEEN, EYES_REST['eye_l']),
          'neck': keys(0, (16, 0, 0), 1.5, (16, 24, 0), 4.5, (16, 30, 0), UNSEEN, (16, 0, 0))}

# -- smothers: one comes too near; its tremor throws them down, and it climbs on top of them, and the weight of its
# shell smothers them ---------------------------------------------------------------------------------------------------
SMOTHER = 9.0
person(m, 'victim', (0, 0, -60), yaw=180)
_, DUST2 = bits(m, 'dust2', 'dust', (SLAM_AT[0], 0.6, SLAM_AT[2]), 8, 1.0, 4.0, seed=2)
smother = merge({
    'prop_victim#': shown((0, SMOTHER), length=SMOTHER),
    'prop_victim@': keys(0, (0, 0, 0), 1.6, (0, 0, 20)),
    # (the tremor: they stagger and fall, and lie there)
    'prop_victim': keys(0, (0, 180, 0), 2.3, (0, 180, 0), 2.45, (-8, 180, 10), 2.6, (6, 180, -10), 2.95, (86, 180, 0), SMOTHER, (86, 180, 0)),
    # (they lie stunned; it comes on them, and their arms beat at its sides, weaker and weaker, and are still)
    'prop_victim_arm_r': keys(0, 0, 2.3, 0, 2.5, (120, 0, 30), 2.95, (150, 0, 60), 5.4, (150, 0, 60), 5.8, (100, 0, 90), 6.2, (150, 0, 70),
                              6.6, (110, 0, 90), 7.0, (140, 0, 75), 7.6, (120, 0, 90), SMOTHER, (120, 0, 90)),
    'prop_victim_arm_l': keys(0, 0, 2.3, 0, 2.5, (120, 0, -30), 2.95, (150, 0, -60), 5.4, (150, 0, -60), 6.0, (100, 0, -90), 6.4, (150, 0, -70),
                              6.8, (110, 0, -90), 7.3, (130, 0, -80), 7.8, (120, 0, -90), SMOTHER, (120, 0, -90)),
    'prop_victim_leg_r': keys(0, 0, 0.4, 28, 0.8, -28, 1.2, 28, 1.6, 0, 6.0, 0, 6.3, 20, 6.6, 0, 7.0, 14, 7.4, 0),
    'prop_victim_leg_l': keys(0, 0, 0.4, -28, 0.8, 28, 1.2, -28, 1.6, 0, 6.2, 0, 6.5, 18, 6.9, 0),
    'root@': keys(0, (0, 0, 0), 2.29, (0, 0, 0)) + shake(2.3, 8, 0.8),
    'prop_dust2#': shown((2.3, 3.4), length=SMOTHER)},
    slam(1.6, 2.3, 2.7, 3.2), fly(DUST2, 2.3, 3.2, 2.2, 5), {
    # (it creeps up to them and climbs on top of them, its foot over them from their knees to their head, its shell on
    # their chest; and it stays there, the weight of its shell pressing down, till they are still)
    'snail@': keys(0, (0, 0, 0), 3.2, (0, 0, 0), 4.6, (0, 0, -22), 5.3, (0, 2.5, -40), 6.0, (0, 4.2, -58), SMOTHER, (0, 4.2, -58)),
    'snail': keys(0, (0, 0, 0), 4.4, (0, 0, 0), 4.8, (12, 0, 0), 5.4, (8, 0, 0), 6.0, (0, 0, 0)),
    'shell@': keys(0, (0, 0, 0), 6.0, (0, 0, 0), 6.4, (0, -0.8, 0), 6.8, (0, -0.2, 0), 7.2, (0, -0.9, 0), 7.6, (0, -0.3, 0), SMOTHER, (0, -0.8, 0)),
    'tail@': [(6.0 + k * 0.5, (0, 0, -0.8 if k % 2 else 0)) for k in range(6)]})
smother = merge(smother, {
    'neck': keys(0, (16, 0, 0), 3.2, (16, 0, 0), 4.6, (16, 0, 0), 5.3, (26, 0, 0), 6.0, (4, 0, 0), SMOTHER, (4, 0, 0)),
    'head': keys(0, (-8, 0, 0), 3.2, (-8, 0, 0), 5.3, (-14, 0, 0), 6.0, (-4, 0, 0), SMOTHER, (-4, 0, 0))})

# -- hides: frightened, it folds all of itself into its shell, and after a while comes out again ----------------------
INSIDE_AT, INSIDE = (0, 1, 7), 0.3        # (where its body goes, and how small, to be wholly in its shell; the shell
SHELL_DOWN = (0, -4, 0)                   #  let down to the ground over it)
def fold(t0, t1, t2=None, t3=None):
    """Into its shell, from t0 to t1 (and out again, from t2 to t3)."""
    out = {'body#': keys(t0, 1, t1, INSIDE), 'body@': keys(t0, (0, 0, 0), t1, INSIDE_AT),
           'shell@': keys(t0, (0, 0, 0), t1, SHELL_DOWN)}
    for b, r in EYES_FOLD.items():
        out[b] = keys(t0 - 0.15, dict(EYES_REST, **FEELERS)[b], t0, r)
    if t2 is not None:
        out['body#'] += keys(t2, INSIDE, t3, 1); out['body@'] += keys(t2, INSIDE_AT, t3, (0, 0, 0))
        out['shell@'] += keys(t2, SHELL_DOWN, t3, (0, 0, 0))
        for b, r in EYES_FOLD.items():
            out[b] += keys(t3, r, t3 + 0.25, dict(EYES_REST, **FEELERS)[b])
    for b in out: out[b] = [(0, out[b][0][1])] + out[b]
    return out
HIDE = 6.4
hide = merge(fold(0.8, 1.15, 3.8, 4.4), {
    'shell': keys(0, (0, 0, 0), 1.2, (0, 0, 0), 1.3, (0, 0, -4), 1.45, (0, 0, 3), 1.6, (0, 0, 0), 3.0, (0, 0, 0), 3.15, (0, 0, 2), 3.3, (0, 0, 0)),
    'eye_r': keys(4.65, EYES_REST['eye_r'], 5.1, (34, -64, 0), 5.6, (20, -34, 0), HIDE, EYES_REST['eye_r']),
    'eye_l': keys(4.65, EYES_REST['eye_l'], 5.2, (20, 34, 0), 5.7, (34, 64, 0), HIDE, EYES_REST['eye_l'])})

# -- its shell broken: it folds in when struck, but struck and struck again the shell breaks ------------------
SHELL = 6.4
person(m, 'fighter', (-30, 0, 4), yaw=-90)
sword(m, 'sword', 'prop_fighter_arm_r', (-30, 12, 10))
_, SHARDS = bits(m, 'shards', 'shell', (0, 11, 3), 12, 2.4, 7.0)
_, CRACKS = bits(m, 'chips', 'shell_rim', (-4.6, 11, 3), 5, 0.8, 2.0)
_, SPLAT = bits(m, 'splat', 'goo_bit', (0, 4, 0), 7, 0.9, 3.0)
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
    # (struck once, it folds into its shell; the shell broken, there it is, bare, and it is cut)
    'neck': keys(0, (16, 0, 0), 4.6, (16, 0, 0), 5.0, (30, 0, 0), 5.5, (-30, 0, 0), SHELL, (-30, 0, 0)),
    'shell': wob, 'shell#': shown((0, 4.3), length=SHELL),
    'prop_chips#': shown((2.9, 4.3), length=SHELL), 'prop_shards#': shown((4.3, SHELL), length=SHELL),
    'prop_splat#': shown((5.5, SHELL), length=SHELL),
    'snail@': keys(0, (0, 0, 0), 5.5, (0, 0, 0), 5.8, (0, -0.8, 0))},
    fold(1.1, 1.45, 4.3, 4.6),
    fly(CRACKS, 2.9, 3.3, 1.4, 2), fly(SHARDS, 4.3, 4.9, 1.8, 6), fly(SPLAT, 5.5, 5.9, 1.3, 2))

m.save({
    # it breathes; its eyes look about, slowly, as it sees little
    'idle': ('loop', 3.0, {
        'neck': [(0, (16, 0, 0)), (1.5, (13, 0, 0)), (3.0, (16, 0, 0))],
        'eye_r': [(0, (28, -22, 0)), (1.0, (34, -62, 0)), (2.0, (20, -34, 0)), (3.0, (28, -22, 0))],
        'eye_l': [(0, (28, 22, 0)), (1.2, (20, 34, 0)), (2.2, (34, 62, 0)), (3.0, (28, 22, 0))],
        'shell@': [(0, (0, 0, 0)), (1.5, (0, 0.2, 0)), (3.0, (0, 0, 0))]}),
    'creep': ('loop', CREEP, creep), 'tremor': ('loop', TREMOR, tremor), 'unseen': ('loop', UNSEEN, unseen),
    'smother': ('loop', SMOTHER, smother), 'hide': ('loop', HIDE, hide), 'shell_broken': ('loop', SHELL, shell_broken)})
if os.environ.get('SHOW'): print('slam at', SLAM_AT, SLAM_N, SLAM_N2, SLAM_H, round(slam_score((SLAM_N, SLAM_N2, SLAM_H)), 2))
print('Made', ['cochlea_biloricata'])
