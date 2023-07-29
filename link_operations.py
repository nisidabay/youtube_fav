import subprocess
import threading
from tkinter import messagebox

from add_videos import AddVideos
from download_link import DownloadLink
from filter_videos import FilterVideos
from mail_video import MailVideo
from modify_categories import ModifyCategories
from modify_videos import ModifyVideos
from player import VideoPlayer
from rate_videos import RateVideo
from url_validator import UrlValidator


class LinkOperations:
    def __init__(self, master) -> None:
        self.master = master

    def watch_link(self) -> None:
        """Show video in the webbrowser

        returns:
            None
        """

        if selected_item := self.master.treeview.selection():
            link = self.get_link(selected_item)
        else:
            messagebox.showwarning(
                title="No selection", message="Please select a video to watch!"
            )
            return

        confirmation = messagebox.askquestion(
            "Confirmation",
            message="This will preview the link in the browser.\n\nContinue?",
        )

        if confirmation == "yes":
            vp = VideoPlayer()
            try:
                threading.Thread(target=vp.watch_browser, args=(link,)).start()
            except (IndexError, subprocess.SubprocessError):
                messagebox.showerror("Error", "Failed to preview video!")

    def get_link(self, selected_item: tuple) -> str:
        """
        Retrieves the youtube link of a selected video.

        args:
            selected_item (tuple): the selected video item in the treeview.

        returns:
            str: the link of the selected video.
        """
        video_id = self.master.treeview.item(selected_item, "values")[0]
        video_data = self.master.db.get_videos(video_id)

        return video_data[0]["link"]

    def mail_link(self) -> None:
        """Mail the video link

        returns:
            None

        """

        if selected_item := self.master.treeview.selection():
            link = self.get_link(selected_item)
        else:
            messagebox.showwarning(
                title="No link selected", message="Please select a link to e-mail!"
            )
            return

        MailVideo(self.master, link)

    def download_link(self) -> None:
        """Download link"""

        if selected_item := self.master.treeview.selection():
            link = self.get_link(selected_item)
        else:
            messagebox.showwarning(
                title="No link selected", message="Please select a link to download!"
            )
            return

        confirmation = messagebox.askquestion(
            "Confirmation",
            message="This will download the link.\n\nContinue?",
        )

        if confirmation == "yes":
            DownloadLink.download(link)

    def add_links(self) -> None:
        """Show a dialog box to insert videos."""

        AddVideos(self.master)

    def delete_link(self) -> None:
        """
        Delete the selected videos from the database

        Returns:
            None
        """

        selected_videos = self.master.treeview.selection()
        num_links_to_delete = len(selected_videos)

        if num_links_to_delete < 1:
            messagebox.showwarning(
                title="No link selected",
                message="Please select the range of links to delete.",
            )
            return

<<<<<<< HEAD
        _links = "links" if num_links_to_delete > 1 else "link"

        if not messagebox.askyesno(
            title="Delete link?",
            message=f"Do you want to delete {num_links_to_delete} {_links}?",
=======
        _links = "links" if num_videos_to_delete > 1 else "link"

        if not messagebox.askyesno(
            title="Delete video?",
            message=f"Do you want to delete {num_videos_to_delete} {_links}?",
>>>>>>> 0b3429f (Squashed commit of the following:)
        ):
            return

        # Store the video_id
        videos_to_delete = [
            self.master.treeview.item(video)["values"][0] for video in selected_videos
        ]

        # -- Delete the video and related information from the database
        for video_id in videos_to_delete:
            # --Delete a video from both 'video_categories_table' and 'videos_table'.
            self.master.db.delete_video(video_id)
            if info_id := self.master.db.get_info_id(video_id):
                # --Delete a video from both 'info_table' and 'video_info_table'.
                self.master.db.delete_info(info_id)
                self.master.db.delete_video_info(video_id)

            # --Delete a video from both 'rating_table' and 'video_rating_table'.
            if rating_id := self.master.db.get_rating_id_for_video(video_id):
                self.master.db.delete_rating_for_video(video_id, rating_id)

        # -- Video deleted
        messagebox.showinfo(
            title=f"{_links.capitalize()} deleted.",
<<<<<<< HEAD
            message=f"{num_links_to_delete} {_links} deleted!",
=======
            message=f"{num_videos_to_delete} {_links} deleted!",
>>>>>>> 0b3429f (Squashed commit of the following:)
        )
        self.master.update_data()

    def edit_selected_link(self) -> None:
        """
        Modify the selected video in the treeview.

        returns:
            None
        """

        if selected_item := self.master.treeview.selection():
            # -- retrieve the video data
            video_id = self.master.treeview.item(selected_item, "values")[0]
            video_data = self.master.db.get_videos(video_id)
            self._edit_link(video_data)
        else:
            messagebox.showwarning(
                title="No link selected", message="Please select a link to modify!"
            )
            return

    def _edit_link(self, video_data: list) -> None:
        """
        Create a simple dialog box to prompt the user to modify an existing video.

        Args:
            video_data (tuple): a tuple containing the data for the video to modify.

        Returns:
            None
        """
        ModifyVideos(self.master, video_data)

    def rate_selected_video(self) -> None:
        """
        Rate the selected video in the treeview.

        Returns:
            None
        """

        if selected_item := self.master.treeview.selection():
            if len(selected_item) == 1:
                # -- retrieve the video data
                video_id = self.master.treeview.item(selected_item, "values")[0]
                video_data = self.master.db.get_videos(video_id)
                self._rate_video(video_data)
            else:
                messagebox.showwarning(
                    title="Select one link", message="Please select one link to rate!"
                )
                return
        else:
            messagebox.showwarning(
                title="No link selected", message="Please select a video to rate!"
            )
            return

    def _rate_video(self, video_data: list) -> None:
        """
        Create a simple dialog box to rate an existing video.

        Args:
            video_data (tuple): a tuple containing the data for the video to
            rate.

        Returns:
            None
        """
        RateVideo(self.master, video_data)

    def check_link(self) -> None:
        """Ask before checking the video_links"""

        confirmation = messagebox.askquestion(
            "Confirmation",
            message="This will take time.\n\nDo not take any action that could alter the current display.\n\nContinue?",
        )

        if confirmation == "yes":
            self.validate_links()
            self.master.treeview.setup_tags()

    def validate_links(self) -> None:
        """Check the links"""

        # Set the flag to the parent to avoid exit the application
        self.master.validating_links_active = True

        # The database contains records
        if self.master.query_videos:
            self.master.after(
                0, UrlValidator.check_video_availability(self.master.treeview)
            )
            self.master.treeview.update_idletasks()
        else:
            messagebox.showwarning(
                title="No link found", message="The database has no links!"
            )

        return None

    def filter_links(self) -> None:
        """Filter videos on category or channel."""

        FilterVideos(self.master)

    def modify_categories(self) -> None:
        """Add or delete categories."""

        ModifyCategories(self.master)
