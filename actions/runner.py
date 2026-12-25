import pyautogui

from storage.mapping import load


def run(gesture):
    key = load().get(gesture, "nothing")
    if key != "nothing":
        pyautogui.press(key)