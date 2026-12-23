"""Test each session using only the other sessions for training."""
from collections import Counter

from models.knn import predict
from storage.store import load

samples = load()
sessions = sorted({s["session"] for s in samples})
if len(sessions) < 2:
    raise SystemExit("Record at least 2 sessions first.")

for threshold in [0.4, 0.6, 0.8, 1.0, 1.5, 2.0]:
    results = Counter()
    for session in sessions:
        train = [(s["label"], s["vector"]) for s in samples
                 if s["session"] != session]
        for s in samples:
            if s["session"] == session:
                guess = predict(train, s["vector"], threshold=threshold)[0]
                results[(s["label"], guess)] += 1
    right = sum(n for (true, guess), n in results.items() if true == guess)
    print(f"\nthreshold {threshold}: {right / len(samples):.1%} correct")
    for (true, guess), n in sorted(results.items()):
        if true != guess:
            print(f"  {true} seen as {guess}: {n}")