"""What the bestiary's models are made with: the texture's helpers, the model, and the things its scenes need
besides the monster (people, a bug, a bat, a blade, a potion). Each make_*.py imports it.

Bones whose names begin with prop_ are not counted in a model's size; the bestiary hides one (and all on it)
until an animation gives it a size.
"""
import base64, copy, io, json, math, random, uuid, os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
# a Blockbench model's bare bones: the fields of a file, of a bone, a cube, a texture and an animation
TEMPLATE = json.loads('{"meta": {"format_version": "5.0", "model_format": "free", "box_uv": false}, "name": "hound_sphinx", "model_identifier": "", "visible_box": [1, 1, 0], "variable_placeholders": "", "variable_placeholder_buttons": [], "timeline_setups": [], "unhandled_root_fields": {}, "ai_used": true, "ai_agents": "claude-code", "resolution": {"width": 256, "height": 128}, "elements": [{"name": "chest", "box_uv": false, "render_order": "default", "locked": false, "allow_mirror_modeling": true, "from": [-8, 3, -14], "to": [8, 18, 2], "autouv": 0, "color": 4, "origin": [0, 10, 6], "faces": {"north": {"uv": [0, 15, 16, 30], "texture": 0}, "east": {"uv": [11, 9, 27, 24], "texture": 0}, "south": {"uv": [4, 3, 20, 18], "texture": 0}, "west": {"uv": [5, 12, 21, 27], "texture": 0}, "up": {"uv": [12, 8, 28, 24], "texture": 0}, "down": {"uv": [10, 10, 26, 26], "texture": 0}}, "type": "cube", "uuid": "cda9e01f-9d4d-7c49-ca0b-41d972bee60c"}], "groups": [{"uuid": "15d3d8a2-fa36-5975-7a00-f11f94c8dc67", "export": true, "locked": false, "origin": [0, 0, 0], "rotation": [0, 0, 0], "color": 0, "name": "root", "children": [], "reset": false, "shade": true, "mirror_uv": false, "selected": false, "visibility": true, "autouv": 0, "isOpen": true, "primary_selected": false}], "textures": [{"name": "hound_sphinx.png", "relative_path": "hound_sphinx.png", "folder": "", "namespace": "", "id": "0", "group": "", "width": 256, "height": 128, "uv_width": 256, "uv_height": 128, "particle": false, "use_as_default": false, "layers_enabled": false, "sync_to_project": "", "render_mode": "default", "render_sides": "auto", "pbr_channel": "color", "frame_time": 1, "frame_order_type": "loop", "frame_order": "", "frame_interpolate": false, "visible": true, "internal": true, "saved": true, "uuid": "8ccb23f6-689b-1572-515c-5eea7c4f38fc", "source": ""}], "animations": [{"uuid": "79a966c1-2d7f-6026-b668-6699f80ef7d8", "name": "idle", "loop": "loop", "override": false, "length": 4, "snapping": 24, "selected": true, "group_name": "", "anim_time_update": "", "blend_weight": "", "start_delay": "", "loop_delay": ""}]}')
D = 2                     # texture pixels to a model pixel
P = 64                    # a material's patch
W, H = 512, 512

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
    def __init__(self, name, sheet=None):
        self.sheet = sheet or name + '.png'; self.name = name; self.rng = random.Random(name)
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
        t.update(name=self.sheet, relative_path=self.sheet, width=W, height=H, uv_width=W, uv_height=H, uuid=self.uid(),
                 source='data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode())
        m['textures'] = [t]
        m['animations'] = []
        for name, (loop, length, tracks) in animations.items():
            a = {k: v for k, v in TEMPLATE['animations'][0].items() if k != 'animators'}
            a.update(uuid=self.uid(), name=name, loop=loop, length=length, animators={})
            for bone, keys in tracks.items():
                # (a bone's name alone: its turn, as the whole of it, rest and all, which is written as the change
                # from its rest, as Blockbench and the bestiary take it; name@: how far it is moved; name#: its size)
                channel = 'rotation'
                if bone.endswith('@'): bone, channel = bone[:-1], 'position'
                elif bone.endswith('#'): bone, channel = bone[:-1], 'scale'
                rest = self.groups[bone]['rotation'] if channel == 'rotation' else (0, 0, 0)
                an = a['animators'].setdefault(self.groups[bone]['uuid'], {'name': bone, 'type': 'bone', 'rotation_global': False,
                                                                         'quaternion_interpolation': False, 'keyframes': []})
                for time, value in keys:
                    x, y, z = value if isinstance(value, tuple) else (value, value, value) if channel == 'scale' else (value, 0, 0)
                    x, y, z = round(x - rest[0], 3), round(y - rest[1], 3), round(z - rest[2], 3)
                    an['keyframes'].append({'channel': channel, 'data_points': [{'x': str(x), 'y': str(y), 'z': str(z)}],
                                            'uuid': self.uid(), 'time': time, 'color': -1, 'interpolation': 'linear'})
            m['animations'].append(a)
        json.dump(m, open(os.path.join(HERE, self.name + '.bbmodel'), 'w'))

def turned(p, about, rx):
    """Where a point goes when turned rx degrees about x round a pivot (as Blockbench turns a bone)."""
    a = math.radians(rx); y, z = p[1] - about[1], p[2] - about[2]
    return (p[0], about[1] + y * math.cos(a) - z * math.sin(a), about[2] + y * math.sin(a) + z * math.cos(a))




# ---- the things its scenes need besides the monster ---------------------------------------------------
# Each is a bone named prop_<name>, at the spot given, turned yaw degrees about the up (0: facing -z, as the
# monsters do); all its parts are on bones under it (prop_<name>_...), so that one size on it shows or hides all.
def material(name, make):
    """A material, drawn the first time it is wanted."""
    if name not in ORIGIN: make()
    return name

def _person_stuff():
    SKIN, HAIR, TUNIC = (214, 166, 128), (104, 62, 34), (62, 110, 58)
    material('p_skin', lambda: flat('p_skin', SKIN, [shade(SKIN, -10), shade(SKIN, 6)], 3, 80))
    material('p_hood', lambda: flat('p_hood', (122, 92, 60), [(104, 78, 50), (138, 106, 72)], 4, 260))
    material('p_tunic', lambda: striped('p_tunic', TUNIC, shade(TUNIC, -16), 6, across=True))
    material('p_belt', lambda: flat('p_belt', (70, 46, 28), [(54, 36, 22)], 3, 60))
    material('p_trousers', lambda: flat('p_trousers', (78, 72, 92), [(66, 60, 80), (90, 84, 104)], 4, 200))
    material('p_boots', lambda: flat('p_boots', (60, 40, 26), [(46, 30, 20), (76, 52, 34)], 3, 120))
    E, W_ = (40, 70, 120), (240, 240, 236)
    def draw_face():
        # (8 by 8 model pixels, each two of the texture's: the hood's edge round it, the hair under it, the eyes, a mouth)
        face('face_person', SKIN, 16, 16, [(2 * x0, 2 * y0, 2 * x1 + 1, 2 * y1 + 1, c) for x0, y0, x1, y1, c in [(0, 0, 7, 0, (122, 92, 60)), (0, 0, 0, 7, (122, 92, 60)), (7, 0, 7, 7, (122, 92, 60)),
                                          (1, 1, 6, 1, HAIR), (1, 2, 1, 2, HAIR), (6, 2, 6, 2, HAIR),
                                          (1, 3, 2, 3, W_), (5, 3, 6, 3, W_), (2, 3, 2, 3, E), (5, 3, 5, 3, E),
                                          (3, 5, 4, 5, shade(SKIN, -30)), (3, 4, 4, 4, shade(SKIN, -12))]])
    material('face_person', draw_face)

def person(m, name, at, yaw=0, parent='root'):
    """A person, as blocky as the world's own (32 pixels tall), in a hood and a green tunic. Bones: prop_<name>
    (at its feet), _body (at its hips), _head (at its neck), _arm_r/_arm_l (at the shoulders), _leg_r/_leg_l."""
    _person_stuff()
    x, y, z = at; b = 'prop_' + name
    m.bone(b, parent, (x, y, z), (0, yaw, 0))
    m.bone(b + '_body', b, (x, y + 12, z))
    m.cube(b + '_body', 'tunic', (x - 4, y + 12, z - 2), (x + 4, y + 24, z + 2), 'p_tunic')
    m.cube(b + '_body', 'belt', (x - 4.1, y + 12.6, z - 2.1), (x + 4.1, y + 13.6, z + 2.1), 'p_belt')
    m.bone(b + '_head', b + '_body', (x, y + 24, z))
    m.cube(b + '_head', 'head', (x - 4, y + 24, z - 4), (x + 4, y + 32, z + 4), 'p_hood', front='face_person')
    for s, side in ((1, 'r'), (-1, 'l')):
        m.bone(b + '_arm_' + side, b + '_body', (x + s * 6, y + 22, z))
        m.cube(b + '_arm_' + side, 'sleeve', (x + s * 4, y + 16, z - 2), (x + s * 8, y + 24, z + 2), 'p_tunic')
        m.cube(b + '_arm_' + side, 'hand', (x + s * 4, y + 12, z - 2), (x + s * 8, y + 16, z + 2), 'p_skin')
        m.bone(b + '_leg_' + side, b, (x + s * 2, y + 12, z))
        m.cube(b + '_leg_' + side, 'leg', (x + s * 0.02, y + 3, z - 2), (x + s * 4, y + 12, z + 2), 'p_trousers')
        m.cube(b + '_leg_' + side, 'boot', (x + s * 0.02, y, z - 2.2), (x + s * 4, y + 3, z + 2.2), 'p_boots')
    return b

def sword(m, name, parent, hand):
    """A plain sword in a hand (the hand's middle, at its bottom): it points forward, -z, as the arm hangs."""
    material('s_blade', lambda: flat('s_blade', (196, 200, 206), [(170, 174, 182), (224, 228, 232)], 3, 60))
    material('s_hilt', lambda: flat('s_hilt', (84, 56, 30), [(66, 44, 24)], 3, 60))
    x, y, z = hand; b = 'prop_' + name
    m.bone(b, parent, (x, y, z))
    m.cube(b, 'grip', (x - 0.6, y - 0.6, z - 1.4), (x + 0.6, y + 0.6, z + 2.4), 's_hilt')
    m.cube(b, 'guard', (x - 2.2, y - 0.7, z - 2.0), (x + 2.2, y + 0.7, z - 1.2), 's_hilt')
    m.cube(b, 'blade', (x - 0.9, y - 0.35, z - 14), (x + 0.9, y + 0.35, z - 2.0), 's_blade')
    m.cube(b, 'tip', (x - 0.45, y - 0.3, z - 15.2), (x + 0.45, y + 0.3, z - 13.8), 's_blade')
    return b

def beetle(m, name, at, yaw=0, parent='root'):
    """A beetle, 4 pixels long, shiny and dark; its legs on a bone of their own (_legs) to scuttle with."""
    material('bug_shell', lambda: flat('bug_shell', (34, 40, 70), [(60, 70, 120), (20, 24, 40)], 3, 120))
    material('bug_leg', lambda: flat('bug_leg', (70, 48, 30), [(50, 34, 20)], 3, 40))
    x, y, z = at; b = 'prop_' + name
    m.bone(b, parent, (x, y, z), (0, yaw, 0))
    m.cube(b, 'body', (x - 1.1, y + 0.5, z - 1.6), (x + 1.1, y + 1.9, z + 1.8), 'bug_shell')
    m.cube(b, 'head', (x - 0.7, y + 0.5, z - 2.5), (x + 0.7, y + 1.4, z - 1.5), 'bug_leg')
    m.bone(b + '_legs', b, (x, y + 0.6, z))
    for dz in (-1.0, 0.1, 1.2):
        m.cube(b + '_legs', 'leg', (x - 1.9, y, dz + z - 0.2), (x + 1.9, y + 0.6, dz + z + 0.2), 'bug_leg')
    return b

def bat(m, name, at, yaw=0, parent='root'):
    """A bat: its body, ears, and two wings (_wing_r, _wing_l) that beat by turning about z."""
    material('bat_fur', lambda: flat('bat_fur', (64, 48, 40), [(48, 36, 30), (80, 62, 52)], 3, 140))
    material('bat_wing', lambda: flat('bat_wing', (42, 32, 30), [(30, 22, 20), (56, 44, 40)], 3, 100))
    x, y, z = at; b = 'prop_' + name
    m.bone(b, parent, (x, y, z), (0, yaw, 0))
    m.cube(b, 'body', (x - 1.2, y - 1.2, z - 1.5), (x + 1.2, y + 1.2, z + 1.5), 'bat_fur')
    m.cube(b, 'head', (x - 1.0, y - 0.6, z - 2.8), (x + 1.0, y + 1.2, z - 1.3), 'bat_fur')
    for s, side in ((1, 'r'), (-1, 'l')):
        m.cube(b, 'ear', (x + s * 0.4, y + 1.1, z - 2.4), (x + s * 1.0, y + 2.0, z - 1.8), 'bat_fur')
        m.bone(b + '_wing_' + side, b, (x + s * 1.1, y + 0.6, z))
        m.cube(b + '_wing_' + side, 'wing', (x + s * 1.1, y + 0.4, z - 1.6), (x + s * 6.0, y + 0.7, z + 1.8), 'bat_wing')
        m.cube(b + '_wing_' + side, 'wing_tip', (x + s * 4.4, y + 0.4, z + 1.6), (x + s * 6.0, y + 0.7, z + 2.8), 'bat_wing')
    return b

def potion(m, name, at, parent='root'):
    """A potion of healing: a round glass bottle, the red of it inside, a cork."""
    material('glass', lambda: flat('glass', (200, 226, 232), [(230, 244, 248), (170, 200, 210)], 3, 60))
    material('heal', lambda: flat('heal', (214, 40, 78), [(240, 90, 120), (180, 24, 60)], 3, 120))
    material('cork', lambda: flat('cork', (150, 110, 70), [(126, 90, 56)], 3, 40))
    x, y, z = at; b = 'prop_' + name
    m.bone(b, parent, (x, y, z))
    m.cube(b, 'bottle', (x - 2.2, y, z - 2.2), (x + 2.2, y + 4.4, z + 2.2), 'glass')
    # (the red of it on a bone of its own, at the bottle's bottom, so that a bottle can be seen filling)
    m.bone(b + '_drink', b, (x, y + 0.3, z))
    m.cube(b + '_drink', 'drink', (x - 1.9, y + 0.3, z - 2.3), (x + 1.9, y + 3.2, z + 2.3), 'heal')
    m.cube(b + '_drink', 'drink_side', (x - 2.3, y + 0.3, z - 1.9), (x + 2.3, y + 3.2, z + 1.9), 'heal')
    m.cube(b, 'neck', (x - 0.9, y + 4.4, z - 0.9), (x + 0.9, y + 6.0, z + 0.9), 'glass')
    m.cube(b, 'cork', (x - 0.7, y + 6.0, z - 0.7), (x + 0.7, y + 7.0, z + 0.7), 'cork')
    return b

def lesser(m, name, at, yaw=0, parent='root'):
    """A lesser monster: a squat grey-green thing on four stubby legs, one eye, all mouth (_legs to scurry)."""
    material('lesser', lambda: blotched('lesser', (110, 128, 96), [(90, 106, 78), (132, 146, 110)], 3, 12))
    material('lesser_eye', lambda: flat('lesser_eye', (236, 220, 120), [(200, 180, 90)], 2, 20))
    material('lesser_mouth', lambda: flat('lesser_mouth', (40, 20, 24), [(70, 40, 40)], 2, 30))
    x, y, z = at; b = 'prop_' + name
    m.bone(b, parent, (x, y, z), (0, yaw, 0))
    m.cube(b, 'body', (x - 3.5, y + 2, z - 3.5), (x + 3.5, y + 7.5, z + 3.5), 'lesser')
    m.cube(b, 'eye', (x - 1.2, y + 4.8, z - 3.8), (x + 1.2, y + 7.0, z - 3.4), 'lesser_eye')
    m.cube(b, 'mouth', (x - 2.6, y + 2.6, z - 3.7), (x + 2.6, y + 3.8, z - 3.4), 'lesser_mouth')
    m.bone(b + '_legs', b, (x, y + 2, z))
    for dx in (-2.2, 2.2):
        for dz in (-2.2, 2.2):
            m.cube(b + '_legs', 'leg', (x + dx - 0.9, y, z + dz - 0.9), (x + dx + 0.9, y + 2.2, z + dz + 0.9), 'lesser')
    return b

def sea(m, name, at, half, parent='root'):
    """The sea: a slab of water, half pixels each way from at, its top at at's y."""
    material('sea', lambda: flat('sea', (44, 96, 170), [(60, 120, 196), (32, 76, 140), (120, 170, 220)], 4, 300))
    x, y, z = at; b = 'prop_' + name
    m.bone(b, parent, (x, y, z))
    m.cube(b, 'water', (x - half, y - 6, z - half), (x + half, y, z + half), 'sea')
    return b

def bits(m, name, material_name, at, n, size=1.0, spread=3.0, parent='root', seed=1):
    """Bits (dust, shards, crumbs) round a spot, each on a bone of its own (_0, _1, ...) to be thrown about."""
    r = random.Random(name + str(seed)); x, y, z = at; b = 'prop_' + name
    m.bone(b, parent, (x, y, z)); out = []
    for i in range(n):
        dx, dy, dz = r.uniform(-spread, spread), r.uniform(0, spread * 0.6), r.uniform(-spread, spread)
        s = size * r.uniform(0.6, 1.2)
        m.bone('%s_%d' % (b, i), b, (x + dx, y + dy, z + dz))
        m.cube('%s_%d' % (b, i), 'bit', (x + dx - s / 2, y + dy - s / 2, z + dz - s / 2), (x + dx + s / 2, y + dy + s / 2, z + dz + s / 2), material_name)
        out.append(('%s_%d' % (b, i), (dx, dy, dz)))
    return b, out


# ---- writing an animation's keys ----------------------------------------------------------------------
def keys(*pairs):
    """keys(t0, v0, t1, v1, ...) -> [(t0, v0), (t1, v1), ...]"""
    return [(pairs[i], pairs[i + 1]) for i in range(0, len(pairs), 2)]

def shown(*spans, length):
    """A prop's size over an animation: shown (1) through each (start, end) span, else not there (0)."""
    out = [(0, 0)] if spans[0][0] > 0 else []
    for a, b in spans:
        out += [(max(0, a - 0.001), 0)] if a > 0 else []
        out += [(a, 1), (b, 1), (min(length, b + 0.001), 0)] if b < length else [(a, 1), (b, 1)]
    return out

def where(m, bone, point, pose=None):
    """Where a point on a bone is, in the model, with the bones turned and moved as pose says
    ({bone: (turn, move)}, the turn the whole of it, rest and all; bones not in it at rest), turned as the
    bestiary turns them (about z, then y, then x, each at the bone's pivot)."""
    pose = pose or {}
    def rot(p, o, r):
        x, y, z = (p[i] - o[i] for i in range(3))
        a = math.radians(r[0]); y, z = y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a)
        a = math.radians(r[1]); x, z = x * math.cos(a) + z * math.sin(a), -x * math.sin(a) + z * math.cos(a)
        a = math.radians(r[2]); x, y = x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)
        return (x + o[0], y + o[1], z + o[2])
    parent = {c: b for b, kids in m.children.items() for kind, c in kids if kind == 'bone'}
    p, b = tuple(point), bone
    while b:
        g = m.groups[b]; turn, move = pose.get(b, (tuple(g['rotation']), (0, 0, 0)))
        p = rot(p, g['origin'], turn); p = tuple(p[i] + move[i] for i in range(3))
        b = parent.get(b)
    return tuple(round(v, 2) for v in p)
