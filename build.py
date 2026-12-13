#!/usr/bin/env python3
"""
Builds the Shangapallia Monsters retro pixel-art interactive 3D Bestiary book from:
  - monsters.json      (the book's entries, starting from 0)
  - models/*.bbmodel   (3D Blockbench models + skeletal animations)

Usage:
  python build.py                     # rebuilds index.html in this repo
  python build.py --out <path.html>   # also writes a copy (e.g. side-pane artifact)
  python build.py --book creatures --site <path.html>
                                      # another book of the same kind, from creatures.json (its title and
                                      # author in it): Creatures, by Sevgi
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
    extent_pts: list[tuple[float, float, float]] = []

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
                if not bones[b_idx]["name"].startswith("prop_"):
                    if pt_w[0] < min_x: min_x = pt_w[0]
                    if pt_w[1] < min_y: min_y = pt_w[1]
                    if pt_w[2] < min_z: min_z = pt_w[2]
                    if pt_w[0] > max_x: max_x = pt_w[0]
                    if pt_w[1] > max_y: max_y = pt_w[1]
                    if pt_w[2] > max_z: max_z = pt_w[2]
                    extent_pts.append(pt_w)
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
    # The sphere round the point the camera looks at that holds all of the model: the viewer stands the camera back
    # far enough for it whenever its usual distance would cut a part off (a head thrust out, a long tail)
    look_y = min_y + height_b * 0.48 * 16.0
    fit_b = max((math.dist(p, (cx, look_y, cz)) for p in extent_pts), default=0.0) / 16.0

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
        "fit": round(fit_b, 3),
        "offset": [round(-cx / 16.0, 4), round(-cy / 16.0, 4), round(-cz / 16.0, 4)],
        "cubes": len(d.get("elements", [])),
        "bones": exported_bones,
        "animations": exported_anims,
    }


def build_payload(data_file: Path = DATA_FILE) -> dict[str, Any]:
    raw = json.loads(data_file.read_text(encoding="utf-8"))
    tex_pool: list[str] = []
    tex_index: dict[str, int] = {}
    out_monsters: list[dict[str, Any]] = []

    for m in raw.get("monsters", raw.get("creatures", [])):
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
        "book": raw.get("book", "Monsters"),
        "author": raw.get("author", "Shangapallia"),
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
  <title>__PAGE_TITLE__</title>
  <style>
    *, *::before, *::after { box-sizing: border-box; }
    html, body { margin: 0; padding: 0; }
    body {
      background: __BODY_BG__;
      color: #231d16;
      font-family: "Courier New", Courier, monospace;
      min-height: 100vh;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 20px 20px 24px;
      image-rendering: pixelated;
    }

    /* ---- Widescreen Open Two-Page Paper Spread (fits 16:9 / 16:10 monitors naturally) ---- */
    .spread-shell {
      position: relative;
      width: 100%;
      max-width: 1180px;
      background-color: #f2ead8;
      background-image:
        radial-gradient(rgba(95, 76, 48, 0.065) 1px, transparent 0),
        radial-gradient(rgba(255, 253, 245, 0.4) 1px, transparent 0);
      background-size: 6px 6px;
      background-position: 0 0, 3px 3px;
      border: 2px solid #b9ab8f;
      box-shadow:
        4px 4px 0 #d8ccb2,
        6px 6px 0 #b8aa8d,
        0 16px 38px rgba(0, 0, 0, 0.38);
      display: flex;
      flex-direction: column;
    }

    .spread-shell.is-cover {
      max-width: 560px;
      border-left: 6px solid #8a7c63;
    }

    .spread-pages {
      position: relative;
      display: grid;
      grid-template-columns: 1fr 1fr;
      min-height: 600px;
    }

    /* Subtle central book fold shadow where left and right sheets meet */
    .spread-pages::after {
      content: "";
      position: absolute;
      top: 0;
      bottom: 0;
      left: 50%;
      width: 28px;
      transform: translateX(-50%);
      background: linear-gradient(90deg,
        transparent 0%,
        rgba(64, 48, 28, 0.06) 28%,
        rgba(42, 30, 16, 0.16) 49%,
        rgba(255, 252, 240, 0.35) 52%,
        rgba(64, 48, 28, 0.07) 74%,
        transparent 100%);
      pointer-events: none;
      z-index: 3;
    }

    .page-left, .page-right {
      position: relative;
      padding: 26px 34px 20px;
      display: flex;
      flex-direction: column;
      min-width: 0;
    }
    .page-left { padding-right: 38px; }
    .page-right { padding-left: 38px; }

    /* ---- Top: Quiet Page Number Top-Left + Optional Home Link Top-Right + Monster Name ---- */
    .page-num-tl {
      position: absolute;
      top: 14px;
      left: 18px;
      font-size: 12px;
      color: #6b5e4a;
      letter-spacing: 0.04em;
    }
    .home-link-tr {
      position: absolute;
      top: 13px;
      right: 18px;
      font-size: 12px;
      color: #6b5e4a;
      text-decoration: none;
      border-bottom: 1px solid transparent;
      z-index: 4;
    }
    .home-link-tr:hover { color: #211a12; border-bottom-color: #6b5e4a; }

    .page-title {
      margin: 0 0 18px;
      padding-bottom: 10px;
      text-align: center;
      font-size: 24px;
      font-weight: bold;
      letter-spacing: 0.04em;
      color: #1f1912;
      border-bottom: 2px solid #44382a;
    }

    /* ---- Mounted Field Photograph (Left Page Full Showcase) ---- */
    .photo-frame {
      position: relative;
      width: 100%;
      flex: 1;
      display: flex;
      flex-direction: column;
      margin: 0;
      padding: 10px 10px 14px;
      background: #faf6ec;
      border: 2px solid #aba089;
      box-shadow: 3px 4px 0 rgba(36, 28, 18, 0.22);
    }

    .photo-stage {
      position: relative;
      width: 100%;
      flex: 1;
      min-height: 485px;
      background: #cfc6b2;
      border: 2px solid #8a7f6a;
      box-shadow: inset 0 0 28px rgba(42, 32, 20, 0.22);
      overflow: hidden;
      user-select: none;
    }

    /* The monster's ways, under its picture: one button for each */
    .behavior-bar {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      margin-top: 10px;
    }
    .behavior-bar:empty { display: none; }
    .beh-btn {
      font-family: inherit;
      font-size: 12px;
      padding: 4px 10px;
      background: transparent;
      border: 1px solid #8a7c63;
      color: #2c2319;
      cursor: pointer;
    }
    .beh-btn:hover { background: rgba(80, 64, 42, 0.1); border-color: #3f3324; }
    .beh-btn.active { background: #3f3324; border-color: #3f3324; color: #faf6ec; }

    canvas#gl-canvas {
      width: 100%;
      height: 100%;
      display: block;
      cursor: grab;
      touch-action: none;
    }
    canvas#gl-canvas:active { cursor: grabbing; }

    .photo-empty {
      position: absolute;
      inset: 0;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 13px;
      color: #665b4a;
      pointer-events: none;
    }
    .hidden { display: none !important; }

    /* ---- Facts (Right Page Full Height) ---- */
    .notes-col {
      display: flex;
      flex-direction: column;
      height: 590px;
      min-width: 0;
    }

    .col-heading {
      margin: 0 0 10px;
      padding-bottom: 5px;
      font-size: 13px;
      font-weight: bold;
      text-transform: uppercase;
      letter-spacing: 0.1em;
      color: #362c20;
      border-bottom: 1px solid #8f8168;
    }

    .scroll-shell {
      flex: 1;
      display: flex;
      min-height: 0;
      overflow: hidden;
    }

    .scroll-body {
      flex: 1;
      overflow-y: auto;
      padding-right: 10px;
      scrollbar-width: none;
    }
    .scroll-body::-webkit-scrollbar { display: none; }

    /* Clean thin retro pixel slider right of Attacks & right of Text */
    .pixel-slider {
      width: 14px;
      flex-shrink: 0;
      display: flex;
      flex-direction: column;
      border: 1px solid #9c8f77;
      background: #e6dcc6;
      user-select: none;
    }
    .ps-arrow {
      height: 15px;
      border: none;
      border-bottom: 1px solid #9c8f77;
      background: #ece3cf;
      color: #4a3d2d;
      font-family: inherit;
      font-size: 8px;
      cursor: pointer;
      padding: 0;
      line-height: 1;
    }
    .ps-arrow.down { border-bottom: none; border-top: 1px solid #9c8f77; }
    .ps-arrow:hover { background: #dfd4bc; }

    .ps-track {
      flex: 1;
      position: relative;
      cursor: pointer;
    }
    .ps-thumb {
      position: absolute;
      left: 2px;
      right: 2px;
      top: 0;
      height: 36px;
      background: #786954;
      border: 1px solid #3c3226;
      cursor: grab;
    }
    .ps-thumb:active { cursor: grabbing; background: #5a4e3e; }
    .ps-thumb.disabled {
      background: #cbbda3;
      border-color: #a89b82;
      cursor: default;
    }

    /* Ink prose directly on paper */
    .prose {
      font-size: 13.5px;
      line-height: 1.72;
      color: #211a12;
    }
    .prose p { margin: 0 0 14px; }
    .prose p:last-child { margin-bottom: 0; }

    .facts-list {
      margin: 10px 0 0;
      padding-left: 16px;
      font-size: 12.5px;
      line-height: 1.55;
      color: #211a12;
    }
    .facts-list li { margin-bottom: 6px; }

    /* Minimal static ink behavior entries (read-only while animations are paused) */
    .behavior-entry {
      border-bottom: 1px dotted #a99b80;
      padding: 6px 2px;
      margin-bottom: 4px;
      color: #231c13;
    }
    .behavior-name {
      display: block;
      font-size: 12.5px;
      line-height: 1.5;
      color: #231c13;
    }
    .behavior-desc {
      display: block;
      font-size: 12px;
      line-height: 1.48;
      color: #3a3125;
      margin-top: 2px;
    }

    .blank-dash {
      font-size: 12.5px;
      color: #8a7d67;
      padding: 2px 0;
    }

    /* ---- Quiet Footer Navigation spanning bottom of the open spread ---- */
    .paper-footer {
      padding: 12px 34px 16px;
      border-top: 1px solid #b5a78c;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      font-size: 12px;
    }

    .nav-btn {
      font-family: inherit;
      font-size: 12px;
      padding: 4px 10px;
      background: transparent;
      border: 1px solid #8a7c63;
      color: #2c2319;
      cursor: pointer;
    }
    .nav-btn:hover:not(:disabled) { background: rgba(80, 64, 42, 0.1); border-color: #3f3324; }
    .nav-btn:disabled { opacity: 0.35; cursor: default; }

    .footer-search-wrap {
      flex: 1;
      max-width: 280px;
      display: flex;
      align-items: center;
      gap: 8px;
    }
    .footer-search {
      flex: 1;
      min-width: 0;
      padding: 4px 6px;
      font-family: inherit;
      font-size: 12px;
      color: #211a12;
      background: transparent;
      border: none;
      border-bottom: 1px solid #7d7059;
      outline: none;
    }
    .footer-search:focus { border-bottom-color: #241c13; }
    .footer-search::placeholder { color: #8c7f68; }
    .page-count {
      font-size: 11.5px;
      color: #6b5e4a;
      white-space: nowrap;
    }

    /* ---- Simple Single-Page Front Cover ---- */
    .cover-view {
      min-height: 620px;
      padding: 54px 40px 44px;
      display: flex;
      align-items: center;
      justify-content: center;
    }

    .cover-frame {
      width: 100%;
      padding: 72px 32px 68px;
      border: 2px solid #8a7c63;
      outline: 1px solid #b5a78c;
      outline-offset: -7px;
      text-align: center;
    }

    .cover-kicker {
      font-size: 11px;
      letter-spacing: 0.24em;
      text-transform: uppercase;
      color: #6b5e4a;
      margin: 0 0 18px;
    }

    .cover-title {
      margin: 0 0 16px;
      font-size: 36px;
      font-weight: bold;
      letter-spacing: 0.06em;
      color: #1f1912;
    }

    .cover-rule {
      width: 110px;
      height: 0;
      margin: 0 auto 18px;
      border: none;
      border-top: 2px solid #44382a;
    }

    .cover-author {
      margin: 0;
      font-size: 13.5px;
      color: #5c4f3d;
      letter-spacing: 0.04em;
    }

    @media (max-width: 860px) {
      body { display: block; padding: 14px 10px 22px; }
      .spread-shell.is-cover { margin: 0 auto; }
      .cover-view { min-height: 440px; padding: 30px 18px 24px; }
      .cover-frame { padding: 48px 20px 44px; }
      .cover-title { font-size: 28px; }
      .spread-pages { grid-template-columns: 1fr; min-height: 0; }
      .spread-pages::after { display: none; }
      .page-left, .page-right { padding: 20px 18px 14px; }
      .page-left { border-bottom: 1px solid #b5a78c; }
      .photo-stage { min-height: 280px; height: 280px; }
      .notes-col { height: 320px; }
      .paper-footer { padding: 12px 18px 16px; }
    }
  </style>
</head>
<body>
  <article id="book-shell" class="spread-shell is-cover">
    <span id="page-num" class="page-num-tl">1</span>
    __HOME_LINK__

    <section id="cover-view" class="cover-view">
      <div class="cover-frame">
        <p class="cover-kicker">Fantasy48</p>
        <h1 class="cover-title">__BOOK_NAME__</h1>
        <hr class="cover-rule" />
        <p class="cover-author">by __BOOK_AUTHOR__</p>
      </div>
    </section>

    <div id="spread-pages" class="spread-pages hidden">
      <!-- LEFT PAGE: Name + Full Mounted 3D Specimen Photo -->
      <div class="page-left">
        <h1 id="m-name" class="page-title">Unwritten Page</h1>

        <figure class="photo-frame">
          <div class="photo-stage">
            <canvas id="gl-canvas"></canvas>
            <div id="photo-empty" class="photo-empty">No specimen yet.</div>
          </div>
          <div id="behavior-bar" class="behavior-bar"></div>
        </figure>
      </div>

      <!-- RIGHT PAGE: Full-Height Facts & Field Entry -->
      <div class="page-right">
        <section class="notes-col">
          <h2 class="col-heading">Facts</h2>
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
    </div>

    <footer class="paper-footer">
      <button id="btn-prev" class="nav-btn">← Prev</button>
      <div class="footer-search-wrap">
        <input id="search-input" class="footer-search" type="text" placeholder="search..." />
        <span id="folio-num" class="page-count">0 / 0</span>
      </div>
      <button id="btn-next" class="nav-btn">Next →</button>
    </footer>
  </article>

  <script>
    const BOOK = __BOOK_DATA_JSON__;

    function esc(s) {
      const d = document.createElement('div');
      d.textContent = s ?? '';
      return d.innerHTML;
    }

    // ---- Custom Retro Sliders (right of Attacks & right of Notes) ----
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
          const thumbH = Math.max(22, Math.round(trackH * ratio));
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
          dragging = true; startY = e.clientY; startScroll = body.scrollTop;
          thumb.setPointerCapture(e.pointerId);
          e.stopPropagation();
        });
        thumb.addEventListener('pointermove', e => {
          if (!dragging) return;
          const maxScroll = body.scrollHeight - body.clientHeight;
          const maxTop = Math.max(1, track.clientHeight - thumb.clientHeight);
          body.scrollTop = Math.max(0, Math.min(maxScroll, startScroll + ((e.clientY - startY) / maxTop) * maxScroll));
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

    // ---- Matrix Math ----
    function m4Mul(a, b) {
      const o = new Float32Array(16);
      for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++)
        o[c*4+r] = a[r]*b[c*4] + a[4+r]*b[c*4+1] + a[8+r]*b[c*4+2] + a[12+r]*b[c*4+3];
      return o;
    }
    function m4Translate(x, y, z) { return new Float32Array([1,0,0,0, 0,1,0,0, 0,0,1,0, x,y,z,1]); }
    function m4Scale(sx, sy, sz) { return new Float32Array([sx,0,0,0, 0,sy,0,0, 0,0,sz,0, 0,0,0,1]); }
    function m4RotX(deg) { const r = deg*Math.PI/180, c=Math.cos(r), s=Math.sin(r); return new Float32Array([1,0,0,0, 0,c,s,0, 0,-s,c,0, 0,0,0,1]); }
    function m4RotY(deg) { const r = deg*Math.PI/180, c=Math.cos(r), s=Math.sin(r); return new Float32Array([c,0,-s,0, 0,1,0,0, s,0,c,0, 0,0,0,1]); }
    function m4RotZ(deg) { const r = deg*Math.PI/180, c=Math.cos(r), s=Math.sin(r); return new Float32Array([c,s,0,0, -s,c,0,0, 0,0,1,0, 0,0,0,1]); }
    function m4ToNormalMat3(m) { return new Float32Array([m[0],m[1],m[2], m[4],m[5],m[6], m[8],m[9],m[10]]); }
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

    // ---- Animated WebGL1 3D Specimen Viewer ----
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
        this.idleTime = 0;
        this.activeAttack = null;
        this.sceneZoom = 1.0;
        this.sceneLift = 0.0;
        this.sceneFocus = [0, 0];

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
          varying vec3 vWorldPos;
          void main() {
            vec4 wp = uModel * vec4(aPos, 1.0);
            gl_Position = uVP * wp;
            vWorldPos = wp.xyz;
            vNorm = normalize(uNormMat * aNorm);
            vUV = aUV;
          }
        `, `
          precision mediump float;
          uniform sampler2D uTex;
          uniform float uClipZ;
          varying vec3 vNorm;
          varying vec2 vUV;
          varying vec3 vWorldPos;
          void main() {
            if (vWorldPos.z > uClipZ) discard;
            vec4 col = texture2D(uTex, vUV);
            if (col.a < 0.1) discard;
            vec3 n = normalize(gl_FrontFacing ? vNorm : -vNorm);
            vec3 keyDir = normalize(vec3(0.55, 0.85, 0.45));
            vec3 fillDir = normalize(vec3(-0.6, 0.25, -0.5));
            float key = max(dot(n, keyDir), 0.0) * 0.62;
            float fill = max(dot(n, fillDir), 0.0) * 0.22;
            float hemi = mix(0.32, 0.48, n.y * 0.5 + 0.5);
            float light = clamp(hemi + key + fill, 0.36, 1.12);
            gl_FragColor = vec4(col.rgb * light, col.a);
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
          uClipZ: gl.getUniformLocation(this.prog, 'uClipZ'),
        };

        gl.enable(gl.DEPTH_TEST);
        gl.disable(gl.CULL_FACE);
      }

      makeProgram(vsSrc, fsSrc) {
        const gl = this.gl;
        const vs = gl.createShader(gl.VERTEX_SHADER); gl.shaderSource(vs, vsSrc); gl.compileShader(vs);
        const fs = gl.createShader(gl.FRAGMENT_SHADER); gl.shaderSource(fs, fsSrc); gl.compileShader(fs);
        const p = gl.createProgram(); gl.attachShader(p, vs); gl.attachShader(p, fs); gl.linkProgram(p);
        return p;
      }

      getTexture(idx) {
        if (this.texCache.has(idx)) return this.texCache.get(idx);
        const gl = this.gl;
        const tex = gl.createTexture();
        gl.bindTexture(gl.TEXTURE_2D, tex);
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array([165, 155, 138, 255]));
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

      resetCamera() { this.yaw = Math.PI + 0.55; this.pitch = 0.22; this.zoom = 1.0; }

      // A behaviour: {name, animation, zoom?, lift?, noClip?}. Its clip plays over and over (with a breath
      // between) until another is chosen or stop() is called; without one, the model's idle clip plays.
      play(entry) {
        const anims = (this.model && this.model.animations) || {};
        const clipName = entry && anims[(entry.animation || '').toLowerCase()] ? entry.animation.toLowerCase() : null;
        if (!clipName) { this.stop(); return; }
        this.activeAttack = { clipName, entry, t: 0, duration: anims[clipName].length + 0.8, repeat: true };
        // (a behaviour may say where to look from: yaw and pitch, as the camera's own)
        if (entry.yaw != null) this.yaw = entry.yaw;
        if (entry.pitch != null) this.pitch = entry.pitch;
      }
      stop() { this.activeAttack = null; this.idleTime = 0; }

      triggerBehavior(entryObj, onDone) {
        const name = typeof entryObj === 'string' ? entryObj : (entryObj.name || 'Behavior');
        const wantedAnim = (typeof entryObj === 'object' && entryObj.animation) ? entryObj.animation.toLowerCase() : '';
        const anims = (this.model && this.model.animations) ? this.model.animations : {};
        let clipName = wantedAnim && anims[wantedAnim] ? wantedAnim : null;
        if (!clipName) {
          const low = name.toLowerCase();
          for (const key of Object.keys(anims)) {
            if (low.includes(key) || key.includes(low.split(' ')[0])) { clipName = key; break; }
          }
        }
        const style = (typeof entryObj === 'object' && entryObj.style) ? entryObj.style : 'lunge';
        const duration = clipName ? Math.max(0.45, anims[clipName].length) : 0.85;
        this.activeAttack = { clipName, style, t: 0, duration, onDone };
      }

      sampleChannel(kfs, t, defVal) {
        if (!kfs || !kfs.length) return defVal;
        if (t <= kfs[0][0]) return [kfs[0][1], kfs[0][2], kfs[0][3]];
        const last = kfs[kfs.length - 1];
        if (t >= last[0]) return [last[1], last[2], last[3]];
        for (let i = 0; i < kfs.length - 1; i++) {
          const a = kfs[i], b = kfs[i + 1];
          if (t >= a[0] && t <= b[0]) {
            const f = (t - a[0]) / Math.max(1e-5, b[0] - a[0]);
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
        const rotSpd = 2.0 * dt;
        if (this.keys.has('a') || this.keys.has('arrowleft')) this.yaw -= rotSpd;
        if (this.keys.has('d') || this.keys.has('arrowright')) this.yaw += rotSpd;
        if (this.keys.has('w') || this.keys.has('arrowup')) this.pitch = Math.min(1.25, this.pitch + rotSpd * 0.7);
        if (this.keys.has('s') || this.keys.has('arrowdown')) this.pitch = Math.max(-1.25, this.pitch - rotSpd * 0.7);
        if (this.keys.has('e') || this.keys.has('+') || this.keys.has('=')) this.zoom = Math.max(0.42, this.zoom * (1 - 1.3 * dt));
        if (this.keys.has('q') || this.keys.has('-') || this.keys.has('_')) this.zoom = Math.min(2.8, this.zoom * (1 + 1.3 * dt));

        this.idleTime += dt;
        let targetSceneZoom = 1.0, targetSceneLift = 0.0, targetFocus = [0, 0];
        if (this.activeAttack) {
          this.activeAttack.t += dt;
          const en = this.activeAttack.entry || {};
          if (en.zoom) targetSceneZoom = en.zoom;
          if (en.lift) targetSceneLift = en.lift;
          if (en.focus) targetFocus = [en.focus[0] / 16.0, en.focus[1] / 16.0];   // (where it looks: x, z in model pixels)
          if (this.activeAttack.repeat && this.activeAttack.t >= this.activeAttack.duration) this.activeAttack.t = 0;
          if (this.activeAttack.t >= this.activeAttack.duration) {
            const done = this.activeAttack.onDone;
            this.activeAttack = null;
            if (done) done();
          }
        }
        const blend = Math.min(1, dt * 6.5);
        this.sceneZoom += (targetSceneZoom - this.sceneZoom) * blend;
        this.sceneLift += (targetSceneLift - this.sceneLift) * blend;
        this.sceneFocus = this.sceneFocus.map((v, k) => v + (targetFocus[k] - v) * blend);
        this.render();
        requestAnimationFrame(t => this.loop(t));
      }

      render() {
        const gl = this.gl;
        if (!gl) return;
        gl.clearColor(0, 0, 0, 0);
        gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
        if (!this.model || !this.model.bones || !this.model.bones.length) return;

        const aspect = this.canvas.width / Math.max(1, this.canvas.height);
        const rad = this.model.radius || 1.2;
        const cy = (this.model.centerY || 0.9) + this.sceneLift;
        // (stood back further when the model's whole sphere would not fit at the usual distance, at the narrower
        // of the view's two angles)
        const halfV = 20 * Math.PI / 180, halfH = Math.atan(Math.tan(halfV) * aspect);
        const fitDist = (this.model.fit || 0) * 1.04 / Math.sin(Math.min(halfV, halfH));
        const dist = Math.max(rad * 2.45, fitDist) * this.zoom * this.sceneZoom;
        const fx = this.sceneFocus[0], fz = this.sceneFocus[1];
        const eye = [
          fx + Math.sin(this.yaw) * Math.cos(this.pitch) * dist,
          cy + Math.sin(this.pitch) * dist,
          fz + Math.cos(this.yaw) * Math.cos(this.pitch) * dist,
        ];
        const vp = m4Mul(m4Perspective(40 * Math.PI / 180, aspect, 0.05, Math.max(60, dist * 8)), m4LookAt(eye, [fx, cy, fz], [0, 1, 0]));

        // the behaviour's clip, if one is playing; else the model's idle, over and over; else its rest
        const anims = this.model.animations || {};
        let clip = null, clipTime = 0;
        if (this.activeAttack && this.activeAttack.clipName && anims[this.activeAttack.clipName]) {
          clip = anims[this.activeAttack.clipName]; clipTime = Math.min(this.activeAttack.t, clip.length);
        } else if (anims.idle) {
          clip = anims.idle; clipTime = this.idleTime % Math.max(0.1, clip.length);
        }
        if (this.freezeAt != null && clip) clipTime = this.freezeAt;   // (to look at one moment of it)

        const off = this.model.offset || [0, 0, 0];
        let rootBase = m4Translate(off[0], off[1], off[2]);
        if (this.activeAttack && !this.activeAttack.clipName) {
          const u = Math.min(1, this.activeAttack.t / this.activeAttack.duration);
          const lunge = u < 0.35 ? (u / 0.35) * 0.25 : u < 0.6 ? 0.25 - ((u - 0.35) / 0.25) * 0.95 : -0.7 * (1 - (u - 0.6) / 0.4);
          rootBase = m4Mul(m4Translate(0, 0, lunge), rootBase);
        }

        const worldMats = new Array(this.model.bones.length);
        const visible = new Array(this.model.bones.length).fill(true);
        for (let i = 0; i < this.model.bones.length; i++) {
          const b = this.model.bones[i];
          const parentM = b.parent < 0 ? rootBase : worldMats[b.parent];
          const parentVis = b.parent < 0 ? true : visible[b.parent];
          const tr = clip && clip.tracks ? clip.tracks[String(i)] : null;
          // (a prop is hidden till its clip gives it a size; the parts on it go with it)
          const parentName = b.parent < 0 ? '' : (this.model.bones[b.parent].name || '');
          const isProp = (b.name || '').startsWith('prop_') && !parentName.startsWith('prop_');
          const defaultScale = isProp ? [0, 0, 0] : [1, 1, 1];
          const ap = tr && tr.p ? this.sampleChannel(tr.p, clipTime, [0, 0, 0]) : [0, 0, 0];
          const ar = tr && tr.r ? this.sampleChannel(tr.r, clipTime, [0, 0, 0]) : [0, 0, 0];
          const as = tr && tr.s ? this.sampleChannel(tr.s, clipTime, defaultScale) : defaultScale;
          visible[i] = parentVis && (Math.abs(as[0]) > 1e-3 || Math.abs(as[1]) > 1e-3 || Math.abs(as[2]) > 1e-3);
          const ox = b.origin[0], oy = b.origin[1], oz = b.origin[2];
          const rx = b.rot[0] + ar[0], ry = b.rot[1] + ar[1], rz = b.rot[2] + ar[2];
          let local = m4Translate(ox + ap[0], oy + ap[1], oz + ap[2]);
          if (Math.abs(rz) > 1e-4) local = m4Mul(local, m4RotZ(rz));
          if (Math.abs(ry) > 1e-4) local = m4Mul(local, m4RotY(ry));
          if (Math.abs(rx) > 1e-4) local = m4Mul(local, m4RotX(rx));
          if (Math.abs(as[0]-1) > 1e-4 || Math.abs(as[1]-1) > 1e-4 || Math.abs(as[2]-1) > 1e-4) local = m4Mul(local, m4Scale(as[0], as[1], as[2]));
          local = m4Mul(local, m4Translate(-ox, -oy, -oz));
          worldMats[i] = m4Mul(parentM, local);
        }

        this.lastWorld = worldMats;   // (kept, to look at)
        gl.useProgram(this.prog);
        gl.uniformMatrix4fv(this.loc.uVP, false, vp);
        gl.activeTexture(gl.TEXTURE0);
        gl.uniform1i(this.loc.uTex, 0);

        // (a monster that lives in something, as in a rock, is not drawn behind the plane clipBehind, in model
        // pixels along z: what of it is inside is not seen through the back; the home's own bones, rock_..., and
        // the props are drawn whole; a behaviour with noClip draws it all)
        const en = this.activeAttack ? (this.activeAttack.entry || {}) : {};
        const clipOn = this.model.clipBehind != null && !en.noClip;
        const clipZ = clipOn ? this.model.clipBehind / 16.0 + off[2] : 9999.0;

        const stride = 32;
        for (let i = 0; i < this.boneMeshes.length; i++) {
          if (!visible[i]) continue;
          const list = this.boneMeshes[i];
          if (!list.length) continue;
          const bName = this.model.bones[i].name || '';
          const shouldClip = clipOn && !bName.startsWith('rock') && !bName.startsWith('prop_');
          gl.uniform1f(this.loc.uClipZ, shouldClip ? clipZ : 9999.0);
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

    // ---- Page Controller ----
    initPixelSliders();
    const stage = new AnimatedSpecimenStage(document.getElementById('gl-canvas'));
    let filtered = [...BOOK.monsters];
    let searchActive = false;
    let currentIdx = -1; // -1 = Front Page (Single-Page Cover)

    function renderPage() {
      const shellEl = document.getElementById('book-shell');
      const coverEl = document.getElementById('cover-view');
      const spreadEl = document.getElementById('spread-pages');
      const btnPrev = document.getElementById('btn-prev');
      const btnNext = document.getElementById('btn-next');
      const emptyEl = document.getElementById('photo-empty');
      const factsScroll = document.getElementById('facts-scroll');

      // Front Page (Single-Page Cover)
      if (!searchActive && currentIdx < 0) {
        shellEl.classList.add('is-cover');
        coverEl.classList.remove('hidden');
        spreadEl.classList.add('hidden');
        document.getElementById('page-num').textContent = '';
        document.getElementById('folio-num').textContent = 'Cover';
        btnPrev.disabled = true;
        btnNext.disabled = filtered.length === 0;
        return;
      }

      shellEl.classList.remove('is-cover');
      coverEl.classList.add('hidden');
      spreadEl.classList.remove('hidden');
      stage.resize();
      factsScroll.scrollTop = 0;

      if (filtered.length === 0) {
        btnPrev.disabled = true;
        btnNext.disabled = true;
        document.getElementById('m-name').textContent = BOOK.monsters.length === 0 ? BOOK.book : 'No Match';
        factsScroll.innerHTML = '<div class="blank-dash">—</div>';
        document.getElementById('page-num').textContent = '';
        document.getElementById('folio-num').textContent = '0 / 0';
        emptyEl.classList.remove('hidden');
        stage.loadModel(null);
        syncAllSliders();
        return;
      }

      if (currentIdx < 0) currentIdx = 0;
      if (currentIdx >= filtered.length) currentIdx = filtered.length - 1;
      const m = filtered[currentIdx];
      const origNum = BOOK.monsters.indexOf(m) + 1;

      btnPrev.disabled = searchActive ? currentIdx <= 0 : false;
      btnNext.disabled = currentIdx >= filtered.length - 1;
      document.getElementById('m-name').textContent = m.name || 'Unnamed';

      if (m.modelData && m.modelData.bones && m.modelData.bones.length > 0) {
        emptyEl.classList.add('hidden');
        stage.loadModel(Object.assign({}, m.modelData, { clipBehind: m.clipBehind }));
      } else {
        emptyEl.classList.remove('hidden');
        stage.loadModel(null);
      }
      renderBehaviors(m);

      // Notes / Text
      const parts = [];
      if (m.text) {
        const paras = m.text.split(/\n\s*\n/).map(p => p.trim()).filter(Boolean);
        parts.push('<div class="prose">' + paras.map(p => `<p>${esc(p)}</p>`).join('') + '</div>');
      }
      const facts = m.facts || [];
      if (facts.length > 0) {
        parts.push('<ul class="facts-list">' + facts.map(f => `<li>${esc(f)}</li>`).join('') + '</ul>');
      }
      factsScroll.innerHTML = parts.length ? parts.join('') : '<div class="blank-dash">—</div>';

      document.getElementById('page-num').textContent = String(origNum);
      document.getElementById('folio-num').textContent = `${origNum} / ${BOOK.monsters.length}`;
      syncAllSliders();
    }

    // the monster's ways: a button for each under its picture; the one playing is dark; choosing it again goes
    // back to the monster at rest
    function renderBehaviors(m) {
      const bar = document.getElementById('behavior-bar');
      bar.innerHTML = '';
      const list = (m.behaviors || []).filter(b => b && typeof b === 'object' && b.animation);
      list.forEach(b => {
        const btn = document.createElement('button');
        btn.className = 'beh-btn'; btn.type = 'button'; btn.textContent = b.name;
        btn.addEventListener('click', () => {
          const on = btn.classList.contains('active');
          bar.querySelectorAll('.beh-btn').forEach(x => x.classList.remove('active'));
          if (on) { stage.stop(); return; }
          btn.classList.add('active'); stage.play(b);
        });
        bar.appendChild(btn);
      });
    }
    window.__stage = stage;

    document.getElementById('search-input').addEventListener('input', e => {
      const q = e.target.value.trim().toLowerCase();
      searchActive = q.length > 0;
      filtered = BOOK.monsters.filter(m => {
        if (!q) return true;
        const behTxt = (m.behaviors || m.attacks || []).map(b => typeof b === 'string' ? b : `${b.name} ${b.description || ''}`).join(' ');
        const hay = [m.name, m.text, behTxt, ...(m.facts || [])].join(' ').toLowerCase();
        return hay.includes(q);
      });
      currentIdx = searchActive ? 0 : -1;
      renderPage();
    });

    document.getElementById('btn-prev').addEventListener('click', () => {
      const minIdx = searchActive ? 0 : -1;
      if (currentIdx > minIdx) { currentIdx--; renderPage(); }
    });
    document.getElementById('btn-next').addEventListener('click', () => {
      if (currentIdx < filtered.length - 1) { currentIdx++; renderPage(); }
    });

    renderPage();
  </script>
</body>
</html>
"""


def render_html(payload: dict[str, Any], artifact_mode: bool, home_href: str | None = None) -> str:
    data_json = json.dumps(payload, separators=(",", ":")).replace("</", "<\\/")
    body_bg = "var(--background)" if artifact_mode else "#1c1916"
    home_html = f'<a class="home-link-tr" href="{home_href}">← Home</a>' if home_href else ""
    esc = lambda t: str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return (
        HTML_TEMPLATE
        .replace("__PAGE_TITLE__", esc(payload["title"]))
        .replace("__BOOK_NAME__", esc(payload["book"]))
        .replace("__BOOK_AUTHOR__", esc(payload["author"]))
        .replace("__BODY_BG__", body_bg)
        .replace("__HOME_LINK__", home_html)
        .replace("__BOOK_DATA_JSON__", data_json)
    )


def main() -> None:
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    args = sys.argv[1:]
    # (another book of the same kind: its entries from <book>.json; this repo's own index.html is the monsters')
    book = args[args.index("--book") + 1] if "--book" in args and args.index("--book") + 1 < len(args) else None
    payload = build_payload(REPO_DIR / f"{book}.json" if book else DATA_FILE)

    if not book:
        web_out = REPO_DIR / "index.html"
        web_html = render_html(payload, artifact_mode=False)
        web_out.write_text(web_html, encoding="utf-8")
        print(f"Built {web_out} ({len(web_html) // 1024} KB) — {len(payload['monsters'])} monster(s)")

    if "--out" in args:
        idx = args.index("--out")
        if idx + 1 < len(args):
            art_out = Path(args[idx + 1])
            art_html = render_html(payload, artifact_mode=True)
            art_out.parent.mkdir(parents=True, exist_ok=True)
            art_out.write_text(art_html, encoding="utf-8")
            print(f"Built artifact {art_out} ({len(art_html) // 1024} KB)")

    if "--site" in args:
        idx = args.index("--site")
        if idx + 1 < len(args):
            site_out = Path(args[idx + 1])
            site_html = render_html(payload, artifact_mode=False, home_href="/")
            site_out.parent.mkdir(parents=True, exist_ok=True)
            site_out.write_text(site_html, encoding="utf-8")
            print(f"Built site {site_out} ({len(site_html) // 1024} KB)")


if __name__ == "__main__":
    main()

