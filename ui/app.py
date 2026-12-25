import sys
import time

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import (QApplication, QComboBox, QHBoxLayout, QLabel,
                               QPushButton, QVBoxLayout, QWidget)

from actions.engine import Engine
from actions.runner import run
from capture.camera import frames
from features.normalise import normalise
from storage import mapping
from storage.store import add, load

KEYS = ["nothing", "space", "enter", "left", "right", "up", "down", "pagedown",
        "pageup", "volumeup", "volumedown", "volumemute", "playpause"]
SESSION = time.strftime("%Y%m%d-%H%M%S")


def button(text, action):
    b = QPushButton(text)
    b.setFocusPolicy(Qt.NoFocus)
    b.clicked.connect(action)
    return b


class Window(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Gesture Shortcuts")
        self.setWindowFlag(Qt.WindowStaysOnTopHint)
        self.engine, self.camera, self.enabled = Engine(), frames(), False
        self.label, self.start_at, self.last, self.batch = None, 0, 0, []

        self.video, self.status = QLabel(), QLabel("Last gesture: -")
        self.toggle_button = button("Actions OFF", self.toggle)

        names = ["open_palm", "thumb_up", "fist", "none"]
        names += sorted({s["label"] for s in load()} - set(names))
        self.pose_box = QComboBox()
        self.pose_box.setEditable(True)  # type a new gesture name here
        self.pose_box.addItems(names)

        self.map_box, self.key_box = QComboBox(), QComboBox()
        self.map_box.addItems([n for n in names if n != "none"]
                              + ["swipe_right", "swipe_left"])
        self.key_box.addItems(KEYS)
        self.map_box.currentTextChanged.connect(self.show_key)
        self.key_box.textActivated.connect(
            lambda key: mapping.save(self.map_box.currentText(), key))
        self.show_key(self.map_box.currentText())

        record_row, map_row = QHBoxLayout(), QHBoxLayout()
        for w in (QLabel("Teach:"), self.pose_box,
                  button("Record", self.record)):
            record_row.addWidget(w)
        for w in (QLabel("Action:"), self.map_box, self.key_box):
            map_row.addWidget(w)

        layout = QVBoxLayout(self)
        layout.addWidget(self.video)
        layout.addWidget(self.status)
        layout.addLayout(record_row)
        layout.addLayout(map_row)
        layout.addWidget(self.toggle_button)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(15)

    def show_key(self, gesture):
        self.key_box.setCurrentText(mapping.load().get(gesture, "nothing"))

    def toggle(self):
        self.enabled = not self.enabled
        self.toggle_button.setText(f"Actions {'ON' if self.enabled else 'OFF'}")

    def record(self):
        name = self.pose_box.currentText().strip().lower().replace(" ", "_")
        if not name or name.startswith("swipe") or self.label:
            return
        self.label, self.batch = name, []
        self.start_at = time.monotonic() + 2

    def collect(self, points, now):
        if now < self.start_at:
            self.status.setText(f"{self.label}: get ready")
            return
        if points and now - self.last >= 0.1:
            self.batch.append(normalise(points))
            self.last = now
        self.status.setText(f"{self.label}: {len(self.batch)}/30")
        if len(self.batch) < 30:
            return
        for vector in self.batch:
            add(self.label, SESSION, vector)
        self.engine.samples = [(s["label"], s["vector"]) for s in load()]
        if self.label != "none" and self.map_box.findText(self.label) < 0:
            self.map_box.addItem(self.label)
        self.status.setText(f"Saved {self.label}")
        self.label = None

    def tick(self):
        item = next(self.camera, None)
        if item is None:
            self.timer.stop()
            self.status.setText("Camera stopped")
            return
        frame, points = item
        now = time.monotonic()
        if self.label:
            self.collect(points, now)
        else:
            fired = self.engine.update(points, now)
            if fired:
                self.status.setText(f"Last gesture: {fired}")
                # no key presses while you are using this window
                if self.enabled and not self.isActiveWindow():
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