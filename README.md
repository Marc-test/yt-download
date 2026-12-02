# yt-batch-downloader

A simple command-line tool to batch download YouTube videos as **MP3** or **MP4**, using a plain text file of URLs.

---

## ⚠️ Legal Disclaimer

This tool is provided for **personal and educational use only**.

- Do **not** download content without the explicit consent of the copyright holder.
- Downloading copyrighted videos without authorization may violate YouTube's [Terms of Service](https://www.youtube.com/t/terms) and applicable copyright laws in your country.
- The author of this tool takes **no responsibility** for any misuse or copyright infringement caused by its use.
- Only download content you own, have permission to download, or that is explicitly licensed under a Creative Commons or public domain license.

---

## Prerequisites

- **macOS** (or Linux)
- [Homebrew](https://brew.sh/) (macOS)
- **yt-dlp** and **ffmpeg**

Install the dependencies:

```bash
brew install yt-dlp ffmpeg
```

- **Python 3.8+** (pre-installed on macOS)

---

## Installation

Clone or download this repository, then make the script executable:

```bash
git clone https://github.com/YOUR_USERNAME/yt-batch-downloader.git
cd yt-batch-downloader
chmod +x video_download.py
```

---

## Usage

### 1. Create a URL file

Create a plain text file (e.g. `urls.txt`) with one YouTube URL per line.  
Lines starting with `#` are treated as comments and ignored.

```
# Worship music
https://www.youtube.com/watch?v=XXXXXXX
https://www.youtube.com/watch?v=YYYYYYY

# Sermons
https://www.youtube.com/watch?v=ZZZZZZZ
```

### 2. Run the script

**Download as MP3:**
```bash
python3 video_download.py urls.txt --format mp3
```

**Download as MP4:**
```bash
python3 video_download.py urls.txt --format mp4
```

**Specify an output folder:**
```bash
python3 video_download.py urls.txt --format mp3 --output ~/Music/Downloads
```

---

## Options

| Option | Default | Description |
|---|---|---|
| `url_file` | *(required)* | Path to the text file containing URLs |
| `--format` | `mp4` | Output format: `mp3` or `mp4` |
| `--output` | `.` (current directory) | Destination folder for downloaded files |

After processing, the script prints a summary line (`Completed: X ok, Y failed`) and exits with status `1` if any download failed, or `0` if all downloads succeeded. This makes it safe to use in scripts and CI pipelines.

---

## File naming

Files are automatically named after the video title. No manual renaming needed.

Example output:
```
Grace Of God.mp3
How Great Is Our God.mp3
Sunday Sermon - November 2026.mp4
```

---

## Example

```bash
python3 video_download.py urls.txt --format mp3 --output ~/Downloads/music
```

```
Downloading 3 URL(s) as MP3 → /Users/you/Downloads/music

→ https://www.youtube.com/watch?v=XXXXXXX
  ✓ Done

→ https://www.youtube.com/watch?v=YYYYYYY
  ✓ Done

→ https://www.youtube.com/watch?v=ZZZZZZZ
  ✓ Done

Completed: 3 ok, 0 failed
```

---

## License

MIT License — free to use and modify for personal, non-commercial purposes.
