#!/usr/bin/env python3
"""
Generates models/placeholder_monster.bbmodel — Page 3 of Shangapallia Monsters:
  Placeholder (First D-Rank Monster — Dungeon Dweller)

- Slender, long, gaunt body (~43 units tall) with a dramatic hunched back & spine ridges
- Eyeless, featureless dark head — where a face should be sits a flared, round/octagonal
  ribbed leathery suction apparatus anchored by taut sinew strings, with a pitch-black throat
- Long, spindly connected arms drooping forward from hunched shoulders, ending in TWO short
  opposing snappers (pincers) instead of five fingers
- Monotone dark charcoal / weathered hide palette focused on a LEATHERY and STRINGY texture:
  creased dark leather grain, stretched fibrous sinew lines, taut 3D tendon cords bridging
  the hunch/neck/shoulders, and thin stringy tendrils hanging from the arms, ribs, and suction rim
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

OUT_PATH = Path(__file__).resolve().parent / "placeholder_monster.bbmodel"
TEX_W, TEX_H = 128, 128


def make_uuid(seed: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, "shangapallia.placeholder_monster." + seed))


def build_texture() -> str:
    rng = random.Random(4811)
    img = Image.new("RGBA", (TEX_W, TEX_H), (0, 0, 0, 0))
    px = img.load()

    def clamp(v: int) -> int:
        return max(0, min(255, v))

    def mono(v: int, cool_b: int = 2) -> tuple[int, int, int, int]:
        return (clamp(v), clamp(v), clamp(v + cool_b), 255)

    # ---- (0, 0, 64, 64): Dark Monotone LEATHERY + STRINGY Hide (main torso & hunch) ----
    # Pebble-creased dark leather base with taut sinew striations and dull leather highlights
    for y in range(0, 64):
        for x in range(0, 64):
            # Subtle organic leather cell/crack pattern + stretched vertical fibers
            cell = math.sin(x * 0.55 + math.sin(y * 0.35) * 1.6) * math.cos(y * 0.45)
            fiber = math.sin(x * 1.65 + math.sin(y * 0.18) * 1.2)
            v = 44 + int(cell * 9) + int(fiber * 5) + rng.randint(-4, 4)
            px[x, y] = mono(v, cool_b=3)
    # Dark leather fold creases & taut pale-ash sinew strings running down the hide
    for _ in range(18):
        cx = rng.randint(4, 59)
        cy = rng.randint(2, 50)
        length = rng.randint(10, 26)
        drift = rng.choice([-1, 0, 0, 1])
        x = cx
        for k in range(length):
            yy = cy + k
            if 0 <= x < 64 and 0 <= yy < 64:
                # Deep dark crease beside a taut stringy highlight strand
                px[x, yy] = mono(21 + rng.randint(-3, 3), 2)
                if x + 1 < 64:
                    px[x + 1, yy] = mono(64 + rng.randint(-4, 5), 3)
            if k % 5 == 0:
                x += drift
    # Diagonal taut stretched leather wrinkle seams across the ribs
    for row in range(8, 56, 9):
        for x in range(3, 61):
            yy = row + int(math.sin(x * 0.14) * 2)
            if 0 <= yy < 64:
                px[x, yy] = mono(24 + rng.randint(-3, 3), 2)
                if yy + 1 < 64:
                    px[x, yy + 1] = mono(58 + rng.randint(-3, 4), 3)

    # ---- (64, 0, 32, 32): Deep Stringy Tendon-Wrapped Limbs (vertical taut dark sinew fibers!) ----
    for y in range(0, 32):
        for x in range(64, 96):
            lx = x - 64
            # Strong vertical stringy muscle-cord striations
            strand = math.sin(lx * 1.45 + math.sin(y * 0.25) * 0.9)
            v = 33 + int(strand * 11) + rng.randint(-3, 3)
            px[x, y] = mono(v, 3)
    # Distinct taut sinew highlight threads running lengthwise
    for sx in (68, 74, 81, 88):
        for y in range(0, 32):
            off = int(math.sin(y * 0.22 + sx) * 0.9)
            if 64 <= sx + off < 96:
                px[sx + off, y] = mono(58 + rng.randint(-4, 4), 4)
            if 64 <= sx + off - 1 < 96:
                px[sx + off - 1, y] = mono(18 + rng.randint(-2, 2), 2)

    # ---- (96, 0, 32, 32): Worn Pale-Ash Stretched Leather / Stringy Tendon Cords ----
    for y in range(0, 32):
        for x in range(96, 128):
            lx = x - 96
            strand = math.sin(lx * 1.8 + y * 0.15)
            v = 66 + int(strand * 12) + rng.randint(-4, 4)
            px[x, y] = mono(v, 4)
    for y in range(0, 32):
        px[96, y] = mono(28, 2)
        px[127, y] = mono(28, 2)

    # ---- (0, 64, 64, 64): LEATHERY ROUND SUCTION APPARATUS FACE — Wrinkled Funnel & Pitch-Black Abyss ----
    cx, cy = 16.0, 16.0
    for gy in range(32):
        for gx in range(32):
            dx = gx + 0.5 - cx
            dy = gy + 0.5 - cy
            r = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            noise = rng.randint(-3, 3)

            if r < 6.4:
                v = clamp(7 + int(r * 0.8) + noise)
            elif r < 9.3:
                # Radial stretched leathery puckers pulling inward toward the abyss
                pucker = 10 if math.sin(ang * 14.0) > 0.15 else -7
                v = clamp(44 + pucker + noise)
            elif r < 11.2:
                v = clamp(18 + noise)
            elif r < 14.0:
                pucker = 9 if math.sin(ang * 18.0) > 0.1 else -6
                v = clamp(65 + pucker + noise)
            else:
                v = clamp(30 + noise)

            col = mono(v, 3)
            for oy in range(2):
                for ox in range(2):
                    px[gx * 2 + ox, 64 + gy * 2 + oy] = col

    # ---- (64, 32, 32, 32): Wrinkled Leathery Bellows Outer Bell of Suction Apparatus ----
    for y in range(32, 64):
        for x in range(64, 96):
            fold = math.sin((y - 32) * 1.35) * 11 + math.sin((x - 64) * 0.9) * 4
            v = 48 + int(fold) + rng.randint(-3, 3)
            px[x, y] = mono(v, 3)

    # ---- (96, 32, 32, 32): Short Snappers / Pincers (Hard dark leathery-chitin + worn pale edge) ----
    for y in range(32, 64):
        for x in range(96, 128):
            grain = math.sin((y - 32) * 0.9 + (x - 96) * 0.5) * 6
            px[x, y] = mono(40 + int(grain) + rng.randint(-3, 3), 4)
    for y in range(32, 64):
        px[96, y] = mono(96, 5)
        px[97, y] = mono(76, 4)
        if y % 5 == 0:
            px[98, y] = mono(108, 5)
    for x in range(96, 128):
        px[x, 32] = mono(80, 4)
        px[x, 63] = mono(20, 2)

    # ---- (64, 64, 32, 32): Tightly Stretched Leathery Eyeless Cranium Skin ----
    for y in range(64, 96):
        for x in range(64, 96):
            # Subtle taut leather cracks pulling forward toward the suction apparatus
            crease = math.sin((x - 64) * 0.7 + math.sin((y - 64) * 0.4) * 1.4) * 6
            shade = int((80 - y) * 0.45)
            px[x, y] = mono(46 + int(crease) + shade + rng.randint(-3, 3), 3)

    # ---- (96, 64, 32, 32): Pitch-Black Void Interior ----
    for y in range(64, 96):
        for x in range(96, 128):
            px[x, y] = mono(9 + rng.randint(-2, 2), 2)

    # ---- (64, 96, 32, 32): Hanging Stringy Tendrils / Frayed Leather Cords ----
    for y in range(96, 128):
        for x in range(64, 96):
            # Twisted stringy fiber look with darker core and lighter frayed edges
            twist = math.sin((y - 96) * 0.8 + (x - 64) * 0.9) * 12
            fade = int((y - 96) * 0.45)  # slightly darker toward dangling tips
            px[x, y] = mono(52 + int(twist) - fade + rng.randint(-4, 4), 3)

    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def uv_box(u0: float, v0: float, u1: float, v1: float) -> dict[str, dict]:
    return {s: {"uv": [u0, v0, u1, v1], "texture": 0} for s in ("north", "south", "east", "west", "up", "down")}


def make_cube(
    name: str,
    frm: list[float],
    to: list[float],
    faces: dict[str, dict],
    origin: list[float] | None = None,
    rot: list[float] | None = None,
    inflate: float = 0.0,
) -> dict:
    return {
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

    def add_cube(
        name: str,
        frm: list[float],
        to: list[float],
        faces: dict[str, dict],
        origin: list[float] | None = None,
        rot: list[float] | None = None,
        inflate: float = 0.0,
    ) -> str:
        c = make_cube(name, frm, to, faces, origin, rot, inflate)
        elements.append(c)
        return c["uuid"]

    def add_limb(
        name: str,
        p0: tuple[float, float, float],
        p1: tuple[float, float, float],
        rx: float,
        rz: float,
        faces: dict[str, dict],
        pad: float = 0.4,
    ) -> str:
        """Connects joint p0 to joint p1 cleanly with exact midpoint & orientation (ZERO floating gaps!)."""
        mx = (p0[0] + p1[0]) * 0.5
        my = (p0[1] + p1[1]) * 0.5
        mz = (p0[2] + p1[2]) * 0.5
        dx = p1[0] - p0[0]
        dy = p1[1] - p0[1]
        dz = p1[2] - p0[2]
        length = math.sqrt(dx * dx + dy * dy + dz * dz) + pad * 2.0
        rot_x = math.degrees(math.atan2(dz, dy))
        rot_z = -math.degrees(math.atan2(dx, math.hypot(dy, dz)))
        return add_cube(
            name,
            [mx - rx, my - length * 0.5, mz - rz],
            [mx + rx, my + length * 0.5, mz + rz],
            faces,
            origin=[mx, my, mz],
            rot=[rot_x, 0.0, rot_z],
        )

    LEATHER = uv_box(2, 2, 62, 62)
    LIMB_STRINGY = uv_box(66, 2, 94, 30)
    TENDON = uv_box(98, 2, 126, 30)
    HEAD = uv_box(66, 66, 94, 94)
    SUCTION_BELL = uv_box(66, 34, 94, 62)
    SUCTION_FACE = {
        "north": {"uv": [0, 64, 64, 128], "texture": 0},
        "south": {"uv": [66, 34, 94, 62], "texture": 0},
        "east": {"uv": [66, 34, 94, 62], "texture": 0},
        "west": {"uv": [66, 34, 94, 62], "texture": 0},
        "up": {"uv": [66, 34, 94, 62], "texture": 0},
        "down": {"uv": [66, 34, 94, 62], "texture": 0},
    }
    VOID = uv_box(98, 66, 126, 94)
    SNAPPER = uv_box(96, 32, 126, 62)
    STRAND = uv_box(66, 98, 94, 126)

    g_root = add_group("root", [0, 0, 0])
    g_body = add_group("body", [0, 20.5, 4.5])
    g_hunch = add_group("hunch", [0, 30.0, 0.5])
    g_head = add_group("head", [0, 29.0, -8.0])
    g_leg_l = add_group("leg_l", [-2.2, 20.5, 4.5])
    g_leg_r = add_group("leg_r", [2.2, 20.5, 4.5])
    g_arm_l = add_group("arm_l", [-4.5, 29.2, -4.6])
    g_arm_r = add_group("arm_r", [4.5, 29.2, -4.6])

    # ---- 1. Long, Slender, Gaunt Stooped Legs (slightly bent knees counterbalancing the deep forward hunch!) ----
    def build_leg(side: str, sx: float) -> list[str]:
        hip = (sx, 20.6, 5.0)
        knee = (sx, 11.0, 1.2)
        ankle = (sx, 1.1, 3.0)
        sign = -1 if sx < 0 else 1
        return [
            add_limb(f"thigh_{side}", knee, hip, 1.1, 1.15, LIMB_STRINGY, pad=0.5),
            add_limb(f"hamstring_{side}", (sx, 10.4, 2.5), (sx, 20.0, 6.2), 0.28, 0.28, TENDON, pad=0.2),
            add_cube(f"knee_{side}", [knee[0] - 1.2, knee[1] - 1.0, knee[2] - 1.2], [knee[0] + 1.2, knee[1] + 1.0, knee[2] + 1.1], TENDON),
            add_limb(f"knee_strand_{side}", (sx + sign * 1.1, 7.2, 0.9), (sx + sign * 1.0, 10.7, 1.1), 0.24, 0.24, STRAND, pad=0.1),
            add_limb(f"shin_{side}", ankle, knee, 0.9, 0.95, LIMB_STRINGY, pad=0.5),
            add_limb(f"achilles_{side}", (sx, 1.2, 4.1), (sx, 10.2, 2.4), 0.25, 0.25, STRAND, pad=0.15),
            add_cube(f"foot_{side}", [sx - 1.15, 0.0, 0.2], [sx + 1.15, 1.45, 4.4], LIMB_STRINGY),
            add_cube(f"toe_{side}_1", [sx - 1.0, 0.0, -0.8], [sx - 0.2, 0.85, 0.4], TENDON),
            add_cube(f"toe_{side}_2", [sx + 0.2, 0.0, -0.8], [sx + 1.0, 0.85, 0.4], TENDON),
        ]

    leg_l_children = build_leg("l", -2.2)
    leg_r_children = build_leg("r", 2.2)

    # ---- 2. Slender, Elongated Torso LEANING Heavily Forward in a Deep Hunched C-Curve ----
    body_children = [
        add_cube("pelvis", [-3.2, 19.6, 3.2], [3.2, 22.8, 6.4], LIMB_STRINGY),
        # Lower waist leaning forward (~30 deg forward lean!)
        add_limb("waist_lower", (0.0, 21.8, 4.8), (0.0, 27.6, 1.6), 2.35, 1.65, LEATHER, pad=0.7),
        # Mid-ribcage curving even further forward (~48 deg stooped lean!)
        add_limb("ribcage", (0.0, 27.0, 1.8), (0.0, 31.6, -2.8), 3.15, 2.15, LEATHER, pad=0.9),
        add_limb("sternum_hollow", (0.0, 26.2, 0.4), (0.0, 30.2, -3.4), 1.5, 0.65, LIMB_STRINGY, pad=0.4),
        # Stretched stringy sinew cords pulling tautly across the bent belly & flanks
        add_limb("rib_cord_l1", (-2.8, 21.6, 3.4), (-3.4, 29.4, -2.6), 0.28, 0.28, TENDON, pad=0.15),
        add_limb("rib_cord_r1", (2.8, 21.6, 3.4), (3.4, 29.4, -2.6), 0.28, 0.28, TENDON, pad=0.15),
        add_limb("rib_cord_l2", (-2.6, 22.6, 5.4), (-3.2, 31.4, 0.2), 0.26, 0.26, STRAND, pad=0.15),
        add_limb("rib_cord_r2", (2.6, 22.6, 5.4), (3.2, 31.4, 0.2), 0.26, 0.26, STRAND, pad=0.15),
        # Frayed stringy leather tatters hanging straight down beneath the forward-leaning ribcage!
        add_limb("rib_dangle_l", (-3.0, 22.8, -1.6), (-3.0, 28.4, -1.5), 0.24, 0.24, STRAND, pad=0.1),
        add_limb("rib_dangle_r", (3.0, 23.4, -1.5), (3.0, 28.4, -1.5), 0.24, 0.24, STRAND, pad=0.1),
        add_limb("belly_dangle_c", (0.3, 21.2, 0.2), (0.2, 26.4, 0.3), 0.24, 0.24, STRAND, pad=0.1),
    ]

    # True STOOPED HUNCHED BACK arching steeply forward over the hanging shoulders & low-slung head!
    hunch_children = [
        # Arched upper back sweeping forward-and-slightly-down into the slumped shoulders
        add_limb("hunch_arch_rear", (0.0, 29.8, 0.8), (0.0, 33.4, -3.2), 3.65, 2.75, LEATHER, pad=0.9),
        add_limb("hunch_arch_front", (0.0, 33.4, -2.8), (0.0, 30.8, -7.8), 3.45, 2.45, LEATHER, pad=0.9),
        # Slumped forward hunched shoulders
        add_cube("shoulder_l", [-5.0, 28.0, -6.6], [-3.1, 31.8, -2.8], LIMB_STRINGY),
        add_cube("shoulder_r", [3.1, 28.0, -6.6], [5.0, 31.8, -2.8], LIMB_STRINGY),
        # Protruding spine vertebrae tracing the entire dramatic leaning C-curve of the hunched back!
        add_cube("spine_1", [-0.7, 25.0, 3.8], [0.7, 27.2, 5.4], TENDON, origin=[0, 26.1, 4.6], rot=[-28, 0, 0]),
        add_cube("spine_2", [-0.8, 28.6, 1.6], [0.8, 30.8, 3.5], TENDON, origin=[0, 29.7, 2.55], rot=[-42, 0, 0]),
        add_cube("spine_3", [-0.85, 31.8, -1.2], [0.85, 34.0, 0.8], TENDON, origin=[0, 32.9, -0.2], rot=[-58, 0, 0]),
        add_cube("spine_4", [-0.80, 33.4, -4.4], [0.80, 35.4, -2.2], TENDON, origin=[0, 34.4, -3.3], rot=[-78, 0, 0]),
        add_cube("spine_5", [-0.70, 32.2, -7.2], [0.70, 34.0, -5.0], TENDON, origin=[0, 33.1, -6.1], rot=[-102, 0, 0]),
        # Stretched taut sinew cords pulling across the hunched back + dangling back-strings!
        add_limb("hunch_cord_l", (-3.8, 30.0, -5.2), (-2.4, 34.0, -0.8), 0.28, 0.28, TENDON, pad=0.15),
        add_limb("hunch_cord_r", (3.8, 30.0, -5.2), (2.4, 34.0, -0.8), 0.28, 0.28, TENDON, pad=0.15),
        add_limb("hunch_hang_l", (-2.6, 23.8, 2.2), (-2.4, 29.8, 1.8), 0.26, 0.26, STRAND, pad=0.1),
        add_limb("hunch_hang_r", (2.6, 24.4, 2.3), (2.4, 29.8, 1.8), 0.26, 0.26, STRAND, pad=0.1),
        add_limb("hunch_hang_c", (-0.3, 21.8, 3.2), (0.0, 27.6, 3.0), 0.24, 0.24, STRAND, pad=0.1),
    ]

    # ---- 3. Low-Slung Faceless Leathery Head & Round Ribbed SUCTION APPARATUS ----
    # Jutting forward & slightly low from the stooped hunched shoulders — truly looming & predatory!
    head_children = [
        add_limb("neck_stalk", (0.0, 30.6, -5.4), (0.0, 29.0, -10.4), 1.65, 1.65, LIMB_STRINGY, pad=0.7),
        # Stretched neck-sinew strings pulling tautly from chest/hunch forward into the head & throat!
        add_limb("neck_cord_l", (-2.6, 28.6, -5.6), (-2.2, 27.8, -13.6), 0.28, 0.28, TENDON, pad=0.15),
        add_limb("neck_cord_r", (2.6, 28.6, -5.6), (2.2, 27.8, -13.6), 0.28, 0.28, TENDON, pad=0.15),
        add_limb("throat_cord_c", (0.0, 26.8, -5.8), (0.0, 26.5, -15.2), 0.28, 0.28, STRAND, pad=0.15),
        # Eyeless taut leathery cranium
        add_cube("head_cranium", [-2.75, 26.4, -14.0], [2.75, 31.9, -9.0], HEAD),
        add_cube("head_crown", [-2.25, 31.6, -13.4], [2.25, 33.0, -9.6], HEAD),
        add_cube("head_back", [-2.35, 27.1, -9.4], [2.35, 31.4, -8.1], LIMB_STRINGY),

        # Ribbed leathery bellows throat of the suction apparatus
        add_cube("suction_bellows_1", [-2.2, 26.8, -15.6], [2.2, 31.2, -13.6], SUCTION_BELL),
        add_cube("suction_bellows_2", [-2.6, 26.4, -16.8], [2.6, 31.6, -15.2], SUCTION_BELL),
        # Taut anchor strings connecting the flared suction rim back to the leathery cranium!
        add_limb("suction_stay_tl", (-2.3, 31.7, -12.8), (-2.6, 31.9, -17.1), 0.24, 0.24, TENDON, pad=0.1),
        add_limb("suction_stay_tr", (2.3, 31.7, -12.8), (2.6, 31.9, -17.1), 0.24, 0.24, TENDON, pad=0.1),
        add_limb("suction_stay_bl", (-2.3, 26.6, -12.8), (-2.6, 26.2, -17.1), 0.24, 0.24, TENDON, pad=0.1),
        add_limb("suction_stay_br", (2.3, 26.6, -12.8), (2.6, 26.2, -17.1), 0.24, 0.24, TENDON, pad=0.1),
        # Creepy short stringy strands dripping/hanging beneath the suction apparatus chin!
        add_limb("suction_drip_l", (-1.5, 22.6, -17.1), (-1.4, 26.0, -17.0), 0.22, 0.22, STRAND, pad=0.1),
        add_limb("suction_drip_c", (0.1, 21.7, -17.3), (0.0, 25.8, -17.2), 0.22, 0.22, STRAND, pad=0.1),
        add_limb("suction_drip_r", (1.6, 23.0, -17.0), (1.5, 26.0, -16.9), 0.22, 0.22, STRAND, pad=0.1),
    ]

    # Smooth 8-sided circular leathery suction-cup bell centered at (0, 29.0, -17.6)
    sc_y, sc_z = 29.0, -17.6
    bell_r = 3.25
    for idx in range(8):
        ang = idx * 45.0
        rad = math.radians(ang)
        cx_b = math.sin(rad) * bell_r
        cy_b = sc_y + math.cos(rad) * bell_r
        head_children.append(
            add_cube(
                f"suction_petal_{idx}",
                [cx_b - 1.45, cy_b - 0.65, sc_z - 1.35],
                [cx_b + 1.45, cy_b + 0.65, sc_z + 1.25],
                SUCTION_BELL if idx % 2 == 0 else TENDON,
                origin=[cx_b, cy_b, sc_z],
                rot=[0, 0, -ang],
            )
        )
    head_children.extend([
        add_cube("suction_disc_a", [-2.65, sc_y - 2.65, sc_z - 0.65], [2.65, sc_y + 2.65, sc_z + 1.1], SUCTION_FACE),
        add_cube("suction_abyss_core", [-1.75, sc_y - 1.75, sc_z - 0.72], [1.75, sc_y + 1.75, sc_z + 0.4], VOID),
    ])

    # ---- 4. Long Slender Stringy-Sinew Arms Hanging Low & Forward from the Hunched Shoulders ----
    def build_arm(side: str, sign: int) -> list[str]:
        shoulder = (sign * 4.5, 29.4, -4.6)
        elbow = (sign * 4.7, 18.2, -5.6)
        wrist = (sign * 4.5, 8.6, -10.2)
        snap_out_mid = (wrist[0] + sign * 1.15, wrist[1] - 2.0, wrist[2] - 1.2)
        snap_out_tip = (wrist[0] + sign * 0.45, wrist[1] - 3.7, wrist[2] - 2.1)
        snap_in_mid = (wrist[0] - sign * 1.15, wrist[1] - 2.0, wrist[2] - 1.2)
        snap_in_tip = (wrist[0] - sign * 0.45, wrist[1] - 3.7, wrist[2] - 2.1)

        return [
            add_limb(f"arm_upper_{side}", elbow, shoulder, 0.9, 0.95, LIMB_STRINGY, pad=0.5),
            # Stretched leathery stringy tendon webbing bridging shoulder -> upper arm -> elbow!
            add_limb(f"arm_web_{side}", (elbow[0], elbow[1] + 1.4, elbow[2] + 1.1), (shoulder[0] - sign * 0.4, shoulder[1] - 1.4, shoulder[2] + 1.0), 0.25, 0.25, STRAND, pad=0.15),
            add_cube(f"elbow_{side}", [elbow[0] - 1.05, elbow[1] - 0.95, elbow[2] - 1.0], [elbow[0] + 1.05, elbow[1] + 0.95, elbow[2] + 1.0], TENDON),
            # Dangling stringy leather strands hanging from the gaunt elbows & forearms!
            add_limb(f"elbow_strand_{side}_1", (elbow[0] + sign * 0.4, elbow[1] - 5.2, elbow[2] + 0.5), (elbow[0] + sign * 0.3, elbow[1] - 0.5, elbow[2] + 0.4), 0.23, 0.23, STRAND, pad=0.1),
            add_limb(f"elbow_strand_{side}_2", (elbow[0] - sign * 0.3, elbow[1] - 3.6, elbow[2] + 0.7), (elbow[0] - sign * 0.2, elbow[1] - 0.4, elbow[2] + 0.6), 0.20, 0.20, TENDON, pad=0.1),
            add_limb(f"arm_fore_{side}", wrist, elbow, 0.8, 0.85, LEATHER, pad=0.5),
            # Taut flexor tendon running along the underside of the forearm into the snappers
            add_limb(f"fore_tendon_{side}", (wrist[0], wrist[1] + 0.3, wrist[2] + 0.9), (elbow[0], elbow[1] - 0.8, elbow[2] + 0.8), 0.24, 0.24, TENDON, pad=0.15),
            # Hanging stringy strand midway down the forearm
            add_limb(f"fore_strand_{side}", (wrist[0] + sign * 0.3, wrist[1] + 0.2, wrist[2] + 2.6), (wrist[0] + sign * 0.3, wrist[1] + 4.4, wrist[2] + 2.4), 0.22, 0.22, STRAND, pad=0.1),
            add_cube(f"wrist_{side}", [wrist[0] - 1.05, wrist[1] - 0.9, wrist[2] - 1.05], [wrist[0] + 1.05, wrist[1] + 0.9, wrist[2] + 1.05], LIMB_STRINGY),

            # TWO SHORT SNAPPERS (compact opposing V-shaped pincers instead of 5 fingers!)
            add_limb(f"snapper_out_base_{side}", snap_out_mid, (wrist[0] + sign * 0.45, wrist[1] - 0.2, wrist[2] - 0.2), 0.55, 0.65, SNAPPER, pad=0.25),
            add_limb(f"snapper_out_tip_{side}", snap_out_tip, snap_out_mid, 0.42, 0.52, SNAPPER, pad=0.2),
            add_limb(f"snapper_in_base_{side}", snap_in_mid, (wrist[0] - sign * 0.45, wrist[1] - 0.2, wrist[2] - 0.2), 0.55, 0.65, SNAPPER, pad=0.25),
            add_limb(f"snapper_in_tip_{side}", snap_in_tip, snap_in_mid, 0.42, 0.52, SNAPPER, pad=0.2),
        ]

    arm_l_children = build_arm("l", -1)
    arm_r_children = build_arm("r", 1)

    outliner = [
        {
            "uuid": g_root["uuid"],
            "isOpen": True,
            "children": [
                {
                    "uuid": g_body["uuid"],
                    "isOpen": True,
                    "children": body_children
                    + [
                        {
                            "uuid": g_hunch["uuid"],
                            "isOpen": True,
                            "children": hunch_children
                            + [
                                {
                                    "uuid": g_head["uuid"],
                                    "isOpen": True,
                                    "children": head_children,
                                },
                                {
                                    "uuid": g_arm_l["uuid"],
                                    "isOpen": True,
                                    "children": arm_l_children,
                                },
                                {
                                    "uuid": g_arm_r["uuid"],
                                    "isOpen": True,
                                    "children": arm_r_children,
                                },
                            ],
                        },
                        {
                            "uuid": g_leg_l["uuid"],
                            "isOpen": True,
                            "children": leg_l_children,
                        },
                        {
                            "uuid": g_leg_r["uuid"],
                            "isOpen": True,
                            "children": leg_r_children,
                        },
                    ],
                }
            ],
        }
    ]

    return {
        "meta": {"format_version": "4.10", "model_format": "free", "box_uv": False},
        "name": "placeholder_monster",
        "model_identifier": "placeholder_monster",
        "resolution": {"width": TEX_W, "height": TEX_H},
        "elements": elements,
        "groups": groups,
        "outliner": outliner,
        "textures": [
            {
                "id": "0",
                "name": "placeholder_monster.png",
                "folder": "",
                "namespace": "shangapallia",
                "width": TEX_W,
                "height": TEX_H,
                "uv_width": TEX_W,
                "uv_height": TEX_H,
                "particle": False,
                "visible": True,
                "mode": "bitmap",
                "saved": True,
                "uuid": make_uuid("texture.main"),
                "source": tex_b64,
            }
        ],
        "animations": [],
    }


def main() -> None:
    model = build_bbmodel()
    OUT_PATH.write_text(json.dumps(model, indent=2), encoding="utf-8")
    print(f"Wrote {OUT_PATH} ({len(model['elements'])} cubes, {len(model['groups'])} groups)")


if __name__ == "__main__":
    main()
