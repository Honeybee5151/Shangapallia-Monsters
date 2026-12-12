#!/usr/bin/env python3
"""
Generates models/parasitus_saxorum.bbmodel — Page 1 of Shangapallia Monsters:
  Parasitus saxorum ("Rock Parasite", 10-15 cm)

- Thin, boneless, articulated cylindrical body in dark crimson/burgundy
- Glossy jet-black eyes, gaping ringed jaw with 8 sharp ivory rock-chewing teeth
- Small-to-medium hollowed mossy forest stone (big enough for the parasite to curl up
  completely INSIDE its hollow chamber without ever poking out the back!)
- True-scale giant humanoid props (much larger than the rock!), forest beetle, and steel blade:
    * prop_bug       — iridescent forest beetle (grab_insect)
    * prop_sleeper   — full giant humanoid sleeping on forest grass (night_creep)
    * prop_passerby  — towering walking humanoid striding past (hide_day)
    * prop_hand      — giant humanoid arm & fingers gripping/shaking the rock (shake behaviors)
    * prop_blade     — giant humanoid arm & steel blade slashing the monster (shake_and_slash)
- Skeletal animations:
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

    # (0,0,32,32): Dark red fleshy parasite skin (dorsal / sides) with annuli rings
    fill_noisy(0, 0, 32, 32, (98, 19, 24), 10, stripes=True)
    for y in range(0, 32):
        for x in range(11, 21):
            r, g, b, _ = px[x, y]
            px[x, y] = (min(255, r + 16), min(255, g + 5), min(255, b + 6), 255)
    for _ in range(36):
        px[rng.randint(1, 30), rng.randint(1, 30)] = (62, 10, 14, 255)

    # (32,0,32,32): Darker muscular head / collar flesh
    fill_noisy(32, 0, 32, 32, (82, 14, 19), 9, stripes=True)
    for y in range(2, 30):
        for x in range(34, 62):
            if (x + y) % 7 == 0:
                px[x, y] = (114, 26, 31, 255)

    # (64,0,32,32): Pale fleshy underside
    fill_noisy(64, 0, 32, 32, (124, 38, 42), 8, stripes=True)

    # (96,0,16,16): Deep maroon-black inner mouth
    fill_noisy(96, 0, 16, 16, (34, 7, 10), 5)

    # (112,0,16,16): Sharp dirty-ivory teeth
    fill_noisy(112, 0, 16, 16, (232, 222, 196), 8)
    for y in range(12, 16):
        for x in range(112, 128):
            px[x, y] = (178, 155, 130, 255)

    # (96,16,16,16): Glossy jet-black eye with wet specular highlight
    fill_noisy(96, 16, 16, 16, (10, 9, 12), 3)
    for y in range(19, 22):
        for x in range(99, 102):
            px[x, y] = (210, 214, 228, 255)
    px[105, 26] = (85, 88, 100, 255)

    # (112,16,16,16): Dark crimson ridge / segment seam
    fill_noisy(112, 16, 16, 16, (60, 10, 14), 6)

    # (0,32,64,64): Mountain-forest boulder stone with moss flecks
    fill_noisy(0, 32, 64, 64, (108, 111, 106), 14)
    for y in range(32, 96):
        for x in range(0, 64):
            r, g, b, _ = px[x, y]
            if (y % 11 == 0 and rng.random() < 0.65) or (x % 15 == 0 and rng.random() < 0.35):
                px[x, y] = (max(0, r - 28), max(0, g - 28), max(0, b - 26), 255)
    for _ in range(20):
        mx, my = rng.randint(2, 60), rng.randint(34, 54)
        for dy in range(-2, 3):
            for dx in range(-3, 4):
                if dx * dx + dy * dy <= 7 and 0 <= mx + dx < 64 and 32 <= my + dy < 96 and rng.random() < 0.72:
                    px[mx + dx, my + dy] = (62 + rng.randint(-8, 10), 84 + rng.randint(-10, 12), 48 + rng.randint(-6, 8), 255)

    # (64,32,32,32): Stone face with dark circular gnawed bore-hole
    for y in range(32, 64):
        for x in range(64, 96):
            px[x, y] = px[x - 64, y]
            dx = (x - 80) / 7.5
            dy = (y - 50) / 7.5
            dist = math.sqrt(dx * dx + dy * dy)
            if dist < 0.85:
                px[x, y] = (12, 10, 11, 255)
            elif dist < 1.15:
                px[x, y] = (144 + rng.randint(-8, 8), 142 + rng.randint(-8, 8), 134 + rng.randint(-8, 8), 255)

    # (64,64,32,32): Dark hollowed stone interior
    fill_noisy(64, 64, 32, 32, (24, 21, 22), 5)

    # ---- Prop Textures ----
    # (96,32,32,16): Iridescent forest beetle shell
    fill_noisy(96, 32, 32, 16, (34, 82, 64), 10)
    for y in range(34, 46):
        px[112, y] = (14, 34, 26, 255)

    # (96,48,32,16): Brown leather boots & belt
    fill_noisy(96, 48, 32, 16, (88, 56, 34), 8)

    # (96,64,32,16): Humanoid wool trousers (dark slate-brown)
    fill_noisy(96, 64, 32, 16, (66, 72, 82), 7)

    # (96,80,16,16): Steel sword blade
    fill_noisy(96, 80, 16, 16, (206, 214, 224), 8)
    for y in range(80, 96):
        px[103, y] = (240, 246, 255, 255)

    # (112,80,16,16): Iron hilt / guard
    fill_noisy(112, 80, 16, 16, (64, 60, 58), 6)

    # (0,96,32,32): Forest grass ground patch
    fill_noisy(0, 96, 32, 32, (62, 88, 46), 10)

    # (32,96,16,16): Humanoid warm skin (hands, face)
    fill_noisy(32, 96, 16, 16, (214, 168, 134), 6)

    # (48,96,16,16): Humanoid face with open eyes (front of head)
    fill_noisy(48, 96, 16, 16, (214, 168, 134), 5)
    for x in range(48, 64):
        for y in range(96, 100):
            px[x, y] = (64, 44, 28, 255)  # hair fringe
    for ex in (51, 52, 59, 60):
        px[ex, 103] = (34, 28, 26, 255)
        px[ex, 104] = (34, 28, 26, 255)
    for mx in range(54, 58):
        px[mx, 108] = (158, 110, 88, 255)

    # (64,96,16,16): Humanoid sleeping face (closed eyes)
    fill_noisy(64, 96, 16, 16, (214, 168, 134), 5)
    for x in range(64, 80):
        for y in range(96, 100):
            px[x, y] = (64, 44, 28, 255)
    for ex in (67, 68, 69, 75, 76, 77):
        px[ex, 104] = (70, 48, 38, 255)  # closed eyelashes
    for mx in range(70, 74):
        px[mx, 108] = (158, 110, 88, 255)

    # (80,96,16,16): Humanoid brown hair
    fill_noisy(80, 96, 16, 16, (66, 45, 29), 7)

    # (96,96,32,32): Humanoid forest-green/brown traveler tunic
    fill_noisy(96, 96, 32, 32, (82, 102, 74), 8)
    for x in range(96, 128):
        for y in range(118, 122):
            px[x, y] = (84, 52, 32, 255)  # leather belt stripe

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
    PANTS_TEX = uv_box(98, 66, 126, 78)
    BLADE_TEX = uv_box(97, 81, 111, 95)
    HILT_TEX = uv_box(113, 81, 127, 95)
    GRASS_TEX = uv_box(2, 98, 30, 126)
    HUMAN_SKIN = uv_box(33, 97, 47, 111)
    HUMAN_HAIR = uv_box(81, 97, 95, 111)
    TUNIC_TEX = uv_box(98, 98, 126, 126)
    FACE_AWAKE = {
        "north": {"uv": [48, 96, 64, 112], "texture": 0}, "south": {"uv": [81, 97, 95, 111], "texture": 0},
        "east":  {"uv": [81, 97, 95, 111], "texture": 0}, "west":  {"uv": [81, 97, 95, 111], "texture": 0},
        "up":    {"uv": [81, 97, 95, 111], "texture": 0}, "down":  {"uv": [33, 97, 47, 111], "texture": 0},
    }
    FACE_SLEEP = {
        "north": {"uv": [64, 96, 80, 112], "texture": 0}, "south": {"uv": [81, 97, 95, 111], "texture": 0},
        "east":  {"uv": [81, 97, 95, 111], "texture": 0}, "west":  {"uv": [81, 97, 95, 111], "texture": 0},
        "up":    {"uv": [81, 97, 95, 111], "texture": 0}, "down":  {"uv": [33, 97, 47, 111], "texture": 0},
    }

    g_root = add_group("root", [0, 0, 0])

    # ---- Medium Forest Stone Home (deep enough: x in [-7..11], y in [0..12.2], z in [10..26] ----
    # Big enough for a curled-up 15 cm parasite to sit 100% INSIDE with zero poke-through!)
    g_rock = add_group("rock_home", [2.0, 5.5, 17.5])
    rock_children = [
        add_cube("rock_core", [-5.5, 0.0, 10.5], [9.5, 9.8, 24.5], STONE_HOLE),
        add_cube("rock_top", [-3.8, 9.4, 12.0], [8.0, 12.2, 22.8], STONE),
        add_cube("rock_side_l", [-7.2, 0.0, 12.2], [-5.2, 7.6, 22.8], STONE),
        add_cube("rock_side_r", [9.2, 0.0, 12.0], [11.2, 7.4, 22.5], STONE),
        add_cube("rock_back", [-4.0, 0.2, 24.0], [8.2, 8.6, 26.6], STONE),
        add_cube("rock_rim_top", [-0.5, 5.0, 9.9], [4.5, 6.2, 10.8], STONE),
        add_cube("rock_rim_bot", [-0.5, 0.0, 9.9], [4.5, 0.9, 10.8], STONE),
        add_cube("rock_rim_l", [-1.5, 0.8, 9.9], [-0.3, 5.2, 10.8], STONE),
        add_cube("rock_rim_r", [4.3, 0.8, 9.9], [5.5, 5.2, 10.8], STONE),
        add_cube("rock_tunnel", [-0.3, 0.9, 10.3], [4.3, 5.0, 11.8], STONE_INNER),
        add_cube("pebble_1", [-6.0, 0.0, 7.6], [-4.4, 1.1, 9.2], STONE, origin=[-5.2, 0.5, 8.4], rot=[0, 22, 0]),
        add_cube("pebble_2", [6.8, 0.0, 8.2], [8.1, 0.9, 9.4], STONE, origin=[7.4, 0.4, 8.8], rot=[0, -18, 0]),
        add_cube("pebble_3", [-2.4, 0.0, 8.8], [-1.4, 0.7, 9.8], STONE, origin=[-1.9, 0.3, 9.3], rot=[0, 35, 0]),
    ]

    # ---- Flexible Boneless Cylindrical Body (~16 units total length — compact enough to curl fully inside stone!) ----
    # 7 articulated segments (tail -> seg5 -> seg4 -> seg3 -> seg2 -> seg1 -> head), each 2.6 units long!
    def add_cylinder_segment(prefix: str, x: float, y: float, z0: float, z1: float, rad: float, ring_front: bool = True) -> list[str]:
        out = []
        a, b = rad * 0.92, rad * 0.62
        out.append(add_cube(f"{prefix}_h", [x - a, y - b, z0], [x + a, y + b, z1], SKIN_BODY))
        out.append(add_cube(f"{prefix}_v", [x - b, y - a, z0], [x + b, y + a, z1], SKIN_BODY))
        if ring_front:
            ra, rb = rad * 0.98, rad * 0.66
            out.append(add_cube(f"{prefix}_ring_h", [x - ra, y - rb, z0 + 0.12], [x + ra, y + rb, z0 + 0.62], RING))
            out.append(add_cube(f"{prefix}_ring_v", [x - rb, y - ra, z0 + 0.12], [x + rb, y + ra, z0 + 0.62], RING))
        return out

    # Body root centered around the coil middle (z = 4.0)
    g_body = add_group("body", [2.0, 2.3, 4.0])

    # Tail sits INSIDE the stone entrance (z=10.6..12.8)
    g_tail = add_group("tail", [2.0, 2.3, 10.8], [0, -8, 0])
    tail_children = add_cylinder_segment("tail", 2.0, 2.3, 10.5, 12.8, 1.15, ring_front=False)

    g_seg5 = add_group("seg5", [2.0, 2.3, 10.6], [0, -14, 0])
    seg5_children = add_cylinder_segment("seg5", 2.0, 2.3, 7.8, 10.8, 1.50)

    g_seg4 = add_group("seg4", [2.0, 2.3, 8.0], [0, 22, 0])
    seg4_children = add_cylinder_segment("seg4", 2.0, 2.3, 5.2, 8.2, 1.62)

    g_seg3 = add_group("seg3", [2.0, 2.3, 5.4], [0, 18, 0])
    seg3_children = add_cylinder_segment("seg3", 2.0, 2.3, 2.6, 5.6, 1.68)

    g_seg2 = add_group("seg2", [2.0, 2.3, 2.8], [9, -24, 0])
    seg2_children = add_cylinder_segment("seg2", 2.0, 2.3, 0.0, 3.0, 1.72)

    g_seg1 = add_group("seg1", [2.0, 2.3, 0.2], [12, -14, 0])
    seg1_children = add_cylinder_segment("seg1", 2.0, 2.3, -2.6, 0.4, 1.76)

    g_head = add_group("head", [2.0, 2.3, -2.4], [-14, 10, 0])
    head_children = [
        add_cube("head_h", [0.3, 1.0, -6.0], [3.7, 3.6, -2.2], HEAD_SKIN),
        add_cube("head_v", [0.7, 0.6, -6.0], [3.3, 4.0, -2.2], HEAD_SKIN),
        add_cube("head_collar_h", [0.15, 0.95, -6.25], [3.85, 3.65, -5.5], RING),
        add_cube("head_collar_v", [0.65, 0.55, -6.25], [3.35, 4.05, -5.5], RING),
        add_cube("maw_inner", [0.95, 1.25, -6.1], [3.05, 3.35, -4.9], MAW),
        add_cube("eye_l", [0.05, 2.60, -5.15], [0.65, 3.35, -4.30], EYE),
        add_cube("eye_r", [3.35, 2.60, -5.15], [3.95, 3.35, -4.30], EYE),
        add_cube("brow_l", [0.10, 3.25, -5.3], [0.70, 3.60, -4.15], RING),
        add_cube("brow_r", [3.30, 3.25, -5.3], [3.90, 3.60, -4.15], RING),
    ]

    g_jaw_top = add_group("jaw_top", [2.0, 3.1, -5.7])
    jaw_top_children = [
        add_cube("tooth_ul1", [1.05, 2.55, -6.95], [1.50, 3.35, -6.05], TOOTH, origin=[1.25, 3.2, -6.2], rot=[18, 0, -10]),
        add_cube("tooth_ur1", [2.50, 2.55, -6.95], [2.95, 3.35, -6.05], TOOTH, origin=[2.75, 3.2, -6.2], rot=[18, 0, 10]),
        add_cube("tooth_ul2", [0.60, 2.25, -6.70], [1.00, 2.90, -5.95], TOOTH, origin=[0.8, 2.75, -6.1], rot=[12, 16, -24]),
        add_cube("tooth_ur2", [3.00, 2.25, -6.70], [3.40, 2.90, -5.95], TOOTH, origin=[3.2, 2.75, -6.1], rot=[12, -16, 24]),
    ]

    g_jaw_bot = add_group("jaw_bot", [2.0, 1.4, -5.7])
    jaw_bot_children = [
        add_cube("tooth_bl1", [1.10, 1.20, -6.90], [1.55, 1.95, -6.05], TOOTH, origin=[1.3, 1.35, -6.2], rot=[-18, 0, 10]),
        add_cube("tooth_br1", [2.45, 1.20, -6.90], [2.90, 1.95, -6.05], TOOTH, origin=[2.7, 1.35, -6.2], rot=[-18, 0, -10]),
        add_cube("tooth_bl2", [0.65, 1.65, -6.65], [1.05, 2.20, -5.95], TOOTH, origin=[0.8, 1.85, -6.1], rot=[-12, 16, 22]),
        add_cube("tooth_br2", [2.95, 1.65, -6.65], [3.35, 2.20, -5.95], TOOTH, origin=[3.2, 1.85, -6.1], rot=[-12, -16, -22]),
    ]

    # ---- Hidden True-Scale Scene Props (scale 0 by default; visible ONLY in matching animations!) ----
    # Scale reference: rock is ~12 units tall (~25-30 cm). A real humanoid (~175 cm) is ~6x taller = ~72 units tall!
    # We sculpt full recognizable Minecraft-style humanoids at ~58-64 units tall so they truly TOWER over the tiny rock!

    # 1. Passerby forest beetle (tiny ~3 units long, smaller than the 15 cm parasite!)
    g_bug = add_group("prop_bug", [2.0, 1.0, -9.0])
    bug_children = [
        add_cube("bug_body", [0.7, 0.4, -10.1], [3.3, 1.8, -7.9], BUG_SHELL),
        add_cube("bug_head", [-0.1, 0.5, -9.5], [0.8, 1.5, -8.5], BUG_SHELL),
        add_cube("bug_leg1", [1.0, 0.0, -10.6], [1.4, 0.7, -7.4], EYE),
        add_cube("bug_leg2", [2.2, 0.0, -10.6], [2.6, 0.7, -7.4], EYE),
        add_cube("bug_ant1", [-0.8, 1.2, -9.4], [0.0, 1.45, -9.15], EYE),
        add_cube("bug_ant2", [-0.8, 1.2, -8.85], [0.0, 1.45, -8.6], EYE),
    ]

    # 2. Full GIANT Sleeping Humanoid lying on the forest grass (for night_creep)
    # Stretched horizontally along X (from x = -28 head to x = +32 feet = 60 units tall!), way bigger than the 12-unit rock!
    g_sleeper = add_group("prop_sleeper", [2.0, 4.0, -19.0])
    sleeper_children = [
        add_cube("slp_grass", [-34.0, -0.6, -30.0], [38.0, 0.2, -8.0], GRASS_TEX),
        # Head with sleeping face & hair (at left, x = -28..-14)
        add_cube("slp_head", [-28.0, 1.2, -25.0], [-14.0, 15.2, -11.0], FACE_SLEEP, origin=[-21.0, 8.2, -18.0], rot=[0, 0, -82]),
        add_cube("slp_hair", [-28.5, 1.0, -25.4], [-22.0, 15.6, -10.6], HUMAN_HAIR),
        # Broad traveler torso in green tunic (x = -14..+8)
        add_cube("slp_torso", [-14.0, 0.5, -24.5], [8.0, 13.5, -11.5], TUNIC_TEX),
        # Resting upper arm draped over side
        add_cube("slp_arm_top", [-12.0, 11.5, -21.0], [5.0, 16.5, -15.0], TUNIC_TEX, origin=[-10.0, 13.5, -18.0], rot=[0, -10, -8]),
        add_cube("slp_hand_top", [4.8, 10.2, -20.5], [9.5, 14.8, -15.5], HUMAN_SKIN),
        # Lower arm tucked under head like a pillow
        add_cube("slp_arm_bot", [-24.0, 0.2, -13.0], [-10.0, 4.8, -8.5], TUNIC_TEX),
        # Two long legs in dark trousers (x = +8..+26)
        add_cube("slp_leg_a", [8.0, 0.5, -24.2], [26.0, 7.0, -18.2], PANTS_TEX),
        add_cube("slp_leg_b", [8.0, 0.8, -17.6], [25.5, 7.3, -11.6], PANTS_TEX, origin=[8.0, 4.0, -14.6], rot=[0, -8, 0]),
        # Big leather boots (x = +25..+33)
        add_cube("slp_boot_a", [25.5, 0.2, -24.6], [32.5, 7.6, -17.8], BOOT_TEX),
        add_cube("slp_boot_b", [25.0, 0.5, -18.0], [32.0, 7.9, -11.2], BOOT_TEX),
    ]

    # 3. Towering Walking Humanoid striding past in daylight (for hide_day)
    # Full upright Minecraft humanoid (~62 units tall — over 5x taller than the rock!) with articulated walking legs & arms!
    g_passer = add_group("prop_passerby", [0.0, 0.0, -16.0])
    g_pass_leg_l = add_group("prop_pass_leg_l", [-3.8, 24.0, -16.0])
    g_pass_leg_r = add_group("prop_pass_leg_r", [3.8, 24.0, -16.0])
    g_pass_arm_l = add_group("prop_pass_arm_l", [-10.5, 44.0, -16.0])
    g_pass_arm_r = add_group("prop_pass_arm_r", [10.5, 44.0, -16.0])

    passer_torso_children = [
        add_cube("pw_torso", [-7.5, 24.0, -20.5], [7.5, 46.0, -11.5], TUNIC_TEX),
        add_cube("pw_head", [-7.0, 46.0, -23.0], [7.0, 60.0, -9.0], FACE_AWAKE),
        add_cube("pw_hair", [-7.4, 56.0, -23.4], [7.4, 60.8, -8.6], HUMAN_HAIR),
    ]
    pass_leg_l_children = [
        add_cube("pw_leg_l", [-7.2, 6.0, -19.8], [-0.4, 24.0, -12.2], PANTS_TEX),
        add_cube("pw_boot_l", [-7.5, 0.0, -21.8], [-0.1, 6.4, -11.8], BOOT_TEX),
    ]
    pass_leg_r_children = [
        add_cube("pw_leg_r", [0.4, 6.0, -19.8], [7.2, 24.0, -12.2], PANTS_TEX),
        add_cube("pw_boot_r", [0.1, 0.0, -21.8], [7.5, 6.4, -11.8], BOOT_TEX),
    ]
    pass_arm_l_children = [
        add_cube("pw_arm_l", [-13.5, 28.0, -19.2], [-7.5, 45.5, -12.8], TUNIC_TEX),
        add_cube("pw_hand_l", [-13.2, 23.0, -18.8], [-7.8, 28.2, -13.2], HUMAN_SKIN),
    ]
    pass_arm_r_children = [
        add_cube("pw_arm_r", [7.5, 28.0, -19.2], [13.5, 45.5, -12.8], TUNIC_TEX),
        add_cube("pw_hand_r", [7.8, 23.0, -18.8], [13.2, 28.2, -13.2], HUMAN_SKIN),
    ]

    # 4. Giant Humanoid Hand + Forearm gripping the small rock to shake it! (parented to g_rock? No — own bone synced with rock!)
    g_hand = add_group("prop_hand", [2.0, 12.0, 18.0])
    hand_children = [
        # Huge forearm descending from upper-right (clearly a giant humanoid hand gripping a small fist-sized stone!)
        add_cube("gh_sleeve", [14.0, 16.0, 12.0], [34.0, 26.0, 23.0], TUNIC_TEX, origin=[14.0, 20.0, 17.5], rot=[0, 0, 26]),
        add_cube("gh_wrist", [9.5, 11.5, 13.0], [16.5, 19.5, 22.0], HUMAN_SKIN, origin=[12.0, 15.5, 17.5], rot=[0, 0, 18]),
        add_cube("gh_palm", [-4.5, 11.2, 12.5], [10.5, 16.0, 23.0], HUMAN_SKIN),
        # Curled fingers gripping both sides of the stone
        add_cube("gh_fing_l1", [-8.2, 4.5, 13.0], [-4.2, 13.0, 16.2], HUMAN_SKIN),
        add_cube("gh_fing_l2", [-8.2, 4.5, 16.8], [-4.2, 13.0, 20.0], HUMAN_SKIN),
        add_cube("gh_fing_l3", [-8.2, 5.0, 20.5], [-4.2, 13.0, 23.2], HUMAN_SKIN),
        add_cube("gh_thumb", [9.5, 4.8, 12.8], [13.5, 13.0, 17.2], HUMAN_SKIN),
    ]

    # 5. Giant Humanoid Sword-Arm slashing down (for shake_and_slash)
    g_blade = add_group("prop_blade", [18.0, 16.0, 2.0])
    blade_children = [
        # Giant hand + sleeve holding a full steel sword!
        add_cube("sw_sleeve", [23.0, 12.0, -1.5], [40.0, 20.0, 5.5], TUNIC_TEX),
        add_cube("sw_hand", [17.0, 12.5, -1.0], [23.5, 19.0, 5.0], HUMAN_SKIN),
        add_cube("sw_hilt", [15.0, 14.4, 0.8], [24.0, 17.0, 3.2], BOOT_TEX),
        add_cube("sw_guard", [13.6, 11.2, 0.2], [15.4, 20.2, 3.8], HILT_TEX),
        add_cube("sw_blade", [-12.0, 14.0, 1.3], [13.8, 17.4, 2.7], BLADE_TEX),
        add_cube("sw_tip", [-16.5, 14.6, 1.4], [-11.8, 16.8, 2.6], BLADE_TEX),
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
                {
                    "uuid": g_passer["uuid"],
                    "isOpen": True,
                    "children": passer_torso_children + [
                        {"uuid": g_pass_leg_l["uuid"], "isOpen": True, "children": pass_leg_l_children},
                        {"uuid": g_pass_leg_r["uuid"], "isOpen": True, "children": pass_leg_r_children},
                        {"uuid": g_pass_arm_l["uuid"], "isOpen": True, "children": pass_arm_l_children},
                        {"uuid": g_pass_arm_r["uuid"], "isOpen": True, "children": pass_arm_r_children},
                    ],
                },
                {"uuid": g_hand["uuid"], "isOpen": True, "children": hand_children},
                {"uuid": g_blade["uuid"], "isOpen": True, "children": blade_children},
            ],
        }
    ]

    def kf(ch: str, t: float, x: float, y: float, z: float) -> dict:
        return {"channel": ch, "time": t, "data_points": [{"x": x, "y": y, "z": z}]}

    def track(grp: dict, frames: list[dict]) -> tuple[str, dict]:
        return grp["uuid"], {"name": grp["name"], "type": "bone", "keyframes": frames}

    # Helper: curled-up-inside-the-rock pose!
    # Moving g_body by (x=+1.5, y=+1.8, z=+11.0) places tail/seg5 at z≈21.5 inside the stone,
    # and curling seg5..head horizontally around Y (+58 deg per joint) coils the entire flexible body
    # neatly into a circle centered at (x≈2, y≈4, z≈17) — 100% INSIDE the rock bounds (x:-5.5..9.5, y:0..9.8, z:10.5..24.5)!
    def curled_in_rock_tracks(t_enter_start: float, t_in: float, t_stay_until: float, t_out: float, t_end: float) -> list[tuple[str, dict]]:
        return [
            track(g_body, [
                kf("position", 0.0, 0, 0, 0),
                kf("position", t_enter_start, 0, 0, 0),
                kf("position", t_in, 1.5, 1.5, 7.8),
                kf("position", t_stay_until, 1.5, 1.5, 7.8),
                kf("position", t_out, 0, 0, 0),
                kf("position", t_end, 0, 0, 0),
                # Subtle scale squeeze inside hollow so even widest ring never clips rock surface
                kf("scale", 0.0, 1, 1, 1),
                kf("scale", t_enter_start, 1, 1, 1),
                kf("scale", t_in, 0.85, 0.85, 0.85),
                kf("scale", t_stay_until, 0.85, 0.85, 0.85),
                kf("scale", t_out, 1, 1, 1),
            ]),
            track(g_tail, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", t_in, 0, 48, 0), kf("rotation", t_stay_until, 0, 48, 0), kf("rotation", t_out, 0, 0, 0)]),
            track(g_seg5, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", t_in, 0, 76, 0), kf("rotation", t_stay_until, 0, 76, 0), kf("rotation", t_out, 0, 0, 0)]),
            track(g_seg4, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", t_in, 0, 44, 0), kf("rotation", t_stay_until, 0, 44, 0), kf("rotation", t_out, 0, 0, 0)]),
            track(g_seg3, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", t_in, 0, 48, 0), kf("rotation", t_stay_until, 0, 48, 0), kf("rotation", t_out, 0, 0, 0)]),
            track(g_seg2, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", t_in, -9, 88, 0), kf("rotation", t_stay_until, -9, 88, 0), kf("rotation", t_out, 0, 0, 0)]),
            track(g_seg1, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", t_in, -12, 76, 0), kf("rotation", t_stay_until, -12, 76, 0), kf("rotation", t_out, 0, 0, 0)]),
            track(g_head, [
                kf("rotation", 0.0, 0, 0, 0),
                kf("rotation", t_in, 14, 48, 0),
                kf("rotation", t_stay_until, 14, 48, 0),
                kf("rotation", t_out, 0, 0, 0),
            ]),
        ]

    animations = [
        # 0. Idle: calm breathing & subtle boneless sway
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

        # 1. Go in, go out of its rock (curls completely inside the hollow chamber — 0% sticking out!)
        {
            "uuid": make_uuid("anim.go_in_out"), "name": "go_in_out", "loop": "once", "length": 3.0,
            "animators": dict(curled_in_rock_tracks(0.15, 0.95, 1.75, 2.75, 3.0)),
        },

        # 2. Quickly extend itself out to grab a passerby insect in its mouth to eat.
        {
            "uuid": make_uuid("anim.grab_insect"), "name": "grab_insect", "loop": "once", "length": 2.4,
            "animators": dict([
                track(g_bug, [
                    kf("scale", 0.0, 1, 1, 1),
                    kf("scale", 1.32, 1, 1, 1),
                    kf("scale", 1.48, 0, 0, 0),
                    kf("position", 0.0, 13.0, 0, 0.5),
                    kf("position", 0.92, 0.0, 0, -0.8),
                    kf("position", 1.32, 0.0, 0.5, 5.2),
                    kf("position", 1.48, 0.0, 0.5, 6.5),
                    kf("rotation", 0.0, 0, 0, 0),
                    kf("rotation", 0.92, 0, 0, 0),
                    kf("rotation", 1.15, 25, 40, 30),
                    kf("rotation", 1.4, -20, -30, 60),
                ]),
                # Coils back near hole -> whips straight out to grab beetle -> retracts chewing!
                track(g_body, [
                    kf("position", 0.0, 0, 0, 4.0),
                    kf("position", 0.65, 0, 0.2, 6.0),
                    kf("position", 0.90, 0, -0.3, -3.5),
                    kf("position", 1.35, 0, 0.1, 3.8),
                    kf("position", 2.4, 0, 0, 0),
                ]),
                track(g_seg4, [kf("rotation", 0.0, 0, 16, 0), kf("rotation", 0.65, 0, 24, 0), kf("rotation", 0.90, 0, -22, 0), kf("rotation", 1.5, 0, 0, 0), kf("rotation", 2.4, 0, 0, 0)]),
                track(g_seg3, [kf("rotation", 0.0, 0, -18, 0), kf("rotation", 0.65, 0, -28, 0), kf("rotation", 0.90, 0, -18, 0), kf("rotation", 1.5, 0, 0, 0), kf("rotation", 2.4, 0, 0, 0)]),
                track(g_seg2, [kf("rotation", 0.0, 4, 10, 0), kf("rotation", 0.65, 14, 18, 0), kf("rotation", 0.90, -9, 24, 0), kf("rotation", 1.5, 0, 0, 0), kf("rotation", 2.4, 0, 0, 0)]),
                track(g_seg1, [kf("rotation", 0.0, 4, 0, 0), kf("rotation", 0.65, 12, 0, 0), kf("rotation", 0.90, -12, 14, 0), kf("rotation", 1.5, 0, 0, 0), kf("rotation", 2.4, 0, 0, 0)]),
                track(g_head, [kf("rotation", 0.0, -6, 0, 0), kf("rotation", 0.65, -14, 0, 0), kf("rotation", 0.90, 14, -10, 0), kf("rotation", 1.6, 6, 0, 0), kf("rotation", 2.4, 0, 0, 0)]),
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

        # 3. Crawl out at night, while huge humanoid is sleeping nearby on the grass!
        {
            "uuid": make_uuid("anim.night_creep"), "name": "night_creep", "loop": "once", "length": 3.4,
            "animators": dict([
                track(g_sleeper, [
                    kf("scale", 0.0, 1, 1, 1),
                    kf("scale", 3.35, 1, 1, 1),
                    kf("scale", 3.4, 0, 0, 0),
                    kf("position", 0.0, 0, 0, 0),
                    kf("position", 1.7, 0, 0.35, 0),
                    kf("position", 3.4, 0, 0, 0),
                ]),
                # Starts curled inside rock -> uncoils and creeps across grass right up to the giant sleeping humanoid!
                track(g_body, [
                    kf("position", 0.0, 1.5, 1.5, 7.8),
                    kf("position", 0.65, 0.0, 0.0, 2.0),
                    kf("position", 2.0, 0.0, -0.3, -5.5),
                    kf("position", 2.6, 0.0, 0.2, -6.2),
                    kf("position", 3.4, 0.0, 0.0, 0.0),
                    kf("scale", 0.0, 0.85, 0.85, 0.85),
                    kf("scale", 0.65, 1, 1, 1),
                    kf("scale", 3.4, 1, 1, 1),
                ]),
                track(g_seg5, [kf("rotation", 0.0, 0, 72, 0), kf("rotation", 0.65, 0, 0, 0), kf("rotation", 3.4, 0, 0, 0)]),
                track(g_seg4, [kf("rotation", 0.0, 0, 44, 0), kf("rotation", 0.65, 0, 22, 0), kf("rotation", 1.35, 0, -26, 0), kf("rotation", 2.05, 0, 20, 0), kf("rotation", 3.4, 0, 0, 0)]),
                track(g_seg3, [kf("rotation", 0.0, 0, 48, 0), kf("rotation", 0.65, 0, -24, 0), kf("rotation", 1.35, 0, 28, 0), kf("rotation", 2.05, 0, -22, 0), kf("rotation", 3.4, 0, 0, 0)]),
                track(g_seg2, [kf("rotation", 0.0, -9, 84, 0), kf("rotation", 0.65, -8, 0, 0), kf("rotation", 1.45, -10, -18, 0), kf("rotation", 2.35, 22, 10, 0), kf("rotation", 3.4, 0, 0, 0)]),
                track(g_seg1, [kf("rotation", 0.0, -12, 72, 0), kf("rotation", 0.65, -10, 0, 0), kf("rotation", 1.45, -12, 16, 0), kf("rotation", 2.35, 24, -8, 0), kf("rotation", 3.4, 0, 0, 0)]),
                track(g_head, [kf("rotation", 0.0, 14, 48, 0), kf("rotation", 0.65, 10, 0, 0), kf("rotation", 1.55, 14, -8, 0), kf("rotation", 2.45, -20, 0, 0), kf("rotation", 3.4, 0, 0, 0)]),
                track(g_jaw_top, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", 2.1, 0, 0, 0), kf("rotation", 2.55, 36, 0, 0), kf("rotation", 2.9, 6, 0, 0), kf("rotation", 3.4, 0, 0, 0)]),
                track(g_jaw_bot, [kf("rotation", 0.0, 0, 0, 0), kf("rotation", 2.1, 0, 0, 0), kf("rotation", 2.55, -36, 0, 0), kf("rotation", 2.9, -6, 0, 0), kf("rotation", 3.4, 0, 0, 0)]),
            ]),
        },

        # 4. Hide by curling completely inside the rock when a huge passerby humanoid walks close at day!
        {
            "uuid": make_uuid("anim.hide_day"), "name": "hide_day", "loop": "once", "length": 3.0,
            "animators": dict([
                track(g_passer, [
                    kf("scale", 0.0, 1, 1, 1),
                    kf("scale", 2.55, 1, 1, 1),
                    kf("scale", 2.6, 0, 0, 0),
                    kf("position", 0.0, -44.0, 0, -2.0),
                    kf("position", 2.55, 48.0, 0, -2.0),
                    kf("rotation", 0.0, 0, 90, 0),
                    kf("rotation", 2.55, 0, 90, 0),
                ]),
                track(g_pass_leg_l, [
                    kf("rotation", 0.0, -28, 0, 0), kf("rotation", 0.45, 28, 0, 0), kf("rotation", 0.90, -28, 0, 0),
                    kf("rotation", 1.35, 28, 0, 0), kf("rotation", 1.80, -28, 0, 0), kf("rotation", 2.25, 28, 0, 0), kf("rotation", 2.55, 0, 0, 0),
                ]),
                track(g_pass_leg_r, [
                    kf("rotation", 0.0, 28, 0, 0), kf("rotation", 0.45, -28, 0, 0), kf("rotation", 0.90, 28, 0, 0),
                    kf("rotation", 1.35, -28, 0, 0), kf("rotation", 1.80, 28, 0, 0), kf("rotation", 2.25, -28, 0, 0), kf("rotation", 2.55, 0, 0, 0),
                ]),
                track(g_pass_arm_l, [
                    kf("rotation", 0.0, 22, 0, 0), kf("rotation", 0.45, -22, 0, 0), kf("rotation", 0.90, 22, 0, 0),
                    kf("rotation", 1.35, -22, 0, 0), kf("rotation", 1.80, 22, 0, 0), kf("rotation", 2.25, -22, 0, 0), kf("rotation", 2.55, 0, 0, 0),
                ]),
                track(g_pass_arm_r, [
                    kf("rotation", 0.0, -22, 0, 0), kf("rotation", 0.45, 22, 0, 0), kf("rotation", 0.90, -22, 0, 0),
                    kf("rotation", 1.35, 22, 0, 0), kf("rotation", 1.80, -22, 0, 0), kf("rotation", 2.25, 22, 0, 0), kf("rotation", 2.55, 0, 0, 0),
                ]),
            ] + curled_in_rock_tracks(0.18, 0.55, 2.25, 2.85, 3.0)),
        },

        # 5. Giant humanoid hand lifts & shakes the small rock until the parasite falls out, then slashes it in half!
        {
            "uuid": make_uuid("anim.shake_and_slash"), "name": "shake_and_slash", "loop": "once", "length": 3.4,
            "animators": dict([
                # Giant hand descends, grips the small rock, lifts & shakes it, then sets it back down!
                track(g_hand, [
                    kf("scale", 0.0, 1, 1, 1),
                    kf("scale", 1.75, 1, 1, 1),
                    kf("scale", 1.82, 0, 0, 0),
                    kf("position", 0.0, 14.0, 24.0, 0),
                    kf("position", 0.25, 0.0, 0.0, 0),
                    kf("position", 0.50, 0.0, 12.0, -3.0),
                    kf("position", 0.68, -3.6, 13.5, -3.0),
                    kf("position", 0.84, 3.6, 11.0, -3.0),
                    kf("position", 1.00, -3.8, 13.8, -3.0),
                    kf("position", 1.16, 3.4, 11.2, -3.0),
                    kf("position", 1.48, 0.0, 0.0, 0),
                    kf("position", 1.75, 14.0, 22.0, 0),
                    kf("rotation", 0.0, 0, 0, 0),
                    kf("rotation", 0.25, 0, 0, 0),
                    kf("rotation", 0.50, -36, 0, 0),
                    kf("rotation", 0.68, -46, 12, -20),
                    kf("rotation", 0.84, -30, -12, 20),
                    kf("rotation", 1.00, -48, 12, -22),
                    kf("rotation", 1.16, -32, -12, 18),
                    kf("rotation", 1.48, 0, 0, 0),
                ]),
                track(g_rock, [
                    kf("position", 0.0, 0, 0, 0),
                    kf("position", 0.25, 0, 0, 0),
                    kf("position", 0.50, 0.0, 12.0, -3.0),
                    kf("position", 0.68, -3.6, 13.5, -3.0),
                    kf("position", 0.84, 3.6, 11.0, -3.0),
                    kf("position", 1.00, -3.8, 13.8, -3.0),
                    kf("position", 1.16, 3.4, 11.2, -3.0),
                    kf("position", 1.48, 0.0, 0.0, 0),
                    kf("rotation", 0.0, 0, 0, 0),
                    kf("rotation", 0.25, 0, 0, 0),
                    kf("rotation", 0.50, -36, 0, 0),
                    kf("rotation", 0.68, -46, 12, -20),
                    kf("rotation", 0.84, -30, -12, 20),
                    kf("rotation", 1.00, -48, 12, -22),
                    kf("rotation", 1.16, -32, -12, 18),
                    kf("rotation", 1.48, 0, 0, 0),
                ]),
                # Parasite starts curled inside the rock, gets shaken loose, tumbles out stunned onto the ground!
                track(g_body, [
                    kf("position", 0.0, 1.5, 1.5, 7.8),
                    kf("position", 0.25, 1.5, 1.5, 7.8),
                    kf("position", 0.50, 1.0, 11.5, 6.5),
                    kf("position", 0.72, -2.5, 11.8, 4.5),
                    kf("position", 0.96, 2.2, 8.2, 1.5),
                    kf("position", 1.28, 0.0, -0.4, -2.5),
                    kf("position", 3.05, 0.0, -0.4, -2.5),
                    kf("position", 3.4, 0, 0, 0),
                    kf("rotation", 0.0, 0, 0, 0),
                    kf("rotation", 0.96, 24, 0, 35),
                    kf("rotation", 1.28, 0, 0, 90),
                    kf("rotation", 3.05, 0, 0, 90),
                    kf("rotation", 3.4, 0, 0, 0),
                    kf("scale", 0.0, 0.85, 0.85, 0.85),
                    kf("scale", 0.90, 0.85, 0.85, 0.85),
                    kf("scale", 1.28, 1, 1, 1),
                ]),
                track(g_seg5, [kf("rotation", 0.0, 0, 72, 0), kf("rotation", 0.90, 0, 60, 0), kf("rotation", 1.28, 0, 0, 0), kf("rotation", 3.4, 0, 0, 0)]),
                track(g_seg4, [
                    kf("rotation", 0.0, 0, 44, 0), kf("rotation", 0.90, 0, 35, 0), kf("rotation", 1.28, 0, 0, 0),
                    kf("rotation", 2.15, 0, 0, 0), kf("rotation", 2.32, 0, 24, -18), kf("rotation", 3.05, 0, 24, -18), kf("rotation", 3.4, 0, 0, 0),
                ]),
                track(g_seg3, [
                    kf("position", 0.0, 0, 0, 0), kf("position", 2.15, 0, 0, 0), kf("position", 2.32, 0, 0.4, -4.2), kf("position", 3.05, 0, 0.4, -4.2), kf("position", 3.4, 0, 0, 0),
                    kf("rotation", 0.0, 0, 48, 0), kf("rotation", 0.90, 0, 35, 0), kf("rotation", 1.28, 0, 0, 0),
                    kf("rotation", 2.15, 0, 0, 0), kf("rotation", 2.32, 0, -26, 20), kf("rotation", 3.05, 0, -26, 20), kf("rotation", 3.4, 0, 0, 0),
                ]),
                track(g_seg2, [kf("rotation", 0.0, -9, 84, 0), kf("rotation", 0.90, -4, 55, 0), kf("rotation", 1.28, 0, 0, 0), kf("rotation", 3.4, 0, 0, 0)]),
                track(g_seg1, [kf("rotation", 0.0, -12, 72, 0), kf("rotation", 0.90, -6, 45, 0), kf("rotation", 1.28, 0, 0, 0), kf("rotation", 3.4, 0, 0, 0)]),
                track(g_head, [kf("rotation", 0.0, 14, 48, 0), kf("rotation", 0.90, 8, 30, 0), kf("rotation", 1.28, 0, 0, 0), kf("rotation", 3.4, 0, 0, 0)]),
                # Giant sword arm swings cleanly down through the stunned parasite!
                track(g_blade, [
                    kf("scale", 0.0, 0, 0, 0),
                    kf("scale", 1.72, 0, 0, 0),
                    kf("scale", 1.78, 1, 1, 1),
                    kf("scale", 2.85, 1, 1, 1),
                    kf("scale", 2.95, 0, 0, 0),
                    kf("position", 1.78, 10.0, 14.0, 0.5),
                    kf("position", 2.00, 6.0, 18.0, 0.5),
                    kf("position", 2.18, -4.0, -12.5, 0.5),
                    kf("position", 2.68, -5.0, -12.5, 0.5),
                    kf("rotation", 1.78, 0, 0, 52),
                    kf("rotation", 2.00, 0, 0, 74),
                    kf("rotation", 2.18, 0, 0, -28),
                    kf("rotation", 2.68, 0, 0, -28),
                ]),
            ]),
        },

        # 6. Giant humanoid hand shakes the rock until the parasite falls out -> no slash in time ->
        #    curls tightly into a boneless ring and flings itself away like a tumbleweed!
        {
            "uuid": make_uuid("anim.shake_and_tumbleweed"), "name": "shake_and_tumbleweed", "loop": "once", "length": 3.6,
            "animators": dict([
                track(g_hand, [
                    kf("scale", 0.0, 1, 1, 1),
                    kf("scale", 1.65, 1, 1, 1),
                    kf("scale", 1.72, 0, 0, 0),
                    kf("position", 0.0, 14.0, 24.0, 0),
                    kf("position", 0.22, 0.0, 0.0, 0),
                    kf("position", 0.45, 0.0, 12.0, -3.0),
                    kf("position", 0.62, -3.6, 13.5, -3.0),
                    kf("position", 0.78, 3.6, 11.0, -3.0),
                    kf("position", 0.94, -3.8, 13.8, -3.0),
                    kf("position", 1.10, 3.4, 11.2, -3.0),
                    kf("position", 1.40, 0.0, 0.0, 0),
                    kf("position", 1.65, 14.0, 22.0, 0),
                    kf("rotation", 0.0, 0, 0, 0),
                    kf("rotation", 0.22, 0, 0, 0),
                    kf("rotation", 0.45, -36, 0, 0),
                    kf("rotation", 0.62, -46, 12, -20),
                    kf("rotation", 0.78, -30, -12, 20),
                    kf("rotation", 0.94, -48, 12, -22),
                    kf("rotation", 1.10, -32, -12, 18),
                    kf("rotation", 1.40, 0, 0, 0),
                ]),
                track(g_rock, [
                    kf("position", 0.0, 0, 0, 0),
                    kf("position", 0.22, 0, 0, 0),
                    kf("position", 0.45, 0.0, 12.0, -3.0),
                    kf("position", 0.62, -3.6, 13.5, -3.0),
                    kf("position", 0.78, 3.6, 11.0, -3.0),
                    kf("position", 0.94, -3.8, 13.8, -3.0),
                    kf("position", 1.10, 3.4, 11.2, -3.0),
                    kf("position", 1.40, 0.0, 0.0, 0),
                    kf("rotation", 0.0, 0, 0, 0),
                    kf("rotation", 0.22, 0, 0, 0),
                    kf("rotation", 0.45, -36, 0, 0),
                    kf("rotation", 0.62, -46, 12, -20),
                    kf("rotation", 0.78, -30, -12, 20),
                    kf("rotation", 0.94, -48, 12, -22),
                    kf("rotation", 1.10, -32, -12, 18),
                    kf("rotation", 1.40, 0, 0, 0),
                ]),
                track(g_body, [
                    kf("position", 0.0, 1.5, 1.5, 7.8),
                    kf("position", 0.22, 1.5, 1.5, 7.8),
                    kf("position", 0.45, 1.0, 11.5, 6.5),
                    kf("position", 0.72, 2.2, 8.2, 2.0),
                    kf("position", 1.12, 0.0, 0.0, -2.5),
                    kf("position", 1.55, 0.0, 0.2, -2.5),      # brief stunned pause — humanoid misses window!
                    kf("position", 1.82, 0.0, 5.2, -4.0),      # coils & springs up!
                    kf("position", 2.15, -5.0, 9.5, -11.0),    # 1st tumbleweed bounce!
                    kf("position", 2.45, -11.0, 2.6, -18.5),
                    kf("position", 2.78, -18.0, 8.8, -26.5),   # 2nd frantic tumbleweed fling!
                    kf("position", 3.12, -26.0, 2.2, -35.0),
                    kf("position", 3.42, -34.0, 6.8, -44.0),
                    kf("position", 3.55, -38.0, 2.2, -50.0),
                    kf("position", 3.60, 0, 0, 0),
                    kf("rotation", 0.0, 0, 0, 0),
                    kf("rotation", 1.12, 0, 0, 85),
                    kf("rotation", 1.55, 0, 0, 85),
                    kf("rotation", 1.82, -140, 22, 14),
                    kf("rotation", 2.20, -520, 30, -18),
                    kf("rotation", 2.65, -960, 26, 20),
                    kf("rotation", 3.10, -1400, 34, -14),
                    kf("rotation", 3.55, -1800, 34, 10),
                    kf("rotation", 3.60, 0, 0, 0),
                    kf("scale", 0.0, 0.85, 0.85, 0.85),
                    kf("scale", 0.90, 0.85, 0.85, 0.85),
                    kf("scale", 1.12, 1, 1, 1),
                    kf("scale", 3.25, 1, 1, 1),
                    kf("scale", 3.55, 0.05, 0.05, 0.05),
                    kf("scale", 3.60, 1, 1, 1),
                ]),
                # Starts curled inside rock -> uncurls stunned on ground -> snaps into a tight circular tumbleweed hoop!
                track(g_seg5, [kf("rotation", 0.0, 0, 72, 0), kf("rotation", 1.12, 0, 0, 0), kf("rotation", 1.55, 0, 0, 0), kf("rotation", 1.80, -54, 14, 0), kf("rotation", 3.55, -54, 14, 0), kf("rotation", 3.60, 0, 0, 0)]),
                track(g_seg4, [kf("rotation", 0.0, 0, 44, 0), kf("rotation", 1.12, 0, 0, 0), kf("rotation", 1.55, 0, 0, 0), kf("rotation", 1.80, -58, -22, 0), kf("rotation", 3.55, -58, -22, 0), kf("rotation", 3.60, 0, 0, 0)]),
                track(g_seg3, [kf("rotation", 0.0, 0, 48, 0), kf("rotation", 1.12, 0, 0, 0), kf("rotation", 1.55, 0, 0, 0), kf("rotation", 1.80, -60, -18, 0), kf("rotation", 3.55, -60, -18, 0), kf("rotation", 3.60, 0, 0, 0)]),
                track(g_seg2, [kf("rotation", 0.0, -9, 84, 0), kf("rotation", 1.12, 0, 0, 0), kf("rotation", 1.55, 0, 0, 0), kf("rotation", 1.80, -64, 24, 0), kf("rotation", 3.55, -64, 24, 0), kf("rotation", 3.60, 0, 0, 0)]),
                track(g_seg1, [kf("rotation", 0.0, -12, 72, 0), kf("rotation", 1.12, 0, 0, 0), kf("rotation", 1.55, 0, 0, 0), kf("rotation", 1.80, -66, 14, 0), kf("rotation", 3.55, -66, 14, 0), kf("rotation", 3.60, 0, 0, 0)]),
                track(g_head, [kf("rotation", 0.0, 14, 48, 0), kf("rotation", 1.12, 0, 0, 0), kf("rotation", 1.55, 0, 0, 0), kf("rotation", 1.80, -34, -10, 0), kf("rotation", 3.55, -34, -10, 0), kf("rotation", 3.60, 0, 0, 0)]),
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
