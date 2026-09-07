#!/usr/bin/env python3

import tkinter as tk
from tkinter import messagebox, ttk
from pathlib import Path
import subprocess
import sys
import threading
import queue
import tempfile


# ============================================================
# CONFIGURAZIONE
# ============================================================

SCRIPT_DIR = Path(__file__).parent.resolve()
CONVERTER_DIR = SCRIPT_DIR / "converter"
CONVERTER_SCRIPT = CONVERTER_DIR / "Mp3SongDonwloader.py"

MAX_THREADS = 12

# Windows: impedisce l'apertura delle finestre console
CREATE_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


# ============================================================
# CONTROLLO FILE
# ============================================================

if not CONVERTER_SCRIPT.exists():
    root_error = tk.Tk()
    root_error.withdraw()

    messagebox.showerror(
        "Errore",
        "Script convertitore non trovato!\n\n"
        f"{CONVERTER_SCRIPT}"
    )

    root_error.destroy()
    sys.exit(1)


# ============================================================
# VARIABILI GLOBALI
# ============================================================

conversione_in_corso = False
strumenti_pronti = False

stop_event = threading.Event()

risultato_queue = queue.Queue()
processi_attivi = {}
processi_lock = threading.Lock()

progressi_canzoni = {}
nomi_canzoni = {}

totale_canzoni = 0
completate = 0
riuscite = 0
fallite = 0


# ============================================================
# COLORI
# ============================================================

BG = "#0f172a"
BG_LIGHT = "#111c32"
CARD = "#17233a"
CARD_LIGHT = "#1d2b46"

TEXT = "#f8fafc"
TEXT_SECONDARY = "#94a3b8"

ACCENT = "#38bdf8"
ACCENT_HOVER = "#0ea5e9"

SUCCESS = "#22c55e"
SUCCESS_DARK = "#166534"

DANGER = "#ef4444"
DANGER_HOVER = "#dc2626"

BORDER = "#263650"

INPUT_BG = "#0b1324"


# ============================================================
# FUNZIONI UTILITY
# ============================================================

def aggiungi_log(testo):
    def inserisci():
        log_text.config(state="normal")
        log_text.insert(tk.END, testo + "\n")
        log_text.see(tk.END)
        log_text.config(state="disabled")

    root.after(0, inserisci)


def aggiorna_progresso():
    if totale_canzoni <= 0:
        return

    somma_progressi = sum(progressi_canzoni.values())
    percentuale = somma_progressi / totale_canzoni

    percentuale = max(0, min(100, percentuale))

    progress_var.set(percentuale)

    label_percentuale.config(
        text=f"{percentuale:.1f}%"
    )

    label_progresso.config(
        text=f"{completate} / {totale_canzoni} completate"
    )


def imposta_stato(testo, colore=TEXT_SECONDARY):
    label_stato.config(
        text=texto_safe(testo),
        foreground=colore
    )


def texto_safe(testo):
    return str(testo)


# ============================================================
# PREPARAZIONE STRUMENTI
# ============================================================

def prepara_strumenti():

    def lavoro():

        try:

            root.after(
                0,
                lambda: label_stato.config(
                    text="● Controllo aggiornamenti...",
                    foreground=ACCENT
                )
            )

            root.after(
                0,
                lambda: btn_convert.config(state="disabled")
            )

            aggiungi_log("Controllo yt-dlp e FFmpeg...")
            aggiungi_log("")

            env = None

            processo = subprocess.run(
                [
                    sys.executable,
                    str(CONVERTER_SCRIPT),
                    "--prepare-tools"
                ],
                cwd=str(CONVERTER_DIR),
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                creationflags=CREATE_NO_WINDOW,
                env=env
            )

            output = processo.stdout or ""

            for linea in output.splitlines():

                linea = linea.strip()

                if linea:
                    aggiungi_log(linea)

            if processo.returncode != 0:
                raise RuntimeError(
                    "Impossibile preparare yt-dlp/FFmpeg."
                )

            def strumenti_ok():

                global strumenti_pronti

                strumenti_pronti = True

                label_stato.config(
                    text="● Pronto",
                    foreground=SUCCESS
                )

                btn_convert.config(
                    state="normal"
                )

            root.after(0, strumenti_ok)

        except Exception as errore:

            def strumenti_errore():

                global strumenti_pronti

                strumenti_pronti = False

                label_stato.config(
                    text="● Strumenti non disponibili",
                    foreground=DANGER
                )

                btn_convert.config(
                    state="disabled"
                )

                messagebox.showerror(
                    "Errore strumenti",
                    "Non è stato possibile preparare "
                    "yt-dlp e FFmpeg.\n\n"
                    f"{errore}\n\n"
                    "Controlla la connessione Internet e riprova."
                )

            aggiungi_log(
                f"✗ Errore aggiornamento strumenti: {errore}"
            )

            root.after(0, strumenti_errore)

    threading.Thread(
        target=lavoro,
        daemon=True,
        name="ToolUpdater"
    ).start()


# ============================================================
# WORKER DOWNLOAD
# ============================================================

def worker(song_queue, worker_id):

    global completate
    global riuscite
    global fallite

    while not stop_event.is_set():

        try:
            indice, canzone = song_queue.get_nowait()

        except queue.Empty:
            break

        temp_dir = tempfile.TemporaryDirectory(
            prefix="mp3_download_"
        )

        try:

            percorso_temp = temp_dir.name

            progressi_canzoni[indice] = 0.0

            risultato_queue.put(
                ("status", indice, canzone)
            )

            comando = [
                sys.executable,
                "-u",
                str(CONVERTER_SCRIPT),
                canzone,
                "--download-dir",
                percorso_temp,
                "--progress",
                "--skip-update"
            ]

            processo = subprocess.Popen(
                comando,
                cwd=str(CONVERTER_DIR),
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                bufsize=1,
                creationflags=CREATE_NO_WINDOW
            )

            with processi_lock:
                processi_attivi[worker_id] = processo

            output_errori = []

            if processo.stdout is not None:

                for linea in processo.stdout:

                    linea = linea.strip()

                    if not linea:
                        continue

                    if linea.startswith("PROGRESS|"):

                        try:

                            percentuale = float(
                                linea.split("|", 1)[1]
                            )

                            percentuale = max(
                                0,
                                min(100, percentuale)
                            )

                            progressi_canzoni[indice] = percentuale

                        except (ValueError, IndexError):
                            pass

                        continue

                    if linea.startswith("CONVERTING|"):

                        progressi_canzoni[indice] = 99.0

                        risultato_queue.put(
                            (
                                "converting",
                                indice,
                                canzone
                            )
                        )

                        continue

                    if linea.startswith("SEARCH|"):
                        continue

                    if linea.startswith("SUCCESS|"):
                        continue

                    if linea.startswith("ERROR|"):

                        output_errori.append(linea)

                        continue

                    output_errori.append(linea)

            return_code = processo.wait()

            with processi_lock:
                processi_attivi.pop(worker_id, None)

            if return_code == 0:

                progressi_canzoni[indice] = 100.0

                riuscite += 1

                risultato_queue.put(
                    (
                        "success",
                        indice,
                        canzone
                    )
                )

            else:

                progressi_canzoni[indice] = 100.0

                fallite += 1

                errore = "\n".join(
                    output_errori
                )

                risultato_queue.put(
                    (
                        "error",
                        indice,
                        canzone,
                        errore
                    )
                )

        except Exception as errore:

            progressi_canzoni[indice] = 100.0

            fallite += 1

            risultato_queue.put(
                (
                    "error",
                    indice,
                    canzone,
                    str(errore)
                )
            )

        finally:

            with processi_lock:
                processi_attivi.pop(worker_id, None)

            try:
                temp_dir.cleanup()
            except Exception:
                pass

            completate += 1

            song_queue.task_done()


# ============================================================
# CONTROLLO RISULTATI
# ============================================================

def controlla_risultati(threads, song_queue):

    while True:

        try:
            risultato = risultato_queue.get_nowait()

        except queue.Empty:
            break

        tipo = risultato[0]

        if tipo == "status":

            canzone = risultato[2]

            aggiungi_log(
                f"⬇  Download: {canzone}"
            )

        elif tipo == "converting":

            canzone = risultato[2]

            aggiungi_log(
                f"⚙  Conversione: {canzone}"
            )

        elif tipo == "success":

            indice = risultato[1]
            canzone = risultato[2]

            progressi_canzoni[indice] = 100.0

            aggiungi_log(
                f"✓  Completato: {canzone}"
            )

        elif tipo == "error":

            indice = risultato[1]
            canzone = risultato[2]

            errore = (
                risultato[3]
                if len(risultato) > 3
                else ""
            )

            progressi_canzoni[indice] = 100.0

            aggiungi_log(
                f"✗  ERRORE: {canzone}"
            )

            if errore:
                print(
                    f"\nErrore: {canzone}"
                )
                print(errore)

    aggiorna_progresso()

    thread_attivo = any(
        thread.is_alive()
        for thread in threads
    )

    if thread_attivo:

        root.after(
            100,
            lambda: controlla_risultati(
                threads,
                song_queue
            )
        )

        return

    if completate >= totale_canzoni:
        conversione_finita()


# ============================================================
# FINE CONVERSIONE
# ============================================================

def conversione_finita():

    global conversione_in_corso

    conversione_in_corso = False

    btn_convert.config(
        state="normal"
    )

    btn_stop.config(
        state="disabled"
    )

    progress_var.set(100)

    label_percentuale.config(
        text="100%"
    )

    label_progresso.config(
        text=f"{totale_canzoni} / {totale_canzoni} completate"
    )

    if fallite == 0:

        label_stato.config(
            text="● Tutti i download completati!",
            foreground=SUCCESS
        )

        aggiungi_log("")
        aggiungi_log("==========================================")
        aggiungi_log("✓ CONVERSIONE COMPLETATA")
        aggiungi_log(f"✓ Riuscite: {riuscite}")
        aggiungi_log("==========================================")

        messagebox.showinfo(
            "Completato",
            "Operazione completata!\n\n"
            f"Riuscite: {riuscite}\n"
            f"Totale: {totale_canzoni}"
        )

        return

    label_stato.config(
        text=f"● Terminato — {fallite} errore/i",
        foreground=DANGER
    )

    aggiungi_log("")
    aggiungi_log("==========================================")
    aggiungi_log("CONVERSIONE TERMINATA")
    aggiungi_log(f"✓ Riuscite: {riuscite}")
    aggiungi_log(f"✗ Fallite: {fallite}")
    aggiungi_log(f"Totale: {totale_canzoni}")
    aggiungi_log("==========================================")

    messagebox.showwarning(
        "Terminato con errori",
        "Operazione terminata.\n\n"
        f"Riuscite: {riuscite}\n"
        f"Fallite: {fallite}\n"
        f"Totale: {totale_canzoni}"
    )


# ============================================================
# AVVIO CONVERSIONE
# ============================================================

def converti():

    global conversione_in_corso
    global totale_canzoni
    global completate
    global riuscite
    global fallite

    if conversione_in_corso:
        return

    if not strumenti_pronti:

        messagebox.showwarning(
            "Attendere",
            "yt-dlp e FFmpeg non sono ancora pronti."
        )

        return

    testo = text_area.get(
        "1.0",
        tk.END
    ).strip()

    if not testo:

        messagebox.showwarning(
            "Attenzione",
            "Inserisci almeno una canzone!"
        )

        return

    canzoni = [
        linea.strip()
        for linea in testo.splitlines()
        if linea.strip()
    ]

    if not canzoni:

        messagebox.showwarning(
            "Attenzione",
            "Nessuna canzone valida."
        )

        return

    totale_canzoni = len(canzoni)

    completate = 0
    riuscite = 0
    fallite = 0

    stop_event.clear()

    progressi_canzoni.clear()
    nomi_canzoni.clear()

    while True:

        try:
            risultato_queue.get_nowait()

        except queue.Empty:
            break

    progress_var.set(0)

    label_percentuale.config(
        text="0%"
    )

    label_progresso.config(
        text=f"0 / {totale_canzoni} completate"
    )

    numero_thread = min(
        MAX_THREADS,
        totale_canzoni
    )

    label_stato.config(
        text=f"● Download in corso — {numero_thread} simultanei",
        foreground=ACCENT
    )

    log_text.config(
        state="normal"
    )

    log_text.delete(
        "1.0",
        tk.END
    )

    log_text.config(
        state="disabled"
    )

    aggiungi_log(
        f"Avvio di {totale_canzoni} canzoni..."
    )

    aggiungi_log(
        f"Download simultanei: {numero_thread}"
    )

    aggiungi_log("")

    conversione_in_corso = True

    btn_convert.config(
        state="disabled"
    )

    btn_stop.config(
        state="normal"
    )

    text_area.config(
        state="disabled"
    )

    song_queue = queue.Queue()

    for indice, canzone in enumerate(canzoni):

        song_queue.put(
            (
                indice,
                canzone
            )
        )

    threads = []

    for worker_id in range(numero_thread):

        thread = threading.Thread(
            target=worker,
            args=(
                song_queue,
                worker_id
            ),
            daemon=True,
            name=f"Downloader-{worker_id + 1}"
        )

        thread.start()

        threads.append(thread)

    root.after(
        100,
        lambda: controlla_risultati(
            threads,
            song_queue
        )
    )


# ============================================================
# STOP
# ============================================================

def ferma_conversione():

    if not conversione_in_corso:
        return

    risposta = messagebox.askyesno(
        "Interrompere?",
        "Ci sono download in corso.\n\n"
        "Vuoi interrompere tutti i download?"
    )

    if not risposta:
        return

    stop_event.set()

    label_stato.config(
        text="● Interruzione in corso...",
        foreground=DANGER
    )

    btn_stop.config(
        state="disabled"
    )

    aggiungi_log(
        "⚠ Interruzione richiesta..."
    )

    with processi_lock:

        processi = list(
            processi_attivi.values()
        )

    for processo in processi:

        try:
            processo.terminate()

        except Exception:
            pass


# ============================================================
# CHIUSURA
# ============================================================

def chiudi_finestra():

    if conversione_in_corso:

        risposta = messagebox.askyesno(
            "Download in corso",
            "Ci sono download in corso.\n\n"
            "Vuoi interromperli e chiudere?"
        )

        if not risposta:
            return

        stop_event.set()

        with processi_lock:

            processi = list(
                processi_attivi.values()
            )

        for processo in processi:

            try:
                processo.terminate()

            except Exception:
                pass

    root.destroy()


# ============================================================
# GUI
# ============================================================

root = tk.Tk()

root.title(
    "Mp3SongDownloader"
)

root.geometry(
    "850x760"
)

root.minsize(
    700,
    620
)

root.configure(
    bg=BG
)

root.protocol(
    "WM_DELETE_WINDOW",
    chiudi_finestra
)


# ============================================================
# STILE
# ============================================================

style = ttk.Style()

try:
    style.theme_use("clam")
except tk.TclError:
    pass


style.configure(
    "Modern.Horizontal.TProgressbar",
    troughcolor=INPUT_BG,
    background=ACCENT,
    bordercolor=INPUT_BG,
    lightcolor=ACCENT,
    darkcolor=ACCENT,
    thickness=12
)


style.configure(
    "Modern.TButton",
    font=("Segoe UI", 10, "bold"),
    padding=(18, 10),
    borderwidth=0
)


style.map(
    "Modern.TButton",
    background=[
        ("active", ACCENT_HOVER),
        ("!disabled", ACCENT)
    ],
    foreground=[
        ("!disabled", "#ffffff")
    ]
)


# ============================================================
# HEADER
# ============================================================

header = tk.Frame(
    root,
    bg=BG
)

header.pack(
    fill="x",
    padx=28,
    pady=(24, 14)
)


title_frame = tk.Frame(
    header,
    bg=BG
)

title_frame.pack(
    side="left"
)


label_titolo = tk.Label(
    title_frame,
    text="Mp3SongDownloader",
    bg=BG,
    fg=TEXT,
    font=("Segoe UI", 25, "bold")
)

label_titolo.pack(
    anchor="w"
)


label_descrizione = tk.Label(
    title_frame,
    text="Scarica e converti automaticamente la tua musica in MP3",
    bg=BG,
    fg=TEXT_SECONDARY,
    font=("Segoe UI", 10)
)

label_descrizione.pack(
    anchor="w",
    pady=(3, 0)
)


# ============================================================
# CARD STATO
# ============================================================

status_card = tk.Frame(
    header,
    bg=CARD,
    highlightbackground=BORDER,
    highlightthickness=1
)

status_card.pack(
    side="right",
    padx=(15, 0),
    ipadx=14,
    ipady=7
)


label_stato = tk.Label(
    status_card,
    text="● Avvio...",
    bg=CARD,
    fg=ACCENT,
    font=("Segoe UI", 10, "bold")
)

label_stato.pack()


# ============================================================
# CARD INPUT
# ============================================================

input_card = tk.Frame(
    root,
    bg=CARD,
    highlightbackground=BORDER,
    highlightthickness=1
)

input_card.pack(
    fill="both",
    expand=True,
    padx=28,
    pady=8
)


input_header = tk.Frame(
    input_card,
    bg=CARD
)

input_header.pack(
    fill="x",
    padx=18,
    pady=(16, 8)
)


label_input_title = tk.Label(
    input_header,
    text="Canzoni da scaricare",
    bg=CARD,
    fg=TEXT,
    font=("Segoe UI", 12, "bold")
)

label_input_title.pack(
    side="left"
)


label_input_hint = tk.Label(
    input_header,
    text="Una canzone per riga",
    bg=CARD,
    fg=TEXT_SECONDARY,
    font=("Segoe UI", 9)
)

label_input_hint.pack(
    side="right"
)


text_frame = tk.Frame(
    input_card,
    bg=CARD
)

text_frame.pack(
    fill="both",
    expand=True,
    padx=18,
    pady=(0, 18)
)


text_area = tk.Text(
    text_frame,
    wrap="none",
    font=("Consolas", 10),
    bg=INPUT_BG,
    fg=TEXT,
    insertbackground=TEXT,
    selectbackground=ACCENT,
    selectforeground="#ffffff",
    relief="flat",
    borderwidth=0,
    padx=12,
    pady=12
)

text_area.pack(
    side="left",
    fill="both",
    expand=True
)


scrollbar = tk.Scrollbar(
    text_frame,
    orient="vertical",
    command=text_area.yview,
    bg=CARD_LIGHT,
    troughcolor=INPUT_BG,
    activebackground=ACCENT,
    relief="flat"
)

scrollbar.pack(
    side="right",
    fill="y"
)


text_area.config(
    yscrollcommand=scrollbar.set
)


# ============================================================
# CARD PROGRESSO
# ============================================================

progress_card = tk.Frame(
    root,
    bg=CARD,
    highlightbackground=BORDER,
    highlightthickness=1
)

progress_card.pack(
    fill="x",
    padx=28,
    pady=8
)


progress_top = tk.Frame(
    progress_card,
    bg=CARD
)

progress_top.pack(
    fill="x",
    padx=18,
    pady=(14, 7)
)


label_progresso = tk.Label(
    progress_top,
    text="0 / 0 completate",
    bg=CARD,
    fg=TEXT,
    font=("Segoe UI", 10, "bold")
)

label_progresso.pack(
    side="left"
)


label_percentuale = tk.Label(
    progress_top,
    text="0%",
    bg=CARD,
    fg=ACCENT,
    font=("Segoe UI", 10, "bold")
)

label_percentuale.pack(
    side="right"
)


progress_var = tk.DoubleVar(
    value=0
)


progress_bar = ttk.Progressbar(
    progress_card,
    variable=progress_var,
    maximum=100,
    mode="determinate",
    style="Modern.Horizontal.TProgressbar"
)

progress_bar.pack(
    fill="x",
    padx=18,
    pady=(0, 15)
)


# ============================================================
# INFORMAZIONI
# ============================================================

info_label = tk.Label(
    root,
    text=f"⚡ {MAX_THREADS} download simultanei   •   MP3 192 kbps   •   yt-dlp + FFmpeg aggiornati automaticamente",
    bg=BG,
    fg=TEXT_SECONDARY,
    font=("Segoe UI", 9)
)

info_label.pack(
    pady=(5, 4)
)


# ============================================================
# PULSANTI
# ============================================================

button_frame = tk.Frame(
    root,
    bg=BG
)

button_frame.pack(
    pady=10
)


btn_convert = ttk.Button(
    button_frame,
    text="▶  Converti in MP3",
    command=converti,
    width=24,
    style="Modern.TButton",
    state="disabled"
)

btn_convert.pack(
    side="left",
    padx=6
)


btn_stop = tk.Button(
    button_frame,
    text="■  Ferma",
    command=ferma_conversione,
    width=13,
    height=2,
    font=("Segoe UI", 10, "bold"),
    bg=DANGER,
    fg="#ffffff",
    activebackground=DANGER_HOVER,
    activeforeground="#ffffff",
    relief="flat",
    borderwidth=0,
    state="disabled",
    cursor="hand2"
)

btn_stop.pack(
    side="left",
    padx=6
)


# ============================================================
# CARD LOG
# ============================================================

log_card = tk.Frame(
    root,
    bg=CARD,
    highlightbackground=BORDER,
    highlightthickness=1
)

log_card.pack(
    fill="both",
    expand=False,
    padx=28,
    pady=(4, 24)
)


log_header = tk.Frame(
    log_card,
    bg=CARD
)

log_header.pack(
    fill="x",
    padx=18,
    pady=(10, 5)
)


label_log = tk.Label(
    log_header,
    text="Attività",
    bg=CARD,
    fg=TEXT,
    font=("Segoe UI", 10, "bold")
)

label_log.pack(
    side="left"
)


log_frame = tk.Frame(
    log_card,
    bg=CARD
)

log_frame.pack(
    fill="both",
    expand=True,
    padx=18,
    pady=(0, 12)
)


log_text = tk.Text(
    log_frame,
    height=8,
    state="disabled",
    font=("Consolas", 9),
    wrap="word",
    bg=INPUT_BG,
    fg=TEXT_SECONDARY,
    insertbackground=TEXT,
    relief="flat",
    borderwidth=0,
    padx=10,
    pady=8
)

log_text.pack(
    side="left",
    fill="both",
    expand=True
)


log_scrollbar = tk.Scrollbar(
    log_frame,
    orient="vertical",
    command=log_text.yview,
    bg=CARD_LIGHT,
    troughcolor=INPUT_BG,
    activebackground=ACCENT,
    relief="flat"
)

log_scrollbar.pack(
    side="right",
    fill="y"
)


log_text.config(
    yscrollcommand=log_scrollbar.set
)


# ============================================================
# AVVIO
# ============================================================

prepara_strumenti()

root.mainloop()