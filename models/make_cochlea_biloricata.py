#!/usr/bin/env python3
"""
Generates models/cochlea_biloricata.bbmodel — Page 2 of Shangapallia Monsters:
  Cochlea biloricata ("Double-Armored Snail")

- Large, heavy, medium-paced snail-like monster facing -Z (north)
- Massive bright green coiled spiral shell with sleek dorsal carapace ridges & painted spiral grooves
- Long muscular turquoise gastropod body with flared foot skirt, rising neck, feelers, and tapered tail
- Piercing glowing yellow eyes with sharp vertical dark pupils clearly visible beneath the helmet visor
- Sculpted dark green battering-ram helmet sitting cleanly on top of the front head/brow,
  armored with a reinforced flat-faced ground-slamming ram prow to unleash tremors when raging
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

OUT_PATH = Path(__file__).resolve().parent / "cochlea_biloricata.bbmodel"
TEX_W, TEX_H = 128, 128


def make_uuid(seed: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, "shangapallia.cochlea_biloricata." + seed))


def build_texture() -> str:
    rng = random.Random(4803)
    img = Image.new("RGBA", (TEX_W, TEX_H), (0, 0, 0, 0))
    px = img.load()

    def clamp(v: int) -> int:
        return max(0, min(255, v))

    def fill_noisy(
        x0: int,
        y0: int,
        w: int,
        h: int,
        base: tuple[int, int, int],
        jitter: int,
        stripes_x: int = 0,
        stripes_y: int = 0,
    ):
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                if 0 <= x < TEX_W and 0 <= y < TEX_H:
                    d = rng.randint(-jitter, jitter)
                    if stripes_y and ((y - y0) % stripes_y == 0):
                        d -= 16
                    if stripes_x and ((x - x0) % stripes_x == 0):
                        d -= 16
                    px[x, y] = (
                        clamp(base[0] + d),
                        clamp(base[1] + d),
                        clamp(base[2] + d),
                        255,
                    )

    # ---- (0, 0, 64, 64): Bright Green Shell Side — Painted Spiral Carapace ----
    cx, cy = 32.0, 32.0
    for y in range(0, 64):
        for x in range(0, 64):
            dx = x - cx
            dy = y - cy
            r = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            spiral_phase = (r * 0.56 - (ang + math.pi) / (2.0 * math.pi) * 2.15) % 1.0
            noise = rng.randint(-7, 7)

            cr, cg, cb = 56, 218, 76

            rib = math.sin(ang * 14.0 + r * 0.25)
            if rib > 0.55:
                cr += 16
                cg += 22
                cb += 12
            elif rib < -0.65:
                cr -= 14
                cg -= 22
                cb -= 10

            if spiral_phase < 0.13 or spiral_phase > 0.94:
                cr, cg, cb = 20, 114, 36
            elif 0.13 <= spiral_phase < 0.26:
                cr, cg, cb = 120, 250, 126
            elif r > 27.5:
                cr -= 14
                cg -= 24
                cb -= 12

            if r < 3.0:
                cr, cg, cb = 24, 134, 42
            elif r < 5.0:
                cr, cg, cb = 98, 242, 108

            px[x, y] = (clamp(cr + noise), clamp(cg + noise), clamp(cb + noise), 255)

    # ---- (64, 0, 32, 32): Bright Green Shell Spine / Ribbed Outer Band ----
    fill_noisy(64, 0, 32, 32, (62, 224, 82), 8, stripes_y=6)
    for y in range(0, 32):
        for x in range(74, 86):
            r, g, b, _ = px[x, y]
            px[x, y] = (clamp(r + 34), clamp(g + 26), clamp(b + 28), 255)
        if y % 6 == 1:
            for x in range(64, 96):
                r, g, b, _ = px[x, y]
                px[x, y] = (clamp(r + 22), clamp(g + 18), clamp(b + 16), 255)

    # ---- (96, 0, 32, 32): Bright Green Shell Rim & Ridges ----
    fill_noisy(96, 0, 32, 32, (98, 242, 110), 7)
    for y in range(0, 32):
        for x in range(96, 128):
            if y < 3 or y > 28 or x < 98 or x > 125:
                px[x, y] = (32, 150, 48, 255)

    # ---- (0, 64, 32, 32): Turquoise Body Skin (Rich saturated turquoise) ----
    fill_noisy(0, 64, 32, 32, (34, 194, 186), 8)
    for _ in range(55):
        mx, my = rng.randint(1, 30), rng.randint(65, 94)
        px[mx, my] = (20, 150, 146, 255)
        if mx + 1 < 31:
            px[mx + 1, my] = (64, 220, 212, 255)
    for y in range(64, 96, 5):
        for x in range(0, 32):
            if rng.random() < 0.65:
                r, g, b, _ = px[x, y]
                px[x, y] = (clamp(r - 12), clamp(g - 18), clamp(b - 16), 255)

    # ---- (32, 64, 32, 32): Deeper Turquoise Foot Skirt & Flank Creases ----
    fill_noisy(32, 64, 32, 32, (20, 148, 144), 7, stripes_x=5)
    for y in range(88, 96):
        for x in range(32, 64):
            d = rng.randint(-6, 6)
            px[x, y] = (clamp(112 + d), clamp(232 + d), clamp(222 + d), 255)

    # ---- (64, 32, 32, 32): Dark Green Helmet Heavy Armor Plating (#174d29) ----
    fill_noisy(64, 32, 32, 32, (22, 74, 38), 6)
    for x in range(64, 96):
        px[x, 32] = (10, 38, 18, 255)
        px[x, 33] = (46, 118, 66, 255)
        px[x, 62] = (10, 38, 18, 255)
        px[x, 63] = (8, 30, 14, 255)
    for y in range(32, 64):
        px[64, y] = (10, 38, 18, 255)
        px[95, y] = (10, 38, 18, 255)
    for y in range(34, 62):
        px[79, y] = (12, 44, 22, 255)
        px[80, y] = (42, 108, 62, 255)
    # Battle-scarred pale stone scratches on helmet armor
    for sx, sy, slen in [(68, 40, 5), (84, 48, 6), (70, 54, 4), (86, 38, 4)]:
        for k in range(slen):
            px[sx + k, sy + (k // 2)] = (78, 134, 90, 255)

    # ---- (96, 32, 32, 32): Dark Green Helmet Crest & Ground-Slamming Impact Face ----
    fill_noisy(96, 32, 32, 32, (15, 52, 26), 5)
    for y in range(32, 64):
        for x in range(106, 118):
            r, g, b, _ = px[x, y]
            px[x, y] = (clamp(r + 24), clamp(g + 42), clamp(b + 26), 255)
    # Scuffed pale mineral chips from smashing earth/rock
    for _ in range(30):
        px[rng.randint(98, 125), rng.randint(50, 62)] = (98, 142, 102, 255)

    # ---- (64, 64, 32, 32): Piercing Yellow Eye (Blazing golden-yellow iris + crisp slit pupil) ----
    fill_noisy(64, 64, 32, 32, (14, 44, 34), 3)
    ecx, ecy = 80.0, 80.0
    for y in range(66, 94):
        for x in range(66, 94):
            dx = (x - ecx) / 13.5
            dy = (y - ecy) / 13.5
            dist = math.hypot(dx, dy)
            if dist < 1.0:
                if dist > 0.84:
                    px[x, y] = (238, 174, 12, 255)
                elif dist > 0.48:
                    px[x, y] = (255, 232, 28, 255)
                else:
                    px[x, y] = (255, 250, 120, 255)
    # Razor-sharp narrow vertical pupil (leaves huge piercing yellow iris!)
    for y in range(70, 90):
        half_w = 2.4 * (1.0 - abs(y - 80.0) / 11.5)
        for x in range(76, 85):
            if abs(x - 80.0) <= half_w:
                px[x, y] = (14, 10, 8, 255)
    # Piercing bright specular glints
    for y in range(72, 76):
        for x in range(72, 76):
            px[x, y] = (255, 255, 248, 255)
    px[85, 85] = (255, 252, 210, 255)
    px[86, 85] = (255, 252, 210, 255)

    # ---- (96, 64, 32, 32): Pale Aqua Belly / Underside Sole ----
    fill_noisy(96, 64, 32, 32, (104, 224, 214), 6, stripes_y=4)

    # ---- (0, 96, 32, 32): Deep Teal Mouth / Ventral Jaw ----
    fill_noisy(0, 96, 32, 32, (12, 66, 64), 5)
    for y in range(106, 118):
        for x in range(6, 26):
            px[x, y] = (14, 34, 32, 255)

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

    SHELL_SPIRAL = {
        "north": {"uv": [66, 2, 94, 30], "texture": 0},
        "south": {"uv": [66, 2, 94, 30], "texture": 0},
        "up": {"uv": [66, 2, 94, 30], "texture": 0},
        "down": {"uv": [66, 2, 94, 30], "texture": 0},
        "east": {"uv": [2, 2, 62, 62], "texture": 0},
        "west": {"uv": [2, 2, 62, 62], "texture": 0},
    }
    SHELL_SPINE = uv_box(66, 2, 94, 30)
    SHELL_RIM = uv_box(98, 2, 126, 30)
    SHELL_WHORL_SIDE = {
        "north": {"uv": [98, 2, 126, 30], "texture": 0},
        "south": {"uv": [98, 2, 126, 30], "texture": 0},
        "up": {"uv": [98, 2, 126, 30], "texture": 0},
        "down": {"uv": [98, 2, 126, 30], "texture": 0},
        "east": {"uv": [14, 14, 50, 50], "texture": 0},
        "west": {"uv": [14, 14, 50, 50], "texture": 0},
    }

    BODY = {
        "north": {"uv": [2, 66, 30, 94], "texture": 0},
        "south": {"uv": [2, 66, 30, 94], "texture": 0},
        "east": {"uv": [2, 66, 30, 94], "texture": 0},
        "west": {"uv": [2, 66, 30, 94], "texture": 0},
        "up": {"uv": [2, 66, 30, 94], "texture": 0},
        "down": {"uv": [98, 66, 126, 94], "texture": 0},
    }
    FOOT = {
        "north": {"uv": [34, 66, 62, 94], "texture": 0},
        "south": {"uv": [34, 66, 62, 94], "texture": 0},
        "east": {"uv": [34, 66, 62, 94], "texture": 0},
        "west": {"uv": [34, 66, 62, 94], "texture": 0},
        "up": {"uv": [2, 66, 30, 94], "texture": 0},
        "down": {"uv": [98, 66, 126, 94], "texture": 0},
    }
    HELMET = uv_box(66, 34, 94, 62)
    HELMET_CREST = uv_box(98, 34, 126, 62)
    EYE = {
        "north": {"uv": [66, 66, 94, 94], "texture": 0},
        "south": {"uv": [2, 66, 30, 94], "texture": 0},
        "east": {"uv": [66, 66, 94, 94], "texture": 0},
        "west": {"uv": [66, 66, 94, 94], "texture": 0},
        "up": {"uv": [2, 66, 30, 94], "texture": 0},
        "down": {"uv": [2, 66, 30, 94], "texture": 0},
    }
    MOUTH = uv_box(2, 98, 30, 126)

    g_root = add_group("root", [0, 0, 0])
    g_body = add_group("body", [0, 2, 0])
    g_head = add_group("head", [0, 7.0, -11.0])
    g_helmet = add_group("helmet", [0, 10.5, -13.0])
    g_shell = add_group("shell", [0, 12.5, 5.0])
    g_tail = add_group("tail", [0, 2.0, 12.5])

    # ---- 1. Muscular Turquoise Snail Body & Flared Foot (z = -17.5 .. +20.0) ----
    body_children = [
        # Heavy ground-hugging gastropod foot pad
        add_cube("foot_base_mid", [-6.5, 0.0, -11.5], [6.5, 2.2, 11.5], FOOT),
        add_cube("foot_base_front", [-5.7, 0.0, -16.8], [5.7, 2.0, -11.0], FOOT),
        add_cube("foot_base_rear", [-5.2, 0.0, 11.0], [5.2, 1.9, 14.2], FOOT),
        # Flared undulating foot rim folds along left & right flanks
        add_cube("foot_skirt_l1", [-7.4, 0.0, -9.5], [-6.1, 1.5, -2.5], FOOT),
        add_cube("foot_skirt_l2", [-7.6, 0.0, -3.0], [-6.1, 1.7, 5.0], FOOT),
        add_cube("foot_skirt_l3", [-6.8, 0.0, 4.5], [-5.6, 1.4, 11.2], FOOT),
        add_cube("foot_skirt_r1", [6.1, 0.0, -9.5], [7.4, 1.5, -2.5], FOOT),
        add_cube("foot_skirt_r2", [6.1, 0.0, -3.0], [7.6, 1.7, 5.0], FOOT),
        add_cube("foot_skirt_r3", [5.6, 0.0, 4.5], [6.8, 1.4, 11.2], FOOT),
        # Thick fleshy turquoise upper body mantle bridging cleanly into shell & neck
        add_cube("mantle_mid", [-5.7, 2.0, -10.5], [5.7, 6.2, 10.5], BODY),
        add_cube("mantle_neck_bridge", [-5.1, 2.6, -12.8], [5.1, 8.6, -5.2], BODY, origin=[0, 5.6, -9.0], rot=[-12, 0, 0]),
    ]

    # Tapered muscular turquoise tail extending cleanly behind the shell
    tail_children = [
        add_cube("tail_seg1", [-4.3, 0.0, 13.0], [4.3, 3.6, 16.5], BODY),
        add_cube("tail_seg2", [-2.9, 0.0, 16.0], [2.9, 2.5, 19.0], FOOT),
        add_cube("tail_tip", [-1.6, 0.0, 18.6], [1.6, 1.5, 20.6], FOOT),
    ]

    # ---- 2. Turquoise Front Head, Lower Feelers & Bold Piercing Yellow Eyes ----
    head_children = [
        # Muscular rising turquoise head & brow base
        add_cube("head_core", [-4.9, 2.0, -17.2], [4.9, 8.8, -10.4], BODY),
        add_cube("head_snout", [-4.2, 1.8, -18.8], [4.2, 6.8, -16.6], BODY),
        # Tucked dark-teal mouth / mandible recess at bottom front
        add_cube("mouth_recess", [-2.6, 1.3, -19.05], [2.6, 3.3, -18.0], MOUTH),
        # Two curved turquoise lower feelers / sensory palps
        add_cube("feeler_l", [-4.4, 1.4, -21.0], [-3.0, 2.6, -18.2], BODY, origin=[-3.7, 2.0, -18.6], rot=[10, 18, 0]),
        add_cube("feeler_r", [3.0, 1.4, -21.0], [4.4, 2.6, -18.2], BODY, origin=[3.7, 2.0, -18.6], rot=[10, -18, 0]),

        # Short muscular turquoise eye stalks jutting forward-outward from the upper cheeks
        add_cube("eye_stalk_l", [-5.8, 5.8, -18.2], [-3.6, 8.2, -15.2], BODY, origin=[-4.7, 7.0, -16.7], rot=[0, 10, 0]),
        add_cube("eye_stalk_r", [3.6, 5.8, -18.2], [5.8, 8.2, -15.2], BODY, origin=[4.7, 7.0, -16.7], rot=[0, -10, 0]),
        # PIERCING GLOWING YELLOW EYES — wide open, unobstructed, glaring fiercely from beneath the helmet brow!
        add_cube("eye_l", [-6.45, 5.9, -20.25], [-3.55, 8.8, -17.35], EYE, origin=[-5.0, 7.35, -18.8], rot=[0, 6, 0]),
        add_cube("eye_r", [3.55, 5.9, -20.25], [6.45, 8.8, -17.35], EYE, origin=[5.0, 7.35, -18.8], rot=[0, -6, 0]),
    ]

    # ---- 3. Sculpted Dark Green Battering-Ram Helmet on Top of Body's Front ----
    # Clean, unified, unmistakable armored juggernaut helmet curving smoothly forward & downward into a tremor-slamming ram!
    helmet_children = [
        # Heavy domed main helmet shell crowning the entire top of the front body/head
        add_cube("helm_crown_main", [-5.8, 9.2, -17.8], [5.8, 13.0, -10.0], HELMET, origin=[0, 11.1, -13.9], rot=[-8, 0, 0]),
        # Beveled upper dome cap giving the helmet a smooth curved juggernaut silhouette
        add_cube("helm_crown_top", [-4.6, 12.2, -16.8], [4.6, 14.2, -10.6], HELMET, origin=[0, 13.2, -13.7], rot=[-10, 0, 0]),
        # Armored brow overhang / visor curving cleanly ABOVE the piercing yellow eyes
        add_cube("helm_brow_visor", [-6.5, 9.2, -20.4], [6.5, 11.6, -16.2], HELMET, origin=[0, 10.4, -18.3], rot=[-18, 0, 0]),
        # Massive central reinforced battering-ram crest & blunt ground-slamming nose prow!
        add_cube("helm_keel_spine", [-2.1, 13.2, -17.8], [2.1, 15.6, -10.2], HELMET_CREST, origin=[0, 14.4, -14.0], rot=[-12, 0, 0]),
        add_cube("helm_ram_bridge", [-2.5, 8.6, -21.8], [2.5, 12.2, -17.2], HELMET_CREST, origin=[0, 10.4, -19.5], rot=[-28, 0, 0]),
        add_cube("helm_ram_head", [-2.3, 6.0, -22.8], [2.3, 9.6, -19.4], HELMET_CREST, origin=[0, 7.8, -21.1], rot=[-36, 0, 0]),
        # Swept armored cheek-plates framing the rear sides of the head (behind the yellow eyes)
        add_cube("helm_cheek_l", [-6.2, 5.4, -15.6], [-4.8, 9.8, -10.2], HELMET, origin=[-5.5, 7.6, -12.9], rot=[-4, 0, -5]),
        add_cube("helm_cheek_r", [4.8, 5.4, -15.6], [6.2, 9.8, -10.2], HELMET, origin=[5.5, 7.6, -12.9], rot=[-4, 0, 5]),
        # Layered dark-green rear neck guard (nape collar) bridging cleanly back toward the bright green shell
        add_cube("helm_nape_guard", [-5.9, 8.4, -10.6], [5.9, 12.6, -6.8], HELMET, origin=[0, 10.5, -8.7], rot=[10, 0, 0]),
        add_cube("helm_nape_crest", [-1.9, 12.0, -10.4], [1.9, 14.2, -6.8], HELMET_CREST, origin=[0, 13.1, -8.6], rot=[10, 0, 0]),
    ]

    # ---- 4. Massive Bright Green Spiral Shell (Clean rounded coil + sleek dorsal armor ridges) ----
    shell_children = [
        # Clean flared shell aperture rim hugging the turquoise shoulder seamlessly
        add_cube("shell_aperture_top", [-6.9, 9.0, -6.2], [6.9, 13.2, -2.6], SHELL_RIM, origin=[0, 11.1, -4.4], rot=[-22, 0, 0]),
        add_cube("shell_aperture_l", [-7.5, 4.4, -5.2], [-5.2, 10.8, -2.2], SHELL_RIM, origin=[-6.4, 7.6, -3.7], rot=[-10, 10, 0]),
        add_cube("shell_aperture_r", [5.2, 4.4, -5.2], [7.5, 10.8, -2.2], SHELL_RIM, origin=[6.4, 7.6, -3.7], rot=[-10, -10, 0]),

        # Massive coiled bright-green main spiral drum (with hand-painted emerald spiral on left & right faces!)
        add_cube("shell_core_main", [-7.4, 5.0, -3.4], [7.4, 20.6, 13.0], SHELL_SPIRAL, origin=[0, 12.8, 4.8], rot=[-12, 0, 0]),
        # Smooth octagonal bevel wrap giving a lush rounded giant snail shell profile
        add_cube("shell_top_crown", [-6.6, 19.6, -1.6], [6.6, 23.0, 11.2], SHELL_SPINE, origin=[0, 21.3, 4.8], rot=[-12, 0, 0]),
        add_cube("shell_top_front", [-6.7, 16.4, -5.4], [6.7, 21.0, 0.8], SHELL_SPINE, origin=[0, 18.7, -2.3], rot=[-38, 0, 0]),
        add_cube("shell_top_back", [-6.5, 15.8, 9.8], [6.5, 20.8, 15.6], SHELL_SPINE, origin=[0, 18.3, 12.7], rot=[30, 0, 0]),
        add_cube("shell_back_curve", [-6.6, 7.0, 11.8], [6.6, 17.6, 16.4], SHELL_SPINE, origin=[0, 12.3, 14.1], rot=[-12, 0, 0]),
        add_cube("shell_lower_back", [-6.1, 3.8, 10.2], [6.1, 8.6, 15.2], SHELL_SPINE, origin=[0, 6.2, 12.7], rot=[26, 0, 0]),

        # Layered protruding 3D spiral whorls on both flanks
        add_cube("shell_whorl_l1", [-9.0, 7.4, -0.8], [-7.2, 18.2, 10.4], SHELL_WHORL_SIDE, origin=[-8.1, 12.8, 4.8], rot=[-12, 0, 0]),
        add_cube("shell_whorl_l2", [-10.2, 9.6, 1.4], [-8.8, 16.0, 8.2], SHELL_WHORL_SIDE, origin=[-9.5, 12.8, 4.8], rot=[-12, 0, 0]),
        add_cube("shell_apex_l", [-11.0, 11.2, 3.1], [-10.0, 14.4, 6.5], SHELL_RIM, origin=[-10.5, 12.8, 4.8], rot=[-12, 0, 0]),

        add_cube("shell_whorl_r1", [7.2, 7.4, -0.8], [9.0, 18.2, 10.4], SHELL_WHORL_SIDE, origin=[8.1, 12.8, 4.8], rot=[-12, 0, 0]),
        add_cube("shell_whorl_r2", [8.8, 9.6, 1.4], [10.2, 16.0, 8.2], SHELL_WHORL_SIDE, origin=[9.5, 12.8, 4.8], rot=[-12, 0, 0]),
        add_cube("shell_apex_r", [10.0, 11.2, 3.1], [11.0, 14.4, 6.5], SHELL_RIM, origin=[10.5, 12.8, 4.8], rot=[-12, 0, 0]),

        # Sleek, wide, low-profile bright-green armored carapace ribs arching along the shell spine
        add_cube("shell_rib_1", [-3.2, 19.6, -4.4], [3.2, 21.4, -1.0], SHELL_RIM, origin=[0, 20.5, -2.7], rot=[-36, 0, 0]),
        add_cube("shell_rib_2", [-3.4, 22.3, 0.8], [3.4, 24.1, 4.8], SHELL_RIM, origin=[0, 23.2, 2.8], rot=[-12, 0, 0]),
        add_cube("shell_rib_3", [-3.2, 21.4, 6.4], [3.2, 23.2, 10.2], SHELL_RIM, origin=[0, 22.3, 8.3], rot=[14, 0, 0]),
        add_cube("shell_rib_4", [-3.0, 17.6, 12.0], [3.0, 19.5, 15.6], SHELL_RIM, origin=[0, 18.5, 13.8], rot=[46, 0, 0]),
        add_cube("shell_rib_5", [-2.6, 11.4, 14.8], [2.6, 14.2, 17.2], SHELL_RIM, origin=[0, 12.8, 16.0], rot=[76, 0, 0]),
    ]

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
                            "uuid": g_head["uuid"],
                            "isOpen": True,
                            "children": head_children
                            + [
                                {
                                    "uuid": g_helmet["uuid"],
                                    "isOpen": True,
                                    "children": helmet_children,
                                }
                            ],
                        },
                        {
                            "uuid": g_shell["uuid"],
                            "isOpen": True,
                            "children": shell_children,
                        },
                        {
                            "uuid": g_tail["uuid"],
                            "isOpen": True,
                            "children": tail_children,
                        },
                    ],
                }
            ],
        }
    ]

    return {
        "meta": {"format_version": "4.10", "model_format": "free", "box_uv": False},
        "name": "cochlea_biloricata",
        "model_identifier": "cochlea_biloricata",
        "resolution": {"width": TEX_W, "height": TEX_H},
        "elements": elements,
        "groups": groups,
        "outliner": outliner,
        "textures": [
            {
                "id": "0",
                "name": "cochlea_biloricata.png",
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
