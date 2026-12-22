import time
import urllib.request
from pathlib import Path

import cv2
import mediapipe as mp

MODEL = Path(__file__).resolve().parents[1] / "data" / "hand_landmarker.task"
URL = ("https://storage.googleapis.com/mediapipe-models/hand_landmarker/"
       "hand_landmarker/float16/latest/hand_landmarker.task")

# Pairs of landmark numbers to join with lines
BONES = [(0, 1), (1, 2), (2, 3), (3, 4), (0, 5), (5, 6), (6, 7), (7, 8),
         (5, 9), (9, 10), (10, 11), (11, 12), (9, 13), (13, 14), (14, 15),
         (15, 16), (13, 17), (0, 17), (17, 18), (18, 19), (19, 20)]

if not MODEL.exists():
    print("Downloading hand model (first run only)...")
    urllib.request.urlretrieve(URL, MODEL)

options = mp.tasks.vision.HandLandmarkerOptions(
    base_options=mp.tasks.BaseOptions(model_asset_buffer=MODEL.read_bytes()),
    running_mode=mp.tasks.vision.RunningMode.VIDEO,
    num_hands=1,
)

camera = cv2.VideoCapture(0)
if not camera.isOpened():
    raise SystemExit("Could not open the webcam.")

start = previous = time.monotonic()
last_ms = -1

with mp.tasks.vision.HandLandmarker.create_from_options(options) as tracker:
    while True:
        ok, frame = camera.read()
        if not ok:
            break
        frame = cv2.flip(frame, 1)  # mirror view
        image = mp.Image(image_format=mp.ImageFormat.SRGB,
                         data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))

        now = time.monotonic()
        last_ms = max(int((now - start) * 1000), last_ms + 1)  # must increase
        result = tracker.detect_for_video(image, last_ms)

        height, width = frame.shape[:2]
        for hand in result.hand_landmarks:
            points = [(int(p.x * width), int(p.y * height)) for p in hand]
            for a, b in BONES:
                cv2.line(frame, points[a], points[b], (255, 255, 255), 2)
            for point in points:
                cv2.circle(frame, point, 5, (0, 200, 0), -1)

        fps = 1 / max(now - previous, 1e-6)
        previous = now
        cv2.putText(frame, f"FPS: {fps:.0f}  (press q to quit)", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
        cv2.imshow("Hand tracking", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

camera.release()
cv2.destroyAllWindows()
