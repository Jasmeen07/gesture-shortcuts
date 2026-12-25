# Gesture Shortcuts

**Pause a video, turn up the volume or flip through photos without touching the keyboard.**

A small desktop app that learns *your* hand gestures through a webcam. No GPU needed.

| Gesture | Does this |
|:---|:---|
| Open palm, held still | Play / pause |
| Thumbs up | Volume up |
| Fist | Right arrow |
| Swipe right / left | Next / previous |

You can change pose keys, or teach a new pose, from the app window.

## Try it (Windows)

You need a webcam, Git and Python 3.11 or 3.12.

    git clone https://github.com/YOUR_USERNAME/gesture-shortcuts.git
    cd gesture-shortcuts
    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt

Record swipes once before opening the app. Press r for a right swipe,
l for left and n for random movement (about 10 of each), then q.
The first run needs internet to download the hand model.

    python -m capture.swipe_recorder
    python main.py

In the app, record each pose (and "none") with the Teach row, turn
actions on, then click into your video or slides.

## Under the hood

    webcam → 21 hand points → still hand?   → KNN            → key press
                              moving palm?  → path matching  → key press

Swipes are matched with Dynamic Time Warping, so a lazy swipe and a quick one both count.

## The fist problem

My first pose tests sat around 70%, mostly because a fist looked like
"nothing" or a thumbs up. More varied recordings helped the most, and adding
finger joint angles cut fist mistakes further. Accuracy across recording
sessions is now 91% (I tuned on those sessions, so it's a bit generous).

Fist is still the troublemaker.

## Test results

| | |
|:---|:---|
| Guided test | 25 / 25 gestures correct |
| Accidental triggers | 7 in 2 minutes (5 were fist) |
| Tested by | just me, so far |

Run it yourself with `python -m tests.live_test`.