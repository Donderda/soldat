"""Lesen/Schreiben von Fahrzeug-Specs mit kompakter Formatierung (kurze Listen einzeilig)."""
import json
from pathlib import Path

WIDTH = 110


def _fmt(o, ind):
    flat = json.dumps(o, ensure_ascii=False)
    if len(flat) + ind <= WIDTH or not isinstance(o, (list, dict)) or not o:
        return flat
    pad = " " * (ind + 2)
    if isinstance(o, list):
        items = [pad + _fmt(v, ind + 2) for v in o]
        return "[\n" + ",\n".join(items) + "\n" + " " * ind + "]"
    items = [pad + json.dumps(k, ensure_ascii=False) + ": " + _fmt(v, ind + 2)
             for k, v in o.items()]
    return "{\n" + ",\n".join(items) + "\n" + " " * ind + "}"


def dumps(obj):
    return _fmt(obj, 0) + "\n"


def load(path):
    return json.loads(Path(path).read_text())


def save(path, obj):
    Path(path).write_text(dumps(obj))
