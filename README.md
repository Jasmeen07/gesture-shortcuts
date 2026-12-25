# Gesture Shortcuts

**Pause a video, turn up the volume or flip through photos without touching the keyboard.**

A small desktop app that learns *your* hand gestures through a webcam. No GPU needed.

<!-- Add a short GIF of you swiping through photos here: ![demo](demo.gif) -->

| Gesture | Does this |
|:---|:---|
| Open palm, held still | Play / pause |
| Thumbs up | Volume up |
| Fist | Right arrow |
| Swipe right / left | Next / previous |

You can change pose keys, or teach a new pose, from the app window.

## Try it

    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt
    python -m capture.swipe_recorder   # first time only: r, l, n
    python main.py

Teach your poses, turn actions on, then click into your video or slides.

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