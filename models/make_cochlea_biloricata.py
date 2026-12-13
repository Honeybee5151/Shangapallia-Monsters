"""Makes Cochlea biloricata, for the bestiary (models/cochlea_biloricata.bbmodel). Run from anywhere:

    python models/make_cochlea_biloricata.py

A great snail, doubly armoured: a bright green shell, coiled in a whorl on its back, and on the top of its
body's front a dark green helmet of horn, thick at the brow, which in its rage it drives into the ground to make
the ground shake. Its body turquoise and wet, its piercing yellow eyes on short stalks under the helmet's brim
(it sees little with them); its poisonous goo at its mouth.

Animations: idle, walk, attack (it rears and strikes the ground: at 0.7s), hide (it folds into its shell).
Front is -z. The texture has two pixels to a model pixel, and is in the model.
"""
import base64, copy, io, json, math, random, uuid, os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
# a Blockbench model's bare bones: the fields of a file, of a bone, a cube, a texture and an animation
TEMPLATE = json.loads('{"meta": {"format_version": "5.0", "model_format": "free", "box_uv": false}, "name": "hound_sphinx", "model_identifier": "", "visible_box": [1, 1, 0], "variable_placeholders": "", "variable_placeholder_buttons": [], "timeline_setups": [], "unhandled_root_fields": {}, "ai_used": true, "ai_agents": "claude-code", "resolution": {"width": 256, "height": 128}, "elements": [{"name": "chest", "box_uv": false, "render_order": "default", "locked": false, "allow_mirror_modeling": true, "from": [-8, 3, -14], "to": [8, 18, 2], "autouv": 0, "color": 4, "origin": [0, 10, 6], "faces": {"north": {"uv": [0, 15, 16, 30], "texture": 0}, "east": {"uv": [11, 9, 27, 24], "texture": 0}, "south": {"uv": [4, 3, 20, 18], "texture": 0}, "west": {"uv": [5, 12, 21, 27], "texture": 0}, "up": {"uv": [12, 8, 28, 24], "texture": 0}, "down": {"uv": [10, 10, 26, 26], "texture": 0}}, "type": "cube", "uuid": "cda9e01f-9d4d-7c49-ca0b-41d972bee60c"}], "groups": [{"uuid": "15d3d8a2-fa36-5975-7a00-f11f94c8dc67", "export": true, "locked": false, "origin": [0, 0, 0], "rotation": [0, 0, 0], "color": 0, "name": "root", "children": [], "reset": false, "shade": true, "mirror_uv": false, "selected": false, "visibility": true, "autouv": 0, "isOpen": true, "primary_selected": false}], "textures": [{"name": "hound_sphinx.png", "relative_path": "hound_sphinx.png", "folder": "", "namespace": "", "id": "0", "group": "", "width": 256, "height": 128, "uv_width": 256, "uv_height": 128, "particle": false, "use_as_default": false, "layers_enabled": false, "sync_to_project": "", "render_mode": "default", "render_sides": "auto", "pbr_channel": "color", "frame_time": 1, "frame_order_type": "loop", "frame_order": "", "frame_interpolate": false, "visible": true, "internal": true, "saved": true, "uuid": "8ccb23f6-689b-1572-515c-5eea7c4f38fc", "source": ""}], "animations": [{"uuid": "79a966c1-2d7f-6026-b668-6699f80ef7d8", "name": "idle", "loop": "loop", "override": false, "length": 4, "snapping": 24, "selected": true, "group_name": "", "anim_time_update": "", "blend_weight": "", "start_delay": "", "loop_delay": ""}]}')
D = 2                     # texture pixels to a model pixel
P = 64                    # a material's patch
W, H = 512, 256

# ---- the texture ----------------------------------------------------------------------------------
img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); px = img.load()
ORIGIN = {}
def patch(name):
    i = len(ORIGIN); ORIGIN[name] = ((i % 8) * P, (i // 8) * P); return ORIGIN[name]
def jit(c, k, r):
    d = r.randint(-k, k); return tuple(max(0, min(255, v + d)) for v in c[:3]) + (255,)
def shade(c, by): return tuple(max(0, min(255, v + by)) for v in c[:3])
def flat(name, base, spots=(), k=4, n=140):
    r = random.Random(name); ox, oy = patch(name)
    for y in range(P):
        for x in range(P): px[ox + x, oy + y] = jit(base, k, r)
    for _ in range(n if spots else 0):
        x, y = r.randrange(P - 1), r.randrange(P - 1); c = jit(r.choice(spots), 3, r)
        px[ox + x, oy + y] = c; px[ox + x + 1, oy + y] = c
def blotched(name, base, blots, k=3, n=14, rad=(1.5, 4)):
    """Skin mottled in soft patches (bruise, liver spot, a flush)."""
    flat(name, base, [shade(base, -10), shade(base, 8)], k, 200)
    r = random.Random(name + 'blots'); ox, oy = ORIGIN[name]
    for _ in range(n):
        cx, cy, rr = r.randrange(P), r.randrange(P), r.uniform(*rad); c = r.choice(blots)
        for y in range(int(cy - rr), int(cy + rr) + 1):
            for x in range(int(cx - rr), int(cx + rr) + 1):
                if 0 <= x < P and 0 <= y < P and (x - cx) ** 2 + (y - cy) ** 2 <= rr * rr * r.uniform(0.4, 1.0):
                    px[ox + x, oy + y] = jit(c, 3, r)
def veins(name, colour, n=6, steps=40):
    """Veins over what is drawn there already: thin lines wandering down it, branching now and then."""
    r = random.Random(name + 'veins'); ox, oy = ORIGIN[name]
    for _ in range(n):
        x, y = r.uniform(0, P), r.uniform(0, P); a = r.uniform(0, math.tau)
        for _ in range(steps):
            a += r.uniform(-0.5, 0.5); x += math.cos(a); y += math.sin(a) * 0.8 + 0.3
            if 0 <= int(x) < P and 0 <= int(y) < P: px[ox + int(x), oy + int(y)] = jit(colour, 4, r)
def streaks(name, colour, n=12):
    """Stretch marks: short pale streaks, all one way."""
    r = random.Random(name + 'streaks'); ox, oy = ORIGIN[name]
    for _ in range(n):
        x, y, l = r.randrange(P), r.randrange(P), r.randint(4, 9)
        for i in range(l):
            if 0 <= x + i < P and 0 <= y + i // 4 < P: px[ox + x + i, oy + y + i // 4] = jit(colour, 3, r)
def striped(name, base, line, every, across=False, k=3):
    r = random.Random(name); ox, oy = patch(name)
    for y in range(P):
        for x in range(P):
            on = (y if across else x) % every == 0 or (not across and r.random() < 0.06)
            px[ox + x, oy + y] = jit(line if on else base, k, r)
def wool(name, base, k=5):
    """Heavy wool: the weave's fibres, long and dark and light, running down it."""
    flat(name, base, [shade(base, -8), shade(base, 8)], k, 300)
    r = random.Random(name + 'wool'); ox, oy = ORIGIN[name]
    for _ in range(90):
        x, y, l = r.randrange(P), r.randrange(P), r.randint(3, 10); c = shade(base, r.choice((-12, -8, 10, 14)))
        for i in range(l):
            if y + i < P: px[ox + x, oy + y + i] = jit(c, 2, r)
def dusted(name, dust, n=26):
    """Dust and earth on the lower part of it (the bottom of the patch), thicker the lower."""
    r = random.Random(name + 'dust'); ox, oy = ORIGIN[name]
    for y in range(P):
        for x in range(P):
            if r.random() < (y / P) ** 2 * 0.55: px[ox + x, oy + y] = jit(r.choice(dust), 4, r)


def face(name, skin, w, h, marks):
    """A face drawn by hand, w by h, at the top left of its patch: (x0, y0, x1, y1, colour), both ends included.
    (Column 0 is the model's right side: the face is drawn as one looks at it.)"""
    r = random.Random(name); ox, oy = patch(name)
    for y in range(P):
        for x in range(P): px[ox + x, oy + y] = jit(skin, 3, r)
    for x0, y0, x1, y1, c in marks:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1): px[ox + x, oy + y] = c if len(c) == 4 else jit(c, 2, r)


# ---- the model ------------------------------------------------------------------------------------
class Model:
    def __init__(self, name):
        self.name = name; self.rng = random.Random(name)
        self.elements = []; self.groups = {}; self.children = {}; self.order = []
    def uid(self): return str(uuid.UUID(int=self.rng.getrandbits(128)))
    def bone(self, name, parent, pivot, rotation=(0, 0, 0)):
        g = copy.deepcopy(TEMPLATE['groups'][0])
        g.update(uuid=self.uid(), name=name, origin=list(pivot), rotation=list(rotation), children=[])
        self.groups[name] = g; self.children[name] = []
        if parent: self.children[parent].append(('bone', name))
        else: self.order.append(name)
    def cube(self, bone, name, lo, hi, material, front=None, sides=None, at=(0, 0)):
        """(front: a drawn face for its north face; sides: one for its east and west faces; at: where on a drawn
        face, in model pixels from its top left, this cube's face begins)"""
        lo, hi = [min(a, b) for a, b in zip(lo, hi)], [max(a, b) for a, b in zip(lo, hi)]
        e = copy.deepcopy(TEMPLATE['elements'][0])
        e.update(name=name, uuid=self.uid(), origin=list(self.groups[bone]['origin']))
        e['from'], e['to'] = lo, hi
        # (each a hair larger than its neighbours, so that no two faces lie in one plane, which flickers)
        e['inflate'] = round(0.004 * (len(self.elements) % 16), 3)
        dx, dy, dz = (hi[i] - lo[i] for i in range(3))
        for f, (w, h) in {'north': (dx, dy), 'south': (dx, dy), 'east': (dz, dy), 'west': (dz, dy), 'up': (dx, dz), 'down': (dx, dz)}.items():
            m = front if f == 'north' and front else sides if f in ('east', 'west') and sides else material
            ox, oy = ORIGIN[m]
            w, h = min(P, w * D), min(P, h * D)
            drawn = m.startswith('face')
            u = at[0] * D if drawn else self.rng.randint(0, int(P - w))
            v = at[1] * D if drawn else self.rng.randint(0, int(P - h))
            e['faces'][f] = {'uv': [ox + u, oy + v, ox + u + w, oy + v + h], 'texture': 0}
        self.elements.append(e); self.children[bone].append(('cube', e['uuid']))
    def pair(self, bone, name, lo, hi, material):
        """The same cube on both sides: bone and name end in _r and _l (or no bone of a side: one bone, both)."""
        b_r, b_l = (bone + '_r', bone + '_l') if bone + '_r' in self.groups else (bone, bone)
        self.cube(b_r, name, lo, hi, material)
        self.cube(b_l, name, (-lo[0], lo[1], lo[2]), (-hi[0], hi[1], hi[2]), material)
    def outline(self, name):
        return {'uuid': self.groups[name]['uuid'], 'isOpen': True,
                'children': [self.outline(c) if kind == 'bone' else c for kind, c in self.children[name]]}
    def save(self, animations):
        m = {k: copy.deepcopy(v) for k, v in TEMPLATE.items() if k not in ('elements', 'groups', 'outliner', 'textures', 'animations')}
        m['name'] = self.name
        m['resolution'] = {'width': W, 'height': H}
        m['elements'] = self.elements
        m['groups'] = list(self.groups.values())
        m['outliner'] = [self.outline(n) for n in self.order]
        buf = io.BytesIO(); img.save(buf, 'PNG')
        t = copy.deepcopy(TEMPLATE['textures'][0])
        t.update(name=SHEET, relative_path=SHEET, width=W, height=H, uv_width=W, uv_height=H, uuid=self.uid(),
                 source='data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode())
        m['textures'] = [t]
        m['animations'] = []
        for name, (loop, length, tracks) in animations.items():
            a = {k: v for k, v in TEMPLATE['animations'][0].items() if k != 'animators'}
            a.update(uuid=self.uid(), name=name, loop=loop, length=length, animators={})
            for bone, keys in tracks.items():
                channel = 'rotation'
                if bone.endswith('@'): bone, channel = bone[:-1], 'position'
                an = a['animators'].setdefault(self.groups[bone]['uuid'], {'name': bone, 'type': 'bone', 'rotation_global': False,
                                                                         'quaternion_interpolation': False, 'keyframes': []})
                for time, value in keys:
                    x, y, z = value if isinstance(value, tuple) else (value, 0, 0)
                    an['keyframes'].append({'channel': channel, 'data_points': [{'x': str(x), 'y': str(y), 'z': str(z)}],
                                            'uuid': self.uid(), 'time': time, 'color': -1, 'interpolation': 'linear'})
            m['animations'].append(a)
        json.dump(m, open(os.path.join(HERE, self.name + '.bbmodel'), 'w'))

def turned(p, about, rx):
    """Where a point goes when turned rx degrees about x round a pivot (as Blockbench turns a bone)."""
    a = math.radians(rx); y, z = p[1] - about[1], p[2] - about[2]
    return (p[0], about[1] + y * math.cos(a) - z * math.sin(a), about[2] + y * math.sin(a) + z * math.cos(a))


SHEET = 'cochlea_biloricata.png'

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

m.save({
    # it breathes; its eyes look about, slowly, as it sees little
    'idle': ('loop', 3.0, {
        'neck': [(0, (16, 0, 0)), (1.5, (13, 0, 0)), (3.0, (16, 0, 0))],
        'eye_r': [(0, (28, -22, 0)), (1.0, (34, -36, 0)), (2.0, (22, -10, 0)), (3.0, (28, -22, 0))],
        'eye_l': [(0, (28, 22, 0)), (1.2, (22, 10, 0)), (2.2, (34, 34, 0)), (3.0, (28, 22, 0))],
        'shell@': [(0, (0, 0, 0)), (1.5, (0, 0.2, 0)), (3.0, (0, 0, 0))]}),
    # it goes, at a middling pace: its body creeping forward, the shell rocking
    'walk': ('loop', 1.6, {
        'body@': [(0, (0, 0, 0)), (0.8, (0, 0, -0.6)), (1.6, (0, 0, 0))],
        'shell': [(0, (0, 0, 0)), (0.8, (2, 0, 0)), (1.6, (0, 0, 0))],
        'tail@': [(0, (0, 0, 0)), (0.8, (0, 0, -0.8)), (1.6, (0, 0, 0))],
        'neck': [(0, (16, 0, 0)), (0.8, (20, 0, 0)), (1.6, (16, 0, 0))]}),
    # in its rage it rears up and drives its helmet into the ground: the tremor is at 0.7s
    'attack': ('once', 1.3, {
        'neck': [(0, (16, 0, 0)), (0.45, (52, 0, 0)), (0.7, (-22, 0, 0)), (0.9, (-22, 0, 0)), (1.3, (16, 0, 0))],
        'head': [(0, (-8, 0, 0)), (0.45, (8, 0, 0)), (0.7, (-34, 0, 0)), (0.9, (-34, 0, 0)), (1.3, (-8, 0, 0))],
        'shell': [(0, (0, 0, 0)), (0.45, (-6, 0, 0)), (0.7, (4, 0, 0)), (1.3, (0, 0, 0))]}),
    # it folds itself into its shell
    'hide': ('hold', 0.8, {
        'neck@': [(0, (0, 0, 0)), (0.8, (0, -1, 6))], 'neck': [(0, (16, 0, 0)), (0.8, (-8, 0, 0))],
        'eye_r': [(0, (28, -22, 0)), (0.4, (-30, -22, 0))], 'eye_l': [(0, (28, 22, 0)), (0.4, (-30, 22, 0))]})})
print('Made', ['cochlea_biloricata'])
