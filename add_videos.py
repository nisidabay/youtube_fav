import tkinter as tk
from tkinter import messagebox
from typing import Any

import ttkbootstrap as ttk  # type:ignore
from ttkbootstrap.tooltip import ToolTip  # type:ignore

from manage_clipboard import ClipboardSupport


class VideoInfo(tk.Toplevel):
    """
    A dialog box for entering additional information for a video.
    """

    def __init__(self) -> None:
        super().__init__()

        self.title("Add Video")
        self.attributes("-topmost", True)
        self.geometry("550x350")
        self.resizable(False, False)

        # -- The additional information entered by the user.
        self.additional_information: str = ""

        self._create_widgets()

        # -- Enable clipboard support on the ScrolledText widget
        ClipboardSupport(self.video_info_text)

    def _create_widgets(self) -> None:
        """Widgets for the VideoInfo dialog."""

        # -- Label
        label_info = ttk.Label(self, text="Enter additional information for the link")
        label_info.pack(pady=5)

        # -- Frames
        scrolled_text_frame = ttk.Frame(self, padding=(5, 5))
        buttons_frame = ttk.Frame(self, padding=(5, 5))

        # ScrolledText
        self.video_info_text = ttk.ScrolledText(scrolled_text_frame)
        self.video_info_text.pack()

        # -- Buttons
        add_button = ttk.Button(buttons_frame, text="Add", command=self._get_info)
        add_button.pack(side=tk.LEFT, padx=5)

        ToolTip(
            add_button,
            text="Save video information or resources",
            bootstyle="danger",
        )

        close_button = ttk.Button(buttons_frame, text="Close", command=self._close)
        close_button.pack(side=tk.LEFT, padx=5)

        ToolTip(
            close_button,
            text="Close without saving video information or resources",
            bootstyle="danger",
        )

        # -- Pack frames
        buttons_frame.pack(pady=10, side=tk.BOTTOM)
        scrolled_text_frame.pack(padx=5, pady=5, side=tk.TOP)

    def _get_info(self) -> None:
        """
        Retrieve the information entered in the ScrolledText widget.
        """

        information = self.video_info_text.get("1.0", tk.END).strip()
        if len(information) > 0:
            self.additional_information = information

        # Close the VideoInfo dialog
        self._close()

    def _close(self):
        """Close the dialog without storing the information."""

        self.destroy()


class AddVideos:
    """
    A dialog box for adding new videos.
    """

    def __init__(self, master) -> None:
        """
        Initialize the AddVideos dialog box.

        Args:
            master: The create_widgets instance.
        """

        self.master = master

        # -- Store an instance of VideoInfo
        self.info_dialog: Any = None

        # -- Store an instance of AddCategory
        self.categories_dialog: Any = AddCategory

        # -- Get the available categories from the database
        self.show_categories = self.master.db._show_categories()

        # -- Create dialog
        self.addvideos_dialog = tk.Toplevel(self.master)
        self.addvideos_dialog.attributes("-topmost", True)
        self.addvideos_dialog.title("Add Video")
        self.addvideos_dialog.geometry(self.master.center_window(550, 350))
        self.addvideos_dialog.resizable(False, False)

        self._create_widgets()

    def _create_widgets(self) -> None:
        """Widgets for the AddVideos dialog."""

        # -- Label
        self.video_title_label = ttk.Label(self.addvideos_dialog, text="Title")
        self.video_title_label.pack(pady=5)

        # -- Entry and StringVar
        self.video_title_var = tk.StringVar()
        self.video_title_entry = ttk.Entry(
            self.addvideos_dialog, width=60, textvariable=self.video_title_var
        )
        self.video_title_entry.pack()
        self.video_title_entry.focus_set()

        # -- Enable clipboard support for the Entry
        ClipboardSupport(self.video_title_entry)

        # -- Label
        video_link = ttk.Label(self.addvideos_dialog, text="Link")
        video_link.pack(pady=5)

        # -- Entry and StringVar
        self.video_link_var = tk.StringVar()
        self.video_link_entry = ttk.Entry(
            self.addvideos_dialog, width=60, textvariable=self.video_link_var
        )
        self.video_link_entry.pack()

        # -- Enable clipboard support for the entry widgets
        ClipboardSupport(self.video_link_entry)

        # -- Label
        video_channel_label = ttk.Label(self.addvideos_dialog, text="Channel")
        video_channel_label.pack(pady=5)

        # -- Get the channels data
        channels = self.master.db._show_channels()

        # -- Combobox and StringVar
        self.video_channel_var = tk.StringVar(value=channels[0])
        self.cb_video_channel = ttk.Combobox(
            self.addvideos_dialog, textvariable=self.video_channel_var, values=channels
        )
        #  -- Set default value
        self.cb_video_channel.current(0)
        self.cb_video_channel.pack(pady=5)

        # -- Enable clipboard support on the widget
        ClipboardSupport(self.cb_video_channel)

        # -- Checkbutton and IntVar
        self.categories_var = tk.IntVar()
        add_categories = ttk.Checkbutton(
            self.addvideos_dialog,
            text="Add categories",
            width=12,
            variable=self.categories_var,
            bootstyle="round-toggle",
            command=self._toggle_category_dialog,
        )
        add_categories.pack(pady=5)

        # -- Checkbutton and IntVar
        self.info_var = tk.IntVar()
        add_info = ttk.Checkbutton(
            self.addvideos_dialog,
            text="Additional info",
            width=12,
            variable=self.info_var,
            bootstyle="round-toggle",
            command=self._toggle_info_dialog,
        )
        add_info.pack(pady=10)

        ToolTip(
            add_info,
            text="Add additional video information or resources",
            bootstyle="danger",
        )

        # -- Button
        add_button = ttk.Button(
            self.addvideos_dialog,
            text="Add video",
            command=self._add_video,
        )

        add_button.pack(padx=10, side=tk.LEFT, fill=tk.X, anchor=tk.CENTER, expand=True)

        ToolTip(
            add_button,
            text="Save and close",
            bootstyle="danger",
        )

        # -- Button
        close_button = ttk.Button(
            self.addvideos_dialog,
            text="Cancel",
            command=self.addvideos_dialog.destroy,
        )

        close_button.pack(
            padx=10, side=tk.LEFT, fill=tk.X, anchor=tk.CENTER, expand=True
        )

        ToolTip(
            close_button,
            text="Cancel without saving",
            bootstyle="danger",
        )

        # -- Wait until dialog is destroyed
        self.master.wait_window(self.addvideos_dialog)

    def set_selected_categories(self, categories) -> None:
        """Access the selected categories from the class instance"""

        self.selected_categories = categories

    def _toggle_category_dialog(self) -> None:
        """Toggle the Category info dialog."""

        # Pass master to AddCategory
        self.categories_dialog = (
            AddCategory(self.show_categories, self)
            if self.categories_var.get() == 1
            else ""
        )

        self.categories_var.set(0)

    def _toggle_info_dialog(self) -> None:
        """Toggle the Additional info dialog."""

        self.info_dialog = VideoInfo() if self.info_var.get() == 1 else ""
        self.info_var.set(0)

    def _add_video(self) -> None:
        """
        Validate the video details and add the new video to the database.
        Refreshes the video information in the Treeview, and closes the dialog.
        """

        _fields_to_validate = [
            self.video_title_var.get(),
            self.video_link_var.get(),
            self.video_channel_var.get(),
        ]

        for validate in _fields_to_validate:
            if validate == "" or not isinstance(validate, str):
                messagebox.showerror(title="Error", message="Empty fields not allowed")
                return

        try:
            if len(self.categories_dialog) == 1:  # one category selected
                self.video_id = self.master.db.insert_video(
                    self.video_title_var.get(),
                    self.video_link_var.get(),
                    self.video_channel_var.get(),
                    self.categories_dialog[0][0],
                )
            elif len(self.categories_dialog) > 1:  # more categories selected
                self.video_id = self.master.db.insert_video(
                    self.video_title_var.get(),
                    self.video_link_var.get(),
                    self.video_channel_var.get(),
                    None,
                )
                self.master.db.insert_category(self.categories_dialog, self.video_id)
        except TypeError:
            messagebox.showerror(title="Error", message="Must select a category")
            return

        if self._check_video_info():
            self.add_video_info(self.video_id)

        self.master.update_data(query="all")

        messagebox.showinfo(
            title="Video added",
            message="New link added",
        )

        self.addvideos_dialog.destroy()

    def add_video_info(self, video_id: int) -> None:
        """
        Add video information to the database.

        Args: video_id:int. The video_id to link the information to.
        """

        self.info_id = self.master.db.insert_info(
            self.info_dialog.additional_information
        )
        self.master.db.insert_video_info(
            self.video_id,
            self.info_id,
        )

    def _check_video_info(self) -> bool:
        """
        Check if the video has additional information.

        Returns:
            bool: True if the video has additional information, False otherwise.
        """

        if self.info_dialog.additional_information:
            self.info_var.set(0)
            return True
        self.info_var.set(0)
        return False


class AddCategory(tk.Toplevel):
    """
    A dialog box for selecting categories.

    Args:
        show_categories: The list of available categories.
        add_videos_instance: The list of selected categories.
    """

    def __init__(self, show_categories: Any, add_videos_instance: Any):
        super().__init__()
        self.show_categories = show_categories
        self.add_videos_instance: Any = add_videos_instance

        self.title("Select category")
        self.geometry("300x200")
        self.attributes("-topmost", True)
        self.resizable(False, False)

        self.selected_categories = []
        self.buttons_frame = ttk.Frame(self)
        self.buttons_frame.pack(side=tk.BOTTOM)

        self.var = tk.Variable(value=self.show_categories)

        self.listbox = tk.Listbox(
            self, listvariable=self.var, height=6, selectmode=tk.EXTENDED
        )
        self.listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar = tk.Scrollbar(self, command=self.listbox.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.listbox.config(yscrollcommand=scrollbar.set)

        add_button = ttk.Button(
            self.buttons_frame, text="Add", command=self.items_selected
        )
        add_button.pack(side=tk.LEFT, padx=5)
        ToolTip(
            add_button,
            text="Add selected categories",
            bootstyle="danger",
        )

        close_button = ttk.Button(self.buttons_frame, text="Close", command=self._close)
        close_button.pack(side=tk.LEFT, padx=5)
        ToolTip(
            close_button,
            text="Close dialog",
            bootstyle="danger",
        )

    def items_selected(self) -> None:
        """Callback function for handling Listbox selection."""
        selected_indices = self.listbox.curselection()
        selected_categories = [
            self.show_categories[index] for index in selected_indices
        ]
        self.add_videos_instance.categories_dialog = selected_categories
        self.add_videos_instance.set_selected_categories(selected_categories)
        self.destroy()

    def _close(self) -> None:
        """Close the dialog without adding categories."""
        self.destroy()
