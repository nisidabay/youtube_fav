# type: ignore
# Author: nisidabay
# A GUI application to manage Youtube videos

import os
import subprocess
import threading
import tkinter as tk
from pathlib import Path
from tkinter import messagebox

import ttkbootstrap as ttk
from ttkbootstrap.tooltip import ToolTip

import url_validator
from add_videos import AddVideos
<<<<<<< HEAD
=======
from backup_utils import create_backup, restore_backup
>>>>>>> development
from chatty_crud import MyDatabase
from filter_videos import FilterVideos
from mail_video import MailVideo
from modify_categories import ModifyCategories
from modify_videos import ModifyVideos
from player import VideoPlayer
from rate_videos import RateVideo
<<<<<<< HEAD
from backup_utils import create_backup, restore_backup
=======
>>>>>>> development


class MakeGui(ttk.Window):
    """
    Manage the graphical display.
    """

    def __init__(self) -> None:
        """
        Creates the widgets and setup the database.

        Returns:
            None
        """

        super().__init__(themename="darkly")
        self.title("Youtube Videos Management")
        self.geometry("1000x600")

        # --Get the path to the script
        script_path = Path(__file__).resolve()

        # --Get the parent directory of the script
        script_directory = script_path.parent

        # --Change the current working directory to script_directory
        os.chdir(script_directory)

        # -- Manage the Database for the application
        self.db = MyDatabase()
        self.db.create_tables()

        self.validate_flags: bool = False

        self.create_widgets()
        self.bind("<Button-3>", self.show_popup_menu)
        self.mainloop()

    def create_widgets(self) -> None:
        """
        Creates and packs all the widgets.

        Returns:
            None
        """

        # -- frames
        buttons_frame = ttk.Frame(self)
        buttons_frame.pack(side=tk.LEFT, padx=10, fill=tk.Y)
        main_frame = ttk.Frame(self)
        main_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        # -- Treeview
        # -- Font for the columns
        self.style.configure("Treeview", font=("Arial", 12))
        self.style.configure("Treeview.Heading", font=("Arial", 12, "bold"))

        self.treeview = ttk.Treeview(
            main_frame,
            columns=(
                "video_id",
                "video_title",
                "video_link",
                "video_channel",
                "video_rating",
            ),
            show="headings",
            bootstyle="primary",
        )

        # self.treeview.heading("#0", text="", anchor=tk.W)
        self.treeview.heading("video_id", text="Video", anchor=tk.W)
        self.treeview.heading("video_title", text="Title", anchor=tk.W)
        self.treeview.heading("video_link", text="Youtube Link", anchor=tk.W)
        self.treeview.heading("video_channel", text="Channel", anchor=tk.W)
        self.treeview.heading("video_rating", text="Rating", anchor=tk.W)

        # -- Configure the behaviour of the columns. This is nor really
        #    necessary for the treeview to work
        self.treeview.column(
            "video_id", width=15, minwidth=15, anchor=tk.W, stretch=True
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

        self.treeview.column(
            "video_rating", width=150, minwidth=50, anchor=tk.W, stretch=True
        )

        self.treeview.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Configure tags for unavailable videos
        self.treeview.tag_configure("unavailable", foreground="red")

        # Configure tags for information in videos
        self.treeview.tag_configure("information", foreground="green")

        # -- Scrollbar
        scrollbar = ttk.Scrollbar(
            main_frame, orient="vertical", command=self.treeview.yview
        )
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Configure Treeview to use the Scrollbar
        self.treeview.configure(yscrollcommand=scrollbar.set)

        # -- CRUD Label
        ttk.Label(
            buttons_frame, text="CRUD", width=12, anchor=tk.CENTER, font=("bold")
        ).pack(
            pady=10,
        )

        # -- CRUD Buttons
        self.add_button = ttk.Button(
            buttons_frame,
            text="Add video",
            width=12,
            command=self.add_videos,
        )
        self.add_button.pack(pady=10)
        ToolTip(
            self.add_button,
            text="Add new video to the database",
            bootstyle="danger",
        )

        self.modify_button = ttk.Button(
            buttons_frame,
            text="Modify video",
            width=12,
            command=self.modify_selected_video,
        )
        self.modify_button.pack(pady=10)
        ToolTip(self.modify_button, text="Modify selected video", bootstyle="danger")

        self.delete_button = ttk.Button(
            buttons_frame,
            text="Delete video",
            width=12,
            command=self.delete_video,
        )
        self.delete_button.pack(pady=10)
        ToolTip(
            self.delete_button,
            text="Delete selected videos",
            bootstyle="danger",
        )

        self.filter_button = ttk.Button(
            buttons_frame, text="Filter videos", width=12, command=self.filter_videos
        )
        self.filter_button.pack(pady=10)
        ToolTip(
            self.filter_button,
            text="Search by filter",
            bootstyle="danger",
        )

        self.rate_button = ttk.Button(
            buttons_frame,
            text="Rate videos",
            width=12,
            command=self.rate_selected_video,
        )
        self.rate_button.pack(pady=10)
        ToolTip(
            self.rate_button,
            text="Rate videos",
            bootstyle="danger",
        )

        self.manage_categories_button = ttk.Button(
            buttons_frame, text="Categories", width=12, command=self.modify_categories
        )
        self.manage_categories_button.pack(pady=10)

        ToolTip(
            self.manage_categories_button,
            text="Add or delete categories",
            bootstyle="danger",
        )

        self.read_button = ttk.Button(
            buttons_frame,
            text="Refresh",
            width=12,
            command=self.update_data,
        )
        self.read_button.pack(pady=10)
        ToolTip(
            self.read_button,
            text="Reset filters",
            bootstyle="danger",
        )

        # -- Separator
        self.separator = ttk.Separator(buttons_frame)
        self.separator.pack(fill=tk.X, pady=10)
        # -- UTILITIES Label
        ttk.Label(
            buttons_frame, text="UTILITIES", width=12, anchor=tk.CENTER, font=("bold")
        ).pack(pady=10)

        self.check_links_button = ttk.Button(
            buttons_frame,
            text="Validate links",
            width=12,
            command=self.check_video,
        )
        self.check_links_button.pack(pady=10)
        ToolTip(
            self.check_links_button,
            text="Check for invalid links",
            bootstyle="danger",
        )

        self.watch_button = ttk.Button(
            buttons_frame,
            text="Watch video",
            width=12,
            command=self.watch_video,
        )
        self.watch_button.pack(pady=10)
        ToolTip(
            self.watch_button,
            text="Watch video in the browser",
            bootstyle="danger",
        )

        self.mail_button = ttk.Button(
            buttons_frame,
            text="Mail video",
            width=12,
            command=self.mail_video,
        )
        self.mail_button.pack(pady=10)
        ToolTip(
            self.mail_button,
            text="Mail the selected video",
            bootstyle="danger",
        )
        self.swap_var = tk.IntVar()
        swap_theme = ttk.Checkbutton(
            buttons_frame,
            text="Swap theme",
            width=12,
            variable=self.swap_var,
            bootstyle="round-toggle",
            command=self.swap_theme,
        )
        swap_theme.pack(pady=10)
        ToolTip(
            swap_theme,
            text="Change appearance",
            bootstyle="danger",
        )

        # -- Separator
        self.separator = ttk.Separator(buttons_frame)
        self.separator.pack(fill=tk.X, pady=10)
        # -- BACKUP Label
        ttk.Label(
            buttons_frame, text="BACKUP", width=12, anchor=tk.CENTER, font=("bold")
        ).pack(pady=10)

        self.backup_button = ttk.Button(
            buttons_frame, text="DB backup", width=12, command=self.backup
        )
        self.backup_button.pack(pady=10)
        ToolTip(
            self.backup_button,
            text="Backup database",
            bootstyle="danger",
        )

        self.restore_button = ttk.Button(
            buttons_frame, text="DB restore", width=12, command=self.restore
        )
        self.restore_button.pack(pady=10)
        ToolTip(
            self.restore_button,
            text="Restore database",
            bootstyle="danger",
        )

        # -- Separator
        self.separator = ttk.Separator(buttons_frame)
        self.separator.pack(fill=tk.X, pady=10)

        self.exit_button = ttk.Button(
            buttons_frame, text="Exit", width=12, command=self.exit
        )
        self.exit_button.pack(pady=10)
        ToolTip(
            self.exit_button,
            text="Exit the application",
            bootstyle="danger",
        )

        # -- Separator
        self.separator = ttk.Separator(buttons_frame)
        self.separator.pack(fill=tk.X, pady=10)

        ttk.Label(
            buttons_frame,
            text="Version: 1.3.1",
            width=12,
            anchor=tk.W,
            foreground="red",
        ).pack(pady=10)

        # -- Update the data to display
        self.update_data()

    def update_data(self, query: str = "all", query_arg: str = "") -> None:
        """
        Updates the data to be display based on the query.

        Args:
            query (str, optional): Determines the type of query to perform. Default is 'all'.
            query_arg (str, optional): Argument for the query if required. Default is an empty string.

        Returns:
            None
        """

        if query == "all":
            self.query_videos = self.db.get_videos()
        elif query == "category":
            self.query_videos = self.db.filter_videos_by_category(query_arg)
        elif query == "channel":
            self.query_videos = self.db.filter_videos_by_channel(query_arg)
        elif query == "rating":
            self.query_videos = self.db.filter_videos_by_rating(query_arg)

        self._update_treeview()

    def _update_treeview(self) -> None:
        """
        Update the treeview to display videos based on the queries

        Returns:
            None
        """

        # -- Delete fields from treeview
        for child in self.treeview.get_children():
            self.treeview.delete(child)

        if self.query_videos:
            for video in self.query_videos:
                video_id: str = video["video_id"]
                title: str = video["title"]
                link: str = video["link"]
                channel: str = video["channel"]
                rating: str = video["rating"]
                self.treeview.insert(
                    "", tk.END, values=(video_id, title, link, channel, rating)
                )

                # self._colored_info_videos()
        else:
            messagebox.showwarning(
                title="No videos found", message="Database contains no videos."
            )

        self._colored_info_videos()

    def _colored_info_videos(self) -> None:
        """Color the records that have additional information."""

        for item in self.treeview.get_children():
            video_id: int = self.treeview.item(item)["values"][0]
            if self.db.get_info_id(video_id):
                self.treeview.item(item, tags=("information",))
            else:
                self.treeview.item(item, tags=())

    def show_popup_menu(self, event) -> None:
        """Create a context menu with a delay before showing."""

        self._menu = ttk.Menu(self, tearoff=0, font=("Arial", 12))
        self._menu.add_command(label="Add video", command=self.add_videos)
        self._menu.add_command(label="Delete video", command=self.delete_video)
        self._menu.add_command(label="Filter videos", command=self.filter_videos)
        self._menu.add_command(label="Modify video", command=self.modify_selected_video)
        self._menu.add_command(label="Rate videos", command=self.rate_selected_video)

        # Define the delay time in milliseconds (adjust as needed)
        popup_menu_delay_time = 200

        # Schedule the showing of the popup menu after the delay
        self.after(
            popup_menu_delay_time,
            lambda: self._menu.tk_popup(event.x_root, event.y_root),
        )

    def add_videos(self) -> None:
        """
        Show a dialog box to insert videos

        Returns:
            None
        """
        AddVideos(self)

    def delete_video(self) -> None:
        """
        Delete the selected videos from the database

        Returns:
            None
        """

        selected_videos = self.treeview.selection()
        num_videos_to_delete = len(selected_videos)

        if num_videos_to_delete < 1:
            messagebox.showwarning(
                title="No video selected",
                message="Please select the range of videos to delete.",
            )
            return

        video_plural = "videos" if num_videos_to_delete > 1 else "video"

        if not messagebox.askyesno(
            title="Delete video?",
            message=f"Do you want to delete {num_videos_to_delete} {video_plural}?",
        ):
            return

        # Store the video_id
        videos_to_delete = [
            self.treeview.item(video)["values"][0] for video in selected_videos
        ]

        # -- Delete the video and related information from the database
        for video_id in videos_to_delete:
            # --Delete a video from both 'video_categories_table' and 'videos_table'.
            self.db.delete_video(video_id)
            if info_id := self.db.get_info_id(video_id):
                # --Delete a video from both 'info_table' and 'video_info_table'.
                self.db.delete_info(info_id)
                self.db.delete_video_info(video_id)

            # --Delete a video from both 'rating_table' and 'video_rating_table'.
            if rating_id := self.db.get_rating_id_for_video(video_id):
                self.db.delete_rating_for_video(video_id, rating_id)

        # -- Video deleted
        messagebox.showinfo(
            title=f"{video_plural.capitalize()} deleted.",
            message=f"{num_videos_to_delete} {video_plural} Deleted",
        )
        self.update_data()

    def modify_selected_video(self) -> None:
        """
        Modify the selected video in the treeview.

        Returns:
            None
        """

        if selected_item := self.treeview.selection():
            # -- Retrieve the video data
            video_id = self.treeview.item(selected_item, "values")[0]
            video_data = self.db.get_videos(video_id)
            self._modify_video(video_data)
        else:
            messagebox.showwarning(
                title="No video selected", message="Please select a video to modify."
            )
            return

    def _modify_video(self, video_data: list) -> None:
        """
        Create a simple dialog box to prompt the user to modify an existing video.

        Args:
            video_data (tuple): A tuple containing the data for the video to modify.

        Returns:
            None
        """
        ModifyVideos(self, video_data)

    def rate_selected_video(self) -> None:
        """
        Rate the selected video in the treeview.

        Returns:
            None
        """

        if selected_item := self.treeview.selection():
            if len(selected_item) == 1:
                # -- Retrieve the video data
                video_id = self.treeview.item(selected_item, "values")[0]
                video_data = self.db.get_videos(video_id)
                self._rate_video(video_data)
            else:
                messagebox.showwarning(
                    title="Select one video", message="Please select one video to rate."
                )
                return
        else:
            messagebox.showwarning(
                title="No video selected", message="Please select a video to rate."
            )
            return

    def _rate_video(self, video_data: list) -> None:
        """
        Create a simple dialog box to rate an existing video.

        Args:
            video_data (tuple): A tuple containing the data for the video to
            rate.

        Returns:
            None
        """
        RateVideo(self, video_data)

    def filter_videos(self) -> None:
        """Filter videos on Category or Channel

        Returns:
            None
        """
        FilterVideos(self)

    def modify_categories(self) -> None:
        """Add or delete categories

        Returns:
            None
        """
        ModifyCategories(self)

    def watch_video(self) -> None:
        """Show video in the webbrowser

        Returns:
            None
        """

        if selected_item := self.treeview.selection():
            video_link = self._get_video_link(selected_item)
        else:
            messagebox.showwarning(
                title="No selection", message="Please select a video to watch."
            )
            return

        vp = VideoPlayer()
        try:
            threading.Thread(target=vp.watch_browser(video_link)).start()
        except (IndexError, subprocess.SubprocessError):
            messagebox.showerror("Error", "Failed to preview video")

    def mail_video(self) -> None:
        """Mail the video link

        Returns:
            None

        """

        if selected_item := self.treeview.selection():
            video_link = self._get_video_link(selected_item)
        else:
            messagebox.showwarning(
                title="No video selected", message="Please select a video to e-mail."
            )
            return

        MailVideo(self, video_link)

    def _get_video_link(self, selected_item: tuple) -> str:
        """
        Retrieves the YouTube link of a selected video.

        Args:
            selected_item (tuple): The selected video item in the treeview.

        Returns:
            str: The YouTube link of the selected video.
        """
        video_id = self.treeview.item(selected_item, "values")[0]
        video_data = self.db.get_videos(video_id)
        self.video_link = video_data[0]["link"]

        return self.video_link

    def swap_theme(self) -> None:
        """Change the application appearance

        Returns:
            None
        """

        style = ttk.Style()
        if self.swap_var.get():
            style.theme_use("sandstone")
        else:
            style.theme_use("darkly")

        # Re apply the font size of the Treeview
        self.style.configure("Treeview", font=("Arial", 12))
        self.style.configure("Treeview.Heading", font=("Arial", 12, "bold"))

    def center_window(self, width, height) -> str:
        """
        Centers the application window on the screen.

        Args:
            width (int): The width of the window.
            height (int): The height of the window.

        Returns:
            str: The geometry string representing the desired window size and
            position.
        """

        screen_width: int = self.winfo_screenwidth()
        screen_height: int = self.winfo_screenheight()
        xpos: int = screen_width // 2 - width // 2
        ypos: int = screen_height // 2 - height // 2

        return f"{width}x{height}+{xpos}+{ypos}"

    def check_video(self) -> None:
        """Ask before checking the video_links"""

        confirmation = messagebox.askquestion(
            "Confirmation",
            message="This will take time.\n\nDo not take any action that could alter the current display.\n\nContinue?",
        )

        if confirmation == "yes":
            self.validate_links()

    def validate_links(self) -> None:
        """Check the video_links"""

        self.validate_flags = True
        # The database contains records
        if self.query_videos:
            self.after(
                0, url_validator.UrlValidator.check_video_availability(self.treeview)
            )
            self.treeview.update_idletasks()
        else:
            messagebox.showwarning(
                title="No videos found", message="Database contains no videos."
            )
            return None

    def backup(self):
        """Backup database"""

        confirmation = messagebox.askquestion(
            "Confirmation",
            message="This will backup the database.\n\nContinue?",
        )

        if confirmation == "yes":
            create_backup()

    def restore(self):
        confirmation = messagebox.askquestion(
            "Confirmation",
            message="This will restore the database.\n\nContinue?",
        )

        if confirmation == "yes":
            restore_backup()

    def exit(self) -> None:
        """Allow or prevent the application to quit if check_video_availability"""

        if self.validate_flags and url_validator.UrlValidator.validation_flag:
            messagebox.showwarning(
                title="Process running",
                message="Wait for the links validation to finished!",
            )
        else:
            self.quit()


if __name__ == "__main__":
    MakeGui()
