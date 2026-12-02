#!/usr/bin/env python3
"""Open a YouTube video in the user's web browser."""

import webbrowser
import threading


class VideoPlayer:
    """Open a video URL in the user's browser."""

    @staticmethod
    def watch_browser(video_link: str) -> None:
        """Open the video in a new browser window (non-blocking)."""

        def _open():
            try:
                webbrowser.open(video_link, new=2)
            except webbrowser.Error:
                pass  # user gets no feedback on success, only on failure

        threading.Thread(target=_open, daemon=True).start()
