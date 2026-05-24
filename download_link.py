#!/usr/bin/env python3
"""Download video links via yt-dlp as an async subprocess on the worker thread.

All Tk widget calls (messagebox, progress dialog) happen exclusively on the
main thread via the AsyncWorker result queue polled by make_gui.py.
"""

import asyncio
import os
import queue
import re
from pathlib import Path

# Get the script directory
script_dir = Path(__file__).resolve().parent

# Download_dir
download_dir = Path.home() / "Downloads" / "youtube_videos"
download_dir.mkdir(exist_ok=True)

# Timeout for download (5 minutes)
DOWNLOAD_TIMEOUT: int = 300

# Pattern to parse yt-dlp progress line: "[download]  XX.X% of ..."
_PROGRESS_PAT = re.compile(r"\[download\]\s+(\d{1,3}\.\d)%")


def _chdir(path: Path) -> None:
    """Change dir to path."""
    os.chdir(path)


class DownloadLink:
    """Download selected link via async subprocess."""

    @staticmethod
    async def _download_coro(
        link: str,
        result_queue: queue.Queue,
    ) -> None:
        """Coroutine that runs yt-dlp and streams progress/results.

        Args:
            link: The YouTube URL to download.
            result_queue: The worker's thread-safe result queue (queue.Queue).
        """
        original_dir = os.getcwd()
        try:
            _chdir(download_dir)

            proc = await asyncio.create_subprocess_exec(
                "yt-dlp", "-f", "bestvideo+bestaudio", link,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )

            # Read stdout line by line with timeout
            async def _read_stdout() -> int:
                while proc.stdout is not None:
                    try:
                        line = await asyncio.wait_for(
                            proc.stdout.readline(), timeout=DOWNLOAD_TIMEOUT
                        )
                    except asyncio.TimeoutError:
                        proc.kill()
                        return -1

                    if not line:
                        break

                    decoded = line.decode("utf-8", errors="replace").strip()
                    match = _PROGRESS_PAT.search(decoded)
                    if match:
                        percent = int(float(match.group(1)))
                        result_queue.put_nowait({
                            "type": "download_progress",
                            "percent": percent,
                        })

                return await proc.wait()

            returncode = await _read_stdout()

            if returncode == 0:
                result_queue.put_nowait({
                    "type": "download_done",
                    "message": "Video link downloaded in ~/Downloads/youtube_videos!",
                })
            else:
                result_queue.put_nowait({
                    "type": "download_error",
                    "message": "Failed to download link",
                })

        except Exception:
            result_queue.put_nowait({
                "type": "download_error",
                "message": "Failed to download link",
            })
        finally:
            _chdir(original_dir)

    @staticmethod
    def download(link: str, worker) -> None:
        """Submit download task to the async worker.

        The progress dialog is created on the main thread before submission.

        Args:
            link: The YouTube URL to download.
            worker: The AsyncWorker instance.
        """
        worker.submit_task(
            DownloadLink._download_coro(link, worker.result_queue),
            task_id="download",
        )
