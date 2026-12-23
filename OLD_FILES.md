# Old Files

Scripts removed from the project after their work moved elsewhere. They remain in Git history if they were committed before removal.

## Removed files

| File | What it did | Replaced by | Run with |
|---|---|---|---|
| `capture/hand_tracking.py` | Week 1 demo: webcam with hand points | `capture/camera.py` | `python -m capture.hand_tracking` |
| `actions/live.py` | Still poses, with key presses | `actions/engine.py`, `ui/app.py` | `python -m actions.live` |
| `actions/swipe_live.py` | Swipes, with key presses | `actions/engine.py`, `ui/app.py` | `python -m actions.swipe_live` |
| `actions/app.py` | Poses and swipes together, without the UI | `actions/engine.py`, `ui/app.py` | `python -m actions.app` |

## Restore a file

Run all commands from the `gesture-shortcuts` folder with `.venv` active.

### 1. Find the commit that removed it

```
git log --diff-filter=D --name-only --oneline
```

Note the commit ID shown above the file name.

### 2. Restore it

Add `~1` to the ID to get the version from just before the removal.

```
git restore --source=COMMIT_ID~1 actions/live.py
```

### 3. Run it

Use the command from the table above.

### 4. Remove it again

```
del actions\live.py
```

Do this before your next `git add .`, so the old file is not committed again.

## Notes

- To check that a file is tracked **before** removing it, run `git ls-files actions capture`.
- Old scripts use the current data and functions, so they may behave differently or no longer run.
- Restoring `hand_tracking.py` does not require changing `main.py`. Use the command in the table.