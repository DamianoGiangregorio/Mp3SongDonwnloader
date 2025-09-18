🎵 Mp3SongDownloader

Questo progetto permette di scaricare audio da YouTube a partire da titoli di canzoni e convertirlo automaticamente in MP3 usando ffmpeg incluso nella cartella.
Tutte le librerie Python necessarie sono incluse nella cartella lib/, quindi non serve fare pip install.

📂 Struttura della repository
Mp3SongDownloader/
│
├─ song_converter.py        # Script principale
├─ ffmpeg.exe               # ffmpeg per Windows
├─ lib/                     # Librerie Python (yt-dlp)
├─ Song/                    # Cartella destinazione MP3
├─ downloads/               # Cartella temporanea (creata ed eliminata automaticamente)
├─ songs.txt                # File con titoli delle canzoni (uno per riga)
└─ README.md

⚡ Come usare

Apri songs.txt e scrivi un titolo per riga.
Esempio:

Despacito
Someone You Loved
Believer


Esegui lo script song_converter.py dal tuo IDE Python (VS Code, PyCharm, ecc.).

Lo script farà automaticamente:

Scaricare le canzoni in downloads/ (cartella temporanea).

Convertire i file .webm in MP3 nella cartella Song/.

Eliminare i .webm, downloads/ vuota e songs.txt.

Al termine, i file MP3 saranno salvati in Song/.

❌ Messaggi di errore

Se il download o la conversione falliscono, lo script mostra a console i titoli che non sono stati processati.

Se nessun file viene scaricato o convertito, le cartelle vuote vengono eliminate automaticamente.

💻 Requisiti

Python 3.10+

Sistema Windows (per il ffmpeg incluso)

Nessuna installazione di librerie richiesta: tutto è incluso in lib/.

⚙️ Note

Se vuoi aggiungere nuove canzoni, basta aggiungerle a songs.txt e rieseguire lo script.

Lo script è progettato per uso personale e con contenuti liberi. Non usare per scaricare contenuti protetti da copyright senza autorizzazione.