"""Makes Parasitus saxorum, for the bestiary (models/parasitus_saxorum.bbmodel). Run from anywhere:

    python models/make_parasitus_saxorum.py

A thin worm of no bones, dark red and wet, black eyed, its round mouth ringed with sharp teeth: out of the hole
it has bored and hollowed in a mossy rock, in a long S, tasting the air. The rock is its home; it is drawn far
larger than it is (10 to 15 cm full grown), so that it can be seen.

Animations: idle (it sways, its jaws working now and then), attack (it strikes, its mouth wide: at 0.35s).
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


SHEET = 'parasitus_saxorum.png'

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
for lo, hi, stuff in (((-7, 0, -6), (7, 6, 6), 'stone'), ((-6, 6, -5), (6.4, 9, 5.4), 'stone'), ((-4.2, 9, -3.6), (4.6, 11, 4), 'stone'),
                      ((-8.2, 0.6, -3.4), (-7, 6.6, 3.8), 'stone_dark'), ((7, 0.4, -4.2), (8.4, 5.6, 2.6), 'stone_dark'),
                      ((-5, 0.4, 6), (4.4, 5.4, 7.2), 'stone_dark'), ((-6.2, 0, -7), (-2.2, 3.4, -6), 'stone'), ((2.6, 0, -6.9), (6.4, 4.2, -6), 'stone_dark'),
                      ((-2.4, 6, -5.8), (3.4, 8.4, -5), 'stone'), ((-8, 0, -7.4), (8.6, 0.5, 7.4), 'dirt')):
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
z, parent = -5.2, 'rock_home'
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
for s in (1, -1):   # (its eyes: small, black, wet, set to the sides)
    m.cube('head', 'eye', (s * 1.05 - 0.3, 4.6, z - 1.7), (s * 1.05 + 0.3, 5.15, z - 1.1), 'eye')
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

def segs(keys):
    """Every segment's turns: its own at rest, and the change from it at each time keys(i) gives."""
    return {('seg%d' % (i + 1)): [(t, (SEGS[i][0] + v[0], SEGS[i][1] + v[1], v[2])) for t, v in keys(i)] for i in range(len(SEGS))}
m.save({
    # out of its hole, it sways, tasting the air; its jaws work
    'idle': ('loop', 3.0, dict(segs(lambda i: [(0, (0, 0, 0)), (0.75, (2, 5 * (-1) ** i, 0)), (1.5, (0, 0, 0)), (2.25, (-2, -5 * (-1) ** i, 0)), (3.0, (0, 0, 0))]), **{
        'jaw_top': [(0, -32), (1.0, -32), (1.1, -44), (1.2, -18), (3.0, -32)], 'jaw_bot': [(0, 36), (1.0, 36), (1.1, 48), (1.2, 20), (3.0, 36)]})),
    # it strikes at whatever is before it, its mouth wide (it bites at 0.35s)
    'attack': ('once', 0.8, dict(segs(lambda i: [(0, (0, 0, 0)), (0.2, (8, 0, 0)), (0.35, (-SEGS[i][0] * 0.7, -SEGS[i][1] * 0.7, 0)), (0.5, (-SEGS[i][0] * 0.7, -SEGS[i][1] * 0.7, 0)), (0.8, (0, 0, 0))]), **{
        'jaw_top': [(0, 0), (0.2, -40), (0.35, 0), (0.8, 0)], 'jaw_bot': [(0, 0), (0.2, 40), (0.35, 0), (0.8, 0)]}))})

print('Made', ['parasitus_saxorum'])
