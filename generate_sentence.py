from utils import RECORDINGS_DIR, OUTPUT_DIR, is_recorded
from dialog import Dialog, show_confirm
from pydub import AudioSegment
import os

def generate_sentence(word_array):
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    print("Words:", word_array)
    full_audio = AudioSegment.empty()
    for i, word in enumerate(word_array):
        recorded = is_recorded(word)
        if not recorded:
            print(f'Word "{word}" is not recorded. Cannot generate sentence.')
            return
        word_path = f"{RECORDINGS_DIR}/{word}.wav"
        word_audio = AudioSegment.from_wav(word_path)
        full_audio += word_audio
    output_path = f"{OUTPUT_DIR}/generated_sentence.wav"
    full_audio.export(output_path, format="wav")
    Dialog(None, f'Sentence generated successfully!\nSaved as "{output_path}"', ["OK"])
