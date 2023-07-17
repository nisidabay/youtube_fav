import contextlib
import requests
import threading
from tkinter import ttk, messagebox
from progressbar_dialog import ProgressDialog  # type:ignore


class UrlValidator:
    """
    Utility class for validating URLs and checking video availability.
    """

    PATTERN = (
        '"playabilityStatus":{"status":"ERROR","reason":"El vídeo no está disponible"'
    )

    broken_links_counter: int = 0

    @staticmethod
    def _try_site(url: str) -> bool:
        """
        Check if a given URL is accessible.

        Args:
            url (str): The URL to check.

        Returns:
            bool: True if the URL is accessible, False otherwise.
        """
        with contextlib.suppress(requests.exceptions.RequestException):
            request = requests.get(url)
            return UrlValidator.PATTERN not in request.text
        return False

    @staticmethod
    def is_valid_url(url: str) -> bool:
        """
        Check if a given URL is valid.

        Args:
            url (str): The URL to check.

        Returns:
            bool: True if the URL is valid, False otherwise.
        """
        if url.startswith("http://") or url.startswith("www"):
            return False

        with contextlib.suppress(requests.exceptions.RequestException):
            request = requests.get(url)
            return request.status_code == requests.codes.ok
        return False

    @staticmethod
    def is_youtube_video_available(url: str) -> bool:
        """
        Check if a YouTube video is available at the given URL.

        Args:
            url (str): The URL to check.

        Returns:
            bool: True if the YouTube video is available, False otherwise.
        """
        return UrlValidator._try_site(url)

    @staticmethod
    def check_video_availability(treeview: ttk.Treeview) -> None:
        """
        Check the availability of video links in a Treeview widget.

        Args:
            treeview (ttk.Treeview): The Treeview widget containing video links.

        Returns:
            None
        """

        progress_dialog = ProgressDialog()
        progress_dialog.start()

        def _validate() -> None:
            """
            Internal function to perform the video link validation.
            """

            for item in treeview.get_children():
                video_link: str = treeview.item(item, "values")[2]
                if (
                    UrlValidator.is_valid_url(video_link)
                    and "you" in video_link
                    and UrlValidator.is_youtube_video_available(video_link)
                ):
                    treeview.item(item, tags=())
                elif UrlValidator.is_valid_url(video_link):
                    treeview.item(item, tags=())
                else:
                    treeview.item(item, tags=("unavailable",))
                    UrlValidator.broken_links_counter += 1

            progress_dialog.stop()

            messagebox.showinfo(
                title="Checking links",
                message=f"{UrlValidator.broken_links_counter} Invalid links",
            )

        threading.Thread(target=_validate).start()
