#!/usr/bin/env python3
"""Lädt die Original-Spieldaten von GTA 1 (PC) und legt GTADATA/ lokal unter references/ ab.

Quelle: archive.org, Eintrag "gta1_cd" (Grand Theft Auto CD, Rerelease). Das ZIP enthält ein
CD-Image (ISO 9660). Es wird nur gelesen, nichts wird ausgeführt. Kopiert werden nur die Daten-
dateien (*.G24, *.FXT, *.CMP, MISSION.INI) – ausschließlich als lokale Referenz (gitignored).

Benötigte Hosts: archive.org und die Speicherserver des Eintrags (Weiterleitung).
"""
from __future__ import annotations

import pathlib
import http.client
import time
import struct
import sys
import urllib.request
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
URL = "https://archive.org/download/gta1_cd/Grand%20Theft%20Auto%201.0.zip"
WANT = (".G24", ".FXT", ".CMP", ".INI")


def iso_files(iso: bytes, prefix: str = "/GTADATA"):
    def rec_at(lba: int, size: int):
        data = iso[lba * 2048: lba * 2048 + size]
        i = 0
        while i < len(data):
            ln = data[i]
            if ln == 0:
                i = (i // 2048 + 1) * 2048
                continue
            yield data[i:i + ln]
            i += ln

    def walk(rec: bytes, path: str):
        lba, size = struct.unpack_from("<I", rec, 2)[0], struct.unpack_from("<I", rec, 10)[0]
        for r in rec_at(lba, size):
            name = r[33:33 + r[32]]
            if name in (b"\x00", b"\x01"):
                continue
            nm = name.decode("latin1").split(";")[0]
            p = f"{path}/{nm}"
            if r[25] & 2:
                yield from walk(r, p)
            else:
                flba, fsize = struct.unpack_from("<I", r, 2)[0], struct.unpack_from("<I", r, 10)[0]
                yield p, iso[flba * 2048: flba * 2048 + fsize]

    pvd = iso[16 * 2048: 17 * 2048]
    assert pvd[1:6] == b"CD001", "kein ISO-9660-Image"
    for p, data in walk(pvd[156:190], ""):
        if p.upper().startswith(prefix):
            yield p, data


def main() -> int:
    target = ROOT / "references" / "GTADATA"
    if (target / "STYLE001.G24").exists():
        print("bereits vorhanden:", target.relative_to(ROOT))
        return 0
    tmp = ROOT / "references" / "gta1_cd.zip.part"
    download(URL, tmp)
    with zipfile.ZipFile(tmp) as z:
        iso = z.read("GTA1.iso")
    target.mkdir(parents=True, exist_ok=True)
    for p, data in iso_files(iso):
        if p.upper().endswith(WANT):
            (target / p.rsplit("/", 1)[1]).write_bytes(data)
            print("  ", p)
    tmp.unlink()
    return 0


def download(url: str, dest: pathlib.Path, tries: int = 5) -> None:
    """Streamt nach dest; setzt nach Verbindungsabbrüchen per HTTP-Range fort."""
    total = None
    for attempt in range(1, tries + 1):
        have = dest.stat().st_size if dest.exists() else 0
        if total is not None and have >= total:
            return
        req = urllib.request.Request(url, headers={"Range": f"bytes={have}-"} if have else {})
        try:
            with urllib.request.urlopen(req, timeout=120) as r, dest.open("ab" if have else "wb") as f:
                if have and r.status != 206:  # Server ignoriert Range: neu beginnen
                    f.seek(0), f.truncate()
                    have = 0
                length = int(r.headers.get("Content-Length", 0))
                total = have + length if length else None
                print(f"lade {url} ab Byte {have} (Versuch {attempt})")
                while chunk := r.read(1 << 20):
                    f.write(chunk)
            if total is None or dest.stat().st_size >= total:
                return
        except (OSError, http.client.HTTPException) as exc:
            print("  abgebrochen:", exc)
            time.sleep(3 * attempt)
    raise SystemExit("Download fehlgeschlagen")


if __name__ == "__main__":
    sys.exit(main())
