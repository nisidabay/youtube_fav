#!/usr/local/bin/python3
# type: ignore
# A GUI application to manage Youtube videos
# Author: nisidabay

import subprocess
import tkinter as tk
import threading
import ttkbootstrap as ttk
from tkinter import messagebox
from chatty_crud import MyDatabase
from modify_videos import ModifyVideos
from filter_videos import FilterVideos
from add_videos import AddVideos
from mail_video import MailVideo


class Application(ttk.Window):
    """A GUI application to manage Youtube videos"""

    def __init__(self) -> None:
        """Initialize the Application object"""

        super().__init__(themename="superhero")
        self.title("Youtube videos management")
        self.geometry("1000x600")

        # -- Manage the Database for the application
        self.db = MyDatabase()
        self.db.create_tables()

        self.create_widgets()
        self.mainloop()

    def create_widgets(self) -> None:
        """
        Create the widgets for the GUI
        """

        # -- frames
        buttons_frame = ttk.Frame(self)
        buttons_frame.pack(side=tk.LEFT, padx=10, fill=tk.Y)
        main_frame = ttk.Frame(self)
        main_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        # -- Treeview
        # -- Font for the columns
        self.style.configure("Treeview", font=("Arial", 14))

        self.treeview = ttk.Treeview(
            main_frame,
            columns=("video_id", "video_title", "video_link", "video_channel"),
            show="headings",
            bootstyle="info",
        )

        self.treeview.heading("#0", text="Root", anchor=tk.W)
        self.treeview.heading("video_id", text="Video", anchor=tk.W)
        self.treeview.heading("video_title", text="Title", anchor=tk.W)
        self.treeview.heading("video_link", text="Link", anchor=tk.W)
        self.treeview.heading("video_channel", text="Channel", anchor=tk.W)

        # -- Configure the behaviour of the columns. This is nor really
        #    necessary for the treeview to work
        self.treeview.column(
            "video_id", width=50, minwidth=50, anchor=tk.W, stretch=False
        )
        self.treeview.column(
            "video_title", width=400, minwidth=150, anchor=tk.W, stretch=True
        )
        self.treeview.column(
            "video_link", width=400, minwidth=150, anchor=tk.W, stretch=True
        )
        self.treeview.column(
            "video_channel", width=150, minwidth=50, anchor=tk.W, stretch=True
        )

        self.treeview.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # -- Buttons
        self.add_button = ttk.Button(
            buttons_frame,
            text="Add video",
            width=12,
            command=lambda: threading.Thread(target=self.add_videos()).start(),
        )
        self.add_button.pack(pady=10)

        self.modify_button = ttk.Button(
            buttons_frame,
            text="Modify video",
            width=12,
            command=self.modify_selected_video,
        )
        self.modify_button.pack(pady=10)

        self.delete_button = ttk.Button(
            buttons_frame,
            text="Delete video",
            width=12,
            command=self.delete_record,
        )
        self.delete_button.pack(pady=10)

        self.read_button = ttk.Button(
            buttons_frame,
            text="Refresh",
            width=12,
            command=self.read_data,
        )
        self.read_button.pack(pady=10)

        self.filter_button = ttk.Button(
            buttons_frame, text="Filter videos", width=12, command=self.filter_videos
        )
        self.filter_button.pack(pady=10)

        # -- Separator
        self.separator = ttk.Separator(buttons_frame)
        self.separator.pack(fill=tk.X, pady=10)

        self.preview_button = ttk.Button(
            buttons_frame,
            text="Preview video",
            width=12,
            command=self.preview_video,
        )
        self.preview_button.pack(pady=10)

        self.mail_button = ttk.Button(
            buttons_frame,
            text="Mail video",
            width=12,
            command=self.mail_video,
        )
        self.mail_button.pack(pady=10)

        # -- Separator
        self.separator = ttk.Separator(buttons_frame)
        self.separator.pack(fill=tk.X, pady=10)

        self.exit_button = ttk.Button(
            buttons_frame, text="Exit", width=12, command=self.quit
        )
        self.exit_button.pack(pady=10)

        # -- Refresh the data to display
        self.read_data()

    def read_data(self, query: str = "all", query_arg: str = "") -> None:
        """
        Read data from the database tables based on the query_arg
        and update the treeview to display the data.
        """

        if query == "all":
            self.query_videos = self.db.get_videos()
        elif query == "category":
            self.query_videos = self.db.filter_videos_by_category(query_arg)
        elif query == "channel":
            self.query_videos = self.db.filter_videos_by_channel(query_arg)
        else:
            messagebox.showwarning(
                title="No records", message="Database contains no records"
            )
            return

        self._update_treeview()

    def _update_treeview(self) -> None:
        """
        Update the treeview to display videos based on the queries
        """

        # -- Delete fields from treeview
        for child in self.treeview.get_children():
            self.treeview.delete(child)

        if self.query_videos:
            for video in self.query_videos:
                video_id = video["video_id"]
                title = video["title"]
                link = video["link"]
                channel = video["channel"]
                self.treeview.insert(
                    "", tk.END, values=(video_id, title, link, channel)
                )
        else:
            messagebox.showwarning(
                title="Filter warning", message="No videos maching the criteria"
            )

    def add_videos(self):
        """
        Show a dialog box to insert videos
        """
        AddVideos(master=self)

    def delete_record(self):
        """
        Delete the selected record in the treeview and from the database.
        """

        if selected_item := self.treeview.selection():
            video_id = self.treeview.item(
                selected_item,
            )[
                "values"
            ][0]
        else:
            messagebox.showwarning(
                title="No video selected",
                message="Please select a video to delete.",
            )
            return

        if messagebox.askyesno(
            title="Delete record?", message="Do you want to delete the video?"
        ):
            self.db.delete_video(video_id)
            self.treeview.delete(selected_item)
            self.read_data()
        else:
            return

    def modify_selected_video(self):
        """
        Modify the selected video in the treeview.
        """

        if selected_item := self.treeview.selection():
            # Retrieve the record data
            video_id = self.treeview.item(selected_item, "values")[0]
            video_data = self.db.get_videos(video_id)
            self._modify_video(video_data)
        else:
            messagebox.showwarning(
                title="No selection", message="Please select a record to modify"
            )
            return

    def _modify_video(self, video_data: list):
        """
        Create a simple dialog box to prompt the user to modify an existing video.

        Args:
            video_data (tuple): A tuple containing the data for the video to modify.

        Returns:
            None.
        """
        ModifyVideos(self, video_data)

    def filter_videos(self):
        """Filter videos on Category or Channel"""
        FilterVideos(self)

    def preview_video(self):
        """Show video in mpv video player"""

        if selected_item := self.treeview.selection():
            video_link = self._get_video_link(selected_item)
        else:
            messagebox.showwarning(
                title="No selection", message="Please select a record to modify"
            )
            return

        try:
            # Start the subprocess in a new thread
            threading.Thread(
                target=subprocess.Popen, args=(["mpv", video_link],)
            ).start()
        except (IndexError, subprocess.SubprocessError):
            messagebox.showerror("Error", "Failed to preview video")

    def mail_video(self):
        """Mail the video link"""

        if selected_item := self.treeview.selection():
            video_link = self._get_video_link(selected_item)
        else:
            messagebox.showwarning(
                title="No selection", message="Please select a record to mail"
            )
            return

        MailVideo(self, video_link)

    def _get_video_link(self, selected_item: tuple) -> str:
        """Return the video link"""

        video_id = self.treeview.item(selected_item, "values")[0]
        video_data = self.db.get_videos(video_id)
        self.video_link = video_data[0]["link"]

        return self.video_link

    def center_window(self, width, height) -> str:
        """Center the window on the screen"""

        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        xpos = screen_width // 2 - width // 2
        ypos = screen_height // 2 - height // 2

        return f"{width}x{height}+{xpos}+{ypos}"


if __name__ == "__main__":
    Application()
