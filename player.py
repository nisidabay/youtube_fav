import webbrowser
import threading
import subprocess
from tkinter import messagebox


class VideoPlayer:
    """
    A simple class to handle video playback via a web browser or mpv video player. It uses threading to open the videos
    in a non-blocking manner.
    """

    def watch_mpv(self, video_link: str) -> None:
        """
        Opens the video in the mpv video player.

        Args:
            video_link (str): The YouTube link of the video to play.

        Note: An error message box is shown if video playback fails.
        """

        messagebox.showinfo("Information", "Video will be displayed in the application")
        try:
            subprocess.Popen(["mpv", video_link])
        except (IndexError, subprocess.SubprocessError):
            messagebox.showerror("Error", "Failed to preview video")

    def watch_browser(self, video_link: str) -> None:
        """
        Opens the video in a web browser.

        Args:
            video_link (str): The YouTube link of the video to play.

        Note: An error message box is shown if video playback fails.
        """

        messagebox.showinfo("Information", "Video will be displayed in the browser")
        try:
            threading.Thread(target=webbrowser.open, args=(video_link,)).start()
        except webbrowser.Error:
            messagebox.showerror("Error", "Failed to preview video")
