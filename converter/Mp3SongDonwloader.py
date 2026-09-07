#!/usr/bin/env python3

import sys
import argparse
import subprocess
import urllib.request
import urllib.error
import json
import zipfile
import tempfile
import shutil
import re
from pathlib import Path


# ============================================================
# UTF-8
# ============================================================

try:
    sys.stdout.reconfigure(
        encoding="utf-8"
    )

    sys.stderr.reconfigure(
        encoding="utf-8"
    )

except Exception:
    pass


# ============================================================
# CONFIGURAZIONE
# ============================================================

SCRIPT_DIR = Path(__file__).parent.resolve()

TOOLS_DIR = SCRIPT_DIR / "tools"

YT_DLP_EXE = TOOLS_DIR / "yt-dlp.exe"
FFMPEG_EXE = TOOLS_DIR / "ffmpeg.exe"

SONG_DIR = SCRIPT_DIR.parent / "Song"

SONGS_FILE = SCRIPT_DIR / "songs.txt"

UPDATE_INFO_FILE = TOOLS_DIR / "update_info.json"


# ============================================================
# WINDOWS
# ============================================================

CREATE_NO_WINDOW = getattr(
    subprocess,
    "CREATE_NO_WINDOW",
    0
)


# ============================================================
# URL
# ============================================================

YT_DLP_API_URL = (
    "https://api.github.com/repos/yt-dlp/yt-dlp/releases/latest"
)

YT_DLP_DOWNLOAD_URL = (
    "https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp.exe"
)


FFMPEG_API_URL = (
    "https://api.github.com/repos/BtbN/FFmpeg-Builds/releases/latest"
)

FFMPEG_ZIP_NAME = (
    "ffmpeg-n9.0-latest-win64-gpl-9.0.zip"
)


# ============================================================
# HTTP
# ============================================================

def http_json(url):

    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mp3SongDownloader"
        }
    )

    with urllib.request.urlopen(
        request,
        timeout=30
    ) as response:

        data = response.read()

    return json.loads(
        data.decode("utf-8")
    )


def scarica_file(url, destinazione):

    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mp3SongDownloader"
        }
    )

    with urllib.request.urlopen(
        request,
        timeout=120
    ) as response:

        with open(
            destinazione,
            "wb"
        ) as file:

            shutil.copyfileobj(
                response,
                file
            )


# ============================================================
# VERSIONI
# ============================================================

def versione_yt_dlp(percorso):

    try:

        risultato = subprocess.run(
            [
                str(percorso),
                "--version"
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=20,
            creationflags=CREATE_NO_WINDOW
        )

        if risultato.returncode != 0:
            return None

        versione = risultato.stdout.strip()

        return versione if versione else None

    except Exception:
        return None


def versione_ffmpeg(percorso):

    try:

        risultato = subprocess.run(
            [
                str(percorso),
                "-version"
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=20,
            creationflags=CREATE_NO_WINDOW
        )

        if risultato.returncode != 0:
            return None

        prima_riga = (
            risultato.stdout or ""
        ).splitlines()

        if not prima_riga:
            return None

        match = re.search(
            r"ffmpeg version\s+([^\s]+)",
            prima_riga[0]
        )

        if match:
            return match.group(1)

        return prima_riga[0].strip()

    except Exception:
        return None


# ============================================================
# UPDATE INFO
# ============================================================

def leggi_update_info():

    try:

        if not UPDATE_INFO_FILE.exists():
            return {}

        with open(
            UPDATE_INFO_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            return json.load(file)

    except Exception:
        return {}


def salva_update_info(info):

    try:

        TOOLS_DIR.mkdir(
            parents=True,
            exist_ok=True
        )

        with open(
            UPDATE_INFO_FILE,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                info,
                file,
                indent=2,
                ensure_ascii=False
            )

    except Exception:
        pass


# ============================================================
# AGGIORNAMENTO YT-DLP
# ============================================================

def aggiorna_yt_dlp():

    TOOLS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    versione_locale = versione_yt_dlp(
        YT_DLP_EXE
    )

    try:

        release = http_json(
            YT_DLP_API_URL
        )

        versione_remota = release.get(
            "tag_name"
        )

        if not versione_remota:
            raise RuntimeError(
                "Versione yt-dlp remota non trovata."
            )

        versione_remota = (
            versione_remota.lstrip("v")
        )

        print(
            f"yt-dlp locale: "
            f"{versione_locale or 'non presente'}"
        )

        print(
            f"yt-dlp disponibile: "
            f"{versione_remota}"
        )

        if (
            versione_locale
            and versione_locale == versione_remota
        ):

            print(
                "✓ yt-dlp è già aggiornato."
            )

            return True

        print(
            "⬇ Aggiornamento yt-dlp..."
        )

        file_temporaneo = (
            TOOLS_DIR / "yt-dlp.new.exe"
        )

        try:

            if file_temporaneo.exists():
                file_temporaneo.unlink()

        except Exception:
            pass

        scarica_file(
            YT_DLP_DOWNLOAD_URL,
            file_temporaneo
        )

        nuova_versione = versione_yt_dlp(
            file_temporaneo
        )

        if not nuova_versione:

            raise RuntimeError(
                "Il nuovo yt-dlp non è valido."
            )

        print(
            f"✓ Nuova versione yt-dlp: "
            f"{nuova_versione}"
        )

        if YT_DLP_EXE.exists():

            try:
                YT_DLP_EXE.unlink()

            except Exception as errore:

                raise RuntimeError(
                    "Impossibile sostituire "
                    "il vecchio yt-dlp.exe: "
                    f"{errore}"
                )

        file_temporaneo.replace(
            YT_DLP_EXE
        )

        print(
            "✓ yt-dlp aggiornato."
        )

        return True

    except Exception as errore:

        print(
            f"⚠ Aggiornamento yt-dlp fallito: "
            f"{errore}"
        )

        if YT_DLP_EXE.exists():

            print(
                "→ Verrà utilizzata "
                "la versione locale."
            )

            return True

        print(
            "✗ yt-dlp non disponibile."
        )

        return False


# ============================================================
# ESTRAZIONE FFMPEG
# ============================================================

def estrai_ffmpeg(
    archivio,
    destinazione
):

    with zipfile.ZipFile(
        archivio,
        "r"
    ) as zip_file:

        nomi = zip_file.namelist()

        candidato = None

        for nome in nomi:

            if nome.lower().endswith(
                "/bin/ffmpeg.exe"
            ):

                candidato = nome
                break

        if candidato is None:

            for nome in nomi:

                if nome.lower().endswith(
                    "ffmpeg.exe"
                ):

                    candidato = nome
                    break

        if candidato is None:

            raise RuntimeError(
                "ffmpeg.exe non trovato "
                "nell'archivio."
            )

        with zip_file.open(
            candidato
        ) as origine:

            with open(
                destinazione,
                "wb"
            ) as destinazione_file:

                shutil.copyfileobj(
                    origine,
                    destinazione_file
                )


# ============================================================
# AGGIORNAMENTO FFMPEG
# ============================================================

def aggiorna_ffmpeg():

    TOOLS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    info = leggi_update_info()

    build_locale = info.get(
        "ffmpeg_build"
    )

    versione_locale = versione_ffmpeg(
        FFMPEG_EXE
    )

    try:

        release = http_json(
            FFMPEG_API_URL
        )

        build_remota = (
            release.get("tag_name")
            or release.get("name")
        )

        if not build_remota:

            raise RuntimeError(
                "Build FFmpeg remota non trovata."
            )

        print(
            f"FFmpeg locale: "
            f"{versione_locale or 'non presente'}"
        )

        print(
            f"Build FFmpeg disponibile: "
            f"{build_remota}"
        )

        if (
            FFMPEG_EXE.exists()
            and build_locale == build_remota
        ):

            print(
                "✓ FFmpeg è già aggiornato."
            )

            return True

        print(
            "⬇ Aggiornamento FFmpeg..."
        )

        archivio_temporaneo = (
            TOOLS_DIR / "ffmpeg.new.zip"
        )

        ffmpeg_temporaneo = (
            TOOLS_DIR / "ffmpeg.new.exe"
        )

        if archivio_temporaneo.exists():

            try:
                archivio_temporaneo.unlink()
            except Exception:
                pass

        if ffmpeg_temporaneo.exists():

            try:
                ffmpeg_temporaneo.unlink()
            except Exception:
                pass

        asset_url = None

        for asset in release.get(
            "assets",
            []
        ):

            nome = asset.get(
                "name",
                ""
            )

            if nome == FFMPEG_ZIP_NAME:

                asset_url = asset.get(
                    "browser_download_url"
                )

                break

        if not asset_url:

            for asset in release.get(
                "assets",
                []
            ):

                nome = asset.get(
                    "name",
                    ""
                )

                if (
                    nome.lower().endswith(".zip")
                    and "win64-gpl" in nome.lower()
                ):

                    asset_url = asset.get(
                        "browser_download_url"
                    )

                    break

        if not asset_url:

            raise RuntimeError(
                "Archivio FFmpeg Windows "
                "non trovato."
            )

        print(
            "⬇ Download FFmpeg..."
        )

        scarica_file(
            asset_url,
            archivio_temporaneo
        )

        print(
            "📦 Estrazione FFmpeg..."
        )

        estrai_ffmpeg(
            archivio_temporaneo,
            ffmpeg_temporaneo
        )

        versione_nuova = versione_ffmpeg(
            ffmpeg_temporaneo
        )

        if not versione_nuova:

            raise RuntimeError(
                "Il nuovo ffmpeg.exe "
                "non è valido."
            )

        if FFMPEG_EXE.exists():

            try:
                FFMPEG_EXE.unlink()

            except Exception as errore:

                raise RuntimeError(
                    "Impossibile sostituire "
                    "il vecchio ffmpeg.exe: "
                    f"{errore}"
                )

        ffmpeg_temporaneo.replace(
            FFMPEG_EXE
        )

        info["ffmpeg_build"] = build_remota

        info["ffmpeg_version"] = versione_nuova

        salva_update_info(
            info
        )

        try:
            archivio_temporaneo.unlink()
        except Exception:
            pass

        print(
            f"✓ FFmpeg aggiornato: "
            f"{versione_nuova}"
        )

        return True

    except Exception as errore:

        print(
            f"⚠ Aggiornamento FFmpeg fallito: "
            f"{errore}"
        )

        if FFMPEG_EXE.exists():

            print(
                "→ Verrà utilizzata "
                "la versione locale."
            )

            return True

        print(
            "✗ FFmpeg non disponibile."
        )

        return False


# ============================================================
# PREPARAZIONE STRUMENTI
# ============================================================

def prepara_strumenti():

    print(
        "=========================================="
    )

    print(
        "Preparazione strumenti"
    )

    print(
        "=========================================="
    )

    yt_ok = aggiorna_yt_dlp()

    print("")

    ffmpeg_ok = aggiorna_ffmpeg()

    print("")

    if not yt_ok or not ffmpeg_ok:

        print(
            "✗ TOOLS_ERROR"
        )

        return False

    if not YT_DLP_EXE.exists():

        print(
            "✗ yt-dlp.exe non trovato."
        )

        return False

    if not FFMPEG_EXE.exists():

        print(
            "✗ ffmpeg.exe non trovato."
        )

        return False

    print(
        "✓ yt-dlp e FFmpeg pronti."
    )

    print(
        "TOOLS_READY"
    )

    return True


# ============================================================
# DOWNLOAD / CONVERSIONE
# ============================================================

def scarica_canzone(
    canzone,
    download_dir,
    mostra_progress=False
):

    print(
        f"SEARCH|{canzone}",
        flush=True
    )

    output_template = (
        str(
            Path(download_dir)
            / "%(title)s.%(ext)s"
        )
    )

    comando = [
        str(YT_DLP_EXE),

        "--no-playlist",

        "--quiet",

        "--no-warnings",

        "--newline",

        "--progress",

        "--progress-template",
        "download:%(progress._percent_str)s",

        "-f",
        "bestaudio/best",

        "-o",
        output_template,

        f"ytsearch1:{canzone}"
    ]

    processo = subprocess.Popen(
        comando,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
        bufsize=1,
        creationflags=CREATE_NO_WINDOW
    )

    percentuale_attuale = 0.0

    if processo.stdout is not None:

        for linea in processo.stdout:

            linea = linea.strip()

            if not linea:
                continue

            # ------------------------------------------------
            # PROGRESSO
            # ------------------------------------------------

            match = re.search(
                r"(\d+(?:\.\d+)?)%",
                linea
            )

            if match:

                try:

                    percentuale_attuale = float(
                        match.group(1)
                    )

                    percentuale_attuale = max(
                        0,
                        min(
                            100,
                            percentuale_attuale
                        )
                    )

                    if mostra_progress:

                        print(
                            f"PROGRESS|"
                            f"{percentuale_attuale:.1f}",
                            flush=True
                        )

                except ValueError:
                    pass

    return_code = processo.wait()

    if return_code != 0:

        print(
            f"ERROR|yt-dlp ha restituito "
            f"codice {return_code}",
            flush=True
        )

        return False

    # --------------------------------------------------------
    # CERCA FILE SCARICATO
    # --------------------------------------------------------

    files = []

    for file in Path(download_dir).iterdir():

        if not file.is_file():
            continue

        if file.suffix.lower() in (
            ".part",
            ".ytdl"
        ):
            continue

        files.append(file)

    if not files:

        print(
            "ERROR|File scaricato non trovato.",
            flush=True
        )

        return False

    file_sorgente = max(
        files,
        key=lambda file: file.stat().st_mtime
    )

    # --------------------------------------------------------
    # NOME FILE
    # --------------------------------------------------------

    titolo = file_sorgente.stem

    titolo = re.sub(
        r'[<>:"/\\|?*]',
        "_",
        titolo
    )

    titolo = titolo.strip(
        " ."
    )

    if not titolo:
        titolo = "Unknown"

    file_mp3 = (
        SONG_DIR / f"{titolo}.mp3"
    )

    SONG_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    # --------------------------------------------------------
    # CONVERSIONE
    # --------------------------------------------------------

    print(
        f"CONVERTING|{canzone}",
        flush=True
    )

    comando_ffmpeg = [
        str(FFMPEG_EXE),

        "-i",
        str(file_sorgente),

        "-vn",

        "-ab",
        "192k",

        "-ar",
        "44100",

        "-y",

        str(file_mp3)
    ]

    processo_ffmpeg = subprocess.run(
        comando_ffmpeg,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
        creationflags=CREATE_NO_WINDOW
    )

    if processo_ffmpeg.returncode != 0:

        errore = (
            processo_ffmpeg.stderr
            or "Errore FFmpeg sconosciuto."
        )

        print(
            f"ERROR|{errore}",
            flush=True
        )

        return False

    # --------------------------------------------------------
    # ELIMINA SORGENTE
    # --------------------------------------------------------

    try:

        file_sorgente.unlink()

    except Exception:
        pass

    print(
        f"PROGRESS|100",
        flush=True
    )

    print(
        f"SUCCESS|{canzone}",
        flush=True
    )

    return True


# ============================================================
# MAIN
# ============================================================

def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "song",
        nargs="?",
        help="Canzone da scaricare"
    )

    parser.add_argument(
        "--download-dir",
        default=None,
        help="Directory temporanea"
    )

    parser.add_argument(
        "--progress",
        action="store_true",
        help="Mostra progresso"
    )

    parser.add_argument(
        "--prepare-tools",
        action="store_true",
        help="Aggiorna/prepara yt-dlp e FFmpeg"
    )

    parser.add_argument(
        "--skip-update",
        action="store_true",
        help="Non aggiornare gli strumenti"
    )

    args = parser.parse_args()

    # --------------------------------------------------------
    # PREPARAZIONE
    # --------------------------------------------------------

    if args.prepare_tools:

        successo = prepara_strumenti()

        sys.exit(
            0 if successo else 1
        )

    # --------------------------------------------------------
    # AGGIORNAMENTO
    # --------------------------------------------------------

    if not args.skip_update:

        if not prepara_strumenti():
            sys.exit(1)

    # --------------------------------------------------------
    # CONTROLLO STRUMENTI
    # --------------------------------------------------------

    if not YT_DLP_EXE.exists():

        print(
            "ERROR|yt-dlp.exe non trovato.",
            flush=True
        )

        sys.exit(1)

    if not FFMPEG_EXE.exists():

        print(
            "ERROR|ffmpeg.exe non trovato.",
            flush=True
        )

        sys.exit(1)

    # --------------------------------------------------------
    # CANZONE
    # --------------------------------------------------------

    canzone = args.song

    if not canzone:

        if not SONGS_FILE.exists():

            print(
                "ERROR|songs.txt non trovato.",
                flush=True
            )

            sys.exit(1)

        with open(
            SONGS_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            righe = [
                riga.strip()
                for riga in file
                if riga.strip()
            ]

        if not righe:

            print(
                "ERROR|songs.txt è vuoto.",
                flush=True
            )

            sys.exit(1)

        # Modalità singola se eseguito direttamente
        canzone = righe[0]

    # --------------------------------------------------------
    # DIRECTORY DOWNLOAD
    # --------------------------------------------------------

    if args.download_dir:

        download_dir = Path(
            args.download_dir
        )

    else:

        download_dir = Path(
            tempfile.mkdtemp(
                prefix="mp3_download_"
            )
        )

    download_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    # --------------------------------------------------------
    # DOWNLOAD
    # --------------------------------------------------------

    successo = scarica_canzone(
        canzone,
        download_dir,
        mostra_progress=args.progress
    )

    sys.exit(
        0 if successo else 1
    )


# ============================================================
# AVVIO
# ============================================================

if __name__ == "__main__":
    main()