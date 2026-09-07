# 🎵 Mp3SongDownloader

> A fast and modern desktop application for downloading YouTube audio and converting it automatically to MP3.

**Mp3SongDownloader** is a lightweight Windows desktop application built with **Python and Tkinter** that allows you to download songs from YouTube and automatically convert them into MP3 files.

The application is designed to handle **multiple downloads simultaneously**, while keeping the interface responsive and automatically keeping its external tools up to date.

---

## ✨ Features

- 🎵 Download audio from YouTube
- 🔎 Automatic YouTube search from the song name
- 🎧 Automatic conversion to MP3
- ⚡ **12 simultaneous downloads**
- 📊 Real-time overall progress bar
- 📝 Live activity log
- 🛑 Stop all active downloads with one click
- 🔄 Automatic **yt-dlp updates**
- 🔄 Automatic **FFmpeg updates**
- 🖥️ Modern dark graphical interface
- 🚫 No console windows during downloads
- 📁 Automatic organization of downloaded MP3 files
- 🧹 Automatic removal of temporary downloaded files
- 🪶 No external GUI framework required

---

## 🖼️ Interface

The application provides a modern dark interface designed to make large download batches easy to monitor.

### Main interface

![Mp3SongDownloader Interface](screenshots/interface.png)

> Add your own screenshot to `screenshots/interface.png` to display it here.

---

## 🚀 How It Works

The application uses three main components:

```text
┌──────────────────────┐
│     Mp3SongDownloader│
│        GUI.py        │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ Mp3SongDonwloader.py │
└──────────┬───────────┘
           │
     ┌─────┴─────┐
     ▼           ▼
 ┌────────┐  ┌────────┐
 │yt-dlp  │  │ FFmpeg │
 └────┬───┘  └────┬───┘
      │           │
      ▼           ▼
   YouTube      MP3
```

### 1. Search

For every line entered by the user, yt-dlp searches YouTube and selects the first matching result.

### 2. Download

The best available audio stream is downloaded to a temporary directory.

### 3. Conversion

FFmpeg converts the downloaded audio to:

```text
MP3
192 kbps
44.1 kHz
```

### 4. Storage

The final MP3 files are saved automatically inside:

```text
Song/
```

---

## 📦 Requirements

### Operating System

Currently the application is designed primarily for:

- Windows 10
- Windows 11

### Python

Python **3.10+** is recommended.

You can verify your Python installation with:

```bash
python --version
```

### Internet connection

An active Internet connection is required to:

- search YouTube
- download songs
- check for yt-dlp updates
- check for FFmpeg updates

---

## 🛠️ Installation

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/Mp3SongDownloader.git
```

Enter the project directory:

```bash
cd Mp3SongDownloader
```

### 2. Install Python dependencies

The application uses Python's standard library for the GUI and tool management.

The only external Python dependency required by the downloader is:

```bash
pip install yt-dlp
```

> If your version of the project uses the bundled `yt-dlp.exe`, this package is not required for normal operation.

### 3. Start the application

Run:

```bash
python GUI.py
```

---

## 📂 Project Structure

```text
Mp3SongDownloader/
│
├── GUI.py
│
├── converter/
│   │
│   ├── Mp3SongDonwloader.py
│   ├── songs.txt
│   │
│   └── tools/
│       ├── yt-dlp.exe
│       ├── ffmpeg.exe
│       └── update_info.json
│
├── Song/
│
├── screenshots/
│   └── interface.png
│
├── .gitignore
│
└── README.md
```

---

## 🎶 Usage

Launch the application:

```bash
python GUI.py
```

Enter one song per line.

For example:

```text
Bohemian Rhapsody - Queen
Billie Jean - Michael Jackson
Smells Like Teen Spirit - Nirvana
Hotel California - Eagles
```

Then press:

**▶ Converti in MP3**

The application will automatically:

1. Search for each song.
2. Download the best available audio.
3. Convert it to MP3.
4. Save the resulting file in `Song/`.
5. Update the progress bar.
6. Report the result in the activity log.

---

## ⚡ Concurrent Downloads

The application supports multiple downloads at the same time.

The default configuration is:

```python
MAX_THREADS = 12
```

This means that up to **12 songs can be processed simultaneously**.

If fewer songs are entered, the application automatically reduces the number of workers.

For example:

```text
5 songs  → 5 simultaneous downloads
12 songs → 12 simultaneous downloads
50 songs → 12 simultaneous downloads
```

You can change this value in `GUI.py`:

```python
MAX_THREADS = 12
```

### ⚠️ Recommended values

Increasing the number of simultaneous downloads can increase:

- CPU usage
- RAM usage
- network usage
- disk activity

It may also increase the likelihood of temporary network errors.

For most systems, **8–12 simultaneous downloads** is a good balance.

---

## 🔄 Automatic Updates

One of the main features of Mp3SongDownloader is automatic management of its external tools.

### yt-dlp

At startup, the application checks the latest available yt-dlp release.

If a newer version is available:

```text
Current version
      ↓
Check GitHub
      ↓
New version?
   ↙       ↘
 NO        YES
 ↓          ↓
Continue   Download
             ↓
          Validate
             ↓
           Replace
```

The application validates the downloaded executable before using it.

### FFmpeg

FFmpeg is handled in a similar way.

The application checks the latest Windows build and downloads a new build when necessary.

If an update fails but a valid local version already exists, the application attempts to continue using the existing version.

---

## 🖥️ No Console Windows

The application launches yt-dlp and FFmpeg as background processes.

On Windows, subprocesses are started using:

```python
CREATE_NO_WINDOW
```

This prevents a separate command prompt window from appearing for every song.

This is particularly important when downloading many songs simultaneously.

---

## 📊 Progress Tracking

The downloader communicates with the graphical interface using structured messages.

Examples:

```text
SEARCH|Song name
```

```text
PROGRESS|54.2
```

```text
CONVERTING|Song name
```

```text
SUCCESS|Song name
```

```text
ERROR|Error description
```

This allows the GUI to display the progress without blocking the main application thread.

---

## 🧵 Multithreading Architecture

The GUI remains responsive because downloads are not performed directly on Tkinter's main thread.

The application uses:

```text
Tkinter Main Thread
        │
        ├── Worker 1 → Download
        ├── Worker 2 → Download
        ├── Worker 3 → Download
        ├── ...
        └── Worker 12 → Download
```

Each worker launches its own downloader process.

A queue is used to distribute songs among the available workers.

This allows the application to process large lists efficiently without freezing the interface.

---

## 📁 Output

All completed MP3 files are stored in:

```text
Song/
```

Example:

```text
Song/
├── Bohemian Rhapsody.mp3
├── Billie Jean.mp3
├── Hotel California.mp3
└── Smells Like Teen Spirit.mp3
```

Temporary download files are automatically removed after conversion.

---

## ⚙️ Configuration

The main configuration options are located in `GUI.py`.

### Number of simultaneous downloads

```python
MAX_THREADS = 12
```

### MP3 bitrate

The current configuration uses:

```text
192 kbps
```

### Sample rate

The current configuration uses:

```text
44100 Hz
```

These settings are defined in the FFmpeg command inside:

```text
converter/Mp3SongDonwloader.py
```

---

## 🧹 Temporary Files

Downloads are initially stored in a temporary directory:

```text
mp3_download_XXXXXX/
```

After conversion:

1. The MP3 is moved/saved to `Song/`.
2. The original downloaded audio is deleted.
3. The temporary directory is removed.

This prevents unnecessary accumulation of temporary files.

---

## 🛑 Stopping Downloads

Press:

**■ Ferma**

The application asks for confirmation and then terminates active downloader processes.

This is useful when:

- the wrong list was entered
- too many songs were selected
- the download needs to be interrupted
- the user wants to close the application

---

## 🐛 Troubleshooting

### yt-dlp cannot be downloaded

Check your Internet connection and make sure GitHub is accessible.

Then restart the application.

---

### FFmpeg update fails

The application will attempt to use the existing local FFmpeg installation if one is available.

If no valid FFmpeg executable exists, restart the application with an active Internet connection.

---

### A song cannot be found

Try using a more specific search:

```text
Queen Bohemian Rhapsody
```

instead of:

```text
Bohemian
```

Adding the artist name generally improves search accuracy.

---

### The application does not start

Verify Python:

```bash
python --version
```

Then try:

```bash
python GUI.py
```

If an error appears, check the terminal output for the corresponding traceback.

---

## 🔐 Privacy

Mp3SongDownloader does not require an account or store user credentials.

The application itself does not collect personal information.

Searches and downloads are performed through the external services used by yt-dlp.

---

## ⚖️ Legal Notice

This project is intended for **educational and personal-use purposes**.

Users are responsible for ensuring that their use of the application complies with:

- applicable copyright laws
- the terms of service of the websites and services involved
- the rights of the content owners

Only download content that you are legally permitted to download.

The developers of this project do not encourage copyright infringement.

---

## 🧑‍💻 Technologies

The project is built using:

| Technology | Purpose |
|---|---|
| 🐍 Python | Application logic |
| 🖼️ Tkinter | Graphical interface |
| 🎬 yt-dlp | YouTube searching and downloading |
| 🎞️ FFmpeg | Audio conversion |
| 🧵 Threading | Concurrent downloads |
| 📦 Subprocess | External tool management |
| 🌐 GitHub API | Automatic updates |

---

## 📌 Roadmap

Possible future improvements:

- [ ] Download playlists
- [ ] Drag & drop support
- [ ] Download history
- [ ] Per-song progress indicators
- [ ] Custom MP3 bitrate
- [ ] Custom output directory
- [ ] Dark/light theme selector
- [ ] Album artwork embedding
- [ ] Automatic metadata extraction
- [ ] Pause/resume downloads
- [ ] Retry failed downloads
- [ ] Standalone `.exe` release
- [ ] Installer for Windows

---

## 🤝 Contributing

Contributions are welcome.

If you find a bug or have an idea for a new feature:

1. Open an **Issue**
2. Describe the problem or feature
3. Include useful logs or screenshots when possible

For code contributions:

```bash
git fork
git clone
git checkout -b feature/my-feature
```

Make your changes and open a Pull Request.

---

## ⭐ Support the Project

If you find this project useful, consider giving the repository a ⭐ on GitHub.

It helps the project gain visibility and motivates further development.

---

## 📄 License

This project is distributed under the license specified in the repository.

See:

```text
LICENSE
```

for the complete terms.

---

## 👨‍💻 Author

**Damiano Giangregorio**

Developed as a Python desktop application focused on efficient batch audio downloading and conversion.

---

<p align="center">
  <b>🎵 Mp3SongDownloader</b><br>
  Fast • Simple • Automatic
</p>
