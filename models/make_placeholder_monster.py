#!/usr/bin/env python3
"""
Generates models/placeholder_monster.bbmodel — Page 3 of Shangapallia Monsters:
  Placeholder

- Slender, long, gaunt body (~43 units tall) with a dramatic hunched back & subtle spine ridges
- Eyeless, featureless dark head — where a face should be sits a flared, round/octagonal
  ribbed suction apparatus with a pitch-black hollow vacuum throat
- Long, spindly connected arms drooping forward from hunched shoulders, ending in TWO short
  opposing snappers (pincers) instead of five fingers
- Monotone dark charcoal / ash-slate palette with subtle weathered shading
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
    rng = random.Random(4809)
    img = Image.new("RGBA", (TEX_W, TEX_H), (0, 0, 0, 0))
    px = img.load()

    def clamp(v: int) -> int:
        return max(0, min(255, v))

    def fill_mono(
        x0: int,
        y0: int,
        w: int,
        h: int,
        base: int,
        jitter: int,
        cool_b: int = 3,
        stripes_y: int = 0,
    ):
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                if 0 <= x < TEX_W and 0 <= y < TEX_H:
                    d = rng.randint(-jitter, jitter)
                    if stripes_y and ((y - y0) % stripes_y == 0):
                        d -= 9
                    r = clamp(base + d)
                    g = clamp(base + d + 1)
                    b = clamp(base + d + cool_b)
                    px[x, y] = (r, g, b, 255)

    # ---- (0, 0, 64, 64): Main Dark Monotone Skin (gaunt charcoal-ash with faint rib/tendon lines) ----
    fill_mono(0, 0, 64, 64, 46, 5, cool_b=4)
    for y in range(6, 58, 7):
        for x in range(4, 60):
            if rng.random() < 0.72:
                r, g, b, _ = px[x, y]
                px[x, y] = (clamp(r - 12), clamp(g - 12), clamp(b - 11), 255)
            if y + 1 < 62 and rng.random() < 0.55:
                r, g, b, _ = px[x, y + 1]
                px[x, y + 1] = (clamp(r + 8), clamp(g + 8), clamp(b + 8), 255)
    for y in range(0, 64):
        for x in (0, 1, 62, 63):
            r, g, b, _ = px[x, y]
            px[x, y] = (clamp(r - 10), clamp(g - 10), clamp(b - 10), 255)

    # ---- (64, 0, 32, 32): Deeper Shadow Skin (thin limbs, joints, hollows) ----
    fill_mono(64, 0, 32, 32, 33, 4, cool_b=3, stripes_y=8)

    # ---- (96, 0, 32, 32): Pale-Ash Monotone Ridges (spine knuckles, joints, suction lip) ----
    fill_mono(96, 0, 32, 32, 70, 5, cool_b=5)
    for y in range(0, 32):
        for x in range(96, 128):
            if y < 2 or y > 29 or x < 98 or x > 125:
                px[x, y] = (36, 37, 41, 255)

    # ---- (0, 64, 64, 64): ROUND SUCTION APPARATUS FACE — Concentric Ribbed Dark Funnel & Pitch-Black Abyss! ----
    cx, cy = 16.0, 16.0
    for gy in range(32):
        for gx in range(32):
            dx = gx + 0.5 - cx
            dy = gy + 0.5 - cy
            r = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            noise = rng.randint(-3, 3)

            if r < 6.4:
                # Pitch-black hollow vacuum throat
                v = clamp(7 + int(r * 0.8) + noise)
            elif r < 9.2:
                # Inner fleshy suction grip ring with radial flutes
                flute = 8 if math.sin(ang * 12.0) > 0.2 else -5
                v = clamp(44 + flute + noise)
            elif r < 11.2:
                # Deep concentric suction crease
                v = clamp(19 + noise)
            elif r < 14.0:
                # Flared outer fleshy suction-cup lip
                flute = 7 if math.sin(ang * 16.0) > 0.15 else -5
                v = clamp(66 + flute + noise)
            else:
                v = clamp(32 + noise)

            col = (v, v, clamp(v + 3), 255)
            for oy in range(2):
                for ox in range(2):
                    px[gx * 2 + ox, 64 + gy * 2 + oy] = col

    # ---- (64, 32, 32, 32): Ribbed Outer Bell of Suction Apparatus (bellows folds) ----
    fill_mono(64, 32, 32, 32, 52, 4, cool_b=4)
    for y in range(32, 64, 5):
        for x in range(64, 96):
            px[x, y] = (24, 25, 29, 255)
            if y + 1 < 64:
                px[x, y + 1] = (68, 70, 76, 255)

    # ---- (96, 32, 32, 32): Short Snappers / Pincers (Dark slate with pale-ash biting inner edge!) ----
    fill_mono(96, 32, 32, 32, 42, 4, cool_b=5)
    for y in range(32, 64):
        px[96, y] = (96, 99, 106, 255)
        px[97, y] = (78, 80, 86, 255)
        if y % 5 == 0:
            px[98, y] = (108, 111, 118, 255)
    for x in range(96, 128):
        px[x, 32] = (82, 84, 90, 255)
        px[x, 63] = (22, 23, 27, 255)

    # ---- (64, 64, 32, 32): Featureless Smooth Eyeless Head Skin ----
    fill_mono(64, 64, 32, 32, 48, 3, cool_b=4)
    for y in range(64, 96):
        shade = int((80 - y) * 0.45)
        for x in range(64, 96):
            r, g, b, _ = px[x, y]
            px[x, y] = (clamp(r + shade), clamp(g + shade), clamp(b + shade), 255)

    # ---- (96, 64, 32, 32): Pitch-Black Void Interior ----
    fill_mono(96, 64, 32, 32, 9, 2, cool_b=2)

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
        """Connects joint p0 to joint p1 cleanly along the Y-Z plane with exact midpoint & X-tilt (ZERO floating gaps!)."""
        mx = (p0[0] + p1[0]) * 0.5
        my = (p0[1] + p1[1]) * 0.5
        mz = (p0[2] + p1[2]) * 0.5
        dx = p1[0] - p0[0]
        dy = p1[1] - p0[1]
        dz = p1[2] - p0[2]
        length = math.sqrt(dx * dx + dy * dy + dz * dz) + pad * 2.0
        # Rotate local +Y axis to point from p0 toward p1 (in Y-Z plane: rot_x = atan2(dz, dy))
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

    SKIN = uv_box(2, 2, 62, 62)
    DARK = uv_box(66, 2, 94, 30)
    RIDGE = uv_box(98, 2, 126, 30)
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

    g_root = add_group("root", [0, 0, 0])
    g_body = add_group("body", [0, 21.5, 0.5])
    g_hunch = add_group("hunch", [0, 32.0, 0.5])
    g_head = add_group("head", [0, 34.5, -5.5])
    g_leg_l = add_group("leg_l", [-2.2, 21.5, 0.5])
    g_leg_r = add_group("leg_r", [2.2, 21.5, 0.5])
    g_arm_l = add_group("arm_l", [-4.5, 34.8, -1.6])
    g_arm_r = add_group("arm_r", [4.5, 34.8, -1.6])

    # ---- 1. Long, Slender, Gaunt Connected Legs (y = 0 .. 22) ----
    def build_leg(side: str, sx: float) -> list[str]:
        hip = (sx, 21.8, 0.8)
        knee = (sx, 11.4, -0.3)
        ankle = (sx, 1.1, 0.6)
        return [
            add_limb(f"thigh_{side}", knee, hip, 1.1, 1.15, DARK, pad=0.5),
            add_cube(f"knee_{side}", [knee[0] - 1.2, knee[1] - 1.0, knee[2] - 1.2], [knee[0] + 1.2, knee[1] + 1.0, knee[2] + 1.1], RIDGE),
            add_limb(f"shin_{side}", ankle, knee, 0.9, 0.95, DARK, pad=0.5),
            add_cube(f"foot_{side}", [sx - 1.15, 0.0, -2.2], [sx + 1.15, 1.45, 2.0], DARK),
            add_cube(f"toe_{side}_1", [sx - 1.0, 0.0, -3.2], [sx - 0.2, 0.85, -2.0], RIDGE),
            add_cube(f"toe_{side}_2", [sx + 0.2, 0.0, -3.2], [sx + 1.0, 0.85, -2.0], RIDGE),
        ]

    leg_l_children = build_leg("l", -2.2)
    leg_r_children = build_leg("r", 2.2)

    # ---- 2. Slender, Long Gaunt Torso Curving Smoothly Into the Steep Hunched Back ----
    body_children = [
        add_cube("pelvis", [-3.2, 20.8, -0.8], [3.2, 23.8, 2.2], DARK),
        # Continuous slender waist -> elongated ribcage sloping forward into the hunch
        add_limb("waist_lower", (0.0, 23.2, 0.7), (0.0, 29.0, 0.0), 2.35, 1.65, SKIN, pad=0.6),
        add_limb("ribcage", (0.0, 28.4, 0.1), (0.0, 34.4, -0.8), 3.15, 2.15, SKIN, pad=0.8),
        add_limb("sternum_hollow", (0.0, 28.8, -1.6), (0.0, 33.4, -2.3), 1.5, 0.65, DARK, pad=0.4),
    ]

    # Dramatic HUNCHED BACK rising high above the craning forward neck!
    hunch_children = [
        # Heavy arched hunched upper back towering slightly behind & above the head
        add_limb("hunch_lower", (0.0, 32.8, 0.4), (0.0, 38.4, 0.8), 3.85, 3.15, SKIN, pad=0.8),
        add_limb("hunch_crest", (0.0, 38.2, 1.2), (0.0, 36.2, -3.8), 3.45, 2.65, SKIN, pad=0.9),
        add_cube("hunch_rear_slope", [-3.1, 31.8, 1.4], [3.1, 38.2, 4.4], DARK, origin=[0, 35.0, 2.9], rot=[-14, 0, 0]),
        # Hunched bony shoulders
        add_cube("shoulder_l", [-5.0, 33.2, -3.4], [-3.2, 36.8, 0.4], DARK),
        add_cube("shoulder_r", [3.2, 33.2, -3.4], [5.0, 36.8, 0.4], DARK),
        # Protruding monotone ash-grey spine vertebrae arching up over the steep hunch!
        add_cube("spine_1", [-0.7, 29.4, 1.5], [0.7, 31.6, 3.1], RIDGE, origin=[0, 30.5, 2.3], rot=[-12, 0, 0]),
        add_cube("spine_2", [-0.8, 32.4, 2.6], [0.8, 34.8, 4.6], RIDGE, origin=[0, 33.6, 3.6], rot=[-20, 0, 0]),
        add_cube("spine_3", [-0.85, 35.4, 2.8], [0.85, 37.8, 4.8], RIDGE, origin=[0, 36.6, 3.8], rot=[-32, 0, 0]),
        add_cube("spine_4", [-0.75, 38.2, 1.2], [0.75, 40.4, 3.4], RIDGE, origin=[0, 39.3, 2.3], rot=[-52, 0, 0]),
        add_cube("spine_5", [-0.65, 38.8, -1.6], [0.65, 40.5, 0.6], RIDGE, origin=[0, 39.65, -0.5], rot=[-72, 0, 0]),
    ]

    # ---- 3. Faceless Head & ROUNDED / OCTAGONAL Ribbed SUCTION APPARATUS ----
    # Craning forward from beneath the hunch with a smooth eyeless skull & flared round vacuum cup!
    head_children = [
        # Thin forward-craning neck connecting seamlessly into the hunched chest
        add_limb("neck_stalk", (0.0, 35.2, -1.5), (0.0, 34.5, -6.4), 1.7, 1.7, DARK, pad=0.7),
        # Featureless, eyeless smooth dark cranium (NO eyes, NO nose!)
        add_cube("head_cranium", [-2.75, 31.8, -10.0], [2.75, 37.3, -5.0], HEAD),
        add_cube("head_crown", [-2.25, 37.0, -9.4], [2.25, 38.4, -5.6], HEAD),
        add_cube("head_back", [-2.35, 32.5, -5.4], [2.35, 36.8, -4.1], DARK),

        # ROUND / OCTAGONAL FLARED SUCTION APPARATUS replacing the entire face!
        # Ribbed suction bellows throat extending forward from the faceless skull
        add_cube("suction_bellows_1", [-2.2, 32.2, -11.6], [2.2, 36.6, -9.6], SUCTION_BELL),
        add_cube("suction_bellows_2", [-2.6, 31.8, -12.8], [2.6, 37.0, -11.2], SUCTION_BELL),
    ]

    # Smooth 8-sided circular suction-cup bell funnel centered at (0, 34.4, -13.6), radius 3.35!
    sc_y, sc_z = 34.4, -13.6
    bell_r = 3.25
    for idx in range(8):
        ang = idx * 45.0
        rad = math.radians(ang)
        cx_b = math.sin(rad) * bell_r
        cy_b = sc_y + math.cos(rad) * bell_r
        # Each petal flares outward toward -Z like a rubbery fleshy suction cup rim!
        head_children.append(
            add_cube(
                f"suction_petal_{idx}",
                [cx_b - 1.45, cy_b - 0.65, sc_z - 1.35],
                [cx_b + 1.45, cy_b + 0.65, sc_z + 1.25],
                SUCTION_BELL if idx % 2 == 0 else RIDGE,
                origin=[cx_b, cy_b, sc_z],
                rot=[0, 0, -ang],
            )
        )
    # Recessed circular ribbed suction face & pitch-black hollow abyss inside the 8-petal bell!
    head_children.extend([
        add_cube("suction_disc_a", [-2.65, sc_y - 2.65, sc_z - 0.65], [2.65, sc_y + 2.65, sc_z + 1.1], SUCTION_FACE),
        add_cube("suction_abyss_core", [-1.75, sc_y - 1.75, sc_z - 0.72], [1.75, sc_y + 1.75, sc_z + 0.4], VOID),
    ])

    # ---- 4. Long Slender Connected Arms Ending in TWO SHORT SNAPPERS ----
    def build_arm(side: str, sign: int) -> list[str]:
        shoulder = (sign * 4.5, 34.8, -1.6)
        elbow = (sign * 4.7, 23.2, -3.2)
        wrist = (sign * 4.5, 13.0, -7.8)
        # Short snapper pincer joint & opposing curved tips!
        snap_out_mid = (wrist[0] + sign * 1.15, wrist[1] - 2.1, wrist[2] - 1.2)
        snap_out_tip = (wrist[0] + sign * 0.45, wrist[1] - 3.9, wrist[2] - 2.1)
        snap_in_mid = (wrist[0] - sign * 1.15, wrist[1] - 2.1, wrist[2] - 1.2)
        snap_in_tip = (wrist[0] - sign * 0.45, wrist[1] - 3.9, wrist[2] - 2.1)

        return [
            # Seamlessly connected long gaunt upper arm -> bony elbow -> lanky forearm -> wrist!
            add_limb(f"arm_upper_{side}", elbow, shoulder, 0.9, 0.95, DARK, pad=0.5),
            add_cube(f"elbow_{side}", [elbow[0] - 1.05, elbow[1] - 0.95, elbow[2] - 1.0], [elbow[0] + 1.05, elbow[1] + 0.95, elbow[2] + 1.0], RIDGE),
            add_limb(f"arm_fore_{side}", wrist, elbow, 0.8, 0.85, SKIN, pad=0.5),
            add_cube(f"wrist_{side}", [wrist[0] - 1.05, wrist[1] - 0.9, wrist[2] - 1.05], [wrist[0] + 1.05, wrist[1] + 0.9, wrist[2] + 1.05], DARK),

            # TWO SHORT SNAPPERS (compact opposing V-shaped pincers, unmistakably 2 short snappers!)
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
