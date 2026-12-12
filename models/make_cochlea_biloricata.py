#!/usr/bin/env python3
"""
Generates models/cochlea_biloricata.bbmodel — Page 2 of Shangapallia Monsters:
  Cochlea biloricata ("Double-Armored Snail")

Refined v4 sculptural Blockbench design (faces -Z north):
- Smooth bright-green coiled spiral shell with nested 3D flank whorls, contoured dorsal ridges,
  and crisp 2x2 pixel-art emerald spiral
- Longer, slimmer, flexible turquoise gastropod body with an articulated 2-segment rising neck
  (built for rearing up and violently shoving its helmeted head into the ground to create tremors!),
  graceful flared foot rim, curved lower feelers, and sleek tapered tail
- True 3D ROUND piercing yellow eyes (beveled orbs, zero square corners!) with dark pinpoint pupils
- Comical slightly-oversized dark-green kid's bike/skate helmet sitting atop the slimmer head:
  plump rounded mushroom dome, classic front helmet sun-brim, air-vent slots, and dark-green chin strap & buckle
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
    rng = random.Random(4806)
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

    # ---- (0, 0, 64, 64): Bright Green Shell Side — Crisp Chunky Pixel-Art Spiral Carapace ----
    cx, cy = 16.0, 16.0
    for gy in range(32):
        for gx in range(32):
            dx = gx + 0.5 - cx
            dy = gy + 0.5 - cy
            r = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            spiral_phase = (r * 0.21 - (ang + math.pi) / (2.0 * math.pi) * 1.0) % 1.0
            noise = rng.randint(-5, 5)

            cr, cg, cb = 54, 218, 76
            light = (-dx * 0.45 - dy * 0.55) / 16.0
            cr += int(light * 22)
            cg += int(light * 26)
            cb += int(light * 16)

            if spiral_phase < 0.19 or spiral_phase > 0.93:
                cr, cg, cb = 16, 108, 34
            elif 0.19 <= spiral_phase < 0.36:
                cr, cg, cb = 122, 250, 124
            elif r > 14.2:
                cr -= 18
                cg -= 30
                cb -= 14

            if r < 2.1:
                cr, cg, cb = 18, 122, 38
            elif r < 3.4:
                cr, cg, cb = 132, 252, 130

            col = (clamp(cr + noise), clamp(cg + noise), clamp(cb + noise), 255)
            for oy in range(2):
                for ox in range(2):
                    px[gx * 2 + ox, gy * 2 + oy] = col

    # ---- (64, 0, 32, 32): Bright Green Shell Outer Arch Band ----
    fill_noisy(64, 0, 32, 32, (58, 222, 78), 7, stripes_y=8)
    for y in range(0, 32):
        for x in range(74, 86):
            r, g, b, _ = px[x, y]
            px[x, y] = (clamp(r + 36), clamp(g + 26), clamp(b + 28), 255)
        for x in (64, 65, 94, 95):
            r, g, b, _ = px[x, y]
            px[x, y] = (clamp(r - 24), clamp(g - 42), clamp(b - 20), 255)
        if y % 8 == 1:
            for x in range(66, 94):
                r, g, b, _ = px[x, y]
                px[x, y] = (clamp(r + 22), clamp(g + 18), clamp(b + 16), 255)

    # ---- (96, 0, 32, 32): Bright Green Shell Rim / Aperture Lip & Sleek Dorsal Ribs ----
    fill_noisy(96, 0, 32, 32, (102, 244, 110), 6)
    for y in range(0, 32):
        for x in range(96, 128):
            if y < 2 or y > 29 or x < 98 or x > 125:
                px[x, y] = (28, 146, 44, 255)
            elif y == 2 or x == 98:
                px[x, y] = (158, 255, 152, 255)

    # ---- (0, 64, 32, 32): Rich Saturated Turquoise Snail Body Skin ----
    fill_noisy(0, 64, 32, 32, (32, 198, 190), 7)
    for _ in range(55):
        mx, my = rng.randint(1, 30), rng.randint(65, 94)
        px[mx, my] = (18, 152, 148, 255)
        if mx + 1 < 31:
            px[mx + 1, my] = (72, 226, 218, 255)
    for y in range(64, 96, 6):
        for x in range(0, 32):
            if rng.random() < 0.65:
                r, g, b, _ = px[x, y]
                px[x, y] = (clamp(r - 10), clamp(g - 16), clamp(b - 14), 255)

    # ---- (32, 64, 32, 32): Deeper Turquoise Muscular Foot Skirt & Aqua Slime Rim ----
    fill_noisy(32, 64, 32, 32, (20, 152, 148), 6, stripes_x=5)
    for y in range(89, 96):
        for x in range(32, 64):
            d = rng.randint(-5, 5)
            px[x, y] = (clamp(124 + d), clamp(238 + d), clamp(228 + d), 255)

    # ---- (64, 32, 32, 32): Comical Dark-Green Kid's Helmet Shell (Smooth glossy dome + helmet vents!) ----
    fill_noisy(64, 32, 32, 32, (24, 86, 44), 4)
    for y in range(35, 42):
        for x in range(70, 90):
            r, g, b, _ = px[x, y]
            px[x, y] = (clamp(r + 22), clamp(g + 38), clamp(b + 24), 255)
    for y in range(60, 64):
        for x in range(64, 96):
            px[x, y] = (12, 46, 23, 255)
    # Comical kid's bike-helmet oval vent holes!
    for vx, vy, vw, vh in [(71, 46, 5, 8), (83, 46, 5, 8)]:
        for y in range(vy, vy + vh):
            for x in range(vx, vx + vw):
                if (x == vx or x == vx + vw - 1) and (y == vy or y == vy + vh - 1):
                    px[x, y] = (46, 118, 66, 255)
                else:
                    px[x, y] = (9, 30, 16, 255)
    for sx, sy in [(68, 56), (69, 56), (86, 55), (87, 56)]:
        px[sx, sy] = (92, 146, 102, 255)

    # ---- (96, 32, 32, 32): Smooth Dark-Green Kid's Helmet Dome / Brim ----
    fill_noisy(96, 32, 32, 32, (20, 76, 38), 4)
    for x in range(96, 128):
        px[x, 32] = (42, 114, 62, 255)
        px[x, 62] = (11, 42, 21, 255)
        px[x, 63] = (9, 34, 17, 255)
    for y in range(37, 45):
        for x in range(104, 120):
            r, g, b, _ = px[x, y]
            px[x, y] = (clamp(r + 20), clamp(g + 34), clamp(b + 22), 255)
    for y in range(33, 62):
        for x in range(110, 114):
            r, g, b, _ = px[x, y]
            px[x, y] = (clamp(r + 14), clamp(g + 26), clamp(b + 14), 255)

    # ---- (64, 64, 32, 32): ROUND PIERCING YELLOW EYE FRONT (Pure luminous yellow + crisp round dark pupil!) ----
    for y in range(64, 96):
        for x in range(64, 96):
            dx = (x - 79.5) / 16.0
            dy = (y - 79.5) / 16.0
            dist = math.hypot(dx, dy)
            if dist > 0.78:
                px[x, y] = (234, 184, 14, 255)
            elif dist > 0.42:
                px[x, y] = (255, 234, 28, 255)
            else:
                px[x, y] = (255, 248, 126, 255)
    for y in range(72, 88):
        for x in range(72, 88):
            if math.hypot(x - 79.5, y - 79.5) <= 4.3:
                px[x, y] = (14, 10, 8, 255)
    for y in range(74, 78):
        for x in range(74, 78):
            px[x, y] = (255, 255, 250, 255)
    px[84, 84] = (255, 254, 224, 255)
    px[85, 84] = (255, 254, 224, 255)

    # ---- (96, 96, 32, 32): Pure Yellow Eyeball Sides ----
    fill_noisy(96, 96, 32, 32, (246, 212, 22), 5)
    for y in range(96, 128):
        for x in range(96, 128):
            if y < 100 or y > 123 or x < 100 or x > 123:
                px[x, y] = (224, 174, 14, 255)

    # ---- (96, 64, 32, 32): Pale Aqua Belly / Underside Sole ----
    fill_noisy(96, 64, 32, 32, (112, 232, 222), 5, stripes_y=4)

    # ---- (0, 96, 32, 32): Deep Teal Ventral Mouth / Jaw ----
    fill_noisy(0, 96, 32, 32, (12, 66, 64), 4)
    for y in range(106, 118):
        for x in range(6, 26):
            px[x, y] = (12, 32, 30, 255)

    # ---- (32, 96, 32, 32): Kid's Helmet Chin-Strap & Buckle ----
    fill_noisy(32, 96, 32, 32, (18, 56, 32), 4, stripes_y=3)
    for y in range(108, 116):
        for x in range(40, 56):
            px[x, y] = (52, 86, 58, 255)
    for y in range(110, 114):
        for x in range(44, 52):
            px[x, y] = (14, 34, 20, 255)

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
    SHELL_ARCH = uv_box(66, 2, 94, 30)
    SHELL_RIM = uv_box(98, 2, 126, 30)
    SHELL_WHORL_SIDE = {
        "north": {"uv": [98, 2, 126, 30], "texture": 0},
        "south": {"uv": [98, 2, 126, 30], "texture": 0},
        "up": {"uv": [98, 2, 126, 30], "texture": 0},
        "down": {"uv": [98, 2, 126, 30], "texture": 0},
        "east": {"uv": [10, 10, 54, 54], "texture": 0},
        "west": {"uv": [10, 10, 54, 54], "texture": 0},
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
    HELMET_VENTED = {
        "north": {"uv": [66, 34, 94, 62], "texture": 0},
        "south": {"uv": [98, 34, 126, 62], "texture": 0},
        "east": {"uv": [66, 34, 94, 62], "texture": 0},
        "west": {"uv": [66, 34, 94, 62], "texture": 0},
        "up": {"uv": [66, 34, 94, 62], "texture": 0},
        "down": {"uv": [98, 34, 126, 62], "texture": 0},
    }
    HELMET_SMOOTH = uv_box(98, 34, 126, 62)
    STRAP = uv_box(34, 98, 62, 126)

    EYE_FRONT = {
        "north": {"uv": [64, 64, 96, 96], "texture": 0},
        "south": {"uv": [98, 98, 126, 126], "texture": 0},
        "east": {"uv": [98, 98, 126, 126], "texture": 0},
        "west": {"uv": [98, 98, 126, 126], "texture": 0},
        "up": {"uv": [98, 98, 126, 126], "texture": 0},
        "down": {"uv": [98, 98, 126, 126], "texture": 0},
    }
    EYE_ORB = uv_box(98, 98, 126, 126)
    MOUTH = uv_box(2, 98, 30, 126)

    # Articulated hierarchy ready for future ground-shove tremor animation:
    # root -> body -> neck_base -> neck_upper -> head -> helmet
    #              -> shell
    #              -> tail
    g_root = add_group("root", [0, 0, 0])
    g_body = add_group("body", [0, 2, 0])
    g_neck_base = add_group("neck_base", [0, 3.2, -7.0])
    g_neck_upper = add_group("neck_upper", [0, 5.2, -14.5])
    g_head = add_group("head", [0, 7.6, -20.5])
    g_helmet = add_group("helmet", [0, 10.6, -21.5])
    g_shell = add_group("shell", [0, 11.4, 5.2])
    g_tail = add_group("tail", [0, 1.8, 13.5])

    # ---- 1. Longer, Slimmer Turquoise Snail Body & Sleek Foot (z = -25.5 .. +24.5) ----
    body_children = [
        # Slim ground-hugging gastropod foot running smoothly under the shell
        add_cube("foot_mid", [-4.6, 0.0, -8.5], [4.6, 1.9, 13.8], FOOT),
        # Soft thin undulating foot skirt rim on left & right flanks
        add_cube("skirt_l1", [-5.3, 0.0, -6.5], [-4.4, 1.2, 1.5], FOOT),
        add_cube("skirt_l2", [-5.4, 0.0, 1.0], [-4.4, 1.3, 9.5], FOOT),
        add_cube("skirt_r1", [4.4, 0.0, -6.5], [5.3, 1.2, 1.5], FOOT),
        add_cube("skirt_r2", [4.4, 0.0, 1.0], [5.4, 1.3, 9.5], FOOT),
        # Slimmer muscular turquoise mantle & dorsal saddle seating the giant bright-green shell
        add_cube("mantle_body", [-4.0, 1.8, -7.8], [4.0, 5.6, 12.6], BODY),
        add_cube("mantle_saddle", [-4.3, 4.8, -4.5], [4.3, 8.6, 9.6], BODY),
    ]

    # Articulated Segment 1 of the long slim neck (emerges smoothly forward from under the shell!)
    neck_base_children = [
        add_cube("foot_front_1", [-4.2, 0.0, -15.8], [4.2, 1.8, -8.0], FOOT),
        add_cube("skirt_front_l", [-4.8, 0.0, -14.8], [-4.0, 1.1, -7.2], FOOT),
        add_cube("skirt_front_r", [4.0, 0.0, -14.8], [4.8, 1.1, -7.2], FOOT),
        add_cube("neck_seg1", [-3.5, 1.7, -15.6], [3.5, 5.8, -7.0], BODY, origin=[0, 3.8, -11.3], rot=[5, 0, 0]),
    ]

    # Articulated Segment 2 of the long slim rising neck (gives real reach & hammer leverage for shoving!)
    neck_upper_children = [
        add_cube("foot_front_2", [-3.7, 0.0, -25.2], [3.7, 1.7, -15.2], FOOT),
        add_cube("neck_seg2", [-3.2, 1.6, -21.6], [3.2, 7.0, -14.4], BODY, origin=[0, 4.3, -18.0], rot=[10, 0, 0]),
        # Slim rising throat sweep smoothly into the head
        add_cube("neck_throat", [-3.1, 3.2, -24.2], [3.1, 8.6, -18.4], BODY, origin=[0, 5.9, -21.3], rot=[14, 0, 0]),
    ]

    # Smoothly tapered slim turquoise snail tail behind the shell
    tail_children = [
        add_cube("tail_seg1", [-3.5, 0.0, 13.0], [3.5, 3.1, 17.0], BODY),
        add_cube("tail_seg2", [-2.6, 0.0, 16.5], [2.6, 2.2, 20.2], FOOT),
        add_cube("tail_seg3", [-1.6, 0.0, 19.8], [1.6, 1.4, 22.8], FOOT),
        add_cube("tail_tip", [-0.8, 0.0, 22.4], [0.8, 0.8, 24.6], FOOT),
    ]

    # ---- 2. Slimmer Turquoise Head, Curved Feelers & TRUE 3D ROUND YELLOW EYES ----
    head_children = [
        # Slimmer rounded turquoise snail head perched proudly at the end of the long neck
        add_cube("head_core", [-3.6, 3.4, -25.4], [3.6, 9.6, -19.6], BODY),
        add_cube("head_snout", [-3.2, 2.4, -26.4], [3.2, 6.0, -24.8], BODY),
        add_cube("mouth_fold", [-1.8, 2.6, -26.6], [1.8, 3.9, -25.8], MOUTH),
        # Graceful slender curved turquoise feelers / palps
        add_cube("feeler_l1", [-3.4, 2.8, -28.0], [-2.5, 3.7, -25.8], BODY, origin=[-2.95, 3.25, -26.0], rot=[8, 16, 0]),
        add_cube("feeler_l2", [-4.0, 2.2, -29.8], [-3.2, 3.0, -27.7], FOOT, origin=[-3.6, 2.6, -27.9], rot=[16, 24, 0]),
        add_cube("feeler_r1", [2.5, 2.8, -28.0], [3.4, 3.7, -25.8], BODY, origin=[2.95, 3.25, -26.0], rot=[8, -16, 0]),
        add_cube("feeler_r2", [3.2, 2.2, -29.8], [4.0, 3.0, -27.7], FOOT, origin=[3.6, 2.6, -27.9], rot=[16, -24, 0]),
    ]

    # Build each eye as a TRUE 3D ROUNDED YELLOW ORB (genuinely circular & bulging, zero square corners!)
    def add_round_eye(side: str, ex: float, ey: float, ez: float, yaw: float) -> list[str]:
        o = [ex, ey, ez]
        r = [0, yaw, 0]
        return [
            add_cube(f"eye_{side}_front", [ex - 1.05, ey - 1.05, ez - 1.25], [ex + 1.05, ey + 1.05, ez + 0.95], EYE_FRONT, origin=o, rot=r),
            add_cube(f"eye_{side}_wide", [ex - 1.42, ey - 0.78, ez - 0.98], [ex + 1.42, ey + 0.78, ez + 1.05], EYE_ORB, origin=o, rot=r),
            add_cube(f"eye_{side}_tall", [ex - 0.78, ey - 1.42, ez - 0.98], [ex + 0.78, ey + 1.42, ez + 1.05], EYE_ORB, origin=o, rot=r),
            add_cube(f"eye_{side}_mid", [ex - 1.22, ey - 1.22, ez - 0.80], [ex + 1.22, ey + 1.22, ez + 0.92], EYE_ORB, origin=o, rot=r),
        ]

    head_children.extend(add_round_eye("l", -2.2, 7.6, -25.8, 12))
    head_children.extend(add_round_eye("r", 2.2, 7.6, -25.8, -12))

    # ---- 3. Comical Oversized Dark-Green Kid's Bike / Skate Helmet on Top of Slimmer Head ----
    # Slightly oversized plump rounded mushroom-dome kids' helmet — hilarious on the slim neck & built to smash earth!
    helmet_children = [
        # Chunky rounded lower helmet shell rim (comically wider than the slim snail head!)
        add_cube("helm_rim_band", [-5.0, 9.5, -26.4], [5.0, 11.6, -18.2], HELMET_SMOOTH),
        # Plump beveled main mushroom dome (with classic painted kid's helmet air-vent slots!)
        add_cube("helm_dome_mid", [-4.6, 11.4, -26.0], [4.6, 13.8, -18.6], HELMET_VENTED),
        # Soft rounded upper dome crown
        add_cube("helm_dome_upper", [-3.6, 13.6, -25.0], [3.6, 15.1, -19.5], HELMET_SMOOTH),
        # Cute rounded top cap completing the classic bicycle-helmet mushroom curve!
        add_cube("helm_dome_top", [-2.4, 14.9, -23.9], [2.4, 15.9, -20.5], HELMET_SMOOTH),
        # Rounded rear back-of-head bumper curve
        add_cube("helm_rear_curve", [-4.4, 8.9, -18.8], [4.4, 12.6, -17.3], HELMET_SMOOTH, origin=[0, 10.75, -18.05], rot=[12, 0, 0]),
        # Classic little rounded kid's bike-helmet front sun-visor brim sticking comically over the eyes!
        add_cube("helm_front_brim", [-4.3, 9.4, -28.2], [4.3, 10.3, -26.0], HELMET_SMOOTH, origin=[0, 9.85, -27.1], rot=[-10, 0, 0]),
        add_cube("helm_front_brim_tip", [-3.2, 9.25, -29.0], [3.2, 9.95, -27.8], HELMET_SMOOTH, origin=[0, 9.6, -28.4], rot=[-14, 0, 0]),
        # Comical dark-green chin straps running down the slim turquoise cheeks + little snap buckle under chin!
        add_cube("helm_strap_l", [-4.05, 3.2, -23.2], [-3.55, 9.7, -22.2], STRAP),
        add_cube("helm_strap_r", [3.55, 3.2, -23.2], [4.05, 9.7, -22.2], STRAP),
        add_cube("helm_strap_chin", [-3.85, 2.95, -23.2], [3.85, 3.45, -22.2], STRAP),
        add_cube("helm_strap_buckle", [-0.85, 2.8, -23.45], [0.85, 3.6, -22.05], STRAP),
    ]

    # ---- 4. Massive Bright-Green Coiled Spiral Shell (Even grander behind the slim elongated body!) ----
    shell_children = []
    sc_y, sc_z = 11.4, 5.2
    shell_r = 9.0
    shell_half_w = 6.7
    seg_thick = 3.2
    seg_len = 5.65

    arch_angles = [-76, -44, -12, 20, 52, 84, 116, 148, 178]
    for idx, deg in enumerate(arch_angles):
        rad = math.radians(deg)
        rm = shell_r - seg_thick * 0.45
        cy_s = sc_y + math.cos(rad) * rm
        cz_s = sc_z + math.sin(rad) * rm
        w = shell_half_w - idx * 0.10
        shell_children.append(
            add_cube(
                f"shell_arch_{idx}",
                [-w, cy_s - seg_thick * 0.5, cz_s - seg_len * 0.5],
                [w, cy_s + seg_thick * 0.5, cz_s + seg_len * 0.5],
                SHELL_ARCH,
                origin=[0, cy_s, cz_s],
                rot=[deg, 0, 0],
            )
        )
        if 1 <= idx <= 6:
            rr = shell_r + 0.35
            ry_s = sc_y + math.cos(rad) * rr
            rz_s = sc_z + math.sin(rad) * rr
            shell_children.append(
                add_cube(
                    f"shell_rib_{idx}",
                    [-2.3, ry_s - 0.55, rz_s - 1.5],
                    [2.3, ry_s + 0.55, rz_s + 1.5],
                    SHELL_RIM,
                    origin=[0, ry_s, rz_s],
                    rot=[deg, 0, 0],
                )
            )

    inner_r = 6.15
    shell_children.extend([
        add_cube(
            "shell_drum_a",
            [-shell_half_w - 0.12, sc_y - inner_r, sc_z - inner_r],
            [shell_half_w + 0.12, sc_y + inner_r, sc_z + inner_r],
            SHELL_SPIRAL,
            origin=[0, sc_y, sc_z],
            rot=[-12, 0, 0],
        ),
        add_cube(
            "shell_drum_b",
            [-shell_half_w + 0.18, sc_y - inner_r, sc_z - inner_r],
            [shell_half_w - 0.18, sc_y + inner_r, sc_z + inner_r],
            SHELL_ARCH,
            origin=[0, sc_y, sc_z],
            rot=[33, 0, 0],
        ),
    ])

    for side_name, sign in (("l", -1), ("r", 1)):
        for step_i, (x_in, x_out, wr, ang) in enumerate([
            (6.6, 8.0, 5.1, -12),
            (7.8, 9.1, 3.3, 22),
            (8.9, 9.9, 1.7, -12),
        ]):
            x0, x1 = (sign * x_out, sign * x_in) if sign < 0 else (sign * x_in, sign * x_out)
            mat = SHELL_RIM if step_i == 2 else SHELL_WHORL_SIDE
            shell_children.append(
                add_cube(
                    f"shell_whorl_{side_name}{step_i}",
                    [x0, sc_y - wr, sc_z - wr],
                    [x1, sc_y + wr, sc_z + wr],
                    mat,
                    origin=[(x0 + x1) * 0.5, sc_y, sc_z],
                    rot=[ang, 0, 0],
                )
            )

    shell_children.extend([
        add_cube("shell_collar_top", [-6.4, 8.4, -5.6], [6.4, 11.0, -2.8], SHELL_RIM, origin=[0, 9.7, -4.2], rot=[-44, 0, 0]),
    ])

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
                            "uuid": g_neck_base["uuid"],
                            "isOpen": True,
                            "children": neck_base_children
                            + [
                                {
                                    "uuid": g_neck_upper["uuid"],
                                    "isOpen": True,
                                    "children": neck_upper_children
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
                                        }
                                    ],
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
