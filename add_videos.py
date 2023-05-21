# type: ignore
import tkinter as tk
import ttkbootstrap as ttk


class AddVideos:
    """Create a dialog box to prompt the user for new videos data."""

    def __init__(self, master):
        """
        self: Instance variable
        master: main Application
        """
        self.master = master

        # --Toplevel
        self.dialog = tk.Toplevel(self.master)
        self.dialog.title("Add Video")
        self.dialog.geometry(self.master.center_window(550, 350))
        self.dialog.resizable(False, False)

        # --video_title Label
        self.video_title = ttk.Label(self.dialog, text="Title")
        self.video_title.pack(pady=5)

        # --video_title Entry
        self.video_title_var = tk.StringVar()
        self.video_title_entry = ttk.Entry(
            self.dialog, width=60, textvariable=self.video_title_var
        )
        self.video_title_entry.pack()

        # --video_link Label
        video_link = ttk.Label(self.dialog, text="Link")
        video_link.pack(pady=5)

        # --video_link Entry
        self.video_link_var = tk.StringVar()
        self.video_link_entry = ttk.Entry(
            self.dialog, width=60, textvariable=self.video_link_var
        )
        self.video_link_entry.pack()

        # --video_channel Label
        video_channel_label = ttk.Label(self.dialog, text="Channel")
        video_channel_label.pack(pady=5)

        # --video_channel Entry
        self.video_channel_var = tk.StringVar()
        self.video_channel_entry = ttk.Entry(
            self.dialog, width=30, textvariable=self.video_channel_var
        )
        self.video_channel_entry.pack()

        # --video_categories_label Label
        video_categories_label = ttk.Label(self.dialog, text="Category")
        video_categories_label.pack(pady=5)

        # --Combobox
        items = self.master.db._show_categories()
        self.combo_var = tk.StringVar(value=items[0])
        self.video_categories = ttk.Combobox(
            self.dialog, textvariable=self.combo_var, values=items
        )
        self.video_categories.pack(pady=5)

        add_button = ttk.Button(
            self.dialog,
            text="Add video",
            style="Accent.TButton",
            command=lambda: threading.Thread(target=self._add_video()).start,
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

        self.video_title_entry.focus_set()

        # Wait until dialog is destroyed
        self.master.wait_window(self.dialog)

    def _add_video(self) -> None:
        """
        Add the new video to the videos table in the database and update the treeview to display the new data.
        """

        _validate_fields = [
            self.video_title_var.get(),
            self.video_link_var.get(),
            self.video_channel_var.get(),
            self.combo_var.get()[0],
        ]

        for validate in _validate_fields:
            if validate == "":
                messagebox.showerror(
                    title="Empty fields", message="Empty fields not allowed"
                )
                return

        # -- Query to insert videos
        self.query_insert_video = self.master.db.insert_video(
            self.video_title_var.get(),
            self.video_link_var.get(),
            self.video_channel_var.get(),
            self.combo_var.get().split(),
        )

        # -- Refresh data to display in the Treeview
        self.master.read_data()

        # Close dialog
        self.dialog.destroy()
