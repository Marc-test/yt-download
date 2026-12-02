#!/usr/bin/env python3

import argparse
import subprocess
import sys
from pathlib import Path


def download(url: str, fmt: str, output_dir: Path) -> bool:
    url = url.strip()

    print(f"\n→ {url}")

    output_template = str(output_dir / "%(artist,uploader)s_%(title).30s.%(ext)s")
    archive = str(output_dir / "downloaded.txt")
    common = [
        "--restrict-filenames",
        "--retries", "1",
        "--download-archive", archive,
        "-o", output_template,
    ]

    if fmt == "mp3":
        cmd = [
            "yt-dlp",
            "-x",
            "--audio-format", "mp3",
            "--audio-quality", "0",
            *common,
            url,
        ]
    else:
        cmd = [
            "yt-dlp",
            "-f", "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]",
            *common,
            url,
        ]

    try:
        result = subprocess.run(cmd)
    except FileNotFoundError:
        print(f"  ✗ Failed: {url}", file=sys.stderr)
        return False
    if result.returncode != 0:
        print(f"  ✗ Failed: {url}", file=sys.stderr)
        return False
    print(f"  ✓ Done")
    return True


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Batch download YouTube videos as MP3 or MP4."
    )
    parser.add_argument("url_file", help="Text file with one URL per line")
    parser.add_argument(
        "--format",
        choices=["mp3", "mp4"],
        default="mp4",
        help="Output format (default: mp4)",
    )
    parser.add_argument(
        "--output",
        default=".",
        help="Destination folder (default: current directory)",
    )
    args = parser.parse_args()

    url_file = Path(args.url_file)
    if not url_file.exists():
        print(f"Error: file not found — {url_file}", file=sys.stderr)
        sys.exit(1)

    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    urls = url_file.read_text(encoding="utf-8").splitlines()
    urls = [u for u in urls if u.strip() and not u.strip().startswith("#")]

    if not urls:
        print("No URLs found in file.")
        sys.exit(0)

    print(f"Downloading {len(urls)} URL(s) as {args.format.upper()} → {output_dir.resolve()}")

    succeeded = 0
    failed = 0
    for url in urls:
        if download(url, args.format, output_dir):
            succeeded += 1
        else:
            failed += 1

    print(f"\nCompleted: {succeeded} ok, {failed} failed")
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
