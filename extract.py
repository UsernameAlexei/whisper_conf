import sys, os, ffmpeg, whisper
from docx import Document


# Указываем полный путь к ffmpeg.exe
FFMPEG_BIN = r"C:\ffmpeg\ffmpeg-master-latest-win64-gpl-shared\bin\ffmpeg.exe"

# Делаем этот путь видимым ВСЕМ subprocess‑вызовам (в т.ч. внутри Whisper)
os.environ["PATH"] += os.pathsep + os.path.dirname(FFMPEG_BIN)
# ──────────────────────────────────────────────────────────────

def extract_audio(video_path, wav_path):
    (
        ffmpeg
        .input(video_path)
        .output(wav_path, ac=1, ar=16000, format="wav")
        .run(cmd=FFMPEG_BIN, quiet=True)          # ffmpeg‑python использует тот же bin
    )

def transcribe(wav_path):
    model = whisper.load_model("medium")        # medium / small, если мало RAM. large-v3 лучше всего
    return model.transcribe(wav_path, language="ru")["text"].strip()

def save_docx(text, docx_path, title):
    doc = Document()
    doc.add_heading(title, level=1)
    for p in text.split("\n\n"):
        doc.add_paragraph(p)
    doc.save(docx_path)

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Использование: python transcribe_mkv.py <video.mkv>")
        sys.exit(1)

    video = sys.argv[1]
    base  = os.path.splitext(video)[0]
    wav   = base + ".wav"
    docx  = base + ".docx"

    print("→ Извлечение аудио...")
    # extract_audio(video, wav)

    print("→ Распознавание речи...")
    text = transcribe(wav)

    print("→ Сохранение в DOCX...")
    save_docx(text, docx, f"Транскрипт «{os.path.basename(video)}»")

    print("Готово:", docx)
