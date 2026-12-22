import json
from pathlib import Path

FILE = Path(__file__).resolve().parents[1] / "data" / "samples.json"


def load():
    return json.loads(FILE.read_text()) if FILE.exists() else []


def add(label, session, vector):
    samples = load()
    samples.append({"label": label, "session": session, "vector": vector})
    FILE.write_text(json.dumps(samples))
