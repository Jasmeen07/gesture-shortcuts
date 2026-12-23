# Gesture Shortcuts

Teach your own hand gestures through a webcam and use them as keyboard shortcuts.
Built with Python, OpenCV, MediaPipe and a k-nearest neighbours classifier.

## Gestures
| Gesture | Action |
|---|---|
| Open palm | Space (play/pause) |
| Thumbs up | Volume up |
| Fist | Right arrow |

## Setup (Windows)
    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt

## Usage
    python -m capture.recorder     # 1 palm, 2 thumb, 3 fist, 0 none, q quit
    python -m actions.live         # e on/off, q quit
    python -m models.evaluate      # accuracy across sessions
    python -m capture.debug        # show the closest saved matches

Record at least two complete sessions before evaluating.
Keyboard actions go to whichever window is selected.

## How it works
MediaPipe finds 21 hand points. They are normalised for position and size,
combined with thumb distances and joint angles, and classified with KNN.
A gesture must be held for 0.5 s before it fires, once per hold.

## Results (single user)
- Across recording sessions (threshold 2.5): 91.0%
- One newly recorded session: 95.8%

## Known limitations
- Fist is sometimes read as none or thumbs up at certain angles.
- Random or relaxed poses can be read as open palm.
- Only tested on one person's hand.
- Accidental triggers in normal use have not been measured yet.

## Next
- Swipe gestures
- Desktop UI
