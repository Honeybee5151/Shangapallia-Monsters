#!/usr/bin/env python3
"""
Generates models/cochlea_biloricata.bbmodel — Page 2 of Shangapallia Monsters:
  Cochlea biloricata ("Double-Armored Snail")

Refined v2 sculptural Blockbench design (faces -Z north):
- Mathematically-joined smooth curved bright-green coiled spiral shell with nested 3D flank whorls,
  rolled front aperture collar, subtle low-profile dorsal carapace ribs, and crisp pixel-art emerald spiral
- Organic muscular turquoise gastropod body with flared foot skirt, rising neck, curved feelers, and tapered tail
- Bold, unmistakable piercing golden-yellow eyes with razor vertical black slit pupils glaring straight ahead
- Sleek, unified dark-green battering-ram helmet crowning the head with beveled forest-green armor trim,
  angry brow visor, cheek guards, nape collar, and scarred central ground-slamming tremor prow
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
    rng = random.Random(4805)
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
    # Painted at 2x2 Minecraft-pixel resolution (32x32 crisp texels) so the snail spiral reads boldly at every zoom!
    cx, cy = 16.0, 16.0
    for gy in range(32):
        for gx in range(32):
            dx = gx + 0.5 - cx
            dy = gy + 0.5 - cy
            r = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            # Clean bold 2.2-turn spiral coil
            spiral_phase = (r * 0.21 - (ang + math.pi) / (2.0 * math.pi) * 1.0) % 1.0
            noise = rng.randint(-5, 5)

            # Vibrant bright emerald-green base
            cr, cg, cb = 54, 218, 76

            # Soft radial shell shading (lighter upper-left, deeper lower-right)
            light = (-dx * 0.45 - dy * 0.55) / 16.0
            cr += int(light * 22)
            cg += int(light * 26)
            cb += int(light * 16)

            # Bold unmistakable dark-emerald spiral coil seam + bright lime highlight edge
            if spiral_phase < 0.19 or spiral_phase > 0.93:
                cr, cg, cb = 16, 108, 34
            elif 0.19 <= spiral_phase < 0.36:
                cr, cg, cb = 122, 250, 124
            elif r > 14.2:
                cr -= 18
                cg -= 30
                cb -= 14

            # Clean spiral center apex
            if r < 2.1:
                cr, cg, cb = 18, 122, 38
            elif r < 3.4:
                cr, cg, cb = 132, 252, 130

            col = (clamp(cr + noise), clamp(cg + noise), clamp(cb + noise), 255)
            for oy in range(2):
                for ox in range(2):
                    px[gx * 2 + ox, gy * 2 + oy] = col

    # ---- (64, 0, 32, 32): Bright Green Shell Outer Arch Band (Ribbed glossy emerald) ----
    fill_noisy(64, 0, 32, 32, (58, 222, 78), 7, stripes_y=8)
    for y in range(0, 32):
        # Glossy specular highlight strip running along the shell's dorsal crest
        for x in range(74, 86):
            r, g, b, _ = px[x, y]
            px[x, y] = (clamp(r + 36), clamp(g + 26), clamp(b + 28), 255)
        # Subtle darker edge shadow where outer arch meets the side whorls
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
    # Organic gastropod pebbled skin mottling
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

    # ---- (64, 32, 32, 32): Dark Green Helmet Heavy Armor Plating (#18522b with crisp bevel trim!) ----
    fill_noisy(64, 32, 32, 32, (24, 82, 43), 6)
    # Crisp dark-pine outer frame + bright moss-green beveled inner ridge so 3D plates pop cleanly!
    for x in range(64, 96):
        px[x, 32] = (10, 38, 19, 255)
        px[x, 33] = (54, 134, 76, 255)
        px[x, 34] = (40, 108, 60, 255)
        px[x, 62] = (14, 48, 24, 255)
        px[x, 63] = (8, 30, 15, 255)
    for y in range(32, 64):
        px[64, y] = (10, 38, 19, 255)
        px[65, y] = (46, 118, 66, 255)
        px[94, y] = (14, 48, 24, 255)
        px[95, y] = (10, 38, 19, 255)
    # Center plate seam + subtle stone-impact scars
    for y in range(35, 61):
        px[79, y] = (12, 46, 23, 255)
        px[80, y] = (48, 122, 68, 255)
    for sx, sy, slen in [(68, 41, 5), (84, 48, 6), (70, 54, 4), (86, 39, 4)]:
        for k in range(slen):
            px[sx + k, sy + (k // 2)] = (92, 148, 102, 255)

    # ---- (96, 32, 32, 32): Dark Green Helmet Battering Ram & Crest (Reinforced impact face) ----
    fill_noisy(96, 32, 32, 32, (16, 58, 30), 5)
    for x in range(96, 128):
        px[x, 32] = (9, 34, 17, 255)
        px[x, 33] = (56, 132, 76, 255)
        px[x, 63] = (8, 28, 14, 255)
    for y in range(32, 64):
        px[96, y] = (9, 34, 17, 255)
        px[127, y] = (9, 34, 17, 255)
        for x in range(107, 117):
            r, g, b, _ = px[x, y]
            px[x, y] = (clamp(r + 22), clamp(g + 44), clamp(b + 26), 255)
    # Chipped mineral scuff marks on the lower ground-slamming prow edge
    for _ in range(32):
        px[rng.randint(99, 124), rng.randint(51, 61)] = (116, 158, 118, 255)

    # ---- (64, 64, 32, 32): PIERCING YELLOW EYE (Luminous blazing yellow + razor vertical slit pupil!) ----
    # Dark menacing socket border
    fill_noisy(64, 64, 32, 32, (12, 38, 30), 3)
    ecx, ecy = 80.0, 80.0
    for y in range(65, 95):
        for x in range(65, 95):
            dx = (x - ecx) / 14.0
            dy = (y - ecy) / 14.0
            dist = math.hypot(dx, dy)
            if dist < 1.0:
                if dist > 0.86:
                    # Fiery golden-amber outer ring
                    px[x, y] = (242, 176, 10, 255)
                elif dist > 0.45:
                    # Intense piercing bright yellow iris
                    px[x, y] = (255, 236, 22, 255)
                else:
                    # Blazing pale-lemon inner glow around pupil
                    px[x, y] = (255, 252, 136, 255)
    # Narrow fierce predator slit pupil (keeps yellow blazing!)
    for y in range(70, 90):
        half_w = 2.2 * (1.0 - abs(y - 80.0) / 11.2)
        for x in range(76, 85):
            if abs(x - 80.0) <= half_w:
                px[x, y] = (14, 10, 6, 255)
    # Crisp bright specular catch-lights
    for y in range(71, 75):
        for x in range(72, 76):
            px[x, y] = (255, 255, 250, 255)
    px[85, 85] = (255, 254, 218, 255)
    px[86, 85] = (255, 254, 218, 255)

    # ---- (96, 64, 32, 32): Pale Aqua Belly / Underside Sole ----
    fill_noisy(96, 64, 32, 32, (112, 232, 222), 5, stripes_y=4)

    # ---- (0, 96, 32, 32): Deep Teal Ventral Mouth / Jaw ----
    fill_noisy(0, 96, 32, 32, (12, 66, 64), 4)
    for y in range(106, 118):
        for x in range(6, 26):
            px[x, y] = (12, 32, 30, 255)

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
    HELMET = uv_box(66, 34, 94, 62)
    HELMET_CREST = uv_box(98, 34, 126, 62)
    EYE = {
        "north": {"uv": [64, 64, 96, 96], "texture": 0},
        "south": {"uv": [2, 66, 30, 94], "texture": 0},
        "east": {"uv": [2, 66, 30, 94], "texture": 0},
        "west": {"uv": [2, 66, 30, 94], "texture": 0},
        "up": {"uv": [2, 66, 30, 94], "texture": 0},
        "down": {"uv": [2, 66, 30, 94], "texture": 0},
    }
    MOUTH = uv_box(2, 98, 30, 126)

    g_root = add_group("root", [0, 0, 0])
    g_body = add_group("body", [0, 2, 0])
    g_head = add_group("head", [0, 7.0, -13.0])
    g_helmet = add_group("helmet", [0, 10.5, -15.0])
    g_shell = add_group("shell", [0, 13.0, 4.5])
    g_tail = add_group("tail", [0, 2.0, 12.0])

    # ---- 1. Organic Muscular Turquoise Snail Body & Flared Foot ----
    body_children = [
        # Ground-hugging muscular gastropod foot pad
        add_cube("foot_mid", [-6.2, 0.0, -12.5], [6.2, 2.2, 11.2], FOOT),
        add_cube("foot_front", [-5.4, 0.0, -18.2], [5.4, 2.0, -12.0], FOOT),
        add_cube("foot_rear", [-5.0, 0.0, 10.8], [5.0, 1.9, 14.0], FOOT),
        # Soft undulating foot skirt lobes along left & right flanks
        add_cube("skirt_l1", [-7.1, 0.0, -10.5], [-5.9, 1.4, -3.5], FOOT),
        add_cube("skirt_l2", [-7.3, 0.0, -4.0], [-5.9, 1.6, 4.5], FOOT),
        add_cube("skirt_l3", [-6.6, 0.0, 4.0], [-5.5, 1.3, 10.8], FOOT),
        add_cube("skirt_r1", [5.9, 0.0, -10.5], [7.1, 1.4, -3.5], FOOT),
        add_cube("skirt_r2", [5.9, 0.0, -4.0], [7.3, 1.6, 4.5], FOOT),
        add_cube("skirt_r3", [5.5, 0.0, 4.0], [6.6, 1.3, 10.8], FOOT),
        # Plump rounded turquoise upper mantle & dorsal saddle seating the giant shell solidly onto the body
        add_cube("mantle_body", [-5.4, 2.0, -11.5], [5.4, 6.6, 10.6], BODY),
        add_cube("mantle_saddle", [-5.3, 5.2, -5.8], [5.3, 9.2, 8.8], BODY),
        # Smooth upward-arching turquoise neck leading cleanly into the armored head
        add_cube("neck_arch", [-4.8, 3.0, -15.6], [4.8, 8.8, -7.8], BODY, origin=[0, 5.9, -11.7], rot=[10, 0, 0]),
    ]

    # Tapered sleek turquoise snail tail behind the shell
    tail_children = [
        add_cube("tail_seg1", [-4.2, 0.0, 12.8], [4.2, 3.8, 16.4], BODY),
        add_cube("tail_seg2", [-2.9, 0.0, 15.8], [2.9, 2.5, 19.2], FOOT),
        add_cube("tail_seg3", [-1.7, 0.0, 18.8], [1.7, 1.5, 21.4], FOOT),
        add_cube("tail_tip", [-0.9, 0.0, 21.0], [0.9, 0.9, 22.8], FOOT),
    ]

    # ---- 2. Turquoise Front Head, Curved Snail Feelers & BOLD PIERCING YELLOW EYES ----
    head_children = [
        # Muscular front head & rounded lower face
        add_cube("head_core", [-4.8, 2.0, -19.2], [4.8, 9.2, -13.4], BODY),
        add_cube("head_snout", [-4.0, 1.8, -20.5], [4.0, 5.4, -18.8], BODY),
        # Tucked dark-teal mouth fold on lower face
        add_cube("mouth_fold", [-2.4, 1.6, -20.75], [2.4, 3.4, -19.8], MOUTH),
        # Graceful two-segment curved lower turquoise feelers/tentacles!
        add_cube("feeler_l1", [-4.3, 1.8, -22.2], [-3.1, 2.9, -19.6], BODY, origin=[-3.7, 2.3, -20.0], rot=[6, 16, 0]),
        add_cube("feeler_l2", [-5.0, 1.4, -24.2], [-4.0, 2.3, -21.8], FOOT, origin=[-4.5, 1.9, -22.0], rot=[14, 24, 0]),
        add_cube("feeler_r1", [3.1, 1.8, -22.2], [4.3, 2.9, -19.6], BODY, origin=[3.7, 2.3, -20.0], rot=[6, -16, 0]),
        add_cube("feeler_r2", [4.0, 1.4, -24.2], [5.0, 2.3, -21.8], FOOT, origin=[4.5, 1.9, -22.0], rot=[14, -24, 0]),

        # BOLD PIERCING YELLOW EYES — set cleanly on the front face, completely unobstructed from Dead Front, 3/4, AND Side!
        add_cube("eye_mount_l", [-5.4, 5.4, -19.5], [-2.5, 8.6, -16.8], BODY, origin=[-4.0, 7.0, -18.1], rot=[0, 8, 0]),
        add_cube("eye_mount_r", [2.5, 5.4, -19.5], [5.4, 8.6, -16.8], BODY, origin=[4.0, 7.0, -18.1], rot=[0, -8, 0]),
        # Piercing bright golden-yellow eyes glaring straight ahead beneath the angry dark-green brow!
        add_cube("eye_l", [-5.45, 5.7, -21.25], [-2.35, 8.8, -19.15], EYE, origin=[-3.9, 7.25, -20.2], rot=[0, 14, 0]),
        add_cube("eye_r", [2.35, 5.7, -21.25], [5.45, 8.8, -19.15], EYE, origin=[3.9, 7.25, -20.2], rot=[0, -14, 0]),
    ]

    # ---- 3. Sleek, Unified Dark-Green Battering-Ram Helmet on Top of Body's Front ----
    # Clean, unmistakable juggernaut siege helmet built for slamming furiously into the ground!
    helmet_children = [
        # Broad domed main dark-green helmet carapace sitting snugly across the top of the head
        add_cube("helm_dome", [-5.8, 8.8, -19.6], [5.8, 12.8, -10.6], HELMET, origin=[0, 10.8, -15.1], rot=[-6, 0, 0]),
        # Smooth beveled upper helmet dome
        add_cube("helm_cap", [-4.6, 12.4, -18.6], [4.6, 14.5, -11.4], HELMET, origin=[0, 13.45, -15.0], rot=[-8, 0, 0]),
        # Bold central armor crest spine down the top of the helmet
        add_cube("helm_crest", [-1.5, 13.8, -19.4], [1.5, 15.6, -11.0], HELMET_CREST, origin=[0, 14.7, -15.2], rot=[-10, 0, 0]),
        # Fierce overhanging brow visor arch right ABOVE the piercing yellow eyes (frames them menacingly!)
        add_cube("helm_visor", [-6.2, 9.0, -22.0], [6.2, 11.4, -18.4], HELMET, origin=[0, 10.2, -20.2], rot=[-12, 0, 0]),
        # Massive blunt ground-slamming central battering nose / tremor ram prow (fits cleanly between the yellow eyes!)
        add_cube("helm_ram_upper", [-1.95, 8.4, -23.0], [1.95, 12.0, -19.6], HELMET_CREST, origin=[0, 10.2, -21.3], rot=[-22, 0, 0]),
        add_cube("helm_ram_nose", [-1.75, 5.4, -23.6], [1.75, 9.0, -20.8], HELMET_CREST, origin=[0, 7.2, -22.2], rot=[-14, 0, 0]),
        # Sleek swept side cheek-plates hugging the temples flush up into the helmet dome (zero gap!)
        add_cube("helm_cheek_l", [-6.0, 4.8, -17.8], [-4.7, 10.6, -10.8], HELMET),
        add_cube("helm_cheek_r", [4.7, 4.8, -17.8], [6.0, 10.6, -10.8], HELMET),
        # Clean overlapping rear neck-guard collar bridging seamlessly back to the bright green shell
        add_cube("helm_collar", [-5.8, 8.2, -11.4], [5.8, 12.2, -6.8], HELMET, origin=[0, 10.2, -9.1], rot=[8, 0, 0]),
    ]

    # ---- 4. Sculptural Smooth Bright-Green Coiled Spiral Shell ----
    # Seated deeply onto the turquoise mantle (sc_y=11.8, cz=4.4) with ZERO hollow gaps underneath!
    shell_children = []
    sc_y, sc_z = 11.8, 4.4
    shell_r = 9.0
    shell_half_w = 6.9
    seg_thick = 3.2
    seg_len = 5.65  # exact tangent chord for 32-deg step (2 * 9.0 * tan(16 deg) = 5.16 + clean overlap)

    # Outer curved bright-green carapace arch: 9 seamless facets wrapping smoothly around the entire coil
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
        # Sleek, contoured bright-green dorsal carapace ridge segments hugging the shell spine smoothly
        if 1 <= idx <= 6:
            rr = shell_r + 0.35
            ry_s = sc_y + math.cos(rad) * rr
            rz_s = sc_z + math.sin(rad) * rr
            shell_children.append(
                add_cube(
                    f"shell_rib_{idx}",
                    [-2.4, ry_s - 0.55, rz_s - 1.5],
                    [2.4, ry_s + 0.55, rz_s + 1.5],
                    SHELL_RIM,
                    origin=[0, ry_s, rz_s],
                    rot=[deg, 0, 0],
                )
            )

    # Inscribed solid inner spiral core (6.15 * sqrt(2) = 8.70 < 9.0: fits 100% inside the smooth arch, ZERO z-fighting!)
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

    # Smooth 3D stepped spiral whorls protruding cleanly on both flanks (distinct X depths = ZERO z-fighting!)
    for side_name, sign in (("l", -1), ("r", 1)):
        for step_i, (x_in, x_out, wr, ang) in enumerate([
            (6.8, 8.2, 5.1, -12),
            (8.0, 9.3, 3.3, 22),
            (9.1, 10.1, 1.7, -12),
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

    # Clean rolled front shell aperture lip arching gracefully over the turquoise shoulder (tucked flush into shell!)
    shell_children.extend([
        add_cube("shell_collar_top", [-6.6, 8.8, -6.4], [6.6, 11.4, -3.6], SHELL_RIM, origin=[0, 10.1, -5.0], rot=[-44, 0, 0]),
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
