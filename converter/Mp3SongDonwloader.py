#!/usr/bin/env python3
"""
Legge songs.txt, scarica audio da YouTube e converte in MP3.
Elimina i .webm, la cartella downloads vuota e il file songs.txt dopo la conversione.
Usa ffmpeg.exe presente nella stessa cartella dello script.
Le librerie sono caricate dalla cartella lib/ senza bisogno di pip install.
"""

from pathlib import Path
import sys
import subprocess
import shutil

# 📦 Carica le librerie dalla cartella lib
SCRIPT_DIR = Path(__file__).parent
LIB_DIR = SCRIPT_DIR / "lib"
sys.path.insert(0, str(LIB_DIR))

try:
    from yt_dlp import YoutubeDL
except ImportError:
    print("❌ Librerie mancanti. Controlla che lib/ contenga yt_dlp")
    sys.exit(1)

# Percorso ffmpeg
FFMPEG_EXE = SCRIPT_DIR / "ffmpeg.exe"

# Cartelle e file
DOWNLOAD_DIR = SCRIPT_DIR / "downloads"
SONG_DIR = SCRIPT_DIR.parent / "Song"
SONGS_FILE = SCRIPT_DIR / "songs.txt"

# Logger silenzioso per yt-dlp
class QuietLogger:
    def debug(self, msg): pass
    def warning(self, msg): pass
    def error(self, msg): pass

# Controlli iniziali
if not SONGS_FILE.exists():
    print("❌ songs.txt non trovato.")
    sys.exit(1)
if not FFMPEG_EXE.exists():
    print("❌ ffmpeg.exe non trovato nella cartella dello script.")
    sys.exit(1)

# Legge i titoli
with open(SONGS_FILE, "r", encoding="utf-8") as f:
    songs = [line.strip() for line in f if line.strip()]
if not songs:
    print("❌ Nessun titolo valido trovato in songs.txt")
    sys.exit(1)

# Crea cartelle solo se ci sono titoli
DOWNLOAD_DIR.mkdir(exist_ok=True)
SONG_DIR.mkdir(exist_ok=True)

# Opzioni yt-dlp
ydl_opts = {
    "format": "bestaudio/best",
    "outtmpl": str(DOWNLOAD_DIR / "%(title)s.%(ext)s"),
    "noplaylist": True,
    "quiet": True,
    "no_warnings": True,
    "ignoreerrors": True,
    "continuedl": True,
    "logger": QuietLogger(),
}

# Download
failed_downloads = []
with YoutubeDL(ydl_opts) as ydl:
    for title in songs:
        # Usa titolo completo senza tagli e solo il primo risultato
        search_url = f"ytsearch1:{title}"
        try:
            result = ydl.download([search_url])
            if result != 0:
                failed_downloads.append(title)
        except Exception:
            failed_downloads.append(title)

# Se non ci sono file .webm scaricati, elimina le cartelle create e termina
webm_files = list(DOWNLOAD_DIR.glob("*.webm"))
if not webm_files:
    if DOWNLOAD_DIR.exists():
        shutil.rmtree(DOWNLOAD_DIR)
    if SONG_DIR.exists() and not any(SONG_DIR.iterdir()):
        shutil.rmtree(SONG_DIR)
    print("❌ Nessun file scaricato. Operazione interrotta.")
    sys.exit(1)

# Conversione in MP3 e rimozione dei .webm
failed_conversion = []
for webm_file in webm_files:
    mp3_file = SONG_DIR / (webm_file.stem + ".mp3")
    try:
        subprocess.run([
            str(FFMPEG_EXE),
            "-hide_banner",
            "-loglevel", "error",
            "-i", str(webm_file),
            "-vn",
            "-ab", "192k",
            "-ar", "44100",
            "-y",
            str(mp3_file)
        ], check=True)
        webm_file.unlink()  # elimina il .webm
    except subprocess.CalledProcessError:
        failed_conversion.append(webm_file.name)

# Rimuove songs.txt
SONGS_FILE.unlink(missing_ok=True)

# Se la cartella downloads è vuota, la elimina
if DOWNLOAD_DIR.exists() and not any(DOWNLOAD_DIR.iterdir()):
    shutil.rmtree(DOWNLOAD_DIR)

# Se la cartella Song è vuota (nessuna conversione riuscita), la elimina
if SONG_DIR.exists() and not any(SONG_DIR.iterdir()):
    shutil.rmtree(SONG_DIR)

# Report finale
if failed_downloads:
    print("❌ Download falliti:", ", ".join(failed_downloads))
if failed_conversion:
    print("❌ Conversioni fallite:", ", ".join(failed_conversion))

print("\n✅ Operazione completata. MP3 salvati in:", SONG_DIR if SONG_DIR.exists() else "Nessuna conversione")
