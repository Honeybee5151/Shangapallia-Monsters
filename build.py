#!/usr/bin/env python3
"""
Builds the Shangapallia Monsters retro pixel-art interactive 3D Bestiary book from:
  - monsters.json      (the book's entries, starting from 0)
  - models/*.bbmodel   (3D Blockbench models + skeletal animations)

Usage:
  python build.py                     # rebuilds index.html in this repo
  python build.py --out <path.html>   # also writes a copy (e.g. side-pane artifact)
"""

from __future__ import annotations

import base64
import hashlib
import json
import math
import struct
import sys
from pathlib import Path
from typing import Any

REPO_DIR = Path(__file__).resolve().parent
DATA_FILE = REPO_DIR / "monsters.json"
MODELS_DIR = REPO_DIR / "models"


# ---- 4x4 Matrix Helpers ----------------------------------------------------------------------------

def mat_identity() -> list[list[float]]:
    return [[1.0, 0.0, 0.0, 0.0],
            [0.0, 1.0, 0.0, 0.0],
            [0.0, 0.0, 1.0, 0.0],
            [0.0, 0.0, 0.0, 1.0]]


def mat_mul(a: list[list[float]], b: list[list[float]]) -> list[list[float]]:
    out = [[0.0] * 4 for _ in range(4)]
    for r in range(4):
        ar0, ar1, ar2, ar3 = a[r]
        for c in range(4):
            out[r][c] = ar0 * b[0][c] + ar1 * b[1][c] + ar2 * b[2][c] + ar3 * b[3][c]
    return out


def mat_translate(x: float, y: float, z: float) -> list[list[float]]:
    return [[1.0, 0.0, 0.0, x],
            [0.0, 1.0, 0.0, y],
            [0.0, 0.0, 1.0, z],
            [0.0, 0.0, 0.0, 1.0]]


def mat_rot_x(deg: float) -> list[list[float]]:
    r = math.radians(deg)
    c, s = math.cos(r), math.sin(r)
    return [[1.0, 0.0, 0.0, 0.0], [0.0, c, -s, 0.0], [0.0, s, c, 0.0], [0.0, 0.0, 0.0, 1.0]]


def mat_rot_y(deg: float) -> list[list[float]]:
    r = math.radians(deg)
    c, s = math.cos(r), math.sin(r)
    return [[c, 0.0, s, 0.0], [0.0, 1.0, 0.0, 0.0], [-s, 0.0, c, 0.0], [0.0, 0.0, 0.0, 1.0]]


def mat_rot_z(deg: float) -> list[list[float]]:
    r = math.radians(deg)
    c, s = math.cos(r), math.sin(r)
    return [[c, -s, 0.0, 0.0], [s, c, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]]


def pivot_transform(origin: list[float] | None, rotation: list[float] | None) -> list[list[float]]:
    if not rotation or (abs(rotation[0]) < 1e-6 and abs(rotation[1]) < 1e-6 and abs(rotation[2]) < 1e-6):
        return mat_identity()
    ox, oy, oz = origin if origin else (0.0, 0.0, 0.0)
    rx, ry, rz = rotation
    rot = mat_mul(mat_rot_z(rz), mat_mul(mat_rot_y(ry), mat_rot_x(rx)))
    return mat_mul(mat_translate(ox, oy, oz), mat_mul(rot, mat_translate(-ox, -oy, -oz)))


def xform_point(m: list[list[float]], p: tuple[float, float, float]) -> tuple[float, float, float]:
    x, y, z = p
    return (
        m[0][0] * x + m[0][1] * y + m[0][2] * z + m[0][3],
        m[1][0] * x + m[1][1] * y + m[1][2] * z + m[1][3],
        m[2][0] * x + m[2][1] * y + m[2][2] * z + m[2][3],
    )


def xform_normal(m: list[list[float]], n: tuple[float, float, float]) -> tuple[float, float, float]:
    x, y, z = n
    nx = m[0][0] * x + m[0][1] * y + m[0][2] * z
    ny = m[1][0] * x + m[1][1] * y + m[1][2] * z
    nz = m[2][0] * x + m[2][1] * y + m[2][2] * z
    length = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
    return (nx / length, ny / length, nz / length)


def parse_num(v: Any, default: float = 0.0) -> float:
    if isinstance(v, (int, float)):
        return float(v)
    if isinstance(v, str):
        try:
            return float(v.strip())
        except ValueError:
            return default
    return default


# ---- Skeletal Blockbench .bbmodel Exporter (with Animations!) --------------------------------------

def bake_bbmodel(bb_path: Path, tex_pool: list[str], tex_index: dict[str, int]) -> dict[str, Any]:
    """Exports bone hierarchy, per-bone geometry, and all Blockbench keyframe animations."""
    d = json.loads(bb_path.read_text(encoding="utf-8"))
    res = d.get("resolution") or {"width": 64, "height": 64}
    res_w = float(res.get("width", 64))
    res_h = float(res.get("height", 64))

    local_tex_map: dict[int, tuple[int, float, float]] = {}
    for idx, t in enumerate(d.get("textures", [])):
        src = t.get("source", "")
        if not src.startswith("data:image/"):
            continue
        h = hashlib.sha256(src.encode("utf-8")).hexdigest()[:16]
        if h not in tex_index:
            tex_index[h] = len(tex_pool)
            tex_pool.append(src)
        uv_w = float(t.get("uv_width") or res_w)
        uv_h = float(t.get("uv_height") or res_h)
        local_tex_map[idx] = (tex_index[h], uv_w, uv_h)

    groups_by_id = {g["uuid"]: g for g in d.get("groups", []) if isinstance(g, dict) and "uuid" in g}

    # Build ordered bone list: bone 0 is always synthetic scene root
    bones: list[dict[str, Any]] = [{
        "uuid": "__root__",
        "name": "__root__",
        "parent": -1,
        "origin": [0.0, 0.0, 0.0],
        "rot": [0.0, 0.0, 0.0],
        "restWorld": mat_identity(),
        "quadsByTex": {},
    }]
    uuid_to_bone: dict[str, int] = {}
    name_to_bone: dict[str, int] = {}
    elem_to_bone: dict[str, int] = {}

    def walk(nodes: list[Any], parent_idx: int) -> None:
        parent_m = bones[parent_idx]["restWorld"]
        for node in nodes:
            if isinstance(node, str):
                elem_to_bone[node] = parent_idx
            elif isinstance(node, dict):
                uid = node.get("uuid") or f"grp_{len(bones)}"
                g = groups_by_id.get(uid, node)
                if g.get("visibility", True) is False:
                    continue
                origin = [float(v) for v in (g.get("origin") or [0, 0, 0])]
                rot = [float(v) for v in (g.get("rotation") or [0, 0, 0])]
                gm = mat_mul(parent_m, pivot_transform(origin, rot))
                b_idx = len(bones)
                b_name = str(g.get("name") or f"bone_{b_idx}")
                bones.append({
                    "uuid": uid,
                    "name": b_name,
                    "parent": parent_idx,
                    "origin": origin,
                    "rot": rot,
                    "restWorld": gm,
                    "quadsByTex": {},
                })
                uuid_to_bone[uid] = b_idx
                name_to_bone[b_name] = b_idx
                walk(node.get("children", []), b_idx)

    walk(d.get("outliner", []), 0)

    # Compute rest-pose bounds across all cubes and store cube vertices in their owning bone's local space
    min_x = min_y = min_z = float("inf")
    max_x = max_y = max_z = float("-inf")

    for e in d.get("elements", []):
        if e.get("type", "cube") != "cube" or e.get("visibility", True) is False:
            continue
        uid = e.get("uuid")
        b_idx = elem_to_bone.get(uid, 0)
        local_m = pivot_transform(e.get("origin"), e.get("rotation"))
        world_m = mat_mul(bones[b_idx]["restWorld"], local_m)

        inf = float(e.get("inflate", 0.0) or 0.0)
        fx, fy, fz = e["from"]
        tx, ty, tz = e["to"]
        x0, y0, z0 = fx - inf, fy - inf, fz - inf
        x1, y1, z1 = tx + inf, ty + inf, tz + inf

        faces_spec = {
            "north": ((0.0, 0.0, -1.0), [(x1, y1, z0), (x0, y1, z0), (x0, y0, z0), (x1, y0, z0)]),
            "south": ((0.0, 0.0,  1.0), [(x0, y1, z1), (x1, y1, z1), (x1, y0, z1), (x0, y0, z1)]),
            "east":  ((1.0, 0.0,  0.0), [(x1, y1, z1), (x1, y1, z0), (x1, y0, z0), (x1, y0, z1)]),
            "west":  ((-1.0, 0.0, 0.0), [(x0, y1, z0), (x0, y1, z1), (x0, y0, z1), (x0, y0, z0)]),
            "up":    ((0.0, 1.0,  0.0), [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)]),
            "down":  ((0.0, -1.0, 0.0), [(x0, y0, z1), (x1, y0, z1), (x1, y0, z0), (x0, y0, z0)]),
        }

        faces = e.get("faces", {})
        for fname, (norm_c, corners_c) in faces_spec.items():
            f = faces.get(fname)
            if not f or f.get("texture") is None:
                continue
            tinfo = local_tex_map.get(int(f["texture"]))
            if tinfo is None:
                continue
            pool_tex_id, uv_w, uv_h = tinfo
            uv = f.get("uv")
            if not uv or len(uv) < 4:
                continue
            u1, v1, u2, v2 = uv[0] / uv_w, uv[1] / uv_h, uv[2] / uv_w, uv[3] / uv_h
            if abs(u2 - u1) < 1e-6 or abs(v2 - v1) < 1e-6:
                continue

            uvs = [(u1, v1), (u2, v1), (u2, v2), (u1, v2)]
            frot = int(f.get("rotation", 0) or 0) % 360
            steps = (frot // 90) % 4
            if steps:
                uvs = uvs[-steps:] + uvs[:-steps]

            norm_b = xform_normal(local_m, norm_c)
            bucket = bones[b_idx]["quadsByTex"].setdefault(pool_tex_id, [])
            for corner, uv_pt in zip(corners_c, uvs):
                pt_b = xform_point(local_m, corner)
                pt_w = xform_point(world_m, corner)
                if pt_w[0] < min_x: min_x = pt_w[0]
                if pt_w[1] < min_y: min_y = pt_w[1]
                if pt_w[2] < min_z: min_z = pt_w[2]
                if pt_w[0] > max_x: max_x = pt_w[0]
                if pt_w[1] > max_y: max_y = pt_w[1]
                if pt_w[2] > max_z: max_z = pt_w[2]
                bucket.append((pt_b, norm_b, uv_pt))

    if min_x == float("inf"):
        return {
            "heightBlocks": 1.0, "widthBlocks": 1.0, "radius": 1.0, "centerY": 0.5,
            "offset": [0.0, 0.0, 0.0], "cubes": 0, "bones": [], "animations": {}
        }

    cx = (min_x + max_x) * 0.5
    cy = min_y
    cz = (min_z + max_z) * 0.5
    width_b = (max_x - min_x) / 16.0
    height_b = (max_y - min_y) / 16.0
    depth_b = (max_z - min_z) / 16.0
    radius_b = math.sqrt(width_b * width_b + height_b * height_b + depth_b * depth_b) * 0.5

    exported_bones = []
    for b in bones:
        meshes = []
        for pool_tex_id, vlist in b["quadsByTex"].items():
            floats: list[float] = []
            for (px, py, pz), (nx, ny, nz), (u, v) in vlist:
                floats.extend((px / 16.0, py / 16.0, pz / 16.0, nx, ny, nz, u, v))
            raw_bytes = struct.pack(f"<{len(floats)}f", *floats)
            meshes.append({
                "tex": pool_tex_id,
                "quads": len(vlist) // 4,
                "v": base64.b64encode(raw_bytes).decode("ascii"),
            })
        exported_bones.append({
            "parent": b["parent"],
            "name": b["name"],
            "origin": [round(b["origin"][0] / 16.0, 4), round(b["origin"][1] / 16.0, 4), round(b["origin"][2] / 16.0, 4)],
            "rot": [round(b["rot"][0], 3), round(b["rot"][1], 3), round(b["rot"][2], 3)],
            "meshes": meshes,
        })

    # Export animations
    exported_anims: dict[str, Any] = {}
    for anim in d.get("animations", []):
        aname = str(anim.get("name") or "").strip()
        if not aname:
            continue
        length = float(anim.get("length") or 1.0)
        loop = str(anim.get("loop") or "once")
        tracks: dict[str, Any] = {}
        for uid, animator in (anim.get("animators") or {}).items():
            if not isinstance(animator, dict):
                continue
            b_idx = uuid_to_bone.get(uid)
            if b_idx is None:
                b_idx = name_to_bone.get(str(animator.get("name") or ""))
            if b_idx is None:
                continue
            chans: dict[str, list[list[float]]] = {"p": [], "r": [], "s": []}
            for kf in animator.get("keyframes", []):
                ch = kf.get("channel")
                pts = kf.get("data_points") or []
                if not pts:
                    continue
                dp = pts[0]
                t = float(kf.get("time") or 0.0)
                if ch == "position":
                    chans["p"].append([t, parse_num(dp.get("x")) / 16.0, parse_num(dp.get("y")) / 16.0, parse_num(dp.get("z")) / 16.0])
                elif ch == "rotation":
                    chans["r"].append([t, parse_num(dp.get("x")), parse_num(dp.get("y")), parse_num(dp.get("z"))])
                elif ch == "scale":
                    chans["s"].append([t, parse_num(dp.get("x"), 1.0), parse_num(dp.get("y"), 1.0), parse_num(dp.get("z"), 1.0)])
            for k in ("p", "r", "s"):
                chans[k].sort(key=lambda row: row[0])
            if chans["p"] or chans["r"] or chans["s"]:
                tracks[str(b_idx)] = {k: v for k, v in chans.items() if v}
        exported_anims[aname.lower()] = {
            "name": aname,
            "length": max(0.1, length),
            "loop": loop == "loop",
            "tracks": tracks,
        }

    return {
        "heightBlocks": round(height_b, 2),
        "widthBlocks": round(max(width_b, depth_b), 2),
        "radius": round(max(radius_b, 0.35), 3),
        "centerY": round(height_b * 0.48, 3),
        "offset": [round(-cx / 16.0, 4), round(-cy / 16.0, 4), round(-cz / 16.0, 4)],
        "cubes": len(d.get("elements", [])),
        "bones": exported_bones,
        "animations": exported_anims,
    }


def build_payload() -> dict[str, Any]:
    raw = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    tex_pool: list[str] = []
    tex_index: dict[str, int] = {}
    out_monsters: list[dict[str, Any]] = []

    for m in raw.get("monsters", []):
        entry = dict(m)
        model_rel = entry.get("model", "")
        model_baked = None
        if model_rel:
            mp = (REPO_DIR / model_rel) if not Path(model_rel).is_absolute() else Path(model_rel)
            if not mp.is_file():
                mp = MODELS_DIR / model_rel
            if mp.is_file():
                model_baked = bake_bbmodel(mp, tex_pool, tex_index)
        entry["modelData"] = model_baked
        out_monsters.append(entry)

    return {
        "title": raw.get("title", "Shangapallia Monsters"),
        "subtitle": raw.get("subtitle", "A Field Bestiary of the Realm"),
        "preface": raw.get("preface", ""),
        "textures": tex_pool,
        "monsters": out_monsters,
    }


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Shangapallia Monsters — Pixel Bestiary</title>
  <style>
    *, *::before, *::after { box-sizing: border-box; }
    html, body { margin: 0; padding: 0; }
    body {
      background: __BODY_BG__;
      color: #26170c;
      font-family: "Courier New", "Lucida Console", Consolas, monospace;
      min-height: 100vh;
      padding: 16px 12px 24px;
      image-rendering: pixelated;
    }

    .desk {
      max-width: 1120px;
      margin: 0 auto;
    }

    /* ---- Retro Pixel-Art Leather Book Cover ---- */
    .book-cover {
      position: relative;
      background-color: #3a1f13;
      background-image:
        repeating-linear-gradient(0deg, rgba(0,0,0,0.08) 0 2px, transparent 2px 4px),
        repeating-linear-gradient(90deg, rgba(255,220,160,0.03) 0 2px, transparent 2px 4px);
      padding: 14px 16px 18px;
      border: 4px solid #1b0d07;
      box-shadow:
        inset 4px 4px 0 #5b3320,
        inset -4px -4px 0 #231109,
        0 8px 0 #140a05,
        0 18px 36px rgba(0, 0, 0, 0.55);
    }

    /* Gold pixel corner brackets */
    .corner {
      position: absolute;
      width: 14px;
      height: 14px;
      background: #d8a23e;
      box-shadow: inset 2px 2px 0 #f7d67e, inset -2px -2px 0 #8a5c16;
      z-index: 8;
      pointer-events: none;
    }
    .c-tl { top: 4px; left: 4px; }
    .c-tr { top: 4px; right: 4px; }
    .c-bl { bottom: 4px; left: 4px; }
    .c-br { bottom: 4px; right: 4px; }

    /* Pixel red silk bookmark ribbon */
    .ribbon {
      position: absolute;
      top: -10px;
      left: 34px;
      width: 22px;
      height: 44px;
      background: #a52422;
      border: 2px solid #470c0b;
      box-shadow: inset 3px 0 0 #d1433e, inset -3px 0 0 #6f1413, 2px 4px 0 rgba(0,0,0,0.35);
      clip-path: polygon(0 0, 100% 0, 100% 100%, 50% 80%, 0 100%);
      z-index: 12;
    }

    /* Layered pixel page edges */
    .pages-stack {
      background: #cbb68a;
      border: 3px solid #2b1a0e;
      padding: 0 4px 6px;
      box-shadow:
        0 3px 0 #a99164,
        0 6px 0 #826d47;
    }

    /* Open 2-page parchment spread with subtle pixel-dither texture */
    .spread {
      display: grid;
      grid-template-columns: 264px 1fr;
      min-height: 680px;
      background-color: #f1e2be;
      background-image:
        radial-gradient(rgba(130, 96, 46, 0.08) 1px, transparent 0),
        radial-gradient(rgba(255, 252, 236, 0.35) 1px, transparent 0);
      background-size: 6px 6px;
      background-position: 0 0, 3px 3px;
      border: 2px solid #7d5c32;
      position: relative;
    }

    /* Pixel stepped spine shadow */
    .spread::after {
      content: "";
      position: absolute;
      top: 0;
      bottom: 0;
      left: 264px;
      width: 16px;
      transform: translateX(-50%);
      background: linear-gradient(90deg,
        transparent 0 2px,
        rgba(70, 42, 16, 0.14) 2px 6px,
        rgba(42, 22, 8, 0.34) 6px 9px,
        rgba(255, 248, 224, 0.35) 9px 11px,
        rgba(70, 42, 16, 0.14) 11px 14px,
        transparent 14px 16px);
      pointer-events: none;
      z-index: 5;
    }

    /* ---- LEFT PAGE: PIXEL INDEX ---- */
    .page-left {
      padding: 22px 18px 18px 20px;
      border-right: 2px solid #8a6739;
      display: flex;
      flex-direction: column;
      background: rgba(164, 126, 68, 0.07);
    }

    .book-crest {
      text-align: center;
      padding: 10px 8px 12px;
      margin-bottom: 12px;
      border: 2px solid #7a572c;
      background: #e6d2a4;
      box-shadow: inset 2px 2px 0 #f9edd0, inset -2px -2px 0 #b89b66;
    }
    .book-crest .eyebrow {
      font-size: 10px;
      letter-spacing: 0.2em;
      text-transform: uppercase;
      color: #7c4e1f;
      font-weight: bold;
    }
    .book-crest h1 {
      margin: 4px 0 3px;
      font-size: 17px;
      line-height: 1.2;
      text-transform: uppercase;
      letter-spacing: 0.06em;
      color: #241309;
      text-shadow: 1px 1px 0 #f9edd0;
    }
    .book-crest .sub {
      font-size: 11px;
      color: #634424;
    }

    .toc-search {
      width: 100%;
      padding: 7px 9px;
      font-family: inherit;
      font-size: 12px;
      color: #24150a;
      background: #fbf3de;
      border: 2px solid #6f4e27;
      box-shadow: inset 2px 2px 0 rgba(70, 42, 16, 0.15);
      margin-bottom: 10px;
      outline: none;
    }
    .toc-search:focus { border-color: #a96416; background: #fffaf0; }
    .toc-search::placeholder { color: #8c704c; }

    .toc-heading {
      display: flex;
      align-items: center;
      justify-content: space-between;
      font-size: 11px;
      text-transform: uppercase;
      letter-spacing: 0.1em;
      color: #5e3c1a;
      margin-bottom: 8px;
      padding-bottom: 4px;
      border-bottom: 2px solid #967241;
      font-weight: bold;
    }

    .toc-list {
      flex: 1;
      overflow-y: auto;
      padding-right: 4px;
      display: flex;
      flex-direction: column;
      gap: 4px;
    }

    .toc-btn {
      width: 100%;
      text-align: left;
      background: rgba(251, 243, 222, 0.55);
      border: 2px solid transparent;
      border-bottom: 2px solid rgba(124, 90, 46, 0.25);
      padding: 6px 8px;
      cursor: pointer;
      font-family: inherit;
      color: #29180c;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 6px;
    }
    .toc-btn:hover {
      background: #f9edd0;
      border-color: #8f6734;
    }
    .toc-btn.active {
      background: #d8a23e;
      color: #1f1006;
      border-color: #4f2f0d;
      box-shadow: inset 2px 2px 0 #f6d47d, inset -2px -2px 0 #9c6a17;
      font-weight: bold;
    }
    .toc-num { font-size: 11px; min-width: 24px; opacity: 0.85; }
    .toc-title { flex: 1; font-size: 12.5px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
    .toc-stars { font-size: 11px; color: #8e4c07; letter-spacing: 1px; }
    .toc-btn.active .toc-stars { color: #3a1a05; }

    .toc-empty {
      padding: 16px 10px;
      text-align: center;
      font-size: 12px;
      color: #634627;
      line-height: 1.55;
      border: 2px dashed #967241;
      background: rgba(251, 243, 222, 0.55);
    }

    .toc-footer {
      margin-top: 12px;
      padding-top: 8px;
      border-top: 2px solid #967241;
      font-size: 10.5px;
      color: #5e4224;
      text-align: center;
      line-height: 1.45;
    }

    /* ---- RIGHT PAGE: TOP 3D VISUAL + ATTACKS & FACTS WITH PIXEL SLIDERS ---- */
    .page-right {
      padding: 20px 24px 18px 28px;
      display: flex;
      flex-direction: column;
      min-width: 0;
    }

    .folio-header {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 8px 14px;
      padding-bottom: 10px;
      margin-bottom: 14px;
      border-bottom: 3px solid #6b4822;
    }
    .folio-title-wrap { display: flex; align-items: baseline; gap: 10px; flex-wrap: wrap; }
    .folio-roman {
      font-size: 11.5px;
      padding: 2px 6px;
      background: #6b431c;
      color: #f8ecd2;
      border: 2px solid #351e09;
      letter-spacing: 0.1em;
      font-weight: bold;
    }
    .folio-title {
      margin: 0;
      font-size: 23px;
      line-height: 1.15;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      color: #211208;
      text-shadow: 2px 2px 0 rgba(255, 250, 232, 0.85);
    }
    .folio-meta {
      display: flex;
      align-items: center;
      gap: 12px;
      font-size: 12px;
      color: #5d3e1e;
      flex-wrap: wrap;
    }
    .danger-badge {
      color: #b45d09;
      font-size: 15px;
      letter-spacing: 2px;
      text-shadow: 1px 1px 0 #fff4d6;
    }
    .danger-off { opacity: 0.25; }

    /* ---- TOP 3D SPECIMEN PLATE (Pure Mouse + Keyboard, Zero Buttons!) ---- */
    .specimen-plate {
      position: relative;
      border: 4px solid #3f2411;
      background-color: #dec99c;
      background-image:
        repeating-conic-gradient(rgba(122, 86, 40, 0.09) 0% 25%, transparent 0% 50%);
      background-size: 16px 16px;
      box-shadow:
        inset 3px 3px 0 #f6e7c4,
        inset -3px -3px 0 #a38653,
        0 4px 0 #8a6c3e;
      margin-bottom: 14px;
      overflow: hidden;
    }

    .plate-canvas-wrap {
      position: relative;
      width: 100%;
      height: 315px;
      user-select: none;
    }
    canvas#gl-canvas {
      width: 100%;
      height: 100%;
      display: block;
      cursor: grab;
      touch-action: none;
    }
    canvas#gl-canvas:active { cursor: grabbing; }

    .plate-empty {
      position: absolute;
      inset: 0;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      text-align: center;
      padding: 20px;
      color: #5d4021;
      pointer-events: none;
    }
    .plate-empty .sigil {
      width: 58px;
      height: 58px;
      border: 3px dashed #7a562b;
      background: rgba(248, 236, 206, 0.72);
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 26px;
      margin-bottom: 10px;
    }
    .plate-empty .caption { font-size: 14px; font-weight: bold; text-transform: uppercase; letter-spacing: 0.06em; color: #361f0d; }
    .plate-empty .subcap { font-size: 12px; color: #674927; margin-top: 5px; max-width: 380px; line-height: 1.5; }
    .hidden { display: none !important; }

    /* Retro action banner when an attack is triggered */
    .action-banner {
      position: absolute;
      left: 10px;
      bottom: 10px;
      padding: 4px 10px;
      background: #24130a;
      color: #ffd56b;
      border: 2px solid #d8a23e;
      box-shadow: 2px 2px 0 rgba(0, 0, 0, 0.45);
      font-size: 11.5px;
      font-weight: bold;
      letter-spacing: 0.06em;
      text-transform: uppercase;
      pointer-events: none;
      opacity: 0;
      transform: translateY(4px);
      transition: opacity 0.15s, transform 0.15s;
    }
    .action-banner.show { opacity: 1; transform: translateY(0); }

    .plate-hint {
      position: absolute;
      right: 10px;
      bottom: 8px;
      font-size: 10.5px;
      color: rgba(66, 42, 18, 0.8);
      background: rgba(244, 230, 198, 0.8);
      border: 1px solid #9c7b48;
      padding: 2px 6px;
      pointer-events: none;
    }

    /* ---- Overview ---- */
    .overview-box {
      margin: 0 0 14px;
      padding: 9px 12px;
      border: 2px solid #8a6739;
      border-left: 5px solid #7d3c16;
      background: #f8edd1;
      font-size: 12.5px;
      line-height: 1.55;
      color: #2b1a0d;
    }

    /* ---- Attacks & Facts Boxes with Dedicated Right-Side Pixel Sliders ---- */
    .sections-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 14px;
      flex: 1;
      min-height: 230px;
    }

    .book-section {
      display: flex;
      flex-direction: column;
      background: #f7ebd0;
      border: 3px solid #4c2d15;
      box-shadow: inset 2px 2px 0 #fff6df, inset -2px -2px 0 #c5aa77;
      min-height: 230px;
      max-height: 270px;
    }

    .section-head {
      padding: 7px 10px;
      background: #5b3419;
      color: #fae8be;
      border-bottom: 3px solid #351c0c;
      font-size: 12px;
      font-weight: bold;
      text-transform: uppercase;
      letter-spacing: 0.1em;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 6px;
    }
    .section-head .subhint {
      font-size: 10px;
      color: #e6c688;
      font-weight: normal;
      letter-spacing: 0.04em;
    }

    /* Scrollable content + pixel slider side-by-side */
    .scroll-shell {
      flex: 1;
      display: flex;
      min-height: 0;
      overflow: hidden;
    }

    .scroll-body {
      flex: 1;
      overflow-y: auto;
      padding: 10px;
      scrollbar-width: none;
    }
    .scroll-body::-webkit-scrollbar { display: none; }

    /* Dedicated Retro Pixel Vertical Slider Rail on the RIGHT of Attacks & Facts */
    .pixel-slider {
      width: 20px;
      flex-shrink: 0;
      background: #ccb483;
      border-left: 3px solid #4c2d15;
      display: flex;
      flex-direction: column;
      align-items: stretch;
      user-select: none;
    }
    .ps-arrow {
      height: 20px;
      border: none;
      border-bottom: 2px solid #4c2d15;
      background: #dfca9e;
      color: #3a200d;
      font-family: inherit;
      font-size: 10px;
      font-weight: bold;
      cursor: pointer;
      padding: 0;
      line-height: 1;
      box-shadow: inset 2px 2px 0 #f8ebd0, inset -1px -1px 0 #9f824e;
    }
    .ps-arrow.down { border-bottom: none; border-top: 2px solid #4c2d15; }
    .ps-arrow:hover { background: #eedcb4; }
    .ps-arrow:active { background: #b89b65; }

    .ps-track {
      flex: 1;
      position: relative;
      background-color: #bfa574;
      background-image: repeating-linear-gradient(0deg, rgba(60,34,12,0.12) 0 2px, transparent 2px 4px);
      cursor: pointer;
    }
    .ps-thumb {
      position: absolute;
      left: 2px;
      right: 2px;
      top: 0;
      height: 40px;
      background: #7c4b22;
      border: 2px solid #2e1708;
      box-shadow: inset 2px 2px 0 #b37840, inset -2px -2px 0 #4d2c10;
      cursor: grab;
    }
    .ps-thumb:active { cursor: grabbing; background: #965c29; }
    .ps-thumb.disabled {
      background: #9f875b;
      border-color: #6b5531;
      box-shadow: inset 1px 1px 0 #bfa778;
      cursor: default;
    }

    /* Clickable Retro RPG Attack Cards */
    .attack-btn {
      width: 100%;
      text-align: left;
      font-family: inherit;
      padding: 8px 9px;
      margin-bottom: 8px;
      background: #efe0bc;
      border: 2px solid #6b4822;
      box-shadow: inset 2px 2px 0 #fff6df, inset -2px -2px 0 #b89b66, 2px 2px 0 rgba(48, 26, 10, 0.25);
      cursor: pointer;
      display: block;
      color: #241409;
      transition: transform 0.06s;
    }
    .attack-btn:last-child { margin-bottom: 0; }
    .attack-btn:hover {
      background: #faecc9;
      border-color: #9e4b16;
    }
    .attack-btn:active,
    .attack-btn.playing {
      background: #f5d17a;
      border-color: #7c2414;
      box-shadow: inset 2px 2px 0 #fff3c4, inset -2px -2px 0 #b88424;
      transform: translate(1px, 1px);
    }
    .attack-head {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 6px;
      margin-bottom: 4px;
    }
    .attack-name {
      font-size: 12.5px;
      font-weight: bold;
      text-transform: uppercase;
      color: #6b1d12;
    }
    .attack-name::before { content: "▶ "; color: #a84214; }
    .attack-tag {
      font-size: 10px;
      padding: 1px 5px;
      background: #7c2414;
      color: #ffefc8;
      border: 1px solid #3c0f07;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      white-space: nowrap;
    }
    .attack-desc { font-size: 12px; line-height: 1.48; color: #2d1b0e; }

    /* Facts List */
    .facts-list {
      margin: 0;
      padding: 0;
      list-style: none;
      font-size: 12px;
      line-height: 1.5;
      color: #2b1a0d;
    }
    .facts-list li {
      padding: 6px 8px 6px 20px;
      margin-bottom: 6px;
      background: #efe0bc;
      border: 2px solid #8c6a3b;
      position: relative;
    }
    .facts-list li:last-child { margin-bottom: 0; }
    .facts-list li::before {
      content: "▪";
      position: absolute;
      left: 7px;
      top: 5px;
      color: #8c4b14;
      font-size: 13px;
    }

    .empty-note {
      font-size: 12px;
      color: #6e5030;
      line-height: 1.55;
      padding: 4px;
    }

    /* ---- Footer Page Turn Bar ---- */
    .folio-footer {
      margin-top: 14px;
      padding-top: 10px;
      border-top: 2px solid #8a6739;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      font-size: 12px;
      color: #5b3d1e;
    }
    .pixel-btn {
      font-family: inherit;
      font-size: 11.5px;
      font-weight: bold;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      padding: 5px 10px;
      border: 2px solid #3c220e;
      background: #e2cb98;
      color: #241409;
      box-shadow: inset 2px 2px 0 #fbf0d3, inset -2px -2px 0 #a38653, 2px 2px 0 rgba(0,0,0,0.22);
      cursor: pointer;
    }
    .pixel-btn:hover:not(:disabled) { background: #f3dfb0; }
    .pixel-btn:active:not(:disabled) { transform: translate(1px, 1px); box-shadow: inset 2px 2px 0 #a38653; }
    .pixel-btn:disabled { opacity: 0.4; cursor: default; }

    .footer-search-wrap {
      flex: 1;
      max-width: 340px;
      display: flex;
      align-items: center;
      gap: 6px;
    }
    .footer-search {
      flex: 1;
      min-width: 0;
      padding: 5px 8px;
      font-family: inherit;
      font-size: 11.5px;
      color: #24150a;
      background: #fbf3de;
      border: 2px solid #5a3a18;
      box-shadow: inset 2px 2px 0 rgba(70, 42, 16, 0.16);
      outline: none;
    }
    .footer-search:focus { border-color: #a96416; background: #fffaf0; }
    .footer-search::placeholder { color: #8c704c; }
    .folio-count {
      font-weight: bold;
      letter-spacing: 0.06em;
      font-size: 11px;
      color: #6b4822;
      white-space: nowrap;
    }

    @media (max-width: 820px) {
      .spread { grid-template-columns: 1fr; }
      .spread::after { display: none; }
      .page-left { border-right: none; border-bottom: 3px solid #6b4822; padding: 16px; }
      .toc-list { max-height: 150px; }
      .page-right { padding: 16px; }
      .sections-grid { grid-template-columns: 1fr; }
      .plate-canvas-wrap { height: 255px; }
    }
  </style>
</head>
<body>
  <div class="desk">
    <div class="book-cover">
      <div class="corner c-tl"></div>
      <div class="corner c-tr"></div>
      <div class="corner c-bl"></div>
      <div class="corner c-br"></div>
      <div class="ribbon" aria-hidden="true"></div>

      <div class="pages-stack">
        <div class="spread">
          <!-- LEFT PAGE: RETRO PIXEL INDEX -->
          <aside class="page-left">
            <div class="book-crest">
              <div class="eyebrow">Bestiary Tome</div>
              <h1 id="book-title">Shangapallia Monsters</h1>
              <div id="book-sub" class="sub">A Field Bestiary of the Realm</div>
            </div>

            <div class="toc-heading">
              <span>Index</span>
              <span id="entry-count">0 Entries</span>
            </div>

            <div id="toc-list" class="toc-list"></div>

            <div class="toc-footer">
              SHANGAPALLIA-MONSTERS<br>Type edits in chat to scribe
            </div>
          </aside>

          <!-- RIGHT PAGE: 3D SPECIMEN TOP + ATTACKS & FACTS WITH PIXEL SLIDERS -->
          <main class="page-right">
            <div class="folio-header">
              <div class="folio-title-wrap">
                <span id="m-roman" class="folio-roman">PAGE I</span>
                <h2 id="m-name" class="folio-title">Unwritten Page</h2>
              </div>
              <div class="folio-meta">
                <span id="m-habitat"></span>
                <span id="m-danger" class="danger-badge"></span>
              </div>
            </div>

            <!-- TOP 3D SPECIMEN STAGE (Pure mouse drag + scroll + keyboard WASD/Arrows) -->
            <section class="specimen-plate">
              <div class="plate-canvas-wrap">
                <canvas id="gl-canvas"></canvas>
                <div id="plate-empty" class="plate-empty">
                  <div class="sigil">⚔</div>
                  <div id="plate-empty-title" class="caption">Blank Specimen Plate</div>
                  <div id="plate-empty-sub" class="subcap">
                    Describe your first monster in chat — I'll craft its 3D model, attacks, and facts onto Page I.
                  </div>
                </div>
                <div id="action-banner" class="action-banner"></div>
                <div id="plate-hint" class="plate-hint">Mouse / WASD: Rotate • Scroll / Q-E: Zoom • R: Reset</div>
              </div>
            </section>

            <div id="m-overview" class="overview-box"></div>

            <!-- ATTACKS (clickable!) & FACTS, each with a retro pixel slider on the right -->
            <div class="sections-grid">
              <section class="book-section">
                <div class="section-head">
                  <span>⚔ Attacks</span>
                  <span class="subhint">Click to preview</span>
                </div>
                <div class="scroll-shell">
                  <div id="attacks-scroll" class="scroll-body"></div>
                  <div class="pixel-slider" data-for="attacks-scroll">
                    <button class="ps-arrow up" aria-label="Scroll attacks up">▲</button>
                    <div class="ps-track"><div class="ps-thumb"></div></div>
                    <button class="ps-arrow down" aria-label="Scroll attacks down">▼</button>
                  </div>
                </div>
              </section>

              <section class="book-section">
                <div class="section-head">
                  <span>✦ Facts</span>
                  <span class="subhint">Field Notes</span>
                </div>
                <div class="scroll-shell">
                  <div id="facts-scroll" class="scroll-body"></div>
                  <div class="pixel-slider" data-for="facts-scroll">
                    <button class="ps-arrow up" aria-label="Scroll facts up">▲</button>
                    <div class="ps-track"><div class="ps-thumb"></div></div>
                    <button class="ps-arrow down" aria-label="Scroll facts down">▼</button>
                  </div>
                </div>
              </section>
            </div>

            <footer class="folio-footer">
              <button id="btn-prev" class="pixel-btn">◀ Prev</button>
              <div class="footer-search-wrap">
                <input id="search-input" class="footer-search" type="text" placeholder="Search monster, attack, fact..." />
                <span id="folio-num" class="folio-count">0 / 0</span>
              </div>
              <button id="btn-next" class="pixel-btn">Next ▶</button>
            </footer>
          </main>
        </div>
      </div>
    </div>
  </div>

  <script>
    const BOOK = __BOOK_DATA_JSON__;

    function toRoman(num) {
      const pairs = [[1000,'M'],[900,'CM'],[500,'D'],[400,'CD'],[100,'C'],[90,'XC'],[50,'L'],[40,'XL'],[10,'X'],[9,'IX'],[5,'V'],[4,'IV'],[1,'I']];
      let n = Math.max(1, num), out = '';
      for (const [v, s] of pairs) { while (n >= v) { out += s; n -= v; } }
      return out;
    }

    function esc(s) {
      const d = document.createElement('div');
      d.textContent = s ?? '';
      return d.innerHTML;
    }

    // ---- Custom Retro Pixel Vertical Sliders (right of Attacks & right of Facts) ----
    const sliders = [];
    function initPixelSliders() {
      document.querySelectorAll('.pixel-slider').forEach(el => {
        const body = document.getElementById(el.dataset.for);
        const track = el.querySelector('.ps-track');
        const thumb = el.querySelector('.ps-thumb');
        const btnUp = el.querySelector('.ps-arrow.up');
        const btnDown = el.querySelector('.ps-arrow.down');

        const sync = () => {
          const maxScroll = Math.max(0, body.scrollHeight - body.clientHeight);
          const trackH = track.clientHeight || 1;
          if (maxScroll <= 1) {
            thumb.classList.add('disabled');
            thumb.style.height = trackH + 'px';
            thumb.style.top = '0px';
            return;
          }
          thumb.classList.remove('disabled');
          const ratio = body.clientHeight / body.scrollHeight;
          const thumbH = Math.max(24, Math.round(trackH * ratio));
          const maxTop = Math.max(1, trackH - thumbH);
          const top = Math.round((body.scrollTop / maxScroll) * maxTop);
          thumb.style.height = thumbH + 'px';
          thumb.style.top = top + 'px';
        };

        body.addEventListener('scroll', sync);
        btnUp.addEventListener('click', () => { body.scrollTop = Math.max(0, body.scrollTop - 42); sync(); });
        btnDown.addEventListener('click', () => { body.scrollTop += 42; sync(); });

        let dragging = false, startY = 0, startScroll = 0;
        thumb.addEventListener('pointerdown', e => {
          const maxScroll = body.scrollHeight - body.clientHeight;
          if (maxScroll <= 1) return;
          dragging = true;
          startY = e.clientY;
          startScroll = body.scrollTop;
          thumb.setPointerCapture(e.pointerId);
          e.stopPropagation();
        });
        thumb.addEventListener('pointermove', e => {
          if (!dragging) return;
          const maxScroll = body.scrollHeight - body.clientHeight;
          const maxTop = Math.max(1, track.clientHeight - thumb.clientHeight);
          const dy = e.clientY - startY;
          body.scrollTop = Math.max(0, Math.min(maxScroll, startScroll + (dy / maxTop) * maxScroll));
          sync();
        });
        const stop = () => { dragging = false; };
        thumb.addEventListener('pointerup', stop);
        thumb.addEventListener('pointercancel', stop);

        track.addEventListener('pointerdown', e => {
          if (e.target === thumb) return;
          const rect = track.getBoundingClientRect();
          const frac = Math.max(0, Math.min(1, (e.clientY - rect.top) / Math.max(1, rect.height)));
          body.scrollTop = frac * Math.max(0, body.scrollHeight - body.clientHeight);
          sync();
        });

        window.addEventListener('resize', sync);
        sliders.push(sync);
      });
    }
    function syncAllSliders() { requestAnimationFrame(() => sliders.forEach(fn => fn())); }

    // ---- Matrix Math (column-major Float32Array for WebGL) ----
    function m4Identity() { return new Float32Array([1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1]); }
    function m4Mul(a, b) {
      const o = new Float32Array(16);
      for (let c = 0; c < 4; c++) {
        for (let r = 0; r < 4; r++) {
          o[c*4+r] = a[r]*b[c*4] + a[4+r]*b[c*4+1] + a[8+r]*b[c*4+2] + a[12+r]*b[c*4+3];
        }
      }
      return o;
    }
    function m4Translate(x, y, z) { return new Float32Array([1,0,0,0, 0,1,0,0, 0,0,1,0, x,y,z,1]); }
    function m4Scale(sx, sy, sz) { return new Float32Array([sx,0,0,0, 0,sy,0,0, 0,0,sz,0, 0,0,0,1]); }
    function m4RotX(deg) {
      const r = deg * Math.PI / 180, c = Math.cos(r), s = Math.sin(r);
      return new Float32Array([1,0,0,0, 0,c,s,0, 0,-s,c,0, 0,0,0,1]);
    }
    function m4RotY(deg) {
      const r = deg * Math.PI / 180, c = Math.cos(r), s = Math.sin(r);
      return new Float32Array([c,0,-s,0, 0,1,0,0, s,0,c,0, 0,0,0,1]);
    }
    function m4RotZ(deg) {
      const r = deg * Math.PI / 180, c = Math.cos(r), s = Math.sin(r);
      return new Float32Array([c,s,0,0, -s,c,0,0, 0,0,1,0, 0,0,0,1]);
    }
    function m4ToNormalMat3(m) {
      return new Float32Array([m[0],m[1],m[2], m[4],m[5],m[6], m[8],m[9],m[10]]);
    }
    function m4Perspective(fovy, aspect, near, far) {
      const f = 1 / Math.tan(fovy / 2), nf = 1 / (near - far);
      return new Float32Array([f/aspect,0,0,0, 0,f,0,0, 0,0,(far+near)*nf,-1, 0,0,2*far*near*nf,0]);
    }
    function m4LookAt(eye, center, up) {
      let zx = eye[0]-center[0], zy = eye[1]-center[1], zz = eye[2]-center[2];
      let len = Math.hypot(zx, zy, zz) || 1; zx/=len; zy/=len; zz/=len;
      let xx = up[1]*zz - up[2]*zy, xy = up[2]*zx - up[0]*zz, xz = up[0]*zy - up[1]*zx;
      len = Math.hypot(xx, xy, xz) || 1; xx/=len; xy/=len; xz/=len;
      const yx = zy*xz - zz*xy, yy = zz*xx - zx*xz, yz = zx*xy - zy*xx;
      return new Float32Array([
        xx,yx,zx,0, xy,yy,zy,0, xz,yz,zz,0,
        -(xx*eye[0]+xy*eye[1]+xz*eye[2]), -(yx*eye[0]+yy*eye[1]+yz*eye[2]), -(zx*eye[0]+zy*eye[1]+zz*eye[2]), 1
      ]);
    }

    // ---- Animated Skeletal WebGL1 Blockbench Specimen Viewer ----
    class AnimatedSpecimenStage {
      constructor(canvas) {
        this.canvas = canvas;
        this.gl = canvas.getContext('webgl', { alpha: true, antialias: true });
        this.yaw = Math.PI + 0.55;
        this.pitch = 0.22;
        this.zoom = 1.0;
        this.dragging = false;
        this.lastX = 0;
        this.lastY = 0;
        this.keys = new Set();

        this.model = null;
        this.boneMeshes = [];
        this.texCache = new Map();

        // Animation playback state
        this.idleTime = 0;
        this.activeAttack = null; // { clipName, style, t, duration, label, onDone }

        if (this.gl) {
          this.initGL();
          this.bindControls();
          this.resize();
          window.addEventListener('resize', () => this.resize());
          this.lastFrame = performance.now();
          this.loop(this.lastFrame);
        }
      }

      initGL() {
        const gl = this.gl;
        this.prog = this.makeProgram(`
          attribute vec3 aPos;
          attribute vec3 aNorm;
          attribute vec2 aUV;
          uniform mat4 uVP;
          uniform mat4 uModel;
          uniform mat3 uNormMat;
          varying vec3 vNorm;
          varying vec2 vUV;
          void main() {
            gl_Position = uVP * uModel * vec4(aPos, 1.0);
            vNorm = normalize(uNormMat * aNorm);
            vUV = aUV;
          }
        `, `
          precision mediump float;
          uniform sampler2D uTex;
          uniform float uFlash;
          varying vec3 vNorm;
          varying vec2 vUV;
          void main() {
            vec4 col = texture2D(uTex, vUV);
            if (col.a < 0.1) discard;
            vec3 n = normalize(gl_FrontFacing ? vNorm : -vNorm);
            vec3 keyDir = normalize(vec3(0.55, 0.85, 0.45));
            vec3 fillDir = normalize(vec3(-0.6, 0.25, -0.5));
            float key = max(dot(n, keyDir), 0.0) * 0.62;
            float fill = max(dot(n, fillDir), 0.0) * 0.22;
            float hemi = mix(0.32, 0.48, n.y * 0.5 + 0.5);
            float light = clamp(hemi + key + fill, 0.36, 1.12);
            vec3 rgb = mix(col.rgb * light, vec3(1.0, 0.92, 0.68), uFlash * 0.38);
            gl_FragColor = vec4(rgb, col.a);
          }
        `);
        this.loc = {
          aPos: gl.getAttribLocation(this.prog, 'aPos'),
          aNorm: gl.getAttribLocation(this.prog, 'aNorm'),
          aUV: gl.getAttribLocation(this.prog, 'aUV'),
          uVP: gl.getUniformLocation(this.prog, 'uVP'),
          uModel: gl.getUniformLocation(this.prog, 'uModel'),
          uNormMat: gl.getUniformLocation(this.prog, 'uNormMat'),
          uTex: gl.getUniformLocation(this.prog, 'uTex'),
          uFlash: gl.getUniformLocation(this.prog, 'uFlash'),
        };

        this.gridProg = this.makeProgram(
          `attribute vec3 aPos; uniform mat4 uMVP; void main() { gl_Position = uMVP * vec4(aPos, 1.0); }`,
          `precision mediump float; uniform vec4 uColor; void main() { gl_FragColor = uColor; }`
        );
        this.gridLoc = {
          aPos: gl.getAttribLocation(this.gridProg, 'aPos'),
          uMVP: gl.getUniformLocation(this.gridProg, 'uMVP'),
          uColor: gl.getUniformLocation(this.gridProg, 'uColor'),
        };

        const lines = [];
        const half = 2.0, step = 0.5;
        for (let v = -half; v <= half + 0.001; v += step) {
          lines.push(-half, 0, v, half, 0, v);
          lines.push(v, 0, -half, v, 0, half);
        }
        this.gridBuffer = gl.createBuffer();
        gl.bindBuffer(gl.ARRAY_BUFFER, this.gridBuffer);
        gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(lines), gl.STATIC_DRAW);
        this.gridCount = lines.length / 3;

        gl.enable(gl.DEPTH_TEST);
        gl.disable(gl.CULL_FACE);
      }

      makeProgram(vsSrc, fsSrc) {
        const gl = this.gl;
        const vs = gl.createShader(gl.VERTEX_SHADER);
        gl.shaderSource(vs, vsSrc); gl.compileShader(vs);
        const fs = gl.createShader(gl.FRAGMENT_SHADER);
        gl.shaderSource(fs, fsSrc); gl.compileShader(fs);
        const p = gl.createProgram();
        gl.attachShader(p, vs); gl.attachShader(p, fs); gl.linkProgram(p);
        return p;
      }

      getTexture(idx) {
        if (this.texCache.has(idx)) return this.texCache.get(idx);
        const gl = this.gl;
        const tex = gl.createTexture();
        gl.bindTexture(gl.TEXTURE_2D, tex);
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array([170, 155, 130, 255]));
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
        const img = new Image();
        img.onload = () => {
          gl.bindTexture(gl.TEXTURE_2D, tex);
          gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false);
          gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, img);
          gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST);
          gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST);
          gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
          gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
        };
        img.src = BOOK.textures[idx];
        this.texCache.set(idx, tex);
        return tex;
      }

      loadModel(model) {
        if (!this.gl) return;
        const gl = this.gl;
        for (const list of this.boneMeshes) {
          for (const m of list) { gl.deleteBuffer(m.vbo); gl.deleteBuffer(m.ibo); }
        }
        this.boneMeshes = [];
        this.model = model;
        this.activeAttack = null;
        this.idleTime = 0;
        if (!model || !model.bones) return;

        for (const b of model.bones) {
          const list = [];
          for (const mesh of (b.meshes || [])) {
            const bin = atob(mesh.v);
            const bytes = new Uint8Array(bin.length);
            for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
            const vbo = gl.createBuffer();
            gl.bindBuffer(gl.ARRAY_BUFFER, vbo);
            gl.bufferData(gl.ARRAY_BUFFER, bytes, gl.STATIC_DRAW);

            const quads = mesh.quads;
            const idxArr = new Uint16Array(quads * 6);
            for (let q = 0; q < quads; q++) {
              const v0 = q * 4, o = q * 6;
              idxArr[o] = v0; idxArr[o+1] = v0+1; idxArr[o+2] = v0+2;
              idxArr[o+3] = v0; idxArr[o+4] = v0+2; idxArr[o+5] = v0+3;
            }
            const ibo = gl.createBuffer();
            gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ibo);
            gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, idxArr, gl.STATIC_DRAW);
            list.push({ vbo, ibo, count: quads * 6, tex: this.getTexture(mesh.tex) });
          }
          this.boneMeshes.push(list);
        }
        this.resetCamera();
      }

      resetCamera() {
        this.yaw = Math.PI + 0.55;
        this.pitch = 0.22;
        this.zoom = 1.0;
      }

      triggerAttack(attackObj, onDone) {
        const name = typeof attackObj === 'string' ? attackObj : (attackObj.name || 'Attack');
        const wantedAnim = (typeof attackObj === 'object' && attackObj.animation) ? attackObj.animation.toLowerCase() : '';
        const anims = (this.model && this.model.animations) ? this.model.animations : {};

        // 1. Exact animation clip name from attack.animation
        let clipName = wantedAnim && anims[wantedAnim] ? wantedAnim : null;
        // 2. Fuzzy match clip name against attack title or common attack clip names
        if (!clipName) {
          const low = name.toLowerCase();
          for (const key of Object.keys(anims)) {
            if (low.includes(key) || key.includes(low.split(' ')[0])) { clipName = key; break; }
          }
        }
        if (!clipName) {
          for (const fallback of ['attack', 'bite', 'slam', 'slash', 'pounce', 'roar', 'cast', 'shoot']) {
            if (anims[fallback]) { clipName = fallback; break; }
          }
        }

        // 3. Procedural attack style fallback if .bbmodel has no matching clip
        const style = (typeof attackObj === 'object' && attackObj.style)
          ? attackObj.style
          : this.guessStyle(name + ' ' + (attackObj.description || ''));

        const duration = clipName ? Math.max(0.45, anims[clipName].length) : 0.85;
        this.activeAttack = { clipName, style, t: 0, duration, label: name, onDone };
      }

      guessStyle(text) {
        const t = text.toLowerCase();
        if (/spin|whirl|sweep|tail|cleave/.test(t)) return 'spin';
        if (/slam|stomp|smash|crush|pound/.test(t)) return 'slam';
        if (/leap|pounce|jump|hop/.test(t)) return 'leap';
        if (/breath|fire|spit|bolt|cast|beam|scream|roar|howl/.test(t)) return 'cast';
        return 'lunge';
      }

      sampleChannel(kfs, t, defVal) {
        if (!kfs || !kfs.length) return defVal;
        if (t <= kfs[0][0]) return [kfs[0][1], kfs[0][2], kfs[0][3]];
        const last = kfs[kfs.length - 1];
        if (t >= last[0]) return [last[1], last[2], last[3]];
        for (let i = 0; i < kfs.length - 1; i++) {
          const a = kfs[i], b = kfs[i + 1];
          if (t >= a[0] && t <= b[0]) {
            const span = Math.max(1e-5, b[0] - a[0]);
            const f = (t - a[0]) / span;
            return [a[1] + (b[1]-a[1])*f, a[2] + (b[2]-a[2])*f, a[3] + (b[3]-a[3])*f];
          }
        }
        return defVal;
      }

      bindControls() {
        const c = this.canvas;
        c.addEventListener('pointerdown', e => {
          this.dragging = true; this.lastX = e.clientX; this.lastY = e.clientY;
          c.setPointerCapture(e.pointerId);
        });
        c.addEventListener('pointermove', e => {
          if (!this.dragging) return;
          this.yaw += (e.clientX - this.lastX) * 0.01;
          this.pitch = Math.max(-1.25, Math.min(1.25, this.pitch + (e.clientY - this.lastY) * 0.008));
          this.lastX = e.clientX; this.lastY = e.clientY;
        });
        const stop = () => { this.dragging = false; };
        c.addEventListener('pointerup', stop);
        c.addEventListener('pointercancel', stop);
        c.addEventListener('wheel', e => {
          e.preventDefault();
          this.zoom = Math.max(0.42, Math.min(2.8, this.zoom * (e.deltaY > 0 ? 1.1 : 0.91)));
        }, { passive: false });

        window.addEventListener('keydown', e => {
          if (document.activeElement && (document.activeElement.tagName === 'INPUT' || document.activeElement.tagName === 'TEXTAREA')) return;
          const k = e.key.toLowerCase();
          if (['w','a','s','d','q','e','r','arrowup','arrowdown','arrowleft','arrowright','+','=','-','_'].includes(k)) {
            if (k.startsWith('arrow')) e.preventDefault();
            if (k === 'r') this.resetCamera();
            else this.keys.add(k);
          }
        });
        window.addEventListener('keyup', e => { this.keys.delete(e.key.toLowerCase()); });
        window.addEventListener('blur', () => { this.keys.clear(); });
      }

      resize() {
        if (!this.gl) return;
        const r = this.canvas.getBoundingClientRect();
        const dpr = Math.min(window.devicePixelRatio || 1, 2);
        const w = Math.max(1, Math.round(r.width * dpr));
        const h = Math.max(1, Math.round(r.height * dpr));
        if (this.canvas.width !== w || this.canvas.height !== h) {
          this.canvas.width = w; this.canvas.height = h;
          this.gl.viewport(0, 0, w, h);
        }
      }

      loop(now) {
        const dt = Math.min(0.05, (now - this.lastFrame) / 1000);
        this.lastFrame = now;

        // Keyboard orbit & zoom
        const rotSpd = 2.0 * dt;
        if (this.keys.has('a') || this.keys.has('arrowleft')) this.yaw -= rotSpd;
        if (this.keys.has('d') || this.keys.has('arrowright')) this.yaw += rotSpd;
        if (this.keys.has('w') || this.keys.has('arrowup')) this.pitch = Math.min(1.25, this.pitch + rotSpd * 0.7);
        if (this.keys.has('s') || this.keys.has('arrowdown')) this.pitch = Math.max(-1.25, this.pitch - rotSpd * 0.7);
        if (this.keys.has('e') || this.keys.has('+') || this.keys.has('=')) this.zoom = Math.max(0.42, this.zoom * (1 - 1.3 * dt));
        if (this.keys.has('q') || this.keys.has('-') || this.keys.has('_')) this.zoom = Math.min(2.8, this.zoom * (1 + 1.3 * dt));

        this.idleTime += dt;
        if (this.activeAttack) {
          this.activeAttack.t += dt;
          if (this.activeAttack.t >= this.activeAttack.duration) {
            const done = this.activeAttack.onDone;
            this.activeAttack = null;
            if (done) done();
          }
        }

        this.render();
        requestAnimationFrame(t => this.loop(t));
      }

      computeRootProcedural() {
        let px = 0, py = 0, pz = 0, rx = 0, ry = 0, rz = 0, flash = 0;
        if (this.activeAttack && !this.activeAttack.clipName) {
          const u = Math.min(1, this.activeAttack.t / this.activeAttack.duration);
          const s = this.activeAttack.style;
          if (s === 'lunge') {
            if (u < 0.3) { const k = u / 0.3; pz = 0.25 * k; rx = -14 * k; }
            else if (u < 0.55) { const k = (u - 0.3) / 0.25; pz = 0.25 - 0.95 * k; rx = -14 + 34 * k; py = 0.14 * Math.sin(k * Math.PI); flash = Math.sin(k * Math.PI); }
            else { const k = (u - 0.55) / 0.45; pz = -0.7 * (1 - k); rx = 20 * (1 - k); }
          } else if (s === 'slam') {
            if (u < 0.4) { const k = u / 0.4; py = 0.55 * k; rx = -24 * k; }
            else if (u < 0.6) { const k = (u - 0.4) / 0.2; py = 0.55 * (1 - k); rx = -24 + 52 * k; flash = k; }
            else { const k = (u - 0.6) / 0.4; rx = 28 * (1 - k); py = 0.06 * Math.sin(k * Math.PI * 2) * (1 - k); flash = Math.max(0, 1 - k * 2.5); }
          } else if (s === 'spin') {
            ry = 360 * Math.sin(u * Math.PI * 0.5);
            py = 0.22 * Math.sin(u * Math.PI);
            rz = 10 * Math.sin(u * Math.PI * 2);
            flash = Math.sin(u * Math.PI) * 0.8;
          } else if (s === 'leap') {
            py = 0.9 * Math.sin(u * Math.PI);
            pz = -0.75 * Math.sin(u * Math.PI);
            rx = -18 + 38 * u;
            flash = u > 0.45 && u < 0.7 ? 1 : 0;
          } else if (s === 'cast') {
            if (u < 0.35) { const k = u / 0.35; rx = -22 * k; py = 0.12 * k; }
            else if (u < 0.7) { const k = (u - 0.35) / 0.35; rx = -22 + 34 * k; pz = -0.22 * k; flash = 1.0; }
            else { const k = (u - 0.7) / 0.3; rx = 12 * (1 - k); pz = -0.22 * (1 - k); py = 0.12 * (1 - k); flash = 1 - k; }
          }
        } else if (this.activeAttack && this.activeAttack.clipName) {
          const u = this.activeAttack.t / this.activeAttack.duration;
          flash = u > 0.3 && u < 0.6 ? Math.sin(((u - 0.3) / 0.3) * Math.PI) * 0.75 : 0;
        } else {
          // Subtle living idle breath when no Blockbench idle clip exists
          const hasIdle = this.model && this.model.animations && this.model.animations['idle'];
          if (!hasIdle) {
            py = Math.sin(this.idleTime * 2.4) * 0.025;
            rx = Math.sin(this.idleTime * 1.6) * 1.5;
          }
        }
        let m = m4Translate(px, py, pz);
        if (ry) m = m4Mul(m, m4RotY(ry));
        if (rx) m = m4Mul(m, m4RotX(rx));
        if (rz) m = m4Mul(m, m4RotZ(rz));
        return { mat: m, flash };
      }

      render() {
        const gl = this.gl;
        if (!gl) return;
        gl.clearColor(0, 0, 0, 0);
        gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
        if (!this.model || !this.model.bones || !this.model.bones.length) return;

        const aspect = this.canvas.width / Math.max(1, this.canvas.height);
        const rad = this.model.radius || 1.2;
        const cy = this.model.centerY || 0.9;
        const dist = (rad * 2.55) * this.zoom;
        const eye = [
          Math.sin(this.yaw) * Math.cos(this.pitch) * dist,
          cy + Math.sin(this.pitch) * dist,
          Math.cos(this.yaw) * Math.cos(this.pitch) * dist,
        ];
        const vp = m4Mul(m4Perspective(40 * Math.PI / 180, aspect, 0.05, Math.max(60, dist * 8)), m4LookAt(eye, [0, cy, 0], [0, 1, 0]));

        // Floor pixel grid
        const gs = Math.max(0.6, Math.min(3.5, (this.model.widthBlocks || 1) * 0.65));
        gl.useProgram(this.gridProg);
        gl.uniformMatrix4fv(this.gridLoc.uMVP, false, m4Mul(vp, m4Scale(gs, 1, gs)));
        gl.uniform4f(this.gridLoc.uColor, 0.36, 0.24, 0.11, 0.28);
        gl.bindBuffer(gl.ARRAY_BUFFER, this.gridBuffer);
        gl.enableVertexAttribArray(this.gridLoc.aPos);
        gl.vertexAttribPointer(this.gridLoc.aPos, 3, gl.FLOAT, false, 0, 0);
        gl.drawArrays(gl.LINES, 0, this.gridCount);
        gl.disableVertexAttribArray(this.gridLoc.aPos);

        // Select active Blockbench clip (attack clip or idle clip)
        const anims = this.model.animations || {};
        let clip = null, clipTime = 0;
        if (this.activeAttack && this.activeAttack.clipName && anims[this.activeAttack.clipName]) {
          clip = anims[this.activeAttack.clipName];
          clipTime = this.activeAttack.t;
        } else if (anims['idle']) {
          clip = anims['idle'];
          clipTime = this.idleTime % clip.length;
        }

        const proc = this.computeRootProcedural();
        const off = this.model.offset || [0, 0, 0];
        const rootBase = m4Mul(proc.mat, m4Translate(off[0], off[1], off[2]));

        // Evaluate skeletal bone hierarchy
        const worldMats = new Array(this.model.bones.length);
        for (let i = 0; i < this.model.bones.length; i++) {
          const b = this.model.bones[i];
          const parentM = b.parent < 0 ? rootBase : worldMats[b.parent];
          const tr = clip && clip.tracks ? clip.tracks[String(i)] : null;
          const ap = tr && tr.p ? this.sampleChannel(tr.p, clipTime, [0, 0, 0]) : [0, 0, 0];
          const ar = tr && tr.r ? this.sampleChannel(tr.r, clipTime, [0, 0, 0]) : [0, 0, 0];
          const as = tr && tr.s ? this.sampleChannel(tr.s, clipTime, [1, 1, 1]) : [1, 1, 1];

          const ox = b.origin[0], oy = b.origin[1], oz = b.origin[2];
          const rx = b.rot[0] + ar[0], ry = b.rot[1] + ar[1], rz = b.rot[2] + ar[2];

          let local = m4Translate(ox + ap[0], oy + ap[1], oz + ap[2]);
          if (Math.abs(rz) > 1e-4) local = m4Mul(local, m4RotZ(rz));
          if (Math.abs(ry) > 1e-4) local = m4Mul(local, m4RotY(ry));
          if (Math.abs(rx) > 1e-4) local = m4Mul(local, m4RotX(rx));
          if (Math.abs(as[0]-1) > 1e-4 || Math.abs(as[1]-1) > 1e-4 || Math.abs(as[2]-1) > 1e-4) {
            local = m4Mul(local, m4Scale(as[0], as[1], as[2]));
          }
          local = m4Mul(local, m4Translate(-ox, -oy, -oz));
          worldMats[i] = m4Mul(parentM, local);
        }

        gl.useProgram(this.prog);
        gl.uniformMatrix4fv(this.loc.uVP, false, vp);
        gl.uniform1f(this.loc.uFlash, proc.flash);
        gl.activeTexture(gl.TEXTURE0);
        gl.uniform1i(this.loc.uTex, 0);

        const stride = 32;
        for (let i = 0; i < this.boneMeshes.length; i++) {
          const list = this.boneMeshes[i];
          if (!list.length) continue;
          const wm = worldMats[i];
          gl.uniformMatrix4fv(this.loc.uModel, false, wm);
          gl.uniformMatrix3fv(this.loc.uNormMat, false, m4ToNormalMat3(wm));
          for (const m of list) {
            gl.bindTexture(gl.TEXTURE_2D, m.tex);
            gl.bindBuffer(gl.ARRAY_BUFFER, m.vbo);
            gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, m.ibo);
            gl.enableVertexAttribArray(this.loc.aPos);
            gl.enableVertexAttribArray(this.loc.aNorm);
            gl.enableVertexAttribArray(this.loc.aUV);
            gl.vertexAttribPointer(this.loc.aPos, 3, gl.FLOAT, false, stride, 0);
            gl.vertexAttribPointer(this.loc.aNorm, 3, gl.FLOAT, false, stride, 12);
            gl.vertexAttribPointer(this.loc.aUV, 2, gl.FLOAT, false, stride, 24);
            gl.drawElements(gl.TRIANGLES, m.count, gl.UNSIGNED_SHORT, 0);
          }
        }
      }
    }

    // ---- Book Controller ----
    initPixelSliders();
    const stage = new AnimatedSpecimenStage(document.getElementById('gl-canvas'));
    let filtered = [...BOOK.monsters];
    let currentIdx = 0;
    let bannerTimer = null;

    document.getElementById('book-title').textContent = BOOK.title || 'Shangapallia Monsters';
    document.getElementById('book-sub').textContent = BOOK.subtitle || 'A Field Bestiary of the Realm';

    function showActionBanner(text) {
      const b = document.getElementById('action-banner');
      b.textContent = text;
      b.classList.add('show');
      if (bannerTimer) clearTimeout(bannerTimer);
      bannerTimer = setTimeout(() => b.classList.remove('show'), 1400);
    }

    function renderAll() {
      const total = BOOK.monsters.length;
      document.getElementById('entry-count').textContent = `${total} ${total === 1 ? 'Entry' : 'Entries'}`;
      renderTOC();
      renderPage();
    }

    function renderTOC() {
      const toc = document.getElementById('toc-list');
      if (BOOK.monsters.length === 0) {
        toc.innerHTML = `<div class="toc-empty">PAGES ARE BLANK.<br><br>Describe Creature #1 in chat to scribe Page I.</div>`;
        return;
      }
      if (filtered.length === 0) {
        toc.innerHTML = `<div class="toc-empty">No matching creatures.</div>`;
        return;
      }
      toc.innerHTML = filtered.map((m, i) => {
        const origIdx = BOOK.monsters.indexOf(m);
        const active = i === currentIdx ? 'active' : '';
        const stars = m.danger > 0 ? '★'.repeat(Math.min(5, m.danger)) : '';
        return `<button class="toc-btn ${active}" data-i="${i}">
          <span class="toc-num">${toRoman(origIdx + 1)}.</span>
          <span class="toc-title">${esc(m.name)}</span>
          <span class="toc-stars">${stars}</span>
        </button>`;
      }).join('');
      toc.querySelectorAll('.toc-btn').forEach(btn => {
        btn.addEventListener('click', () => {
          currentIdx = Number(btn.dataset.i);
          renderAll();
        });
      });
    }

    function renderPage() {
      const btnPrev = document.getElementById('btn-prev');
      const btnNext = document.getElementById('btn-next');
      const emptyPlate = document.getElementById('plate-empty');
      const atkScroll = document.getElementById('attacks-scroll');
      const factsScroll = document.getElementById('facts-scroll');
      atkScroll.scrollTop = 0;
      factsScroll.scrollTop = 0;

      if (filtered.length === 0) {
        btnPrev.disabled = true;
        btnNext.disabled = true;
        document.getElementById('m-roman').textContent = 'PAGE I';
        document.getElementById('m-name').textContent = BOOK.monsters.length === 0 ? 'Awaiting First Creature' : 'No Match';
        document.getElementById('m-habitat').textContent = '';
        document.getElementById('m-danger').innerHTML = '';
        document.getElementById('m-overview').textContent = BOOK.preface || 'Describe your first monster in chat to begin the Bestiary.';
        document.getElementById('m-overview').classList.remove('hidden');
        atkScroll.innerHTML = '<div class="empty-note">Attacks appear here. Click any attack to watch the monster perform it above!</div>';
        factsScroll.innerHTML = '<div class="empty-note">Facts, weaknesses, and field observations appear here.</div>';
        document.getElementById('folio-num').textContent = '0 / 0';
        emptyPlate.classList.remove('hidden');
        stage.loadModel(null);
        syncAllSliders();
        return;
      }

      if (currentIdx < 0) currentIdx = 0;
      if (currentIdx >= filtered.length) currentIdx = filtered.length - 1;
      const m = filtered[currentIdx];
      const origNum = BOOK.monsters.indexOf(m) + 1;

      btnPrev.disabled = currentIdx <= 0;
      btnNext.disabled = currentIdx >= filtered.length - 1;

      document.getElementById('m-roman').textContent = `PAGE ${toRoman(origNum)}`;
      document.getElementById('m-name').textContent = m.name || 'Unnamed Creature';
      document.getElementById('m-habitat').textContent = m.habitat ? `Habitat: ${m.habitat}` : '';
      if (m.danger > 0) {
        let s = '';
        for (let i = 1; i <= 5; i++) s += i <= m.danger ? '★' : '<span class="danger-off">★</span>';
        document.getElementById('m-danger').innerHTML = s;
      } else {
        document.getElementById('m-danger').innerHTML = '';
      }

      // 3D Specimen
      if (m.modelData && m.modelData.bones && m.modelData.bones.length > 0) {
        emptyPlate.classList.add('hidden');
        stage.loadModel(m.modelData);
      } else {
        emptyPlate.classList.remove('hidden');
        document.getElementById('plate-empty-title').textContent = `${m.name} — Model Pending`;
        document.getElementById('plate-empty-sub').textContent = 'Ask me in chat to build or link a 3D .bbmodel for this creature.';
        stage.loadModel(null);
      }

      // Overview
      const ov = document.getElementById('m-overview');
      if (m.description) {
        ov.textContent = m.description;
        ov.classList.remove('hidden');
      } else {
        ov.classList.add('hidden');
      }

      // Clickable Attacks!
      const attacks = m.attacks || [];
      if (attacks.length === 0) {
        atkScroll.innerHTML = '<div class="empty-note">No attacks recorded yet.</div>';
      } else {
        atkScroll.innerHTML = attacks.map((a, idx) => {
          if (typeof a === 'string') {
            return `<button class="attack-btn" data-ai="${idx}">
              <div class="attack-head"><span class="attack-name">Attack ${idx + 1}</span></div>
              <div class="attack-desc">${esc(a)}</div>
            </button>`;
          }
          const tag = a.tag ? `<span class="attack-tag">${esc(a.tag)}</span>` : '';
          return `<button class="attack-btn" data-ai="${idx}">
            <div class="attack-head"><span class="attack-name">${esc(a.name || 'Attack')}</span>${tag}</div>
            <div class="attack-desc">${esc(a.description || '')}</div>
          </button>`;
        }).join('');

        atkScroll.querySelectorAll('.attack-btn').forEach(btn => {
          btn.addEventListener('click', () => {
            const a = attacks[Number(btn.dataset.ai)];
            atkScroll.querySelectorAll('.attack-btn').forEach(b => b.classList.remove('playing'));
            btn.classList.add('playing');
            const lbl = typeof a === 'string' ? a.slice(0, 28) : (a.name || 'Attack');
            showActionBanner(`⚔ ${lbl}!`);
            stage.triggerAttack(a, () => btn.classList.remove('playing'));
          });
        });
      }

      // Facts
      const facts = m.facts || [];
      if (facts.length === 0) {
        factsScroll.innerHTML = '<div class="empty-note">No facts recorded yet.</div>';
      } else {
        factsScroll.innerHTML = '<ul class="facts-list">' + facts.map(f => `<li>${esc(f)}</li>`).join('') + '</ul>';
      }

      document.getElementById('folio-num').textContent = `${toRoman(origNum)} / ${toRoman(BOOK.monsters.length)}`;
      syncAllSliders();
    }

    document.getElementById('search-input').addEventListener('input', e => {
      const q = e.target.value.trim().toLowerCase();
      filtered = BOOK.monsters.filter(m => {
        if (!q) return true;
        const atkTxt = (m.attacks || []).map(a => typeof a === 'string' ? a : `${a.name} ${a.tag || ''} ${a.description}`).join(' ');
        const hay = [m.name, m.habitat, m.description, atkTxt, ...(m.facts || [])].join(' ').toLowerCase();
        return hay.includes(q);
      });
      currentIdx = 0;
      renderAll();
    });

    document.getElementById('btn-prev').addEventListener('click', () => { if (currentIdx > 0) { currentIdx--; renderAll(); } });
    document.getElementById('btn-next').addEventListener('click', () => { if (currentIdx < filtered.length - 1) { currentIdx++; renderAll(); } });

    renderAll();
  </script>
</body>
</html>
"""


def render_html(payload: dict[str, Any], artifact_mode: bool) -> str:
    data_json = json.dumps(payload, separators=(",", ":")).replace("</", "<\\/")
    body_bg = "var(--background)" if artifact_mode else "#1b1410"
    return (
        HTML_TEMPLATE
        .replace("__BODY_BG__", body_bg)
        .replace("__BOOK_DATA_JSON__", data_json)
    )


def main() -> None:
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    payload = build_payload()

    web_out = REPO_DIR / "index.html"
    web_html = render_html(payload, artifact_mode=False)
    web_out.write_text(web_html, encoding="utf-8")
    print(f"Built {web_out} ({len(web_html) // 1024} KB) — {len(payload['monsters'])} monster(s)")

    args = sys.argv[1:]
    if "--out" in args:
        idx = args.index("--out")
        if idx + 1 < len(args):
            art_out = Path(args[idx + 1])
            art_html = render_html(payload, artifact_mode=True)
            art_out.parent.mkdir(parents=True, exist_ok=True)
            art_out.write_text(art_html, encoding="utf-8")
            print(f"Built artifact {art_out} ({len(art_html) // 1024} KB)")


if __name__ == "__main__":
    main()
