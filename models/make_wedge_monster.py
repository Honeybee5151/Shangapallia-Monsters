#!/usr/bin/env python3
"""
Generates models/wedge_monster.bbmodel — Page 2 of Shangapallia Monsters,
sculpted directly from the user's pixel sketch:

- Tall, steep wedge-shaped dark slate-indigo body sloping cleanly down to a low pointed snout
- 4 sturdy cobalt/periwinkle-blue legs with chunky paws
- Puffy sky-blue stubby tail mounted high on the vertical rear wall
- Big expressive white eyes with dark pupils low near the pointed snout tip
"""

from __future__ import annotations

import base64
import io
import json
import random
import uuid
from pathlib import Path
from PIL import Image

OUT_PATH = Path(__file__).resolve().parent / "wedge_monster.bbmodel"
TEX_W, TEX_H = 128, 128


def make_uuid(seed: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, "shangapallia.wedge_monster." + seed))


def build_texture() -> str:
    rng = random.Random(4802)
    img = Image.new("RGBA", (TEX_W, TEX_H), (0, 0, 0, 0))
    px = img.load()

    def fill_noisy(x0: int, y0: int, w: int, h: int, base: tuple[int, int, int], jitter: int, border: tuple[int, int, int] | None = None):
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                d = rng.randint(-jitter, jitter)
                r = max(0, min(255, base[0] + d))
                g = max(0, min(255, base[1] + d))
                b = max(0, min(255, base[2] + d))
                px[x, y] = (r, g, b, 255)
        if border is not None:
            for x in range(x0, x0 + w):
                px[x, y0] = (*border, 255)
                px[x, y0 + h - 1] = (*border, 255)
            for y in range(y0, y0 + h):
                px[x0, y] = (*border, 255)
                px[x0 + w - 1, y] = (*border, 255)

    # (0,0,64,64): Slate-indigo main wedge body (#474f72) with subtle pixel fur/hide texture
    fill_noisy(0, 0, 64, 64, (71, 79, 114), 7)
    # Subtle darker shading near bottom edge & crisp dark slate speckles
    for y in range(48, 64):
        for x in range(0, 64):
            r, g, b, _ = px[x, y]
            px[x, y] = (max(0, r - 12), max(0, g - 12), max(0, b - 14), 255)
    for _ in range(90):
        sx, sy = rng.randint(1, 62), rng.randint(1, 62)
        px[sx, sy] = (54, 60, 89, 255)

    # (64,0,32,32): Slightly lighter slate-blue dorsal ridge highlight
    fill_noisy(64, 0, 32, 32, (82, 91, 128), 6)

    # (96,0,32,32): Darker charcoal-navy underside & nose tip
    fill_noisy(96, 0, 32, 32, (48, 53, 78), 5)

    # (0,64,32,32): Cobalt / periwinkle blue legs (#5875e3) matching the sketch
    fill_noisy(0, 64, 32, 32, (88, 117, 227), 8)
    # Darker cobalt paws/ankles at bottom of leg swatch
    for y in range(86, 96):
        for x in range(0, 32):
            r, g, b, _ = px[x, y]
            px[x, y] = (max(0, r - 22), max(0, g - 22), max(0, b - 16), 255)

    # (32,64,32,32): Deeper royal-blue inner leg shadow
    fill_noisy(32, 64, 32, 32, (64, 92, 206), 7)

    # (64,64,32,32): Puffy sky-blue tail (#6ca8f7) matching the sketch
    fill_noisy(64, 64, 32, 32, (108, 168, 247), 9)
    for _ in range(45):
        px[rng.randint(65, 94), rng.randint(65, 94)] = (138, 192, 255, 255)

    # (96,64,16,16): Crisp expressive white eye with dark pupil looking forward-down
    fill_noisy(96, 64, 16, 16, (248, 250, 255), 2, border=(36, 40, 56))
    for y in range(70, 77):
        for x in range(100, 107):
            px[x, y] = (14, 16, 24, 255)
    # 2px white eye glint
    px[101, 71] = (255, 255, 255, 255)
    px[102, 71] = (255, 255, 255, 255)

    # (112,64,16,16): Dark claw / nostril dot
    fill_noisy(112, 64, 16, 16, (26, 28, 40), 4)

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

    BODY = {
        "north": {"uv": [2, 2, 62, 62], "texture": 0},
        "south": {"uv": [2, 2, 62, 62], "texture": 0},
        "east":  {"uv": [2, 2, 62, 62], "texture": 0},
        "west":  {"uv": [2, 2, 62, 62], "texture": 0},
        "up":    {"uv": [66, 2, 94, 30], "texture": 0},
        "down":  {"uv": [98, 2, 126, 30], "texture": 0},
    }
    RIDGE = uv_box(66, 2, 94, 30)
    BELLY = uv_box(98, 2, 126, 30)
    LEG = uv_box(2, 66, 30, 94)
    LEG_INNER = uv_box(34, 66, 62, 94)
    TAIL = uv_box(66, 66, 94, 94)
    EYE = uv_box(96, 64, 112, 80)
    DARK = uv_box(113, 65, 127, 79)

    g_root = add_group("root", [0, 0, 0])
    g_body = add_group("body", [0, 10, 0])

    # ---- Steep Wedge Body (faces -Z north! Rear vertical wall at z=+10, snout tip at z=-12.5) ----
    # Sliced smoothly from rear (+Z) to nose (-Z) with angled top & nose slopes so the silhouette
    # matches the exact iconic ramp-wedge shape from the user's sketch!
    body_children = [
        # Rear tall block (z = 2.0 .. 10.5, y = 7.2 .. 17.5, width = 10.4)
        add_cube("body_rear", [-5.2, 7.2, 2.0], [5.2, 17.5, 10.5], BODY),
        # Mid torso block (z = -3.5 .. 2.2, y = 6.2 .. 15.2, width = 9.6)
        add_cube("body_mid", [-4.8, 6.2, -3.5], [4.8, 15.2, 2.2], BODY),
        # Front tapering chest/head block (z = -7.5 .. -3.2, y = 5.2 .. 11.4, width = 7.4)
        add_cube("head_mid", [-3.7, 5.2, -7.5], [3.7, 11.4, -3.2], BODY),
        # Snout taper (z = -10.4 .. -7.2, y = 4.4 .. 8.0, width = 5.0)
        add_cube("snout_mid", [-2.5, 4.4, -10.4], [2.5, 8.0, -7.2], BODY),
        # Pointed snout tip (z = -12.6 .. -10.0, y = 3.9 .. 5.8, width = 2.8)
        add_cube("snout_tip", [-1.4, 3.9, -12.6], [1.4, 5.8, -10.0], BODY),

        # Smooth angled dorsal ramp from tall sharp rear crest (y=21.2 at z=+10.5) down to shoulder (y=15.6 at z=-2.2)
        add_cube("back_slope", [-5.1, 15.0, -2.5], [5.1, 20.6, 10.7], BODY, origin=[0, 18.0, 4.0], rot=[23.5, 0, 0]),
        # Sharp upper rear crest cap (makes that iconic crisp top-back corner in the sketch!)
        add_cube("rear_crest", [-4.9, 17.2, 7.5], [4.9, 20.8, 10.5], RIDGE, origin=[0, 19.0, 9.0], rot=[22, 0, 0]),

        # Steep forward-sloping brow/snout ramp from shoulder (y=15.6, z=-2.2) straight down to nose tip (y=4.8, z=-12.6)!
        add_cube("brow_slope_upper", [-4.4, 10.6, -8.2], [4.4, 14.8, -1.6], BODY, origin=[0, 12.6, -4.8], rot=[46, 0, 0]),
        add_cube("brow_slope_lower", [-2.9, 6.2, -12.2], [2.9, 9.6, -6.6], BODY, origin=[0, 7.9, -9.4], rot=[44, 0, 0]),

        # Gentle downward-sloping belly plate matching the sketch's straight diagonal underside
        add_cube("belly_slope", [-4.4, 5.4, -7.8], [4.4, 7.6, 10.0], BELLY, origin=[0, 6.5, 1.0], rot=[9.5, 0, 0]),

        # Expressive white eyes with dark pupils low & forward near the snout (both sides!)
        add_cube("eye_l", [-3.35, 5.8, -9.2], [-2.25, 7.6, -7.4], EYE),
        add_cube("eye_r", [2.25, 5.8, -9.2], [3.35, 7.6, -7.4], EYE),

        # Tiny dark nostril / tip accent at the very point of the nose
        add_cube("nostril_l", [-1.45, 4.3, -12.3], [-1.05, 4.9, -11.7], DARK),
        add_cube("nostril_r", [1.05, 4.3, -12.3], [1.45, 4.9, -11.7], DARK),
    ]

    # ---- Puffy Sky-Blue Stubby Tail mounted high on the vertical rear wall ----
    g_tail = add_group("tail", [0, 14.5, 10.5])
    tail_children = [
        add_cube("tail_core", [-2.1, 12.6, 10.4], [2.1, 17.0, 13.6], TAIL),
        add_cube("tail_puff_top", [-1.6, 16.4, 10.6], [1.6, 17.8, 13.0], TAIL),
        add_cube("tail_puff_tip", [-1.5, 13.2, 13.2], [1.5, 16.2, 14.4], TAIL),
    ]

    # ---- 4 Sturdy Cobalt/Periwinkle-Blue Legs with Chunky Paws ----
    def build_leg(name: str, cx: float, cz: float, top_y: float, inner: bool = False) -> tuple[dict, list[str]]:
        grp = add_group(name, [cx, top_y, cz])
        tex = LEG_INNER if inner else LEG
        kids = [
            # Upper rounded thigh
            add_cube(f"{name}_thigh", [cx - 1.65, top_y - 4.2, cz - 1.65], [cx + 1.65, top_y + 0.6, cz + 1.65], tex),
            # Lower column leg
            add_cube(f"{name}_shin", [cx - 1.45, 1.8, cz - 1.45], [cx + 1.45, top_y - 3.6, cz + 1.45], tex),
            # Slightly flared chunky paw / foot
            add_cube(f"{name}_paw", [cx - 1.85, 0.0, cz - 2.1], [cx + 1.85, 2.2, cz + 1.85], tex),
            # Two tiny dark toe accents on front of paw
            add_cube(f"{name}_claw1", [cx - 1.15, 0.0, cz - 2.35], [cx - 0.35, 0.9, cz - 1.95], DARK),
            add_cube(f"{name}_claw2", [cx + 0.35, 0.0, cz - 2.35], [cx + 1.15, 0.9, cz - 1.95], DARK),
        ]
        return grp, kids

    g_leg_bl, leg_bl_kids = build_leg("leg_bl", -4.4, 8.2, 9.4, inner=False)
    g_leg_br, leg_br_kids = build_leg("leg_br", 4.4, 8.2, 9.4, inner=True)
    g_leg_fl, leg_fl_kids = build_leg("leg_fl", -3.8, -1.6, 8.4, inner=False)
    g_leg_fr, leg_fr_kids = build_leg("leg_fr", 3.8, -1.6, 8.4, inner=True)

    outliner = [
        {
            "uuid": g_root["uuid"],
            "isOpen": True,
            "children": [
                {
                    "uuid": g_body["uuid"],
                    "isOpen": True,
                    "children": body_children + [
                        {"uuid": g_tail["uuid"], "isOpen": True, "children": tail_children},
                    ],
                },
                {"uuid": g_leg_bl["uuid"], "isOpen": True, "children": leg_bl_kids},
                {"uuid": g_leg_br["uuid"], "isOpen": True, "children": leg_br_kids},
                {"uuid": g_leg_fl["uuid"], "isOpen": True, "children": leg_fl_kids},
                {"uuid": g_leg_fr["uuid"], "isOpen": True, "children": leg_fr_kids},
            ],
        }
    ]

    return {
        "meta": {"format_version": "4.10", "model_format": "free", "box_uv": False},
        "name": "wedge_monster",
        "model_identifier": "wedge_monster",
        "resolution": {"width": TEX_W, "height": TEX_H},
        "elements": elements,
        "groups": groups,
        "outliner": outliner,
        "textures": [
            {
                "name": "wedge_monster.png", "id": "0",
                "width": TEX_W, "height": TEX_H,
                "uv_width": TEX_W, "uv_height": TEX_H,
                "source": tex_b64, "uuid": make_uuid("tex.main"),
            }
        ],
        "animations": [],
    }


def main() -> None:
    model = build_bbmodel()
    OUT_PATH.write_text(json.dumps(model, indent=2), encoding="utf-8")
    print(f"Wrote {OUT_PATH} ({len(model['elements'])} cubes, {len(model['groups'])} bones)")


if __name__ == "__main__":
    main()
