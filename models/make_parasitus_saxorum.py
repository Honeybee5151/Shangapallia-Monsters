#!/usr/bin/env python3
"""
Generates models/parasitus_saxorum.bbmodel — Page 1 of Shangapallia Monsters:
  Parasitus saxorum ("Rock Parasite")

- Thin, boneless, articulated cylindrical body in dark crimson/burgundy
- Glossy jet-black eyes, gaping ringed jaw with 8 sharp ivory rock-chewing teeth
- Small hollowed mossy forest stone with a dark bored den hole
- Hidden animation props (prop_bug, prop_passerby, prop_sleeper, prop_blade) that appear
  only during their matching behavior clips
- Skeletal Blockbench animations:
    idle, go_in_out, grab_insect, night_creep, hide_day, shake_and_slash, shake_and_tumbleweed
"""

from __future__ import annotations

import base64
import io
import json
import math
import random
import uuid
from pathlib import Path
from PIL import Image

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

    # (0,0,32,32): Dark red fleshy parasite skin (dorsal / sides) with subtle annuli rings
    fill_noisy(0, 0, 32, 32, (98, 19, 24), 10, stripes=True)
    for y in range(0, 32):
        for x in range(11, 21):
            r, g, b, _ = px[x, y]
            px[x, y] = (min(255, r + 16), min(255, g + 5), min(255, b + 6), 255)
    for _ in range(36):
        px[rng.randint(1, 30), rng.randint(1, 30)] = (62, 10, 14, 255)

    # (32,0,32,32): Slightly darker muscular head / collar flesh
    fill_noisy(32, 0, 32, 32, (82, 14, 19), 9, stripes=True)
    for y in range(2, 30):
        for x in range(34, 62):
            if (x + y) % 7 == 0:
                px[x, y] = (114, 26, 31, 255)

    # (64,0,32,32): Pale fleshy underside (ventral)
    fill_noisy(64, 0, 32, 32, (124, 38, 42), 8, stripes=True)

    # (96,0,16,16): Deep dark maroon-black inner mouth / gullet
    fill_noisy(96, 0, 16, 16, (34, 7, 10), 5)

    # (112,0,16,16): Sharp dirty-ivory teeth
    fill_noisy(112, 0, 16, 16, (232, 222, 196), 8)
    for y in range(12, 16):
        for x in range(112, 128):
            px[x, y] = (178, 155, 130, 255)

    # (96,16,16,16): Glossy jet-black eye with wet highlight
    fill_noisy(96, 16, 16, 16, (10, 9, 12), 3)
    for y in range(19, 22):
        for x in range(99, 102):
            px[x, y] = (210, 214, 228, 255)
    px[105, 26] = (85, 88, 100, 255)

    # (112,16,16,16): Darker crimson ridge / fleshy ring seam
    fill_noisy(112, 16, 16, 16, (60, 10, 14), 6)

    # (0,32,64,64): Mountain-forest boulder stone with moss flecks
    fill_noisy(0, 32, 64, 64, (108, 111, 106), 14)
    for y in range(32, 96):
        for x in range(0, 64):
            r, g, b, _ = px[x, y]
            if (y % 11 == 0 and rng.random() < 0.65) or (x % 15 == 0 and rng.random() < 0.35):
                px[x, y] = (max(0, r - 28), max(0, g - 28), max(0, b - 26), 255)
    for _ in range(18):
        mx, my = rng.randint(2, 60), rng.randint(34, 52)
        for dy in range(-2, 3):
            for dx in range(-3, 4):
                if dx * dx + dy * dy <= 7 and 0 <= mx + dx < 64 and 32 <= my + dy < 96 and rng.random() < 0.72:
                    px[mx + dx, my + dy] = (62 + rng.randint(-8, 10), 84 + rng.randint(-10, 12), 48 + rng.randint(-6, 8), 255)

    # (64,32,32,32): Stone face with dark circular gnawed bore-hole
    for y in range(32, 64):
        for x in range(64, 96):
            px[x, y] = px[x - 64, y]
            dx = (x - 80) / 8.5
            dy = (y - 48) / 8.5
            dist = math.sqrt(dx * dx + dy * dy)
            if dist < 0.85:
                px[x, y] = (14, 11, 12, 255)
            elif dist < 1.12:
                px[x, y] = (142 + rng.randint(-8, 8), 140 + rng.randint(-8, 8), 132 + rng.randint(-8, 8), 255)

    # (64,64,32,32): Dark hollowed stone interior
    fill_noisy(64, 64, 32, 32, (28, 25, 26), 6)

    # ---- Prop Textures (used only during behavior animations!) ----
    # (96,32,32,16): Iridescent forest beetle shell (dark emerald/teal)
    fill_noisy(96, 32, 32, 16, (34, 78, 62), 10)
    for y in range(34, 46):
        px[112, y] = (16, 36, 28, 255)  # wing seam

    # (96,48,32,16): Humanoid worn brown leather boot
    fill_noisy(96, 48, 32, 16, (94, 62, 38), 8)

    # (96,64,32,16): Humanoid muted wool trouser / cloak cloth
    fill_noisy(96, 64, 32, 16, (82, 88, 96), 8)

    # (96,80,16,16): Steel sword blade
    fill_noisy(96, 80, 16, 16, (206, 214, 224), 8)
    for y in range(80, 96):
        px[103, y] = (238, 244, 252, 255)

    # (112,80,16,16): Dark iron hilt / guard
    fill_noisy(112, 80, 16, 16, (68, 64, 62), 6)

    # (0,96,32,32): Forest grass tuft / night ground patch (for sleeping traveler)
    fill_noisy(0, 96, 32, 32, (64, 88, 48), 10)

    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def uv_box(u0: float, v0: float, u1: float, v1: float) -> dict[str, dict]:
    return {s: {"uv": [u0, v0, u1, v1], "texture": 0} for s in ("north", "south", "east", "west", "up", "down")}


def make_cube(name: str, frm: list[float], to: list[float], faces: dict[str, dict],
              origin: list[float] | None = None, rot: list[float] | None = None, inflate: float = 0.0) -> dict:
    return {
        "name": name, "box_uv": False, "from": frm, "to": to,
        "origin": origin or [0, 0, 0], "rotation": rot or [0, 0, 0],
        "inflate": inflate, "faces": faces, "type": "cube",
        "uuid": make_uuid("cube." + name),
    }


def make_group(name: str, origin: list[float], rot: list[float] | None = None) -> dict:
    return {
        "name": name, "origin": origin, "rotation": rot or [0, 0, 0],
        "uuid": make_uuid("grp." + name), "visibility": True,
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

    SKIN_BODY = {
        "north": {"uv": [2, 2, 30, 30], "texture": 0}, "south": {"uv": [2, 2, 30, 30], "texture": 0},
        "east":  {"uv": [2, 2, 30, 30], "texture": 0}, "west":  {"uv": [2, 2, 30, 30], "texture": 0},
        "up":    {"uv": [2, 2, 30, 30], "texture": 0}, "down":  {"uv": [66, 2, 94, 30], "texture": 0},
    }
    HEAD_SKIN = {
        "north": {"uv": [98, 2, 110, 14], "texture": 0}, "south": {"uv": [34, 2, 62, 30], "texture": 0},
        "east":  {"uv": [34, 2, 62, 30], "texture": 0},   "west":  {"uv": [34, 2, 62, 30], "texture": 0},
        "up":    {"uv": [34, 2, 62, 30], "texture": 0},   "down":  {"uv": [66, 2, 94, 30], "texture": 0},
    }
    RING = uv_box(113, 17, 127, 31)
    EYE = uv_box(97, 17, 111, 31)
    TOOTH = uv_box(113, 1, 127, 15)
    MAW = uv_box(97, 1, 111, 15)
    STONE = uv_box(4, 36, 60, 92)
    STONE_HOLE = {
        "north": {"uv": [64, 32, 96, 64], "texture": 0}, "south": {"uv": [4, 36, 60, 92], "texture": 0},
        "east":  {"uv": [4, 36, 60, 92], "texture": 0},  "west":  {"uv": [4, 36, 60, 92], "texture": 0},
        "up":    {"uv": [4, 34, 60, 62], "texture": 0},  "down":  {"uv": [4, 64, 60, 92], "texture": 0},
    }
    STONE_INNER = uv_box(66, 66, 94, 94)
    BUG_SHELL = uv_box(98, 34, 126, 46)
    BOOT_TEX = uv_box(98, 50, 126, 62)
    CLOTH_TEX = uv_box(98, 66, 126, 78)
    BLADE_TEX = uv_box(97, 81, 111, 95)
    HILT_TEX = uv_box(113, 81, 127, 95)
    GRASS_TEX = uv_box(2, 98, 30, 126)

    g_root = add_group("root", [0, 0, 0])

    # ---- Hollowed Forest Rock (can be lifted & shaken in behaviors 5 & 6!) ----
    g_rock = add_group("rock_home", [2.0, 5.0, 16.5])
    rock_children = [
        add_cube("rock_core", [-4.5, 0.0, 11.5], [9.5, 9.2, 22.5], STONE_HOLE),
        add_cube("rock_top", [-3.0, 8.8, 12.8], [8.0, 11.4, 21.0], STONE),
        add_cube("rock_side_l", [-6.2, 0.0, 13.0], [-4.2, 7.0, 20.8], STONE),
        add_cube("rock_side_r", [9.2, 0.0, 12.6], [11.0, 6.8, 20.5], STONE),
        add_cube("rock_back", [-2.8, 0.4, 22.2], [7.8, 7.8, 24.4], STONE),
        add_cube("rock_rim_top", [-0.6, 5.2, 10.9], [4.6, 6.5, 11.8], STONE),
        add_cube("rock_rim_bot", [-0.6, 0.0, 10.9], [4.6, 1.0, 11.8], STONE),
        add_cube("rock_rim_l", [-1.6, 0.8, 10.9], [-0.4, 5.4, 11.8], STONE),
        add_cube("rock_rim_r", [4.4, 0.8, 10.9], [5.6, 5.4, 11.8], STONE),
        add_cube("rock_tunnel", [-0.4, 1.0, 11.4], [4.4, 5.2, 13.0], STONE_INNER),
        add_cube("pebble_1", [-5.4, 0.0, 8.2], [-3.8, 1.1, 9.8], STONE, origin=[-4.6, 0.5, 9.0], rot=[0, 22, 0]),
        add_cube("pebble_2", [6.8, 0.0, 9.0], [8.1, 0.9, 10.2], STONE, origin=[7.4, 0.4, 9.6], rot=[0, -18, 0]),
        add_cube("pebble_3", [-2.2, 0.0, 9.8], [-1.2, 0.7, 10.8], STONE, origin=[-1.7, 0.3, 10.3], rot=[0, 35, 0]),
    ]

    # ---- Articulated Boneless Cylindrical Body (tail -> seg5 -> seg4 -> seg3 -> seg2 -> seg1 -> head) ----
    def add_cylinder_segment(prefix: str, x: float, y: float, z0: float, z1: float, rad: float, ring_front: bool = True) -> list[str]:
        out = []
        a, b = rad * 0.92, rad * 0.62
        out.append(add_cube(f"{prefix}_h", [x - a, y - b, z0], [x + a, y + b, z1], SKIN_BODY))
        out.append(add_cube(f"{prefix}_v", [x - b, y - a, z0], [x + b, y + a, z1], SKIN_BODY))
        if ring_front:
            ra, rb = rad * 0.98, rad * 0.66
            out.append(add_cube(f"{prefix}_ring_h", [x - ra, y - rb, z0 + 0.15], [x + ra, y + rb, z0 + 0.85], RING))
            out.append(add_cube(f"{prefix}_ring_v", [x - rb, y - ra, z0 + 0.15], [x + rb, y + ra, z0 + 0.85], RING))
        return out

    # Body pivot centered roughly mid-body so tumbleweed cartwheel spins smoothly around its coiled center!
    g_body = add_group("body", [2.0, 2.5, 2.0])
    g_tail = add_group("tail", [2.0, 2.4, 11.0], [0, -6, 0])
    tail_children = add_cylinder_segment("tail", 2.0, 2.4, 10.6, 13.4, 1.35, ring_front=False)

    g_seg5 = add_group("seg5", [2.0, 2.4, 11.0], [0, -14, 0])
    seg5_children = add_cylinder_segment("seg5", 2.0, 2.4, 7.2, 11.2, 1.75)

    g_seg4 = add_group("seg4", [2.0, 2.4, 7.4], [0, 22, 0])
    seg4_children = add_cylinder_segment("seg4", 2.0, 2.4, 3.6, 7.6, 1.90)

    # seg3 can detach slightly from seg4 during the slash behavior!
    g_seg3 = add_group("seg3", [2.0, 2.4, 3.8], [0, 18, 0])
    seg3_children = add_cylinder_segment("seg3", 2.0, 2.4, 0.0, 4.0, 2.0)

    g_seg2 = add_group("seg2", [2.0, 2.4, 0.2], [10, -24, 0])
    seg2_children = add_cylinder_segment("seg2", 2.0, 2.4, -3.6, 0.4, 2.05)

    g_seg1 = add_group("seg1", [2.0, 2.4, -3.4], [14, -14, 0])
    seg1_children = add_cylinder_segment("seg1", 2.0, 2.4, -7.2, -3.2, 2.1)

    g_head = add_group("head", [2.0, 2.4, -7.0], [-16, 10, 0])
    head_children = [
        add_cube("head_h", [0.0, 0.9, -11.4], [4.0, 3.9, -6.8], HEAD_SKIN),
        add_cube("head_v", [0.5, 0.4, -11.4], [3.5, 4.4, -6.8], HEAD_SKIN),
        add_cube("head_collar_h", [-0.15, 0.85, -11.7], [4.15, 3.95, -10.8], RING),
        add_cube("head_collar_v", [0.45, 0.35, -11.7], [3.55, 4.45, -10.8], RING),
        add_cube("maw_inner", [0.75, 1.15, -11.55], [3.25, 3.65, -10.2], MAW),
        add_cube("eye_l", [-0.25, 2.75, -10.35], [0.45, 3.65, -9.35], EYE),
        add_cube("eye_r", [3.55, 2.75, -10.35], [4.25, 3.65, -9.35], EYE),
        add_cube("brow_l", [-0.15, 3.55, -10.5], [0.55, 3.95, -9.2], RING),
        add_cube("brow_r", [3.45, 3.55, -10.5], [4.15, 3.95, -9.2], RING),
    ]

    g_jaw_top = add_group("jaw_top", [2.0, 3.4, -11.0])
    jaw_top_children = [
        add_cube("tooth_ul1", [0.95, 2.75, -12.45], [1.45, 3.65, -11.45], TOOTH, origin=[1.2, 3.5, -11.6], rot=[18, 0, -10]),
        add_cube("tooth_ur1", [2.55, 2.75, -12.45], [3.05, 3.65, -11.45], TOOTH, origin=[2.8, 3.5, -11.6], rot=[18, 0, 10]),
        add_cube("tooth_ul2", [0.45, 2.35, -12.15], [0.90, 3.10, -11.35], TOOTH, origin=[0.7, 2.9, -11.5], rot=[12, 16, -24]),
        add_cube("tooth_ur2", [3.10, 2.35, -12.15], [3.55, 3.10, -11.35], TOOTH, origin=[3.3, 2.9, -11.5], rot=[12, -16, 24]),
    ]

    g_jaw_bot = add_group("jaw_bot", [2.0, 1.4, -11.0])
    jaw_bot_children = [
        add_cube("tooth_bl1", [1.05, 1.15, -12.40], [1.55, 2.05, -11.45], TOOTH, origin=[1.3, 1.3, -11.6], rot=[-18, 0, 10]),
        add_cube("tooth_br1", [2.45, 1.15, -12.40], [2.95, 2.05, -11.45], TOOTH, origin=[2.7, 1.3, -11.6], rot=[-18, 0, -10]),
        add_cube("tooth_bl2", [0.50, 1.65, -12.10], [0.95, 2.30, -11.35], TOOTH, origin=[0.7, 1.9, -11.5], rot=[-12, 16, 22]),
        add_cube("tooth_br2", [3.05, 1.65, -12.10], [3.50, 2.30, -11.35], TOOTH, origin=[3.3, 1.9, -11.5], rot=[-12, -16, -22]),
    ]

    # ---- Hidden Scene Props (scale 0 by default; appear ONLY in their matching behavior animation!) ----
    # 1. Passerby forest beetle (for grab_insect)
    g_bug = add_group("prop_bug", [2.0, 1.2, -14.0])
    bug_children = [
        add_cube("bug_body", [0.4, 0.5, -15.4], [3.6, 2.2, -12.6], BUG_SHELL),
        add_cube("bug_head", [-0.5, 0.6, -14.7], [0.5, 1.8, -13.3], BUG_SHELL),
        add_cube("bug_leg1", [0.8, 0.0, -16.0], [1.3, 0.8, -12.0], EYE),
        add_cube("bug_leg2", [2.3, 0.0, -16.0], [2.8, 0.8, -12.0], EYE),
        add_cube("bug_ant1", [-1.3, 1.4, -14.6], [-0.4, 1.7, -14.3], EYE),
        add_cube("bug_ant2", [-1.3, 1.4, -13.7], [-0.4, 1.7, -13.4], EYE),
    ]

    # 2. Sleeping humanoid's boot/leg on forest grass (for night_creep)
    g_sleeper = add_group("prop_sleeper", [2.0, 2.0, -17.0])
    sleeper_children = [
        add_cube("sleeper_grass", [-9.0, -0.4, -22.0], [13.0, 0.2, -12.0], GRASS_TEX),
        add_cube("sleeper_leg", [-8.0, 0.4, -20.0], [4.5, 5.2, -15.0], CLOTH_TEX),
        add_cube("sleeper_boot", [4.2, 0.2, -20.5], [8.8, 6.2, -14.6], BOOT_TEX),
        add_cube("sleeper_toe", [7.6, 0.2, -20.2], [10.4, 3.8, -14.9], BOOT_TEX),
    ]

    # 3. Passerby humanoid boot stepping past in daylight (for hide_day)
    g_passerby = add_group("prop_passerby", [2.0, 3.0, -14.0])
    passerby_children = [
        add_cube("pass_leg", [-1.2, 5.5, -16.8], [4.6, 17.0, -11.2], CLOTH_TEX),
        add_cube("pass_boot", [-1.6, 0.0, -17.4], [5.0, 5.8, -10.8], BOOT_TEX),
        add_cube("pass_toe", [-1.4, 0.0, -19.8], [4.8, 3.2, -17.2], BOOT_TEX),
    ]

    # 4. Steel blade slashing down (for shake_and_slash)
    g_blade = add_group("prop_blade", [12.0, 12.0, 2.0])
    blade_children = [
        add_cube("blade_steel", [0.8, 10.0, 0.6], [12.0, 11.8, 1.4], BLADE_TEX),
        add_cube("blade_tip", [-1.8, 10.3, 0.7], [1.0, 11.5, 1.3], BLADE_TEX),
        add_cube("blade_guard", [11.8, 8.8, 0.3], [12.8, 13.0, 1.7], HILT_TEX),
        add_cube("blade_hilt", [12.8, 10.2, 0.5], [16.8, 11.6, 1.5], BOOT_TEX),
    ]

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
                {"uuid": g_bug["uuid"], "isOpen": True, "children": bug_children},
                {"uuid": g_sleeper["uuid"], "isOpen": True, "children": sleeper_children},
                {"uuid": g_passerby["uuid"], "isOpen": True, "children": passerby_children},
                {"uuid": g_blade["uuid"], "isOpen": True, "children": blade_children},
            ],
        }
    ]

    def kf(ch: str, t: float, x: float, y: float, z: float) -> dict:
        return {"channel": ch, "time": t, "data_points": [{"x": x, "y": y, "z": z}]}

    def track(grp: dict, frames: list[dict]) -> tuple[str, dict]:
        return grp["uuid"], {"name": grp["name"], "type": "bone", "keyframes": frames}

    # ---- All 7 Skeletal Animations (idle + 6 exact behaviors!) ----
    animations = [
        # 0. Idle: subtle flexible breathing & curious head sway
        {
            "uuid": make_uuid("anim.idle"), "name": "idle", "loop": "loop", "length": 3.0,
            "animators": dict([
                track(g_seg4, [kf("rotation", 0.0, 0, -4, 0), kf("rotation", 1.5, 0, 5, 0), kf("rotation", 3.0, 0, -4, 0)]),
                track(g_seg3, [kf("rotation", 0.0, 0, 5, 0), kf("rotation", 1.5, 0, -6, 0), kf("rotation", 3.0, 0, 5, 0)]),
                track(g_seg2, [kf("rotation", 0.0, -3, -4, 0), kf("rotation", 1.5, 4, 5, 0), kf("rotation", 3.0, -3, -4, 0)]),
                track(g_seg1, [kf("rotation", 0.0, 3, 6, 0), kf("rotation", 1.5, -4, -6, 0), kf("rotation", 3.0, 3, 6, 0)]),
                track(g_head, [kf("rotation", 0.0, -4, -8, 0), kf("rotation", 1.5, 4, 9, 0), kf("rotation", 3.0, -4, -8, 0)]),
                track(g_jaw_top, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", 1.5, 6, 0, 0), kf("rotation", 3.0, 0, 0, 0)]),
                track(g_jaw_bot, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", 1.5, -6, 0, 0), kf("rotation", 3.0, 0, 0, 0)]),
            ]),
        },

        # 1. Go in, go out of its rock.
        {
            "uuid": make_uuid("anim.go_in_out"), "name": "go_in_out", "loop": "once", "length": 2.8,
            "animators": dict([
                track(g_body, [
                    kf("position", 0.0, 0, 0, 0),
                    kf("position", 0.9, 0, 0.5, 19.5),
                    kf("position", 1.5, 0, 0.5, 19.5),
                    kf("position", 1.9, 0, 0.3, 14.5),
                    kf("position", 2.8, 0, 0, 0),
                ]),
                track(g_seg5, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", 0.7, 0, 14, 0), kf("rotation", 1.6, 0, 14, 0), kf("rotation", 2.8, 0, 0, 0)]),
                track(g_seg4, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", 0.7, 0, -22, 0), kf("rotation", 1.6, 0, -22, 0), kf("rotation", 2.8, 0, 0, 0)]),
                track(g_seg3, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", 0.7, 0, -18, 0), kf("rotation", 1.6, 0, -18, 0), kf("rotation", 2.8, 0, 0, 0)]),
                track(g_seg2, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", 0.7, -10, 24, 0), kf("rotation", 1.6, -10, 24, 0), kf("rotation", 2.8, 0, 0, 0)]),
                track(g_seg1, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", 0.7, -14, 14, 0), kf("rotation", 1.6, -14, 14, 0), kf("rotation", 2.8, 0, 0, 0)]),
                track(g_head, [
                    kf("rotation", 0.0, 0, 0, 0),
                    kf("rotation", 0.7, 16, -10, 0),
                    kf("rotation", 1.75, 12, -26, 0),
                    kf("rotation", 2.05, 12, 22, 0),
                    kf("rotation", 2.8, 0, 0, 0),
                ]),
            ]),
        },

        # 2. Quickly extend itself out to grab a passerby insect in its mouth to eat.
        {
            "uuid": make_uuid("anim.grab_insect"), "name": "grab_insect", "loop": "once", "length": 2.3,
            "animators": dict([
                # Forest beetle scurries past in front of rock, then gets snatched into mouth!
                track(g_bug, [
                    kf("scale", 0.0, 1, 1, 1),
                    kf("scale", 1.35, 1, 1, 1),
                    kf("scale", 1.55, 0, 0, 0),
                    kf("position", 0.0, 14.0, 0, 0.5),
                    kf("position", 0.92, 0.2, 0, -1.5),
                    kf("position", 1.38, 0.2, 0.8, 7.5),
                    kf("position", 1.55, 0.2, 0.8, 9.5),
                    kf("rotation", 0.0, 0, 0, 0),
                    kf("rotation", 0.92, 0, 0, 0),
                    kf("rotation", 1.15, 25, 40, 30),
                    kf("rotation", 1.4, -20, -30, 60),
                ]),
                # Parasite coils back, shoots straight out at blinding speed, clamps bug, drags back chewing
                track(g_body, [
                    kf("position", 0.0, 0, 0, 6.0),
                    kf("position", 0.65, 0, 0.3, 8.5),
                    kf("position", 0.90, 0, -0.4, -4.5),
                    kf("position", 1.38, 0, 0.2, 5.5),
                    kf("position", 2.3, 0, 0, 0),
                ]),
                track(g_seg4, [kf("rotation", 0.0, 0, 18, 0), kf("rotation", 0.65, 0, 26, 0), kf("rotation", 0.90, 0, -22, 0), kf("rotation", 1.5, 0, 0, 0), kf("rotation", 2.3, 0, 0, 0)]),
                track(g_seg3, [kf("rotation", 0.0, 0, -20, 0), kf("rotation", 0.65, 0, -32, 0), kf("rotation", 0.90, 0, -18, 0), kf("rotation", 1.5, 0, 0, 0), kf("rotation", 2.3, 0, 0, 0)]),
                track(g_seg2, [kf("rotation", 0.0, 6, 10, 0), kf("rotation", 0.65, 16, 18, 0), kf("rotation", 0.90, -10, 24, 0), kf("rotation", 1.5, 0, 0, 0), kf("rotation", 2.3, 0, 0, 0)]),
                track(g_seg1, [kf("rotation", 0.0, 6, 0, 0), kf("rotation", 0.65, 14, 0, 0), kf("rotation", 0.90, -14, 14, 0), kf("rotation", 1.5, 0, 0, 0), kf("rotation", 2.3, 0, 0, 0)]),
                track(g_head, [kf("rotation", 0.0, -8, 0, 0), kf("rotation", 0.65, -16, 0, 0), kf("rotation", 0.90, 16, -10, 0), kf("rotation", 1.6, 8, 0, 0), kf("rotation", 2.3, 0, 0, 0)]),
                track(g_jaw_top, [
                    kf("rotation", 0.0, 0, 0, 0), kf("rotation", 0.72, 42, 0, 0), kf("rotation", 0.92, -12, 0, 0),
                    kf("rotation", 1.45, 22, 0, 0), kf("rotation", 1.65, -8, 0, 0), kf("rotation", 1.85, 18, 0, 0), kf("rotation", 2.05, 0, 0, 0),
                ]),
                track(g_jaw_bot, [
                    kf("rotation", 0.0, 0, 0, 0), kf("rotation", 0.72, -42, 0, 0), kf("rotation", 0.92, 12, 0, 0),
                    kf("rotation", 1.45, -22, 0, 0), kf("rotation", 1.65, 8, 0, 0), kf("rotation", 1.85, -18, 0, 0), kf("rotation", 2.05, 0, 0, 0),
                ]),
            ]),
        },

        # 3. Crawl out at night, while humanoid sleeping by.
        {
            "uuid": make_uuid("anim.night_creep"), "name": "night_creep", "loop": "once", "length": 3.0,
            "animators": dict([
                track(g_sleeper, [
                    kf("scale", 0.0, 1, 1, 1),
                    kf("scale", 2.95, 1, 1, 1),
                    kf("scale", 3.0, 0, 0, 0),
                    kf("position", 0.0, 0, 0, 0),
                    kf("position", 1.5, 0, 0.2, 0),  # subtle sleeping breath
                    kf("position", 3.0, 0, 0, 0),
                ]),
                track(g_body, [
                    kf("position", 0.0, 0, 0.4, 15.0),
                    kf("position", 1.6, 0, -0.4, -2.5),
                    kf("position", 2.25, 0, 0.2, -3.5),
                    kf("position", 3.0, 0, 0, 0),
                ]),
                track(g_seg4, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", 0.6, 0, 26, 0), kf("rotation", 1.2, 0, -28, 0), kf("rotation", 1.8, 0, 22, 0), kf("rotation", 3.0, 0, 0, 0)]),
                track(g_seg3, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", 0.6, 0, -30, 0), kf("rotation", 1.2, 0, 30, 0), kf("rotation", 1.8, 0, -24, 0), kf("rotation", 3.0, 0, 0, 0)]),
                track(g_seg2, [kf("rotation", 0.0, -8, 0, 0), kf("rotation", 1.2, -10, -20, 0), kf("rotation", 2.1, 18, 10, 0), kf("rotation", 3.0, 0, 0, 0)]),
                track(g_seg1, [kf("rotation", 0.0, -10, 0, 0), kf("rotation", 1.2, -12, 16, 0), kf("rotation", 2.1, 22, -8, 0), kf("rotation", 3.0, 0, 0, 0)]),
                track(g_head, [kf("rotation", 0.0, 12, 0, 0), kf("rotation", 1.4, 14, -8, 0), kf("rotation", 2.2, -18, 0, 0), kf("rotation", 3.0, 0, 0, 0)]),
                track(g_jaw_top, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", 1.9, 0, 0, 0), kf("rotation", 2.25, 34, 0, 0), kf("rotation", 2.55, 8, 0, 0), kf("rotation", 3.0, 0, 0, 0)]),
                track(g_jaw_bot, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", 1.9, 0, 0, 0), kf("rotation", 2.25, -34, 0, 0), kf("rotation", 2.55, -8, 0, 0), kf("rotation", 3.0, 0, 0, 0)]),
            ]),
        },

        # 4. Hide by going inside the rock when a passerby humanoid is close at day.
        {
            "uuid": make_uuid("anim.hide_day"), "name": "hide_day", "loop": "once", "length": 2.6,
            "animators": dict([
                # Passerby boot walks past in front of rock
                track(g_passerby, [
                    kf("scale", 0.0, 1, 1, 1),
                    kf("scale", 2.2, 1, 1, 1),
                    kf("scale", 2.25, 0, 0, 0),
                    kf("position", 0.0, -18.0, 2.5, -2.0),
                    kf("position", 0.55, -6.0, 0.0, -2.0),
                    kf("position", 1.05, 3.0, 3.0, -2.0),
                    kf("position", 1.55, 11.0, 0.0, -2.0),
                    kf("position", 2.2, 22.0, 2.5, -2.0),
                    kf("rotation", 0.0, 0, 90, 0),
                    kf("rotation", 0.55, 12, 90, 0),
                    kf("rotation", 1.05, -14, 90, 0),
                    kf("rotation", 1.55, 10, 90, 0),
                    kf("rotation", 2.2, 0, 90, 0),
                ]),
                # Parasite spots the shadow/footstep and zips rapidly inside the rock hole!
                track(g_body, [
                    kf("position", 0.0, 0, 0, 0),
                    kf("position", 0.30, 0, 0.4, 2.0),
                    kf("position", 0.65, 0, 0.6, 20.5),
                    kf("position", 1.95, 0, 0.6, 20.5),
                    kf("position", 2.6, 0, 0, 0),
                ]),
                track(g_seg5, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", 0.6, 0, 14, 0), kf("rotation", 1.95, 0, 14, 0), kf("rotation", 2.6, 0, 0, 0)]),
                track(g_seg4, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", 0.6, 0, -22, 0), kf("rotation", 1.95, 0, -22, 0), kf("rotation", 2.6, 0, 0, 0)]),
                track(g_seg3, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", 0.6, 0, -18, 0), kf("rotation", 1.95, 0, -18, 0), kf("rotation", 2.6, 0, 0, 0)]),
                track(g_seg2, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", 0.6, -10, 24, 0), kf("rotation", 1.95, -10, 24, 0), kf("rotation", 2.6, 0, 0, 0)]),
                track(g_seg1, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", 0.6, -14, 14, 0), kf("rotation", 1.95, -14, 14, 0), kf("rotation", 2.6, 0, 0, 0)]),
                track(g_head, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", 0.30, 18, -22, 0), kf("rotation", 0.6, 16, -10, 0), kf("rotation", 2.1, 16, 15, 0), kf("rotation", 2.6, 0, 0, 0)]),
            ]),
        },

        # 5. Humanoid shaking the rock until the monster falls out, and humanoid slashing it.
        {
            "uuid": make_uuid("anim.shake_and_slash"), "name": "shake_and_slash", "loop": "once", "length": 3.2,
            "animators": dict([
                # Rock lifts into the air and shakes violently!
                track(g_rock, [
                    kf("position", 0.0, 0, 0, 0),
                    kf("position", 0.35, 0, 10.0, -3.0),
                    kf("position", 0.52, -3.2, 11.2, -3.0),
                    kf("position", 0.68, 3.2, 9.4, -3.0),
                    kf("position", 0.84, -3.4, 11.4, -3.0),
                    kf("position", 1.00, 3.2, 9.2, -3.0),
                    kf("position", 1.18, -2.0, 10.5, -3.0),
                    kf("position", 1.55, 0, 0, 0),
                    kf("rotation", 0.0, 0, 0, 0),
                    kf("rotation", 0.35, -38, 0, 0),
                    kf("rotation", 0.52, -46, 12, -22),
                    kf("rotation", 0.68, -32, -12, 22),
                    kf("rotation", 0.84, -48, 12, -24),
                    kf("rotation", 1.00, -34, -12, 20),
                    kf("rotation", 1.55, 0, 0, 0),
                ]),
                # Parasite starts inside rock, shakes loose and tumbles stunned onto the ground!
                track(g_body, [
                    kf("position", 0.0, 0, 0.5, 16.0),
                    kf("position", 0.35, 0, 9.5, 10.0),
                    kf("position", 0.55, -2.5, 9.8, 8.5),
                    kf("position", 0.75, 2.5, 7.2, 6.0),
                    kf("position", 0.95, -1.8, 5.5, 2.0),
                    kf("position", 1.25, 0, -0.5, -2.0),
                    kf("position", 2.85, 0, -0.5, -2.0),
                    kf("position", 3.2, 0, 0, 0),
                    kf("rotation", 0.0, 0, 0, 0),
                    kf("rotation", 0.95, 24, 0, 35),
                    kf("rotation", 1.25, 0, 0, 90),   # flopped stunned on its side!
                    kf("rotation", 2.85, 0, 0, 90),
                    kf("rotation", 3.2, 0, 0, 0),
                ]),
                # Sword blade enters, winds up high, slashes cleanly through the midsection!
                track(g_blade, [
                    kf("scale", 0.0, 0, 0, 0),
                    kf("scale", 1.55, 0, 0, 0),
                    kf("scale", 1.60, 1, 1, 1),
                    kf("scale", 2.65, 1, 1, 1),
                    kf("scale", 2.75, 0, 0, 0),
                    kf("position", 1.60, 6.0, 10.0, -3.5),
                    kf("position", 1.85, 4.0, 12.0, -3.5),
                    kf("position", 2.02, -5.0, -8.5, -3.5),
                    kf("position", 2.45, -6.0, -8.5, -3.5),
                    kf("rotation", 1.60, 0, 0, 55),
                    kf("rotation", 1.85, 0, 0, 72),
                    kf("rotation", 2.02, 0, 0, -35),
                    kf("rotation", 2.45, 0, 0, -35),
                ]),
                # Body splits cleanly in half on impact (seg3 separates forward from seg4)!
                track(g_seg3, [
                    kf("position", 0.0, 0, 0, 0),
                    kf("position", 2.00, 0, 0, 0),
                    kf("position", 2.18, 0, 0.4, -3.8),
                    kf("position", 2.85, 0, 0.4, -3.8),
                    kf("position", 3.2, 0, 0, 0),
                    kf("rotation", 0.0, 0, 0, 0),
                    kf("rotation", 2.00, 0, 0, 0),
                    kf("rotation", 2.18, 0, -24, 18),
                    kf("rotation", 2.85, 0, -24, 18),
                    kf("rotation", 3.2, 0, 0, 0),
                ]),
                track(g_seg4, [
                    kf("rotation", 0.0, 0, 0, 0),
                    kf("rotation", 2.00, 0, 0, 0),
                    kf("rotation", 2.18, 0, 22, -16),
                    kf("rotation", 2.85, 0, 22, -16),
                    kf("rotation", 3.2, 0, 0, 0),
                ]),
            ]),
        },

        # 6. Humanoid shaking the rock until the monster falls out, does not slash in time ->
        #    monster curls into a ring and flings itself away like a tumbleweed to escape!
        {
            "uuid": make_uuid("anim.shake_and_tumbleweed"), "name": "shake_and_tumbleweed", "loop": "once", "length": 3.4,
            "animators": dict([
                # Rock lifts & shakes violently, then lowers
                track(g_rock, [
                    kf("position", 0.0, 0, 0, 0),
                    kf("position", 0.32, 0, 10.0, -3.0),
                    kf("position", 0.48, -3.2, 11.2, -3.0),
                    kf("position", 0.64, 3.2, 9.4, -3.0),
                    kf("position", 0.80, -3.4, 11.4, -3.0),
                    kf("position", 0.96, 3.0, 9.4, -3.0),
                    kf("position", 1.38, 0, 0, 0),
                    kf("rotation", 0.0, 0, 0, 0),
                    kf("rotation", 0.32, -38, 0, 0),
                    kf("rotation", 0.48, -46, 12, -22),
                    kf("rotation", 0.64, -32, -12, 22),
                    kf("rotation", 0.80, -48, 12, -24),
                    kf("rotation", 1.38, 0, 0, 0),
                ]),
                # Parasite falls out stunned -> curls into a tight ring -> bounces & cartwheels away like a tumbleweed!
                track(g_body, [
                    kf("position", 0.0, 0, 0.5, 16.0),
                    kf("position", 0.32, 0, 9.5, 10.0),
                    kf("position", 0.64, 2.4, 7.5, 6.0),
                    kf("position", 1.05, 0, 0.0, -1.5),
                    kf("position", 1.45, 0, 0.2, -1.5),     # brief stunned pause — no slash!
                    kf("position", 1.72, 0, 4.5, -2.5),     # coils tightly & springs into the air!
                    kf("position", 2.02, -4.0, 8.2, -8.5),  # 1st tumbleweed bounce!
                    kf("position", 2.28, -8.5, 2.2, -15.0),
                    kf("position", 2.58, -14.0, 7.6, -22.0),# 2nd frantic tumbleweed fling!
                    kf("position", 2.88, -20.5, 2.0, -30.0),
                    kf("position", 3.18, -27.0, 6.2, -38.0),
                    kf("position", 3.35, -31.0, 2.0, -44.0),
                    kf("position", 3.40, 0, 0, 0),
                    kf("rotation", 0.0, 0, 0, 0),
                    kf("rotation", 1.05, 0, 0, 85),
                    kf("rotation", 1.45, 0, 0, 85),
                    kf("rotation", 1.72, -120, 24, 15),
                    kf("rotation", 2.10, -480, 32, -18),
                    kf("rotation", 2.55, -900, 28, 22),
                    kf("rotation", 3.00, -1320, 35, -14),
                    kf("rotation", 3.35, -1680, 35, 10),
                    kf("rotation", 3.40, 0, 0, 0),
                    kf("scale", 0.0, 1, 1, 1),
                    kf("scale", 3.05, 1, 1, 1),
                    kf("scale", 3.35, 0.05, 0.05, 0.05),
                    kf("scale", 3.40, 1, 1, 1),
                ]),
                # Curl all 6 boneless segments into a tight tumbleweed hoop from t=1.55 onward!
                track(g_seg5, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", 1.45, 0, 0, 0), kf("rotation", 1.72, -52, 14, 0), kf("rotation", 3.35, -52, 14, 0), kf("rotation", 3.40, 0, 0, 0)]),
                track(g_seg4, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", 1.45, 0, 0, 0), kf("rotation", 1.72, -56, -22, 0), kf("rotation", 3.35, -56, -22, 0), kf("rotation", 3.40, 0, 0, 0)]),
                track(g_seg3, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", 1.45, 0, 0, 0), kf("rotation", 1.72, -58, -18, 0), kf("rotation", 3.35, -58, -18, 0), kf("rotation", 3.40, 0, 0, 0)]),
                track(g_seg2, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", 1.45, 0, 0, 0), kf("rotation", 1.72, -62, 24, 0), kf("rotation", 3.35, -62, 24, 0), kf("rotation", 3.40, 0, 0, 0)]),
                track(g_seg1, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", 1.45, 0, 0, 0), kf("rotation", 1.72, -64, 14, 0), kf("rotation", 3.35, -64, 14, 0), kf("rotation", 3.40, 0, 0, 0)]),
                track(g_head, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", 1.45, 0, 0, 0), kf("rotation", 1.72, -32, -10, 0), kf("rotation", 3.35, -32, -10, 0), kf("rotation", 3.40, 0, 0, 0)]),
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
                "name": "parasitus_saxorum.png", "id": "0",
                "width": TEX_W, "height": TEX_H,
                "uv_width": TEX_W, "uv_height": TEX_H,
                "source": tex_b64, "uuid": make_uuid("tex.main"),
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
