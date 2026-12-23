import json
import shutil
import sys

from storage.store import FILE, load

if len(sys.argv) not in (2, 3):
    raise SystemExit("Usage: python -m storage.delete SESSION [LABEL]")

session = sys.argv[1]
label = sys.argv[2] if len(sys.argv) == 3 else None

samples = load()
keep = [s for s in samples
        if not (s["session"] == session and label in (None, s["label"]))]

shutil.copy(FILE, FILE.with_name("samples_backup.json"))
FILE.write_text(json.dumps(keep))
print(f"Removed {len(samples) - len(keep)} samples")