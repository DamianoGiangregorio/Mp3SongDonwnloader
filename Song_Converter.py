#!/usr/bin/env python3
"""
GUI per lanciare il convertitore MP3.
Lo script convertitore si trova nella cartella 'converter/'.
Il file songs.txt sarà creato automaticamente nella cartella del convertitore quando si clicca "Converti in MP3".
"""

import tkinter as tk
from tkinter import messagebox
from pathlib import Path
import subprocess
import sys

# Percorsi
SCRIPT_DIR = Path(__file__).parent.resolve()
CONVERTER_DIR = SCRIPT_DIR / "converter"
SONGS_FILE = CONVERTER_DIR / "songs.txt"
CONVERTER_SCRIPT = CONVERTER_DIR / "Mp3SongDonwloader.py"

# Controllo esistenza convertitore
if not CONVERTER_SCRIPT.exists():
    messagebox.showerror(
        "Errore",
        f"Script convertitore non trovato!\nControlla che {CONVERTER_SCRIPT} esista."
    )
    sys.exit(1)

def converti():
    titoli = text_area.get("1.0", tk.END).strip()
    if not titoli:
        messagebox.showwarning("Attenzione", "Inserisci almeno un titolo!")
        return

    # Crea songs.txt nella cartella del convertitore
    with open(SONGS_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(line.strip() for line in titoli.splitlines() if line.strip()))

    try:
        # Lancia lo script convertitore
        subprocess.run([sys.executable, str(CONVERTER_SCRIPT)], check=True)
        messagebox.showinfo("Fatto", "Conversione completata!")
    except subprocess.CalledProcessError:
        messagebox.showerror("Errore", "Si è verificato un errore durante la conversione.")
    finally:
        # Rimuove songs.txt dopo la conversione
        if SONGS_FILE.exists():
            SONGS_FILE.unlink()

# GUI
root = tk.Tk()
root.title("Mp3SongDownloader GUI")
root.geometry("500x400")

label = tk.Label(root, text="Inserisci i titoli delle canzoni (uno per riga):")
label.pack(pady=10)

text_area = tk.Text(root, height=15, width=60)
text_area.pack(padx=10)

# Solo pulsante Converti
btn_convert = tk.Button(root, text="Converti in MP3", command=converti, width=30)
btn_convert.pack(pady=20)

root.mainloop()
