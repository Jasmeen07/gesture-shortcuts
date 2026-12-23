"""Test each session using only the other sessions for training."""
from collections import Counter

from models.knn import predict
from storage.store import load

samples = load()
sessions = sorted({s["session"] for s in samples})
if len(sessions) < 2:
    raise SystemExit("Record at least 2 sessions first.")
# [0.4, 0.6, 0.8, 1.0, 1.5, 2.0]
for threshold in[1.0, 1.5, 2.0, 2.5, 3.0]:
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

new = sessions[-1]
train = [(s["label"], s["vector"]) for s in samples if s["session"] != new]
test = [s for s in samples if s["session"] == new]
right = sum(predict(train, s["vector"], threshold=2.5)[0] == s["label"]
            for s in test)
print(f"\nFresh session {new}: {right / len(test):.1%}")