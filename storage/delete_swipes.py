import json
import shutil
import sys
from pathlib import Path

FILE = Path(__file__).resolve().parents[1] / "data" / "swipes.json"

if len(sys.argv) not in (2, 3):
    raise SystemExit("Usage: python -m storage.delete_swipes LABEL [LAST_N]")

label = sys.argv[1]
swipes = json.loads(FILE.read_text())
matches = [i for i, s in enumerate(swipes) if s["label"] == label]
if len(sys.argv) == 3:
    n = int(sys.argv[2])
    matches = matches[-n:] if n > 0 else []

remove = set(matches)
shutil.copy(FILE, FILE.with_name("swipes_backup.json"))
FILE.write_text(json.dumps([s for i, s in enumerate(swipes) if i not in remove]))
print(f"Removed {len(remove)} {label} swipes")