import json
from pathlib import Path

FILE = Path(__file__).resolve().parents[1] / "data" / "mapping.json"
DEFAULTS = {"open_palm": "space", "thumb_up": "volumeup", "fist": "right",
            "swipe_right": "right", "swipe_left": "left"}


def load():
    saved = json.loads(FILE.read_text()) if FILE.exists() else {}
    return {**DEFAULTS, **saved}


def save(gesture, key):
    mapping = load()
    mapping[gesture] = key
    FILE.write_text(json.dumps(mapping))