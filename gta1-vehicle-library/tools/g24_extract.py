#!/usr/bin/env python3
"""Liest Fahrzeugdaten und Fahrzeug-Sprites aus den Original-Stildateien STYLE00x.G24 von GTA 1.

Nur zur LOKALEN Referenz: Die Ausgabe landet unter references/ (gitignored). Es wird nichts
aus den Spieldateien in das Repository übernommen außer abgeleiteten Zahlen (Maße, Typen).

Format nach DMA-Dokument „GTA Data Formats“ (cds.doc, Abschn. 3.1.3, 3.2, 3.8) und der
Lade-Logik von emdzej/opengta (src/style.c, src/render/sprite.c).

    python3 tools/g24_extract.py /pfad/zu/GTADATA           # schreibt references/<stadt>/...
"""
from __future__ import annotations

import json
import pathlib
import struct
import sys

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
HDR = ("version side_size lid_size aux_size anim_size clut_size tileclut_size spriteclut_size "
       "newcarclut_size fontclut_size palette_index_size object_info_size car_size sprite_info_size "
       "sprite_graphics_size sprite_numbers_size").split()
SPR_GROUPS = ("arrow digits boat box bus car object ped speedo tank traffic_lights train trdoors bike "
              "tram wbus wcar ex tumcar tumtruck ferry").split()
CITY = {1: "liberty-city", 2: "san-andreas", 3: "vice-city"}
CAR_REC = 0xAE
CAR_REMAPS = 12


class Style:
    def __init__(self, path: pathlib.Path):
        d = path.read_bytes()
        h = dict(zip(HDR, struct.unpack_from("<16I", d, 0)))
        assert h["version"] == 336, h["version"]
        self.h = h
        o = 64
        tiles = h["side_size"] + h["lid_size"] + h["aux_size"]
        ntiles = tiles // 4096
        o += (tiles + 0x3FFF) & ~0x3FFF
        o += h["anim_size"]
        clut_bytes = (h["clut_size"] + 0xFFFF) & ~0xFFFF
        self.clut = d[o:o + clut_bytes]
        o += clut_bytes
        self.pal_index = struct.unpack_from("<%dh" % (h["palette_index_size"] // 2), d, o)
        o += h["palette_index_size"]
        o += h["object_info_size"]
        self.car_info = d[o:o + h["car_size"]]
        o += h["car_size"]
        self.sprite_info = d[o:o + h["sprite_info_size"]]
        o += h["sprite_info_size"]
        self.gfx = d[o:o + h["sprite_graphics_size"]]
        o += h["sprite_graphics_size"]
        nums = struct.unpack_from("<%dH" % (h["sprite_numbers_size"] // 2), d, o)
        self.groups = {}
        start = 0
        for name, n in zip(SPR_GROUPS, nums):
            self.groups[name] = (start, n)
            start += n
        self.sprite_pal_base = ntiles * 4
        self.car_pal_base = (h["spriteclut_size"] + h["tileclut_size"]) // 1024
        self._parse_sprites()
        self._parse_cars()

    # -- palettes: 64 palettes per 64-KB page, entry e of palette p at page*64K + e*256 + p*4 (BGRA)
    def palette(self, n: int) -> list[tuple[int, int, int]]:
        pal = self.pal_index[n] if 0 <= n < len(self.pal_index) else 0
        page, p = divmod(pal, 64)
        base = page * 0x10000 + p * 4
        c = self.clut
        return [(c[base + e * 256 + 2], c[base + e * 256 + 1], c[base + e * 256]) for e in range(256)]

    def _parse_sprites(self) -> None:
        self.sprites = []
        p, si = 0, self.sprite_info
        while p + 12 <= len(si):
            w, h, nd = si[p], si[p + 1], si[p + 2]
            size, clut = struct.unpack_from("<HH", si, p + 4)
            off = struct.unpack_from("<I", si, p + 8)[0]
            deltas = [struct.unpack_from("<HI", si, p + 12 + 6 * i) for i in range(nd)]
            self.sprites.append({"w": w, "h": h, "clut": clut, "off": off, "deltas": deltas})
            p += (nd + 2) * 6

    def _parse_cars(self) -> None:
        self.cars = []
        o, c = 0, self.car_info
        while o + CAR_REC <= len(c):
            wdt, hgt, dep, spr = struct.unpack_from("<4h", c, o)
            vtype, model, turning, damagable = c[o + 106], c[o + 107], c[o + 108], c[o + 109]
            value = struct.unpack_from("<4H", c, o + 110)
            convertible = c[o + 166]
            # 12 Farb-Remaps (Photoshop-artige Farbton/Helligkeit/Sättigung-Verschiebung, cds.doc 3.2.2)
            remap24 = [list(struct.unpack_from("<3h", c, o + 22 + 6 * i)) for i in range(CAR_REMAPS)]
            doors = struct.unpack_from("<h", c, o + 172)[0]
            self.cars.append({"record": len(self.cars), "width": wdt, "height": hgt, "depth": dep,
                              "spr_num": spr, "vtype": vtype, "model": model, "turning": turning,
                              "damagable": damagable, "value": list(value), "convertible": convertible, "remap24_hls": remap24,
                              "doors": doors})
            o += CAR_REC + doors * 8

    def sprite_image(self, idx: int, remap_palette: int | None = None, deltas: int = 0) -> Image.Image:
        s = self.sprites[idx]
        buf = bytearray(self.gfx)  # deltas modify a copy
        pos0 = s["off"]
        for i, (size, doff) in enumerate(s["deltas"]):
            if deltas >> i & 1:
                self._apply_delta(buf, pos0, doff, size)
        pal = self.palette(remap_palette if remap_palette is not None else self.sprite_pal_base + s["clut"])
        im = Image.new("RGBA", (s["w"], s["h"]))
        px = im.load()
        for y in range(s["h"]):
            row = pos0 + y * 256
            for x in range(s["w"]):
                v = buf[row + x]
                if v:
                    px[x, y] = pal[v] + (255,)
        return im

    def _apply_delta(self, buf: bytearray, base: int, doff: int, size: int) -> None:
        d, end, pos = doff, doff + size, base
        while d < end:
            ofs = struct.unpack_from("<H", self.gfx, d)[0]
            ln = self.gfx[d + 2]
            pos += ofs
            buf[pos:pos + ln] = self.gfx[d + 3:d + 3 + ln]
            pos += ln
            d += 3 + ln


# vtype (car_info) -> Sprite-Gruppe, in der spr_num gezählt wird
VTYPE_GROUP = {0: "bus", 1: "car", 2: "car", 3: "bike", 4: "car", 8: "train", 9: "tram", 13: "boat", 14: "tank"}
VTYPE_NAME = {0: "Bus-Klasse (groß)", 1: "Sattelzugmaschine", 2: "Auflieger", 3: "Motorrad", 4: "Pkw",
              8: "Zug", 9: "Straßenbahn", 13: "Boot", 14: "Panzer"}


def to_top_view(im: Image.Image) -> Image.Image:
    """Original-Sprites zeigen die Front nach UNTEN. Projektkonvention für Referenzen: Front rechts (+X)."""
    return im.rotate(90, expand=True)


def main() -> None:
    src = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / "references" / "GTADATA")
    out = ROOT / "references"
    summary = {}
    for n in (1, 2, 3):
        st = Style(src / f"STYLE00{n}.G24")
        d = out / CITY[n]
        (d / "raw").mkdir(parents=True, exist_ok=True)
        for g in ("boat", "bus", "car", "tank", "train", "trdoors", "bike", "tram", "wbus", "wcar", "tumcar",
                  "tumtruck", "ferry"):
            a, cnt = st.groups[g]
            for i in range(cnt):
                st.sprite_image(a + i).save(d / "raw" / f"{g}_{i:03d}.png")
        for car in st.cars:
            g = VTYPE_GROUP.get(car["vtype"])
            a, cnt = st.groups[g]
            idx = a + car["spr_num"]
            # Motorräder: 13 Neigungsstufen je Typ ab spr_num; Stufe 0 = aufrecht
            car["sprite_group"], car["sprite_abs"] = g, idx
            car["vtype_name"] = VTYPE_NAME.get(car["vtype"], "?")
            s = st.sprites[idx]
            car["sprite_w"], car["sprite_h"], car["ndeltas"] = s["w"], s["h"], len(s["deltas"])
            img = st.sprite_image(idx)
            to_top_view(img).save(d / f"c{n}_m{car['model']}.png")
            if s["deltas"]:
                to_top_view(st.sprite_image(idx, deltas=(1 << len(s["deltas"])) - 1)).save(
                    d / f"c{n}_m{car['model']}_alldeltas.png")
        # Bauteil-Sprites (Zugwagen, Drehgestelle, Panzerwannen, Tram) als zusätzliche Referenzen
        for g in ("train", "tank", "tram"):
            a, cnt = st.groups[g]
            for i in range(cnt):
                to_top_view(st.sprite_image(a + i)).save(d / f"c{n}_{g}_{i}.png")
        summary[CITY[n]] = {"groups": st.groups, "cars": st.cars, "nsprites": len(st.sprites)}
    (out / "g24_summary.json").write_text(json.dumps(summary, indent=1))
    print("ok", {k: v["nsprites"] for k, v in summary.items()})


if __name__ == "__main__":
    main()
