import pyautogui

MAPPING = {"open_palm": "space", "thumb_up": "volumeup", "fist": "volumemute"}


def run(gesture):
    if gesture in MAPPING:
        pyautogui.press(MAPPING[gesture])
