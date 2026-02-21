import os

RECORDINGS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "recordings")
COLUMNS = 4


def is_recorded(word):
    lower = word.lower()
    for ext in (".wav", ".mp3", ".flac", ".ogg"):
        if os.path.isfile(os.path.join(RECORDINGS_DIR, lower + ext)):
            return True
    return False
