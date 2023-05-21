import tkinter as tk
import ttkbootstrap as ttk


class ModifyVideos:
    """Class to modify videos"""

    def __init__(self, master, video_data: list) -> None:
        """
        self: Instance variable
        master: Main Application
        video_data: List with the video data extracted from the dabase
        """
        self.master = master

        self.dialog = tk.Toplevel(self.master)
        self.dialog.title("Modify Video")
        self.dialog.geometry(self.master.center_window(550, 350))
        self.dialog.resizable(False, False)

        # --video_title Label
        self.video_title_label = ttk.Label(self.dialog, text="Title")
        self.video_title_label.pack(pady=5)

        # --video_title Entry
        self.video_title = tk.StringVar(value=video_data[0]["title"])
        self.video_title_entry = ttk.Entry(
            self.dialog, width=60, textvariable=self.video_title
        )
        self.video_title_entry.pack()
        self.video_title_entry.focus_set()

        # --video_link Label
        video_link_label = ttk.Label(self.dialog, text="Link")
        video_link_label.pack(pady=5)

        # --video_link Entry
        self.video_link = tk.StringVar(value=video_data[0]["link"])
        self.video_link_entry = ttk.Entry(
            self.dialog, width=60, textvariable=self.video_link
        )
        self.video_link_entry.pack()

        # --video_channel Label
        video_channel_label = ttk.Label(self.dialog, text="Channel")
        video_channel_label.pack(pady=5)

        # --video_channel Entry
        self.video_channel = tk.StringVar(value=video_data[0]["channel"])
        self.video_channel_entry = ttk.Entry(
            self.dialog, width=30, textvariable=self.video_channel
        )
        self.video_channel_entry.pack()

        # --video_categories_label Label
        video_categories_label = ttk.Label(self.dialog, text="Category")
        video_categories_label.pack(pady=5)

        # --Combobox video_categories
        categories = self.master.db._show_categories()

        self.combo_var = tk.StringVar(value=video_data[0]["categories"])

        self.video_categories = ttk.Combobox(
            self.dialog, textvariable=self.combo_var, values=categories
        )
        self.video_categories.pack(pady=5)

        add_button = ttk.Button(
            self.dialog,
            text="Save changes",
            style="Accent.TButton",
            # command=lambda: threading.Thread(
            #     target=self._get_new_values(video_data[0]["video_id"]).start()
            command=lambda: self._get_new_values(video_data[0]["video_id"]),
        )

        add_button.pack(
            pady=10, padx=10, side=tk.LEFT, fill=tk.X, anchor=tk.CENTER, expand=True
        )

        cancel_button = ttk.Button(
            self.dialog,
            text="Cancel",
            style="Accent.TButton",
            command=self.dialog.destroy,
        )
        cancel_button.pack(
            padx=10, side=tk.LEFT, fill=tk.X, anchor=tk.CENTER, expand=True
        )

        # Wait until dialog is destroyed
        self.master.wait_window(self.dialog)

    def _get_new_values(self, video_id) -> None:
        """
        Modify an existing video record in the database with the new data entered by the user.

        Args:
            video_id (int): The ID of the video record to modify.

        Returns:
            None.
        """
        title = self.video_title.get()
        link = self.video_link.get()
        channel = self.video_channel.get()
        category = self.combo_var.get().split()

        self.master.db.update_video(video_id, title, link, channel, category)
        self.master.read_data(query="all")

        self.dialog.destroy()
