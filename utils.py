import os
import shutil

_BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RECORDINGS_DIR = os.path.join(_BASE_DIR, "recordings")
BACKUPS_DIR = os.path.join(_BASE_DIR, "backups")
OUTPUT_DIR = os.path.join(_BASE_DIR, "output")
COLUMNS = 4
SAMPLE_RATE = 44100
AUDIO_EXTENSIONS = (".wav", ".mp3", ".flac", ".ogg")


def is_recorded(word):
    lower = word.lower()
    for ext in AUDIO_EXTENSIONS:
        if os.path.isfile(os.path.join(RECORDINGS_DIR, lower + ext)):
            return True
    return False


def list_recordings():
    if not os.path.isdir(RECORDINGS_DIR):
        return []
    return sorted(
        f for f in os.listdir(RECORDINGS_DIR)
        if f.lower().endswith(AUDIO_EXTENSIONS)
    )


def list_backups():
    if not os.path.isdir(BACKUPS_DIR):
        return []
    return sorted(
        f for f in os.listdir(BACKUPS_DIR)
        if f.lower().endswith(AUDIO_EXTENSIONS)
    )


def get_recording_stats():
    count = 0
    total_size = 0
    for f in list_recordings():
        count += 1
        total_size += os.path.getsize(os.path.join(RECORDINGS_DIR, f))

    if total_size < 1024:
        size_str = f"{total_size} B"
    elif total_size < 1024 * 1024:
        size_str = f"{total_size / 1024:.1f} KB"
    else:
        size_str = f"{total_size / (1024 * 1024):.1f} MB"

    return count, size_str


def backup_recording(word):
    path = os.path.join(RECORDINGS_DIR, f"{word}.wav")
    if not os.path.isfile(path):
        return None
    os.makedirs(BACKUPS_DIR, exist_ok=True)
    i = 1
    while True:
        backup = os.path.join(BACKUPS_DIR, f"{word}_{i}.wav")
        if not os.path.isfile(backup):
            break
        i += 1
    shutil.copy2(path, backup)
    return os.path.basename(backup)


def save_recording(word, audio):
    import soundfile as sf
    path = os.path.join(RECORDINGS_DIR, f"{word}.wav")
    sf.write(path, audio, SAMPLE_RATE)
    return path


def delete_recording(filename):
    path = os.path.join(RECORDINGS_DIR, filename)
    if os.path.isfile(path):
        os.remove(path)
        return True
    return False


def delete_backup(filename):
    path = os.path.join(BACKUPS_DIR, filename)
    if os.path.isfile(path):
        os.remove(path)
        return True
    return False


def restore_backup(filename):
    backup_path = os.path.join(BACKUPS_DIR, filename)
    if not os.path.isfile(backup_path):
        return False
    word = os.path.splitext(filename)[0].rsplit("_", 1)[0]
    dest_path = os.path.join(RECORDINGS_DIR, f"{word}.wav")
    shutil.copy2(backup_path, dest_path)
    return True


def backup_recording_by_filename(filename):
    path = os.path.join(RECORDINGS_DIR, filename)
    if not os.path.isfile(path):
        return None
    word = os.path.splitext(filename)[0]
    os.makedirs(BACKUPS_DIR, exist_ok=True)
    i = 1
    while True:
        backup = os.path.join(BACKUPS_DIR, f"{word}_{i}.wav")
        if not os.path.isfile(backup):
            break
        i += 1
    shutil.copy2(path, backup)
    return os.path.basename(backup)
