"""Karosserie als Querschnitts-Loft über Stationen entlang der Fahrzeuglänge.

* Breite je Station = pixelgenauer Umriss des Sprites (data/sprite_metrics.json).
* Höhenverlauf (Dachlinie zt, Schulter zs, Unterkante zb) und Dachbreite wt
  kommen als Stützpunkte aus dem Fahrzeug-Spec.
* Querschnitt je Seite: Unterkante (0.94·w, zb) -> Schulter (w, zs) -> obere
  Kante (wt·w, zt) -> innere Teilungspunkte bis zur Mittellinie. Die inneren
  Punkte liegen an den Kanten der Farbzonen ("topmap"), damit Streifen, Scheiben
  usw. in der Draufsicht exakt an der Sprite-Position liegen.
* Materialzuweisung pro Fläche: von oben sichtbare Flächen über die topmap
  (Grundriss-Rechtecke), Seiten-, Front-, Heck- und Bodenflächen über Defaults
  bzw. die sidemap (Längs-/Höhenrechtecke).
"""
import bisect

import bmesh

from .frame import Frame


def interp(keys, x):
    """Stückweise linear; keys = [[x, v], ...] sortiert."""
    xs = [k[0] for k in keys]
    if x <= xs[0]:
        return keys[0][1]
    if x >= xs[-1]:
        return keys[-1][1]
    i = bisect.bisect_right(xs, x)
    (x0, v0), (x1, v1) = keys[i - 1], keys[i]
    t = (x - x0) / (x1 - x0) if x1 != x0 else 0.0
    return v0 + (v1 - v0) * t


def halfwidth_px(outline, x):
    """Halbe Breite an der Pixelkante x (Maximum der angrenzenden Spalten)."""
    L = len(outline)
    cols = [c for c in (int(x) - 1, int(x)) if 0 <= c < L]
    return max((outline[c][1] - outline[c][0] + 1) / 2.0 for c in cols)


def _simplify(points, tol):
    """Douglas-Peucker auf [(x, v)]."""
    if len(points) < 3:
        return points
    (x0, v0), (x1, v1) = points[0], points[-1]
    best, bi = -1.0, 0
    for i in range(1, len(points) - 1):
        x, v = points[i]
        t = (x - x0) / (x1 - x0) if x1 != x0 else 0
        d = abs(v - (v0 + (v1 - v0) * t))
        if d > best:
            best, bi = d, i
    if best <= tol:
        return [points[0], points[-1]]
    return _simplify(points[:bi + 1], tol)[:-1] + _simplify(points[bi:], tol)


def station_xs(spec, outline, L):
    body = spec["body"]
    prof = [(float(x), halfwidth_px(outline, x)) for x in range(0, L + 1)]
    xs = {p[0] for p in _simplify(prof, body.get("outline_tol", 0.5))}
    for key in ("zt", "zs", "zb", "wt", "upper_dz"):
        xs.update(k[0] for k in body.get(key, []))
    for r in spec.get("topmap", []) + spec.get("sidemap", []):
        xs.update((r[0], r[1]))
    xs.update(body.get("extra_stations", []))
    xs = sorted(x for x in xs if 0 <= x <= L)
    # Lücken auffüllen
    gap = body.get("max_gap", 6)
    out = [xs[0]]
    for x in xs[1:]:
        prev = out[-1]
        n = int((x - prev) // gap)
        for k in range(1, n + 1):
            xi = prev + (x - prev) * k / (n + 1)
            out.append(round(xi, 3))
        out.append(x)
    # Nahezu doppelte Stationen entfernen
    res = [out[0]]
    for x in out[1:]:
        if x - res[-1] > 0.2:
            res.append(x)
    return res


def lateral_breaks(spec, W, s):
    """Seitliche Teilungsabstände (m) von der Mittellinie aus topmap-Kanten."""
    ds = {0.0}
    for r in spec.get("topmap", []):
        for y in (r[2], r[3]):
            d = abs(y - W / 2.0)
            if 0.2 < d < W / 2.0 - 0.2:
                ds.add(round(d * s, 4))
    ds.update(d * s for d in spec["body"].get("extra_breaks_px", []))
    return sorted(ds)


def lookup(rects, a, b, default):
    m = default
    for r in rects:
        if r[0] <= a <= r[1] and r[2] <= b <= r[3]:
            m = r[4]
    return m


def build_body_bmesh(spec, outline, L, W):
    """Erzeugt die Karosserie als bmesh plus Liste der Materialrollen je Fläche."""
    fr = Frame(L, W)
    s = fr.s
    body = spec["body"]
    fix = body.get("outline_fix", {})
    outline = [fix.get(str(i), o) for i, o in enumerate(outline)]
    xs = station_xs(spec, outline, L)
    breaks = lateral_breaks(spec, W, s)
    bfac = body.get("bottom_inset", 0.94)

    bm = bmesh.new()
    sections = []
    upper = body.get("upper")          # [[Anteil von w, z], ...] Schulter -> Dachkante
    side_z = body.get("side_breaks_z", [])
    for x in xs:
        w = halfwidth_px(outline, x) * s
        zb = interp(body["zb"], x)
        if upper:
            dz = interp(body["upper_dz"], x) if body.get("upper_dz") else 0.0
            prof = [(f * w, z + dz) for f, z in upper]
            zt = upper[-1][1] + dz
            wt = upper[-1][0] * w
        else:
            wt = interp(body["wt"], x) * w
            zt, zs = interp(body["zt"], x), interp(body["zs"], x)
            prof = [(w, zs), (wt, zt)]
        zs = prof[0][1]
        side = [(bfac * w + (w - bfac * w) * (z - zb) / (zs - zb), z) for z in (min(max(z, zb), zs) for z in side_z)]
        tops = [min(d, wt) for d in breaks]
        # Reihenfolge links außen -> innen, dann gespiegelt: rechts unten ... Mitte ... links unten
        left = [(bfac * w, zb)] + side + prof[:-1] + [(wt, zt)] + [(t, zt) for t in reversed(tops[1:])]
        pts = [(-u, z) for (u, z) in left] + [(0.0, zt)] + [(u, z) for (u, z) in reversed(left)]
        Y = fr.Y(x)
        sections.append([bm.verts.new((u, Y, z)) for (u, z) in pts])

    n = len(sections[0])
    for a, b in zip(sections, sections[1:]):
        for k in range(n):
            k2 = (k + 1) % n
            bm.faces.new((a[k], a[k2], b[k2], b[k]))
    bm.faces.new(list(reversed(sections[0])))
    bm.faces.new(sections[-1])

    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    assign_roles(bm, spec, fr)
    return bm


ROLE_LAYER = "role"


def assign_roles(bm, spec, fr):
    """Schreibt die Materialrolle jeder Fläche in einen String-Layer."""
    layer = bm.faces.layers.string.get(ROLE_LAYER) or bm.faces.layers.string.new(ROLE_LAYER)
    topmap = spec.get("topmap", [])
    sidemap = spec.get("sidemap", [])
    d = spec.get("defaults", {})
    top_default = d.get("top", "paint")
    side_default = d.get("side", "paint")
    for f in bm.faces:
        c = f.calc_center_median()
        nz, ny = f.normal.z, f.normal.y
        x, y = fr.x_of(c.y), fr.y_of(c.x)
        if nz > 0.25:
            role = lookup(topmap, x, y, top_default)
        elif nz < -0.5:
            role = d.get("bottom", "underbody")
        elif ny < -0.7:
            role = lookup(spec.get("frontmap", []), y, c.z, d.get("front", side_default))
        elif ny > 0.7:
            role = lookup(spec.get("rearmap", []), y, c.z, d.get("rear", side_default))
        else:
            role = lookup(sidemap, x, c.z, side_default)
        f[layer] = role.encode()
