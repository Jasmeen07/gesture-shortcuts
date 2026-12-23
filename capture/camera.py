import time
import urllib.request
from pathlib import Path

import cv2
import mediapipe as mp

MODEL = Path(__file__).resolve().parents[1] / "data" / "hand_landmarker.task"
URL = ("https://storage.googleapis.com/mediapipe-models/hand_landmarker/"
       "hand_landmarker/float16/latest/hand_landmarker.task")


def frames():
    """Yield (frame, points). points is 21 pixel (x, y) pairs, or None."""
    if not MODEL.exists():
        MODEL.parent.mkdir(exist_ok=True)
        urllib.request.urlretrieve(URL, MODEL)
    options = mp.tasks.vision.HandLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_buffer=MODEL.read_bytes()),
        running_mode=mp.tasks.vision.RunningMode.VIDEO,
        num_hands=1,
    )
    camera = cv2.VideoCapture(0)
    if not camera.isOpened():
        raise SystemExit("Could not open the webcam.")
    start, last_ms = time.monotonic(), -1
    try:
        with mp.tasks.vision.HandLandmarker.create_from_options(options) as tracker:
            while True:
                ok, frame = camera.read()
                if not ok:
                    return
                frame = cv2.flip(frame, 1)
                image = mp.Image(image_format=mp.ImageFormat.SRGB,
                                 data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
                last_ms = max(int((time.monotonic() - start) * 1000), last_ms + 1)
                result = tracker.detect_for_video(image, last_ms)
                points = None
                if result.hand_landmarks:
                    h, w = frame.shape[:2]
                    points = [(int(p.x * w), int(p.y * h))
                              for p in result.hand_landmarks[0]]
                    for point in points:
                        cv2.circle(frame, point, 4, (0, 200, 0), -1)
                yield frame, points
    finally:
        camera.release()
        cv2.destroyAllWindows()


def show(frame, text):
    """Draw text, show the frame and return the pressed key."""
    cv2.putText(frame, text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7,
                (0, 255, 255), 2)
    cv2.imshow("Gesture Shortcuts", frame)
    return cv2.waitKey(1) & 0xFF