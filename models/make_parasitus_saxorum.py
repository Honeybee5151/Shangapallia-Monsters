#!/usr/bin/env python3
"""
Generates models/parasitus_saxorum.bbmodel — Page I of Shangapallia Monsters:
  Parasitus saxorum ("Rock Parasite")

- Thin, boneless, 8-segment flexible cylindrical body in dark glistening crimson/burgundy
- Glossy jet-black eyes, gaping ringed jaw with 8 sharp ivory rock-chewing teeth
- Small hollowed mossy forest stone tucked beside its tail with a dark bored den hole
- Skeletal Blockbench animations: idle, rock_bore, bite_lunge, night_creep
"""

from __future__ import annotations

import base64
import io
import json
import math
import random
import uuid
from pathlib import Path
from PIL import Image, ImageDraw

OUT_PATH = Path(__file__).resolve().parent / "parasitus_saxorum.bbmodel"
TEX_W, TEX_H = 128, 128


def make_uuid(seed: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, "shangapallia.parasitus_saxorum." + seed))


def build_texture() -> str:
    rng = random.Random(4801)
    img = Image.new("RGBA", (TEX_W, TEX_H), (0, 0, 0, 0))
    px = img.load()

    def fill_noisy(x0: int, y0: int, w: int, h: int, base: tuple[int, int, int], jitter: int, stripes: bool = False):
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                if 0 <= x < TEX_W and 0 <= y < TEX_H:
                    d = rng.randint(-jitter, jitter)
                    if stripes and ((y - y0) % 4 == 0):
                        d -= 18
                    elif stripes and ((y - y0) % 4 == 2):
                        d += 9
                    r = max(0, min(255, base[0] + d))
                    g = max(0, min(255, base[1] + d // 2))
                    b = max(0, min(255, base[2] + d // 2))
                    px[x, y] = (r, g, b, 255)

    # Region 1 (0, 0, 32, 32): Dark red fleshy parasite skin (dorsal / sides) with subtle annuli rings
    fill_noisy(0, 0, 32, 32, (98, 19, 24), 10, stripes=True)
    # Add moist dark-crimson dorsal sheen & faint parasitic mottling
    for y in range(0, 32):
        for x in range(11, 21):
            r, g, b, a = px[x, y]
            px[x, y] = (min(255, r + 16), min(255, g + 5), min(255, b + 6), 255)
    for _ in range(36):
        sx, sy = rng.randint(1, 30), rng.randint(1, 30)
        px[sx, sy] = (62, 10, 14, 255)

    # Region 2 (32, 0, 32, 32): Slightly darker muscular head / collar flesh
    fill_noisy(32, 0, 32, 32, (82, 14, 19), 9, stripes=True)
    for y in range(2, 30):
        for x in range(34, 62):
            if (x + y) % 7 == 0:
                px[x, y] = (114, 26, 31, 255)

    # Region 3 (64, 0, 32, 32): Pale fleshy underside (ventral)
    fill_noisy(64, 0, 32, 32, (124, 38, 42), 8, stripes=True)

    # Region 4 (96, 0, 16, 16): Deep dark maroon-black inner mouth / gullet
    fill_noisy(96, 0, 16, 16, (34, 7, 10), 5, stripes=False)

    # Region 5 (112, 0, 16, 16): Sharp dirty-ivory teeth
    fill_noisy(112, 0, 16, 16, (232, 222, 196), 8, stripes=False)
    for y in range(12, 16):
        for x in range(112, 128):
            px[x, y] = (178, 155, 130, 255)  # gum-base shading

    # Region 6 (96, 16, 16, 16): Glossy jet-black eye with wet 2px highlight
    fill_noisy(96, 16, 16, 16, (10, 9, 12), 3, stripes=False)
    for y in range(19, 22):
        for x in range(99, 102):
            px[x, y] = (210, 214, 228, 255)
    px[105, 26] = (85, 88, 100, 255)

    # Region 7 (112, 16, 16, 16): Darker crimson ridge / fleshy ring seam
    fill_noisy(112, 16, 16, 16, (60, 10, 14), 6, stripes=False)

    # Region 8 (0, 32, 64, 64): Mountain-forest boulder stone with flecks of moss & bore chips
    fill_noisy(0, 32, 64, 64, (108, 111, 106), 14, stripes=False)
    for y in range(32, 96):
        for x in range(0, 64):
            r, g, b, _ = px[x, y]
            # Subtle stone strata cracks
            if (y % 11 == 0 and rng.random() < 0.65) or (x % 15 == 0 and rng.random() < 0.35):
                px[x, y] = (max(0, r - 28), max(0, g - 28), max(0, b - 26), 255)
    # Forest moss patches on top of stone
    for _ in range(18):
        mx, my = rng.randint(2, 60), rng.randint(34, 52)
        for dy in range(-2, 3):
            for dx in range(-3, 4):
                if dx * dx + dy * dy <= 7 and 0 <= mx + dx < 64 and 32 <= my + dy < 96:
                    if rng.random() < 0.72:
                        px[mx + dx, my + dy] = (62 + rng.randint(-8, 10), 84 + rng.randint(-10, 12), 48 + rng.randint(-6, 8), 255)

    # Region 9 (64, 32, 32, 32): Stone face with dark circular gnawed bore-hole!
    for y in range(32, 64):
        for x in range(64, 96):
            # Copy stone texture first
            px[x, y] = px[x - 64, y]
            dx = (x - 80) / 8.5
            dy = (y - 48) / 8.5
            dist = math.sqrt(dx * dx + dy * dy)
            if dist < 0.85:
                px[x, y] = (14, 11, 12, 255)  # deep dark hollow hole
            elif dist < 1.12:
                # Freshly chewed lighter stone dust & tooth-scar rim
                px[x, y] = (142 + rng.randint(-8, 8), 140 + rng.randint(-8, 8), 132 + rng.randint(-8, 8), 255)

    # Region 10 (64, 64, 32, 32): Dark hollowed stone interior
    fill_noisy(64, 64, 32, 32, (28, 25, 26), 6, stripes=False)

    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def uv_box(u0: float, v0: float, u1: float, v1: float) -> dict[str, dict]:
    return {
        side: {"uv": [u0, v0, u1, v1], "texture": 0}
        for side in ("north", "south", "east", "west", "up", "down")
    }


def make_cube(
    name: str,
    frm: list[float],
    to: list[float],
    faces: dict[str, dict],
    origin: list[float] | None = None,
    rot: list[float] | None = None,
    inflate: float = 0.0,
) -> dict:
    c = {
        "name": name,
        "box_uv": False,
        "from": frm,
        "to": to,
        "origin": origin or [0, 0, 0],
        "rotation": rot or [0, 0, 0],
        "inflate": inflate,
        "faces": faces,
        "type": "cube",
        "uuid": make_uuid("cube." + name),
    }
    return c


def make_group(name: str, origin: list[float], rot: list[float] | None = None) -> dict:
    return {
        "name": name,
        "origin": origin,
        "rotation": rot or [0, 0, 0],
        "uuid": make_uuid("grp." + name),
        "visibility": True,
    }


def build_bbmodel() -> dict:
    tex_b64 = build_texture()
    elements: list[dict] = []
    groups: list[dict] = []

    def add_group(name: str, origin: list[float], rot: list[float] | None = None) -> dict:
        g = make_group(name, origin, rot)
        groups.append(g)
        return g

    def add_cube(name: str, frm: list[float], to: list[float], faces: dict[str, dict],
                 origin: list[float] | None = None, rot: list[float] | None = None, inflate: float = 0.0) -> str:
        c = make_cube(name, frm, to, faces, origin, rot, inflate)
        elements.append(c)
        return c["uuid"]

    # UV presets
    SKIN = uv_box(2, 2, 30, 30)
    SKIN_BODY = {
        "north": {"uv": [2, 2, 30, 30], "texture": 0},
        "south": {"uv": [2, 2, 30, 30], "texture": 0},
        "east":  {"uv": [2, 2, 30, 30], "texture": 0},
        "west":  {"uv": [2, 2, 30, 30], "texture": 0},
        "up":    {"uv": [2, 2, 30, 30], "texture": 0},
        "down":  {"uv": [66, 2, 94, 30], "texture": 0},  # fleshy underside
    }
    HEAD_SKIN = {
        "north": {"uv": [98, 2, 110, 14], "texture": 0},  # dark open maw at front
        "south": {"uv": [34, 2, 62, 30], "texture": 0},
        "east":  {"uv": [34, 2, 62, 30], "texture": 0},
        "west":  {"uv": [34, 2, 62, 30], "texture": 0},
        "up":    {"uv": [34, 2, 62, 30], "texture": 0},
        "down":  {"uv": [66, 2, 94, 30], "texture": 0},
    }
    RING = uv_box(113, 17, 127, 31)
    EYE = uv_box(97, 17, 111, 31)
    TOOTH = uv_box(113, 1, 127, 15)
    MAW = uv_box(97, 1, 111, 15)
    STONE = uv_box(4, 36, 60, 92)
    STONE_HOLE = {
        "north": {"uv": [64, 32, 96, 64], "texture": 0},  # chewed hole faces front!
        "south": {"uv": [4, 36, 60, 92], "texture": 0},
        "east":  {"uv": [4, 36, 60, 92], "texture": 0},
        "west":  {"uv": [4, 36, 60, 92], "texture": 0},
        "up":    {"uv": [4, 34, 60, 62], "texture": 0},
        "down":  {"uv": [4, 64, 60, 92], "texture": 0},
    }
    STONE_INNER = uv_box(66, 66, 94, 94)

    # Scale: sculpted cleanly in Blockbench units (~16 units = 1 block; we show it crisp and detailed)
    # Monster faces -Z (north). Sinuous flexible cylindrical body emerging from its small bored forest rock!

    g_root = add_group("root", [0, 0, 0])

    # ---- Small Hollowed Forest Rock (its stone home right behind its rear tail!) ----
    g_rock = add_group("rock_home", [2.5, 0, 14.0])
    rock_children = [
        # Main rounded forest boulder behind tail with bored hole facing -Z
        add_cube("rock_core", [-4.5, 0.0, 11.5], [9.5, 9.2, 22.5], STONE_HOLE),
        add_cube("rock_top", [-3.0, 8.8, 12.8], [8.0, 11.4, 21.0], STONE),
        add_cube("rock_side_l", [-6.2, 0.0, 13.0], [-4.2, 7.0, 20.8], STONE),
        add_cube("rock_side_r", [9.2, 0.0, 12.6], [11.0, 6.8, 20.5], STONE),
        add_cube("rock_back", [-2.8, 0.4, 22.2], [7.8, 7.8, 24.4], STONE),
        # Chipped stone rim around the bore hole
        add_cube("rock_rim_top", [-0.6, 5.2, 10.9], [4.6, 6.5, 11.8], STONE),
        add_cube("rock_rim_bot", [-0.6, 0.0, 10.9], [4.6, 1.0, 11.8], STONE),
        add_cube("rock_rim_l", [-1.6, 0.8, 10.9], [-0.4, 5.4, 11.8], STONE),
        add_cube("rock_rim_r", [4.4, 0.8, 10.9], [5.6, 5.4, 11.8], STONE),
        # Dark hollow tunnel interior
        add_cube("rock_tunnel", [-0.4, 1.0, 11.4], [4.4, 5.2, 13.0], STONE_INNER),
        # Tiny gnawed stone pebbles scattered in front of hole
        add_cube("pebble_1", [-5.4, 0.0, 8.2], [-3.8, 1.1, 9.8], STONE, origin=[-4.6, 0.5, 9.0], rot=[0, 22, 0]),
        add_cube("pebble_2", [6.8, 0.0, 9.0], [8.1, 0.9, 10.2], STONE, origin=[7.4, 0.4, 9.6], rot=[0, -18, 0]),
        add_cube("pebble_3", [-2.2, 0.0, 9.8], [-1.2, 0.7, 10.8], STONE, origin=[-1.7, 0.3, 10.3], rot=[0, 35, 0]),
    ]

    # ---- Flexible Boneless Cylindrical Body (8 articulated bone segments, S-curved!) ----
    # Center body starts emerging at z = 11.5 (inside hole) and snakes forward to head at z = -11!
    # Cylindrical cross-section approximated cleanly with core + chamfered octo-sleeve so it looks truly cylindrical!
    def add_cylinder_segment(prefix: str, x: float, y: float, z0: float, z1: float, rad: float, ring_front: bool = True) -> list[str]:
        out = []
        # Horizontal & vertical overlapping prisms make a crisp 8-sided retro voxel cylinder!
        a = rad * 0.92
        b = rad * 0.62
        out.append(add_cube(f"{prefix}_h", [x - a, y - b, z0], [x + a, y + b, z1], SKIN_BODY))
        out.append(add_cube(f"{prefix}_v", [x - b, y - a, z0], [x + b, y + a, z1], SKIN_BODY))
        if ring_front:
            # Slightly raised dark parasitic segment ridge
            r_a = rad * 0.98
            r_b = rad * 0.66
            out.append(add_cube(f"{prefix}_ring_h", [x - r_a, y - r_b, z0 + 0.15], [x + r_a, y + r_b, z0 + 0.85], RING))
            out.append(add_cube(f"{prefix}_ring_v", [x - r_b, y - r_a, z0 + 0.15], [x + r_b, y + r_a, z0 + 0.85], RING))
        return out

    # Chain from back anchor (inside stone hole) forward to head!
    # Each bone pivots smoothly at the joint with its parent so boneless waves ripple realistically!
    g_body = add_group("body", [2.0, 2.5, 11.0])

    # Tail hidden/curled into the bore hole
    g_tail = add_group("tail", [2.0, 2.4, 11.0], [0, -6, 0])
    tail_children = add_cylinder_segment("tail", 2.0, 2.4, 10.6, 13.4, 1.35, ring_front=False)

    # Seg 5 (emerging from stone hole)
    g_seg5 = add_group("seg5", [2.0, 2.4, 11.0], [0, -14, 0])
    seg5_children = add_cylinder_segment("seg5", 2.0, 2.4, 7.2, 11.2, 1.75)

    # Seg 4 (curves left)
    g_seg4 = add_group("seg4", [2.0, 2.4, 7.4], [0, 22, 0])
    seg4_children = add_cylinder_segment("seg4", 2.0, 2.4, 3.6, 7.6, 1.90)

    # Seg 3 (mid coil curving right)
    g_seg3 = add_group("seg3", [2.0, 2.4, 3.8], [0, 18, 0])
    seg3_children = add_cylinder_segment("seg3", 2.0, 2.4, 0.0, 4.0, 2.0)

    # Seg 2 (rears slightly off the ground!)
    g_seg2 = add_group("seg2", [2.0, 2.4, 0.2], [10, -24, 0])
    seg2_children = add_cylinder_segment("seg2", 2.0, 2.4, -3.6, 0.4, 2.05)

    # Seg 1 (neck lifting alertly forward)
    g_seg1 = add_group("seg1", [2.0, 2.4, -3.4], [14, -14, 0])
    seg1_children = add_cylinder_segment("seg1", 2.0, 2.4, -7.2, -3.2, 2.1)

    # Head (muscular cylindrical bore-head with glossy black eyes & circular toothed maw!)
    g_head = add_group("head", [2.0, 2.4, -7.0], [-16, 10, 0])
    head_children = [
        # Muscular cylindrical head casing
        add_cube("head_h", [0.0, 0.9, -11.4], [4.0, 3.9, -6.8], HEAD_SKIN),
        add_cube("head_v", [0.5, 0.4, -11.4], [3.5, 4.4, -6.8], HEAD_SKIN),
        # Thick fleshy lip-collar framing the mouth
        add_cube("head_collar_h", [-0.15, 0.85, -11.7], [4.15, 3.95, -10.8], RING),
        add_cube("head_collar_v", [0.45, 0.35, -11.7], [3.55, 4.45, -10.8], RING),
        # Dark recessed gullet
        add_cube("maw_inner", [0.75, 1.15, -11.55], [3.25, 3.65, -10.2], MAW),
        # Glossy jet-black beady eyes (set forward on the sides of the head)
        add_cube("eye_l", [-0.25, 2.75, -10.35], [0.45, 3.65, -9.35], EYE),
        add_cube("eye_r", [3.55, 2.75, -10.35], [4.25, 3.65, -9.35], EYE),
        # Subtle fleshy brow ridges over black eyes
        add_cube("brow_l", [-0.15, 3.55, -10.5], [0.55, 3.95, -9.2], RING),
        add_cube("brow_r", [3.45, 3.55, -10.5], [4.15, 3.95, -9.2], RING),
    ]

    # Upper jaw teeth ring (4 sharp rock-boring teeth!)
    g_jaw_top = add_group("jaw_top", [2.0, 3.4, -11.0], [0, 0, 0])
    jaw_top_children = [
        add_cube("tooth_ul1", [0.95, 2.75, -12.45], [1.45, 3.65, -11.45], TOOTH, origin=[1.2, 3.5, -11.6], rot=[18, 0, -10]),
        add_cube("tooth_ur1", [2.55, 2.75, -12.45], [3.05, 3.65, -11.45], TOOTH, origin=[2.8, 3.5, -11.6], rot=[18, 0, 10]),
        add_cube("tooth_ul2", [0.45, 2.35, -12.15], [0.90, 3.10, -11.35], TOOTH, origin=[0.7, 2.9, -11.5], rot=[12, 16, -24]),
        add_cube("tooth_ur2", [3.10, 2.35, -12.15], [3.55, 3.10, -11.35], TOOTH, origin=[3.3, 2.9, -11.5], rot=[12, -16, 24]),
    ]

    # Lower jaw teeth ring (4 sharp opposing teeth!)
    g_jaw_bot = add_group("jaw_bot", [2.0, 1.4, -11.0], [0, 0, 0])
    jaw_bot_children = [
        add_cube("tooth_bl1", [1.05, 1.15, -12.40], [1.55, 2.05, -11.45], TOOTH, origin=[1.3, 1.3, -11.6], rot=[-18, 0, 10]),
        add_cube("tooth_br1", [2.45, 1.15, -12.40], [2.95, 2.05, -11.45], TOOTH, origin=[2.7, 1.3, -11.6], rot=[-18, 0, -10]),
        add_cube("tooth_bl2", [0.50, 1.65, -12.10], [0.95, 2.30, -11.35], TOOTH, origin=[0.7, 1.9, -11.5], rot=[-12, 16, 22]),
        add_cube("tooth_br2", [3.05, 1.65, -12.10], [3.50, 2.30, -11.35], TOOTH, origin=[3.3, 1.9, -11.5], rot=[-12, -16, -22]),
    ]

    # Hierarchical Outliner Tree
    outliner = [
        {
            "uuid": g_root["uuid"],
            "isOpen": True,
            "children": [
                {"uuid": g_rock["uuid"], "isOpen": True, "children": rock_children},
                {
                    "uuid": g_body["uuid"],
                    "isOpen": True,
                    "children": [
                        {"uuid": g_tail["uuid"], "isOpen": True, "children": tail_children},
                        {
                            "uuid": g_seg5["uuid"],
                            "isOpen": True,
                            "children": seg5_children + [
                                {
                                    "uuid": g_seg4["uuid"],
                                    "isOpen": True,
                                    "children": seg4_children + [
                                        {
                                            "uuid": g_seg3["uuid"],
                                            "isOpen": True,
                                            "children": seg3_children + [
                                                {
                                                    "uuid": g_seg2["uuid"],
                                                    "isOpen": True,
                                                    "children": seg2_children + [
                                                        {
                                                            "uuid": g_seg1["uuid"],
                                                            "isOpen": True,
                                                            "children": seg1_children + [
                                                                {
                                                                    "uuid": g_head["uuid"],
                                                                    "isOpen": True,
                                                                    "children": head_children + [
                                                                        {"uuid": g_jaw_top["uuid"], "isOpen": True, "children": jaw_top_children},
                                                                        {"uuid": g_jaw_bot["uuid"], "isOpen": True, "children": jaw_bot_children},
                                                                    ],
                                                                }
                                                            ],
                                                        }
                                                    ],
                                                }
                                            ],
                                        }
                                    ],
                                }
                            ],
                        },
                    ],
                },
            ],
        }
    ]

    def kf(ch: str, t: float, x: float, y: float, z: float) -> dict:
        return {"channel": ch, "time": t, "data_points": [{"x": x, "y": y, "z": z}]}

    def track(grp: dict, frames: list[dict]) -> tuple[str, dict]:
        return grp["uuid"], {"name": grp["name"], "type": "bone", "keyframes": frames}

    # ---- Skeletal Animations ----
    animations = [
        # 1. Idle: slow boneless sinuous breathing & curious head sway
        {
            "uuid": make_uuid("anim.idle"),
            "name": "idle",
            "loop": "loop",
            "length": 3.0,
            "animators": dict([
                track(g_seg4, [kf("rotation", 0.0, 0, -4, 0), kf("rotation", 1.5, 0, 5, 0), kf("rotation", 3.0, 0, -4, 0)]),
                track(g_seg3, [kf("rotation", 0.0, 0, 5, 0), kf("rotation", 1.5, 0, -6, 0), kf("rotation", 3.0, 0, 5, 0)]),
                track(g_seg2, [kf("rotation", 0.0, -3, -4, 0), kf("rotation", 1.5, 4, 5, 0), kf("rotation", 3.0, -3, -4, 0)]),
                track(g_seg1, [kf("rotation", 0.0, 3, 6, 0), kf("rotation", 1.5, -4, -6, 0), kf("rotation", 3.0, 3, 6, 0)]),
                track(g_head, [kf("rotation", 0.0, -4, -8, 0), kf("rotation", 1.5, 4, 9, 0), kf("rotation", 3.0, -4, -8, 0)]),
                track(g_jaw_top, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", 1.5, 8, 0, 0), kf("rotation", 3.0, 0, 0, 0)]),
                track(g_jaw_bot, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", 1.5, -8, 0, 0), kf("rotation", 3.0, 0, 0, 0)]),
            ]),
        },
        # 2. Rock Bore: coils tightly, plunges head forward while drilling/twisting Z-axis and chomping stone!
        {
            "uuid": make_uuid("anim.rock_bore"),
            "name": "rock_bore",
            "loop": "once",
            "length": 1.15,
            "animators": dict([
                track(g_body, [kf("position", 0.0, 0, 0, 0), kf("position", 0.25, 0, 0, 2.2), kf("position", 0.45, 0, -0.4, -3.8), kf("position", 0.85, 0, -0.4, -4.4), kf("position", 1.15, 0, 0, 0)]),
                track(g_seg2, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", 0.25, 18, 0, 0), kf("rotation", 0.45, -14, 0, 0), kf("rotation", 0.85, -12, 0, 0), kf("rotation", 1.15, 0, 0, 0)]),
                track(g_seg1, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", 0.25, 16, 0, 0), kf("rotation", 0.45, -18, 0, 0), kf("rotation", 0.85, -18, 0, 0), kf("rotation", 1.15, 0, 0, 0)]),
                track(g_head, [
                    kf("rotation", 0.0, 0, 0, 0),
                    kf("rotation", 0.25, -12, 0, 0),
                    kf("rotation", 0.42, 6, 0, 48),
                    kf("rotation", 0.56, 6, 0, -48),
                    kf("rotation", 0.70, 6, 0, 48),
                    kf("rotation", 0.84, 6, 0, -42),
                    kf("rotation", 1.15, 0, 0, 0),
                ]),
                track(g_jaw_top, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", 0.25, 28, 0, 0), kf("rotation", 0.42, -6, 0, 0), kf("rotation", 0.56, 26, 0, 0), kf("rotation", 0.70, -6, 0, 0), kf("rotation", 0.84, 22, 0, 0), kf("rotation", 1.15, 0, 0, 0)]),
                track(g_jaw_bot, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", 0.25, -28, 0, 0), kf("rotation", 0.42, 6, 0, 0), kf("rotation", 0.56, -26, 0, 0), kf("rotation", 0.70, 6, 0, 0), kf("rotation", 0.84, -22, 0, 0), kf("rotation", 1.15, 0, 0, 0)]),
            ]),
        },
        # 3. Bite Lunge: compresses into an S-coil, flares jaws wide, whips forward to snap a bug/ankle!
        {
            "uuid": make_uuid("anim.bite_lunge"),
            "name": "bite_lunge",
            "loop": "once",
            "length": 0.9,
            "animators": dict([
                track(g_body, [kf("position", 0.0, 0, 0, 0), kf("position", 0.28, 0, 0.8, 3.2), kf("position", 0.46, 0, 0.2, -5.8), kf("position", 0.9, 0, 0, 0)]),
                track(g_seg4, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", 0.28, 0, 26, 0), kf("rotation", 0.46, 0, -18, 0), kf("rotation", 0.9, 0, 0, 0)]),
                track(g_seg3, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", 0.28, 0, -34, 0), kf("rotation", 0.46, 0, 14, 0), kf("rotation", 0.9, 0, 0, 0)]),
                track(g_seg2, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", 0.28, 22, 22, 0), kf("rotation", 0.46, -16, -6, 0), kf("rotation", 0.9, 0, 0, 0)]),
                track(g_seg1, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", 0.28, 16, 0, 0), kf("rotation", 0.46, -22, 0, 0), kf("rotation", 0.9, 0, 0, 0)]),
                track(g_head, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", 0.28, -24, 0, 0), kf("rotation", 0.46, 18, 0, 0), kf("rotation", 0.9, 0, 0, 0)]),
                track(g_jaw_top, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", 0.28, 38, 0, 0), kf("rotation", 0.46, -12, 0, 0), kf("rotation", 0.65, -8, 0, 0), kf("rotation", 0.9, 0, 0, 0)]),
                track(g_jaw_bot, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", 0.28, -38, 0, 0), kf("rotation", 0.46, 12, 0, 0), kf("rotation", 0.65, 8, 0, 0), kf("rotation", 0.9, 0, 0, 0)]),
            ]),
        },
        # 4. Night Creep: low flexible boneless slither creeping out across the forest grass toward a sleeper
        {
            "uuid": make_uuid("anim.night_creep"),
            "name": "night_creep",
            "loop": "once",
            "length": 1.3,
            "animators": dict([
                track(g_body, [kf("position", 0.0, 0, 0, 0), kf("position", 0.65, 0, -0.7, -4.2), kf("position", 0.95, 0, 0.2, -4.8), kf("position", 1.3, 0, 0, 0)]),
                track(g_seg4, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", 0.32, 0, 28, 0), kf("rotation", 0.65, 0, -28, 0), kf("rotation", 0.98, 0, 18, 0), kf("rotation", 1.3, 0, 0, 0)]),
                track(g_seg3, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", 0.32, 0, -32, 0), kf("rotation", 0.65, 0, 32, 0), kf("rotation", 0.98, 0, -22, 0), kf("rotation", 1.3, 0, 0, 0)]),
                track(g_seg2, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", 0.32, -12, 24, 0), kf("rotation", 0.65, -14, -24, 0), kf("rotation", 0.98, 12, 10, 0), kf("rotation", 1.3, 0, 0, 0)]),
                track(g_seg1, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", 0.65, -14, 14, 0), kf("rotation", 0.98, 22, -8, 0), kf("rotation", 1.3, 0, 0, 0)]),
                track(g_head, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", 0.65, 10, -10, 0), kf("rotation", 0.98, -16, 0, 0), kf("rotation", 1.3, 0, 0, 0)]),
                track(g_jaw_top, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", 0.82, 32, 0, 0), kf("rotation", 1.0, -10, 0, 0), kf("rotation", 1.3, 0, 0, 0)]),
                track(g_jaw_bot, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", 0.82, -32, 0, 0), kf("rotation", 1.0, 10, 0, 0), kf("rotation", 1.3, 0, 0, 0)]),
            ]),
        },
    ]

    return {
        "meta": {"format_version": "4.10", "model_format": "free", "box_uv": False},
        "name": "parasitus_saxorum",
        "model_identifier": "parasitus_saxorum",
        "resolution": {"width": TEX_W, "height": TEX_H},
        "elements": elements,
        "groups": groups,
        "outliner": outliner,
        "textures": [
            {
                "name": "parasitus_saxorum.png",
                "id": "0",
                "width": TEX_W,
                "height": TEX_H,
                "uv_width": TEX_W,
                "uv_height": TEX_H,
                "source": tex_b64,
                "uuid": make_uuid("tex.main"),
            }
        ],
        "animations": animations,
    }


def main() -> None:
    model = build_bbmodel()
    OUT_PATH.write_text(json.dumps(model, indent=2), encoding="utf-8")
    print(f"Wrote {OUT_PATH} ({len(model['elements'])} cubes, {len(model['groups'])} bones, {len(model['animations'])} animations)")


if __name__ == "__main__":
    main()
