# Gesture Shortcuts

Control your laptop with your own hand gestures through a webcam.
Built with Python, OpenCV and MediaPipe, using KNN for poses and DTW for swipes.

## Gestures
| Gesture | Action |
|---|---|
| Open palm (held still) | Space (play/pause) |
| Thumbs up | Volume up |
| Fist | Right arrow |
| Swipe right | Right arrow |
| Swipe left | Left arrow |

## Setup (Windows)
    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt

## Usage
    python -m capture.recorder        # 1 palm, 2 thumb, 3 fist, 0 none, q quit
    python -m capture.swipe_recorder  # r right, l left, n none, q quit
    python -m actions.app             # e on/off, q quit
    python -m models.evaluate         # pose accuracy across sessions
    python -m capture.debug           # closest saved pose matches

Record both poses and swipes before running the app.
Keyboard actions go to whichever window is selected.

## How it works
MediaPipe finds 21 hand points. Poses use normalised points, thumb distances
and joint angles with KNN. Swipes compare the wrist's path with recorded
examples using Dynamic Time Warping. A still hand is read as a pose, and a
moving open palm as a swipe.

## Pose results (single user)
- Across recording sessions (threshold 2.5): 91.0%
- One newly recorded session: 95.8%

## Known limitations
- Fist is sometimes read as none or thumbs up at certain angles.
- Swipes can be missed, and need an open palm.
- Only tested on one person's hand.
- False triggers and swipe accuracy have not been measured yet.

## Next
- Desktop UI