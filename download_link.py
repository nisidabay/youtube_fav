#!/usr/bin/env python3
import os
import subprocess
import threading
from pathlib import Path
from tkinter import messagebox

from progressbar_dialog import ProgressDialog  # type:ignore

# Get the script directory
script_dir = Path(__file__).resolve().parent

# Download_dir
download_dir = Path.home() / "Downloads" / "youtube_videos"
download_dir.mkdir(exist_ok=True)


def _chdir(path: Path) -> None:
    """Change dir to path."""
    os.chdir(path)


class DownloadLink:
    """Download selected link."""

    @staticmethod
    def download(link: str) -> None:
        progress_dialog = ProgressDialog()
        progress_dialog.label.configure(text="Downloading link ...")
        progress_dialog.start()

        def _download() -> None:
            try:
                _chdir(download_dir)
                command = ["yt-dlp", "-f", "bestvideo+bestaudio", link]
                is_link_downloaded = subprocess.run(
                    command, stdout=subprocess.PIPE, text=True
                )

                if is_link_downloaded.returncode == 0:
                    progress_dialog.stop()
                    messagebox.showinfo(
                        title="Link Downloaded",
                        message="Video link downloaded in ~/Downloads/youtube_videos!",
                    )
                else:
                    raise subprocess.SubprocessError

                _chdir(script_dir)

            except (IndexError, subprocess.SubprocessError):
                messagebox.showerror(title="Error", message="Failed to download link")

        threading.Thread(target=_download).start()
