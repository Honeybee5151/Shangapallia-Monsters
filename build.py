#!/usr/bin/env python3
"""
Builds the Shangapallia Monsters interactive 3D Bestiary book from:
  - monsters.json      (the book's entries, starting from 0)
  - models/*.bbmodel   (3D Blockbench models referenced by each monster)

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


# ---- 4x4 Matrix & Blockbench .bbmodel Geometry Baker -----------------------------------------------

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


def bake_bbmodel(bb_path: Path, tex_pool: list[str], tex_index: dict[str, int]) -> dict[str, Any]:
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
    elem_matrices: dict[str, list[list[float]]] = {}

    def walk(nodes: list[Any], parent_m: list[list[float]]) -> None:
        for node in nodes:
            if isinstance(node, str):
                elem_matrices[node] = parent_m
            elif isinstance(node, dict):
                uid = node.get("uuid")
                g = groups_by_id.get(uid, node)
                if g.get("visibility", True) is False:
                    continue
                gm = mat_mul(parent_m, pivot_transform(g.get("origin"), g.get("rotation")))
                walk(node.get("children", []), gm)

    walk(d.get("outliner", []), mat_identity())

    quads_by_tex: dict[int, list[tuple[tuple[float, float, float], tuple[float, float, float], tuple[float, float]]]] = {}
    min_x = min_y = min_z = float("inf")
    max_x = max_y = max_z = float("-inf")

    for e in d.get("elements", []):
        if e.get("type", "cube") != "cube" or e.get("visibility", True) is False:
            continue
        uid = e.get("uuid")
        parent_m = elem_matrices.get(uid, mat_identity())
        m = mat_mul(parent_m, pivot_transform(e.get("origin"), e.get("rotation")))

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
        for fname, (norm_local, corners_local) in faces_spec.items():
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

            norm_w = xform_normal(m, norm_local)
            bucket = quads_by_tex.setdefault(pool_tex_id, [])
            for corner, uv_pt in zip(corners_local, uvs):
                pt = xform_point(m, corner)
                if pt[0] < min_x: min_x = pt[0]
                if pt[1] < min_y: min_y = pt[1]
                if pt[2] < min_z: min_z = pt[2]
                if pt[0] > max_x: max_x = pt[0]
                if pt[1] > max_y: max_y = pt[1]
                if pt[2] > max_z: max_z = pt[2]
                bucket.append((pt, norm_w, uv_pt))

    if min_x == float("inf"):
        return {"heightBlocks": 1.0, "widthBlocks": 1.0, "radius": 1.0, "centerY": 0.5, "cubes": 0, "meshes": []}

    cx = (min_x + max_x) * 0.5
    cy = min_y
    cz = (min_z + max_z) * 0.5
    width_b = (max_x - min_x) / 16.0
    height_b = (max_y - min_y) / 16.0
    depth_b = (max_z - min_z) / 16.0
    radius_b = math.sqrt(width_b * width_b + height_b * height_b + depth_b * depth_b) * 0.5

    meshes = []
    for pool_tex_id, vlist in quads_by_tex.items():
        floats: list[float] = []
        for (px, py, pz), (nx, ny, nz), (u, v) in vlist:
            floats.extend((
                (px - cx) / 16.0,
                (py - cy) / 16.0,
                (pz - cz) / 16.0,
                nx, ny, nz,
                u, v,
            ))
        raw_bytes = struct.pack(f"<{len(floats)}f", *floats)
        meshes.append({
            "tex": pool_tex_id,
            "quads": len(vlist) // 4,
            "v": base64.b64encode(raw_bytes).decode("ascii"),
        })

    return {
        "heightBlocks": round(height_b, 2),
        "widthBlocks": round(max(width_b, depth_b), 2),
        "radius": round(max(radius_b, 0.35), 3),
        "centerY": round(height_b * 0.48, 3),
        "cubes": len(d.get("elements", [])),
        "meshes": meshes,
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
  <title>Shangapallia Monsters — Field Bestiary</title>
  <style>
    *, *::before, *::after { box-sizing: border-box; }
    html, body { margin: 0; padding: 0; }
    body {
      background: __BODY_BG__;
      color: #2b1e12;
      font-family: Georgia, "Palatino Linotype", "Book Antiqua", Palatino, serif;
      min-height: 100vh;
      padding: 18px 14px 28px;
      -webkit-font-smoothing: antialiased;
    }

    /* ---- Leather-Bound Open Tome Frame ---- */
    .desk {
      max-width: 1120px;
      margin: 0 auto;
    }

    .book-cover {
      position: relative;
      background:
        radial-gradient(ellipse at 50% 0%, rgba(185, 138, 66, 0.14), transparent 60%),
        linear-gradient(135deg, #3c2214 0%, #2a170d 48%, #1e1008 100%);
      border-radius: 14px;
      padding: 14px 16px 18px;
      box-shadow:
        0 24px 54px rgba(0, 0, 0, 0.55),
        0 4px 12px rgba(0, 0, 0, 0.4),
        inset 0 1px 0 rgba(235, 195, 120, 0.28),
        inset 0 -2px 6px rgba(0, 0, 0, 0.6);
      border: 2px solid #5a3820;
    }

    /* Brass corner clasps on leather cover */
    .book-cover::before,
    .book-cover::after {
      content: "";
      position: absolute;
      inset: 6px;
      border: 1px solid rgba(212, 168, 88, 0.35);
      border-radius: 9px;
      pointer-events: none;
    }

    /* Stacked paper edge thickness */
    .pages-stack {
      position: relative;
      background: #d8c7a4;
      border-radius: 6px;
      padding: 0 5px 5px;
      box-shadow:
        0 3px 0 #c4b089,
        0 6px 0 #ae9870,
        0 10px 18px rgba(0, 0, 0, 0.45);
    }

    /* Two-page open spread */
    .spread {
      display: grid;
      grid-template-columns: 280px 1fr;
      min-height: 680px;
      background:
        radial-gradient(circle at 20% 15%, rgba(255, 250, 236, 0.6), transparent 55%),
        radial-gradient(circle at 85% 85%, rgba(168, 132, 78, 0.16), transparent 50%),
        #f4e8ce;
      border-radius: 5px;
      overflow: hidden;
      position: relative;
      border: 1px solid #b59d72;
    }

    /* Center stitched spine crease */
    .spread::after {
      content: "";
      position: absolute;
      top: 0;
      bottom: 0;
      left: 280px;
      width: 28px;
      transform: translateX(-50%);
      background: linear-gradient(90deg,
        transparent 0%,
        rgba(70, 44, 18, 0.08) 28%,
        rgba(46, 26, 10, 0.26) 49%,
        rgba(255, 248, 228, 0.35) 52%,
        rgba(70, 44, 18, 0.11) 74%,
        transparent 100%);
      pointer-events: none;
      z-index: 5;
    }

    /* Red silk bookmark ribbon hanging at top-left */
    .ribbon {
      position: absolute;
      top: -14px;
      left: 34px;
      width: 24px;
      height: 52px;
      background: linear-gradient(180deg, #9e2222 0%, #781515 100%);
      clip-path: polygon(0 0, 100% 0, 100% 100%, 50% 80%, 0 100%);
      box-shadow: 2px 4px 8px rgba(0, 0, 0, 0.4);
      z-index: 10;
    }

    /* ---- Left Page: Index / Contents ---- */
    .page-left {
      padding: 26px 22px 20px 24px;
      border-right: 1px solid rgba(116, 86, 48, 0.25);
      display: flex;
      flex-direction: column;
      background: linear-gradient(90deg, rgba(160, 128, 82, 0.09) 0%, transparent 12%, transparent 88%, rgba(88, 58, 28, 0.08) 100%);
    }

    .book-crest {
      text-align: center;
      padding-bottom: 14px;
      margin-bottom: 14px;
      border-bottom: 2px double #8c6b3f;
    }
    .book-crest .eyebrow {
      font-size: 10px;
      letter-spacing: 0.22em;
      text-transform: uppercase;
      color: #7c5830;
      font-weight: bold;
    }
    .book-crest h1 {
      margin: 4px 0 3px;
      font-size: 20px;
      line-height: 1.18;
      color: #2b1a0e;
      letter-spacing: 0.02em;
    }
    .book-crest .sub {
      font-size: 12px;
      font-style: italic;
      color: #6b5134;
    }

    .toc-search {
      width: 100%;
      padding: 7px 10px;
      font-family: inherit;
      font-size: 12px;
      color: #2b1e12;
      background: rgba(255, 251, 240, 0.72);
      border: 1px solid #b59a6d;
      border-radius: 4px;
      margin-bottom: 12px;
      outline: none;
    }
    .toc-search:focus { border-color: #7c4e1f; background: #fffdf6; }
    .toc-search::placeholder { color: #8c7455; font-style: italic; }

    .toc-heading {
      display: flex;
      align-items: center;
      justify-content: space-between;
      font-size: 11px;
      text-transform: uppercase;
      letter-spacing: 0.14em;
      color: #6f4e28;
      margin-bottom: 8px;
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
      background: transparent;
      border: 1px solid transparent;
      border-bottom: 1px dotted rgba(122, 92, 52, 0.35);
      border-radius: 4px;
      padding: 7px 8px;
      cursor: pointer;
      font-family: inherit;
      color: #2f2012;
      display: flex;
      align-items: baseline;
      justify-content: space-between;
      gap: 6px;
      transition: background 0.15s, border-color 0.15s;
    }
    .toc-btn:hover { background: rgba(168, 126, 62, 0.13); }
    .toc-btn.active {
      background: rgba(164, 114, 42, 0.2);
      border-color: #9b7034;
      font-weight: bold;
    }
    .toc-num {
      font-size: 11px;
      color: #825b2d;
      min-width: 24px;
      font-variant-numeric: tabular-nums;
    }
    .toc-title {
      flex: 1;
      font-size: 13px;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
    .toc-stars { font-size: 11px; color: #a96d12; letter-spacing: 1px; }

    .toc-empty {
      padding: 18px 10px;
      text-align: center;
      font-size: 12.5px;
      font-style: italic;
      color: #6c5337;
      line-height: 1.6;
      border: 1px dashed rgba(122, 92, 52, 0.45);
      border-radius: 6px;
      background: rgba(255, 250, 238, 0.45);
    }

    .toc-footer {
      margin-top: 14px;
      padding-top: 10px;
      border-top: 1px solid rgba(122, 92, 52, 0.3);
      font-size: 11px;
      color: #6f5538;
      text-align: center;
      font-style: italic;
    }

    /* ---- Right Page: Illustrated Monster Folio (Visual AT THE TOP!) ---- */
    .page-right {
      padding: 24px 30px 20px 34px;
      display: flex;
      flex-direction: column;
      background: linear-gradient(90deg, rgba(88, 58, 28, 0.08) 0%, transparent 7%, transparent 94%, rgba(160, 128, 82, 0.1) 100%);
    }

    .folio-header {
      display: flex;
      flex-wrap: wrap;
      align-items: baseline;
      justify-content: space-between;
      gap: 8px 16px;
      padding-bottom: 10px;
      margin-bottom: 14px;
      border-bottom: 2px double #8c6b3f;
    }
    .folio-title-wrap { display: flex; align-items: baseline; gap: 10px; flex-wrap: wrap; }
    .folio-roman {
      font-size: 13px;
      letter-spacing: 0.12em;
      color: #84592a;
      font-weight: bold;
    }
    .folio-title {
      margin: 0;
      font-size: 26px;
      line-height: 1.15;
      color: #24160b;
    }
    .folio-meta {
      display: flex;
      align-items: center;
      gap: 12px;
      font-size: 12px;
      color: #6b4e2e;
      flex-wrap: wrap;
    }
    .danger-badge {
      color: #a9670d;
      font-size: 14px;
      letter-spacing: 2px;
    }
    .danger-off { opacity: 0.25; }

    /* ---- TOP 3D SPECIMEN PLATE ---- */
    .specimen-plate {
      position: relative;
      border: 2px solid #7d5b32;
      outline: 1px solid rgba(125, 91, 50, 0.35);
      outline-offset: 3px;
      border-radius: 4px;
      background:
        radial-gradient(ellipse at 50% 44%, rgba(255, 250, 236, 0.85) 0%, rgba(226, 206, 168, 0.65) 68%, rgba(186, 156, 108, 0.55) 100%);
      margin-bottom: 18px;
      overflow: hidden;
    }

    .plate-canvas-wrap {
      position: relative;
      width: 100%;
      height: 310px;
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
      color: #6e5232;
      pointer-events: none;
    }
    .plate-empty .sigil {
      width: 68px;
      height: 68px;
      border: 1.5px dashed #8e6c3f;
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 28px;
      margin-bottom: 10px;
      background: rgba(255, 250, 238, 0.45);
    }
    .plate-empty .caption {
      font-size: 14px;
      font-weight: bold;
      color: #462f18;
    }
    .plate-empty .subcap {
      font-size: 12px;
      font-style: italic;
      color: #755838;
      margin-top: 4px;
      max-width: 340px;
    }
    .hidden { display: none !important; }

    .plate-controls {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      padding: 7px 12px;
      border-top: 1px solid rgba(125, 91, 50, 0.4);
      background: rgba(232, 214, 178, 0.75);
      font-size: 11.5px;
      color: #5b4024;
    }
    .btn-group { display: flex; flex-wrap: wrap; gap: 4px; align-items: center; }
    .ink-btn {
      font-family: inherit;
      font-size: 11.5px;
      padding: 3px 8px;
      border-radius: 3px;
      border: 1px solid #9d7d4e;
      background: rgba(255, 250, 238, 0.8);
      color: #3a2614;
      cursor: pointer;
      transition: background 0.12s, border-color 0.12s;
    }
    .ink-btn:hover { background: #fffbf0; border-color: #6b471e; }
    .ink-btn.on { background: #6b431c; color: #f8ecd5; border-color: #523214; }
    .ink-btn:disabled { opacity: 0.4; cursor: default; }

    /* ---- Body Below Visual: Overview, Attacks, Facts ---- */
    .overview-quote {
      margin: 0 0 16px;
      padding: 10px 14px;
      border-left: 3px solid #8c5c28;
      background: rgba(255, 250, 238, 0.55);
      font-size: 14px;
      line-height: 1.62;
      font-style: italic;
      color: #332214;
    }

    .sections-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 18px;
      flex: 1;
    }

    .book-section {
      background: rgba(255, 251, 240, 0.45);
      border: 1px solid rgba(138, 106, 62, 0.42);
      border-radius: 5px;
      padding: 14px 16px;
    }
    .section-title {
      margin: 0 0 10px;
      padding-bottom: 6px;
      border-bottom: 1px solid rgba(138, 106, 62, 0.45);
      font-size: 13px;
      text-transform: uppercase;
      letter-spacing: 0.13em;
      color: #6a421a;
      display: flex;
      align-items: center;
      gap: 7px;
    }

    .attack-card {
      padding: 8px 10px;
      margin-bottom: 8px;
      border-radius: 4px;
      background: rgba(244, 232, 206, 0.65);
      border: 1px solid rgba(140, 102, 54, 0.35);
    }
    .attack-card:last-child { margin-bottom: 0; }
    .attack-head {
      display: flex;
      align-items: baseline;
      justify-content: space-between;
      gap: 8px;
      margin-bottom: 3px;
    }
    .attack-name { font-size: 13.5px; font-weight: bold; color: #542214; }
    .attack-tag {
      font-size: 10.5px;
      padding: 1px 6px;
      border-radius: 999px;
      background: rgba(154, 42, 26, 0.12);
      color: #842316;
      border: 1px solid rgba(154, 42, 26, 0.28);
      font-family: system-ui, sans-serif;
    }
    .attack-desc { font-size: 13px; line-height: 1.52; color: #312113; }

    .facts-list {
      margin: 0;
      padding-left: 18px;
      font-size: 13px;
      line-height: 1.58;
      color: #312113;
    }
    .facts-list li { margin-bottom: 7px; }
    .facts-list li:last-child { margin-bottom: 0; }

    .empty-note {
      font-size: 12.5px;
      font-style: italic;
      color: #7c6040;
      line-height: 1.55;
    }

    /* ---- Book Footer Navigation ---- */
    .folio-footer {
      margin-top: 18px;
      padding-top: 12px;
      border-top: 1px solid rgba(122, 92, 52, 0.35);
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      font-size: 12px;
      color: #6b4e2e;
    }
    .folio-num {
      font-style: italic;
      letter-spacing: 0.08em;
    }

    /* ---- Responsive (Narrow side pane / mobile) ---- */
    @media (max-width: 820px) {
      .spread { grid-template-columns: 1fr; }
      .spread::after { display: none; }
      .page-left {
        border-right: none;
        border-bottom: 2px double #8c6b3f;
        padding: 20px 18px 14px;
      }
      .toc-list { max-height: 165px; }
      .page-right { padding: 18px 18px 16px; }
      .sections-grid { grid-template-columns: 1fr; }
      .plate-canvas-wrap { height: 260px; }
    }
  </style>
</head>
<body>
  <div class="desk">
    <div class="book-cover">
      <div class="ribbon" aria-hidden="true"></div>
      <div class="pages-stack">
        <div class="spread">
          <!-- LEFT PAGE: TABLE OF CONTENTS -->
          <aside class="page-left">
            <div class="book-crest">
              <div class="eyebrow">Field Bestiary</div>
              <h1 id="book-title">Shangapallia Monsters</h1>
              <div id="book-sub" class="sub">A Field Bestiary of the Realm</div>
            </div>

            <input id="search-input" class="toc-search" type="text" placeholder="Search entries, attacks, facts..." />

            <div class="toc-heading">
              <span>Index of Creatures</span>
              <span id="entry-count">0 Entries</span>
            </div>

            <div id="toc-list" class="toc-list"></div>

            <div class="toc-footer">
              Saved in <strong>Shangapallia-Monsters</strong> • Edit via chat
            </div>
          </aside>

          <!-- RIGHT PAGE: MONSTER FOLIO (3D VISUAL AT TOP, ATTACKS & FACTS BELOW) -->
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

            <!-- TOP VISUAL: 3D ROTATABLE SPECIMEN PLATE -->
            <section class="specimen-plate">
              <div class="plate-canvas-wrap">
                <canvas id="gl-canvas"></canvas>
                <div id="plate-empty" class="plate-empty">
                  <div class="sigil">✦</div>
                  <div id="plate-empty-title" class="caption">No Specimen Drawn Yet</div>
                  <div id="plate-empty-sub" class="subcap">
                    Tell me your first monster in chat — I'll sculpt its 3D model, record its attacks, and scribe its facts onto this page.
                  </div>
                </div>
              </div>
              <div class="plate-controls">
                <div class="btn-group">
                  <button data-angle="front" class="ink-btn angle-btn">Front</button>
                  <button data-angle="threequarter" class="ink-btn angle-btn">3/4</button>
                  <button data-angle="side" class="ink-btn angle-btn">Side</button>
                  <button data-angle="back" class="ink-btn angle-btn">Back</button>
                  <button id="btn-spin" class="ink-btn on">⟳ Spin</button>
                </div>
                <div class="btn-group">
                  <span id="m-dims" style="font-style:italic; margin-right:4px;">Drag to rotate • Scroll to zoom</span>
                  <button id="zoom-in" class="ink-btn" title="Zoom in">+</button>
                  <button id="zoom-out" class="ink-btn" title="Zoom out">−</button>
                </div>
              </div>
            </section>

            <!-- OVERVIEW -->
            <blockquote id="m-overview" class="overview-quote"></blockquote>

            <!-- ATTACKS & FACTS -->
            <div class="sections-grid">
              <section class="book-section">
                <h3 class="section-title"><span>⚔</span> Attacks</h3>
                <div id="m-attacks"></div>
              </section>
              <section class="book-section">
                <h3 class="section-title"><span>✦</span> Facts &amp; Field Notes</h3>
                <div id="m-facts"></div>
              </section>
            </div>

            <!-- PAGE TURN FOOTER -->
            <footer class="folio-footer">
              <button id="btn-prev" class="ink-btn">◀ Previous Page</button>
              <span id="folio-num" class="folio-num">— Blank Folio —</span>
              <button id="btn-next" class="ink-btn">Next Page ▶</button>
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

    // ---- Zero-Dependency WebGL1 Blockbench 3D Specimen Viewer ----
    class SpecimenStage {
      constructor(canvas) {
        this.canvas = canvas;
        this.gl = canvas.getContext('webgl', { alpha: true, antialias: true });
        this.yaw = Math.PI + 0.55;
        this.pitch = 0.22;
        this.zoom = 1.0;
        this.autoSpin = true;
        this.dragging = false;
        this.lastX = 0;
        this.lastY = 0;
        this.currentModel = null;
        this.gpuMeshes = [];
        this.texCache = new Map();

        if (this.gl) {
          this.initGL();
          this.bindEvents();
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
          uniform mat4 uMVP;
          varying vec3 vNorm;
          varying vec2 vUV;
          void main() {
            gl_Position = uMVP * vec4(aPos, 1.0);
            vNorm = normalize(aNorm);
            vUV = aUV;
          }
        `, `
          precision mediump float;
          uniform sampler2D uTex;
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
            gl_FragColor = vec4(col.rgb * light, col.a);
          }
        `);
        this.loc = {
          aPos: gl.getAttribLocation(this.prog, 'aPos'),
          aNorm: gl.getAttribLocation(this.prog, 'aNorm'),
          aUV: gl.getAttribLocation(this.prog, 'aUV'),
          uMVP: gl.getUniformLocation(this.prog, 'uMVP'),
          uTex: gl.getUniformLocation(this.prog, 'uTex'),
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
          this.render();
        };
        img.src = BOOK.textures[idx];
        this.texCache.set(idx, tex);
        return tex;
      }

      loadModel(model) {
        if (!this.gl) return;
        const gl = this.gl;
        for (const m of this.gpuMeshes) { gl.deleteBuffer(m.vbo); gl.deleteBuffer(m.ibo); }
        this.gpuMeshes = [];
        this.currentModel = model;
        if (!model || !model.meshes || !model.meshes.length) { this.render(); return; }
        for (const mesh of model.meshes) {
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
          this.gpuMeshes.push({ vbo, ibo, count: quads * 6, tex: this.getTexture(mesh.tex) });
        }
        this.zoom = 1.0;
        this.render();
      }

      setAngle(kind) {
        if (kind === 'front') { this.yaw = Math.PI; this.pitch = 0.14; }
        else if (kind === 'threequarter') { this.yaw = Math.PI + 0.55; this.pitch = 0.22; }
        else if (kind === 'side') { this.yaw = Math.PI * 0.5; this.pitch = 0.16; }
        else if (kind === 'back') { this.yaw = 0.0; this.pitch = 0.18; }
        this.zoom = 1.0;
        this.render();
      }

      bindEvents() {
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
          this.render();
        });
        const stop = () => { this.dragging = false; };
        c.addEventListener('pointerup', stop);
        c.addEventListener('pointercancel', stop);
        c.addEventListener('wheel', e => {
          e.preventDefault();
          this.zoom = Math.max(0.45, Math.min(2.6, this.zoom * (e.deltaY > 0 ? 1.1 : 0.91)));
          this.render();
        }, { passive: false });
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
        this.render();
      }

      loop(now) {
        const dt = Math.min(0.05, (now - this.lastFrame) / 1000);
        this.lastFrame = now;
        if (this.autoSpin && !this.dragging && this.currentModel) {
          this.yaw += dt * 0.42;
          this.render();
        }
        requestAnimationFrame(t => this.loop(t));
      }

      render() {
        const gl = this.gl;
        if (!gl) return;
        gl.clearColor(0, 0, 0, 0);
        gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
        if (!this.currentModel || !this.gpuMeshes.length) return;

        const aspect = this.canvas.width / Math.max(1, this.canvas.height);
        const rad = this.currentModel.radius || 1.2;
        const cy = this.currentModel.centerY || 0.9;
        const dist = (rad * 2.55) * this.zoom;
        const eye = [
          Math.sin(this.yaw) * Math.cos(this.pitch) * dist,
          cy + Math.sin(this.pitch) * dist,
          Math.cos(this.yaw) * Math.cos(this.pitch) * dist,
        ];
        const vp = mat4Mul(mat4Perspective(40 * Math.PI / 180, aspect, 0.05, Math.max(60, dist * 8)), mat4LookAt(eye, [0, cy, 0], [0, 1, 0]));

        // Ink-colored parchment floor grid
        const gs = Math.max(0.6, Math.min(3.5, (this.currentModel.widthBlocks || 1) * 0.65));
        gl.useProgram(this.gridProg);
        gl.uniformMatrix4fv(this.gridLoc.uMVP, false, mat4Mul(vp, mat4Scale(gs, 1, gs)));
        gl.uniform4f(this.gridLoc.uColor, 0.42, 0.29, 0.14, 0.25);
        gl.bindBuffer(gl.ARRAY_BUFFER, this.gridBuffer);
        gl.enableVertexAttribArray(this.gridLoc.aPos);
        gl.vertexAttribPointer(this.gridLoc.aPos, 3, gl.FLOAT, false, 0, 0);
        gl.drawArrays(gl.LINES, 0, this.gridCount);
        gl.disableVertexAttribArray(this.gridLoc.aPos);

        gl.useProgram(this.prog);
        gl.uniformMatrix4fv(this.loc.uMVP, false, vp);
        gl.activeTexture(gl.TEXTURE0);
        gl.uniform1i(this.loc.uTex, 0);
        const stride = 32;
        for (const m of this.gpuMeshes) {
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

    function mat4Perspective(fovy, aspect, near, far) {
      const f = 1 / Math.tan(fovy / 2), nf = 1 / (near - far);
      return new Float32Array([f/aspect,0,0,0, 0,f,0,0, 0,0,(far+near)*nf,-1, 0,0,2*far*near*nf,0]);
    }
    function mat4Scale(sx, sy, sz) { return new Float32Array([sx,0,0,0, 0,sy,0,0, 0,0,sz,0, 0,0,0,1]); }
    function mat4LookAt(eye, center, up) {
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
    function mat4Mul(a, b) {
      const o = new Float32Array(16);
      for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++)
        o[c*4+r] = a[r]*b[c*4] + a[4+r]*b[c*4+1] + a[8+r]*b[c*4+2] + a[12+r]*b[c*4+3];
      return o;
    }

    // ---- Book Controller ----
    const stage = new SpecimenStage(document.getElementById('gl-canvas'));
    let filtered = [...BOOK.monsters];
    let currentIdx = 0;

    document.getElementById('book-title').textContent = BOOK.title || 'Shangapallia Monsters';
    document.getElementById('book-sub').textContent = BOOK.subtitle || 'A Field Bestiary of the Realm';

    function renderAll() {
      const total = BOOK.monsters.length;
      document.getElementById('entry-count').textContent = `${total} ${total === 1 ? 'Entry' : 'Entries'}`;
      renderTOC();
      renderPage();
    }

    function renderTOC() {
      const toc = document.getElementById('toc-list');
      if (BOOK.monsters.length === 0) {
        toc.innerHTML = `<div class="toc-empty">The pages are blank.<br><br>Describe your first creature in chat to add Page I.</div>`;
        return;
      }
      if (filtered.length === 0) {
        toc.innerHTML = `<div class="toc-empty">No matching creatures found.</div>`;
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

      if (filtered.length === 0) {
        btnPrev.disabled = true;
        btnNext.disabled = true;
        document.getElementById('m-roman').textContent = 'PAGE I';
        document.getElementById('m-name').textContent = BOOK.monsters.length === 0 ? 'Awaiting First Creature' : 'No Match';
        document.getElementById('m-habitat').textContent = '';
        document.getElementById('m-danger').innerHTML = '';
        document.getElementById('m-dims').textContent = '3D Specimen Plate';
        document.getElementById('m-overview').textContent = BOOK.preface || 'Describe your first monster in chat to begin the Bestiary.';
        document.getElementById('m-attacks').innerHTML = '<div class="empty-note">Attacks will be inscribed here once added.</div>';
        document.getElementById('m-facts').innerHTML = '<div class="empty-note">Facts, weaknesses, and field observations will appear here.</div>';
        document.getElementById('folio-num').textContent = '— Blank Folio —';
        emptyPlate.classList.remove('hidden');
        stage.loadModel(null);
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
      if (m.modelData && m.modelData.meshes && m.modelData.meshes.length > 0) {
        emptyPlate.classList.add('hidden');
        stage.loadModel(m.modelData);
        document.getElementById('m-dims').textContent = `Height ${m.modelData.heightBlocks}m • ${m.modelData.cubes} parts • Drag to rotate`;
      } else {
        emptyPlate.classList.remove('hidden');
        document.getElementById('plate-empty-title').textContent = `${m.name} — Sketch Pending`;
        document.getElementById('plate-empty-sub').textContent = 'Ask me in chat to build or link a 3D .bbmodel for this creature.';
        document.getElementById('m-dims').textContent = 'No 3D model attached yet';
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

      // Attacks
      const atkEl = document.getElementById('m-attacks');
      const attacks = m.attacks || [];
      if (attacks.length === 0) {
        atkEl.innerHTML = '<div class="empty-note">No attacks recorded yet.</div>';
      } else {
        atkEl.innerHTML = attacks.map(a => {
          if (typeof a === 'string') {
            return `<div class="attack-card"><div class="attack-desc">${esc(a)}</div></div>`;
          }
          const tag = a.tag ? `<span class="attack-tag">${esc(a.tag)}</span>` : '';
          return `<div class="attack-card">
            <div class="attack-head"><span class="attack-name">${esc(a.name || 'Attack')}</span>${tag}</div>
            <div class="attack-desc">${esc(a.description || '')}</div>
          </div>`;
        }).join('');
      }

      // Facts
      const factsEl = document.getElementById('m-facts');
      const facts = m.facts || [];
      if (facts.length === 0) {
        factsEl.innerHTML = '<div class="empty-note">No facts recorded yet.</div>';
      } else {
        factsEl.innerHTML = '<ul class="facts-list">' + facts.map(f => `<li>${esc(f)}</li>`).join('') + '</ul>';
      }

      document.getElementById('folio-num').textContent = `— Folio ${toRoman(origNum)} of ${toRoman(BOOK.monsters.length)} —`;
    }

    // Search & controls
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

    document.querySelectorAll('.angle-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        stage.autoSpin = false;
        syncSpin();
        stage.setAngle(btn.dataset.angle);
      });
    });

    const spinBtn = document.getElementById('btn-spin');
    function syncSpin() {
      spinBtn.classList.toggle('on', stage.autoSpin);
      spinBtn.textContent = stage.autoSpin ? '⟳ Spin' : '⟳ Paused';
    }
    spinBtn.addEventListener('click', () => { stage.autoSpin = !stage.autoSpin; syncSpin(); });
    document.getElementById('zoom-in').addEventListener('click', () => { stage.zoom = Math.max(0.45, stage.zoom * 0.85); stage.render(); });
    document.getElementById('zoom-out').addEventListener('click', () => { stage.zoom = Math.min(2.6, stage.zoom * 1.18); stage.render(); });

    syncSpin();
    renderAll();
  </script>
</body>
</html>
"""


def render_html(payload: dict[str, Any], artifact_mode: bool) -> str:
    data_json = json.dumps(payload, separators=(",", ":")).replace("</", "<\\/")
    body_bg = "var(--background)" if artifact_mode else "radial-gradient(circle at 50% 0%, #2a211b 0%, #16110e 100%)"
    return (
        HTML_TEMPLATE
        .replace("__BODY_BG__", body_bg)
        .replace("__BOOK_DATA_JSON__", data_json)
    )


def main() -> None:
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    payload = build_payload()

    # 1. Always build standalone index.html for GitHub Pages
    web_out = REPO_DIR / "index.html"
    web_html = render_html(payload, artifact_mode=False)
    web_out.write_text(web_html, encoding="utf-8")
    print(f"Built {web_out} ({len(web_html) // 1024} KB) — {len(payload['monsters'])} monster(s)")

    # 2. Optional side-pane artifact copy (--out <path>)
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
