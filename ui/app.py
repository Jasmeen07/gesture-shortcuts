import sys
import time

import pyautogui
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import (QApplication, QLabel, QPushButton,
                               QVBoxLayout, QWidget)

from actions.engine import Engine
from actions.runner import run
from capture.camera import frames

SWIPE_KEYS = {"swipe_right": "right", "swipe_left": "left"}


class Window(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Gesture Shortcuts")
        self.setWindowFlag(Qt.WindowStaysOnTopHint)
        self.engine, self.camera, self.enabled = Engine(), frames(), False

        self.video = QLabel()
        self.status = QLabel("Last gesture: -")
        self.button = QPushButton("Actions OFF (click to turn on)")
        # stops a space press from clicking the button
        self.button.setFocusPolicy(Qt.NoFocus)
        self.button.clicked.connect(self.toggle)

        layout = QVBoxLayout(self)
        for widget in (self.video, self.status, self.button):
            layout.addWidget(widget)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(15)

    def toggle(self):
        self.enabled = not self.enabled
        state = "ON (click to turn off)" if self.enabled else "OFF (click to turn on)"
        self.button.setText(f"Actions {state}")

    def tick(self):
        item = next(self.camera, None)
        if item is None:
            self.timer.stop()
            self.status.setText("Camera stopped")
            return
        frame, points = item
        fired = self.engine.update(points, time.monotonic())
        if fired:
            self.status.setText(f"Last gesture: {fired}")
            if self.enabled:
                if fired in SWIPE_KEYS:
                    pyautogui.press(SWIPE_KEYS[fired])
                else:
                    run(fired)
        h, w = frame.shape[:2]
        image = QImage(frame.data, w, h, 3 * w, QImage.Format_BGR888)
        self.video.setPixmap(QPixmap.fromImage(image).scaledToWidth(420))

    def closeEvent(self, event):
        self.timer.stop()
        self.camera.close()
        event.accept()


app = QApplication(sys.argv)
window = Window()
window.show()
sys.exit(app.exec())