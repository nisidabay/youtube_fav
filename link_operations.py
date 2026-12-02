#!/usr/bin/env python3

import webbrowser
from tkinter import messagebox

from add_videos import AddVideos
from download_link import DownloadLink
from filter_videos import FilterVideos
from modify_categories import ModifyCategories
from modify_videos import ModifyVideos
from player import VideoPlayer
from progressbar_dialog import ProgressDialog
from rate_videos import RateVideo
from url_validator import UrlValidator


class LinkOperations:
    def __init__(self, master) -> None:
        self.master = master

    def watch_video(self) -> None:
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
            message="This will preview the video in the browser.\n\nContinue?",
        )

        if confirmation != "yes":
            return

        VideoPlayer.watch_browser(link)

    def browse_youtube(self) -> None:
        """Open YouTube homepage in the browser."""

        VideoPlayer().watch_browser("https://www.youtube.com")

    def get_link(self, selected_item: tuple) -> str:
        """
        Retrieves the youtube link of a selected video.

        args:
            selected_item (tuple): the selected video item in the treeview.

        returns:
            str: the link of the selected video.
        """
        # selected_item[0] is the item ID, which is the video_id
        video_id = selected_item[0]
        video_data = self.master.db.get_videos(video_id)

        return video_data[0]["link"]

    def download_video(self) -> None:
        """Download video via async worker."""

        if selected_item := self.master.treeview.selection():
            link = self.get_link(selected_item)
        else:
            messagebox.showwarning(
                title="No video selected", message="Please select a video to download!"
            )
            return

        confirmation = messagebox.askquestion(
            "Confirmation",
            message="This will download the video.\n\nContinue?",
        )

        if confirmation == "yes":
            # Create indeterminate progress dialog on main thread
            self.master._download_progress = ProgressDialog(
                mode="indeterminate",
                title="Downloading",
                label_text="Downloading link...",
            )
            # Submit to async worker
            DownloadLink.download(link, self.master.worker)
            # Start polling timer
            self._start_polling()

    def add_videos(self) -> None:
        """Show a dialog box to insert videos."""

        AddVideos(self.master)

    def delete_video(self) -> None:
        """
        Delete the selected videos from the database

        Returns:
            None
        """

        selected_videos = self.master.treeview.selection()
        num_videos_to_delete = len(selected_videos)

        if num_videos_to_delete < 1:
            messagebox.showwarning(
                title="No video selected",
                message="Please select the videos to delete.",
            )
            return

        _videos = "videos" if num_videos_to_delete > 1 else "video"

        if not messagebox.askyesno(
            title="Delete video?",
            message=f"Do you want to delete {num_videos_to_delete} {_videos}?",
        ):
            return

        # selected_videos are the item IDs (video_ids) directly
        videos_to_delete = list(selected_videos)

        # -- Delete the video (cascades to video_subcategories)
        for video_id in videos_to_delete:
            self.master.db.delete_video(video_id)

        # -- Video deleted
        messagebox.showinfo(
            title=f"{_videos.capitalize()} deleted.",
            message=f"{num_videos_to_delete} {_videos} deleted!",
        )
        self.master.update_data()

    def edit_selected_video(self) -> None:
        """
        Modify the selected video in the treeview.

        returns:
            None
        """

        if selected_item := self.master.treeview.selection():
            # -- retrieve the video data
            video_id = selected_item[0]  # item ID is the video_id
            video_data = self.master.db.get_videos(video_id)
            self._edit_video(video_data)
        else:
            messagebox.showwarning(
                title="No video selected", message="Please select a video to modify!"
            )
            return

    def _edit_video(self, video_data: list) -> None:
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
                # selected_item[0] is the video_id (item iid)
                video_id = selected_item[0]
                video_data = self.master.db.get_videos(video_id)
                self._rate_video(video_data)
            else:
                messagebox.showwarning(
                    title="Select one video", message="Please select one video to rate!"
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

    def filter_videos(self) -> None:
        """Filter videos on category or channel."""

        FilterVideos(self.master)

    def check_videos(self) -> None:
        """Ask before checking the videos."""

        confirmation = messagebox.askquestion(
            "Confirmation",
            message="This will take time.\n\nDo not take any action that could alter the current display.\n\nContinue?",
        )

        if confirmation == "yes":
            self.master.treeview.setup_tags()
            self.validate_videos()

    def validate_videos(self) -> None:
        """Check the videos via async worker."""

        # The database contains records
        if self.master.query_videos:
            # Create indeterminate progress dialog on main thread
            self.master._validation_progress = ProgressDialog(
                mode="indeterminate",
                title="Validating",
                label_text="Validating videos. Please wait...",
            )
            # Submit to async worker
            UrlValidator.check_video_availability(
                self.master.treeview, self.master.worker
            )
            # Start polling timer
            self._start_polling()
        else:
            messagebox.showwarning(
                title="No video found", message="The database has no videos!"
            )

        return None

    def _start_polling(self) -> None:
        """Start the async task polling timer if not already running."""
        if self.master._poll_timer_id is None:
            self.master._poll_timer_id = self.master.after(
                100, self.master._poll_async_tasks
            )



    def modify_categories(self) -> None:
        """Add or delete categories."""

        ModifyCategories(self.master)
