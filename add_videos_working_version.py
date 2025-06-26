import tkinter as tk
from tkinter import messagebox
from typing import Any

import ttkbootstrap as ttk  # type:ignore
from ttkbootstrap.tooltip import ToolTip  # type:ignore

from manage_clipboard import ClipboardSupport


class VideoInfo(tk.Toplevel):
    """
    A dialog box for entering additional information for a video.

    Attributes:
        additional_information (str): The additional information entered by the user.
    """

    def __init__(self) -> None:
        """Initialize the VideoInfo dialog box."""
        super().__init__()

        self.title("Add Video")
        self.attributes("-topmost", True)
        self.geometry("550x350")
        self.resizable(False, False)
        self.additional_information: str = ""
        self._create_widgets()

        # Enable clipboard support on the ScrolledText widget
        ClipboardSupport(self.video_info_text)

    def _create_widgets(self) -> None:
        """Create the widgets for the VideoInfo dialog."""
        # Label
        label_info = ttk.Label(self, text="Enter additional information for the link")
        label_info.pack(pady=5)

        # Frames
        scrolled_text_frame = ttk.Frame(self, padding=(5, 5))
        buttons_frame = ttk.Frame(self, padding=(5, 5))

        # ScrolledText
        self.video_info_text = ttk.ScrolledText(scrolled_text_frame)
        self.video_info_text.pack()

        # Buttons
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

        # Display buttons
        buttons_frame.pack(pady=10, side=tk.BOTTOM)
        scrolled_text_frame.pack(padx=5, pady=5, side=tk.TOP)

    def _get_info(self) -> None:
        """
        Retrieve the information entered in the ScrolledText widget.

        Returns:
            The text entered in the ScrolledText widget.
        """
        additional_information = self.video_info_text.get("1.0", tk.END).strip()
        if len(additional_information) > 0:
            self.additional_information = self.video_info_text.get("1.0", tk.END)

        # Close the VideoInfo dialog
        self._close()

    def _close(self):
        """Close the dialog without storing the information."""
        # Close the VideoInfo dialog
        self.destroy()


class AddVideos:
    """
    A dialog box for adding new videos.

    Args:
        master: The master create_widgets instance.
    """

    def __init__(self, master) -> None:
        """
        Initialize the AddVideos dialog box.

        Args:
            master: The master create_widgets instance.
        """
        self.master = master
        # Store an instance of VideoInfo
        self.info_dialog: Any = None
        self.categories_dialog: Any = []
        # Get the available categories from the database
        self.show_categories = self.master.db._show_categories()

        # Create dialog
        self.addvideos_dialog = tk.Toplevel(self.master)
        self.addvideos_dialog.attributes("-topmost", True)
        self.addvideos_dialog.title("Add Video")
        self.addvideos_dialog.geometry(self.master.center_window(550, 350))
        self.addvideos_dialog.resizable(False, False)

        self._create_widgets()

    def _create_widgets(self) -> None:
        """Create the widgets for the AddVideos dialog."""
        # video_title Label
        self.video_title_label = ttk.Label(self.addvideos_dialog, text="Title")
        self.video_title_label.pack(pady=5)

        # video_title Entry
        self.video_title_var = tk.StringVar()
        self.video_title_entry = ttk.Entry(
            self.addvideos_dialog, width=60, textvariable=self.video_title_var
        )
        self.video_title_entry.pack()
        self.video_title_entry.focus_set()
        # Enable clipboard support for the entry widgets
        ClipboardSupport(self.video_title_entry)

        # video_link Label
        video_link = ttk.Label(self.addvideos_dialog, text="Link")
        video_link.pack(pady=5)

        # video_link Entry
        self.video_link_var = tk.StringVar()
        self.video_link_entry = ttk.Entry(
            self.addvideos_dialog, width=60, textvariable=self.video_link_var
        )
        self.video_link_entry.pack()
        # Enable clipboard support for the entry widgets
        ClipboardSupport(self.video_link_entry)

        # video_channel_label
        video_channel_label = ttk.Label(self.addvideos_dialog, text="Channel")
        video_channel_label.pack(pady=5)

        # video_channel Combobox
        channels = self.master.db._show_channels()

        # video_channel_var
        self.video_channel_var = tk.StringVar(value=channels[0])

        self.cb_video_channel = ttk.Combobox(
            self.addvideos_dialog, textvariable=self.video_channel_var, values=channels
        )
        # Enable clipboard support on the widget
        ClipboardSupport(self.cb_video_channel)

        # Set default value
        self.cb_video_channel.current(0)
        self.cb_video_channel.pack(pady=5)

        # video_categories Combobox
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

        # add_info Checkbutton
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

        # add_button Button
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

        # close_button Button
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

        # Wait until dialog is destroyed
        self.master.wait_window(self.addvideos_dialog)

    def _toggle_category_dialog(self) -> None:
        """Toggle the Category info dialog."""

        if self.categories_var.get() == 1:
            self.categories_dialog = AddCategory(
                self.show_categories, self.categories_dialog
            )

        self.categories_var.set(0)

    def _toggle_info_dialog(self) -> None:
        """Toggle the Additional info dialog."""
        self.info_dialog = VideoInfo() if self.info_var.get() == 1 else ""
        self.info_var.set(0)

    def _add_video(self) -> None:
        """
        Validate the video details and add the new video to the database.

        If all details are valid, it inserts the video into the 'videos_table'
        in the database, refreshes the video information in the Treeview,
        and closes the dialog.
        """
        _fields_to_validate = [
            self.video_title_var.get(),
            self.video_link_var.get(),
            self.video_channel_var.get(),
        ]

        for validate in _fields_to_validate:
            if validate == "" or not isinstance(validate, str):
                messagebox.showerror(
                    title="Empty fields", message="Empty fields not allowed"
                )
                return

        try:
            if not self.master.categories_dialog:
                messagebox.showerror(title="Error", message="Must select a category")
                return
        except AttributeError:
            messagebox.showerror(title="Error", message="Must select a category")
            return

        messagebox.showinfo(title="CATEGORIES", message="CATEGORIES")
        if len(self.master.categories_dialog) == 1:
            self.video_id = self.master.db.insert_video(
                self.video_title_var.get(),
                self.video_link_var.get(),
                self.video_channel_var.get(),
                self.master.categories_dialog[0][0],
            )
        elif len(self.master.categories_dialog) > 1:
            messagebox.showinfo(title="MORE CATEGORIES", message="MORE CATEGORIES")
            self.video_id = self.master.db.insert_video(
                self.video_title_var.get(),
                self.video_link_var.get(),
                self.video_channel_var.get(),
                None,
            )
            messagebox.showinfo(title="video_id", message=f"{self.video_id}")
            self.master.db.insert_category(self.master.categories_dialog, self.video_id)

        if self._check_video_info():
            self.info_id = self.master.db.insert_info(
                self.info_dialog.additional_information
            )
            self.master.db.insert_video_info(
                self.video_id,
                self.info_id,
            )

        self.master.update_data(query="all")

        messagebox.showinfo(
            title="Video added",
            message="New video has been added",
        )

        self.addvideos_dialog.destroy()

    def _check_video_info(self) -> bool:
        """
        Check if the video has additional information.

        Returns:
            bool: True if the video has additional information, False otherwise.
        """
        if (
            hasattr(self.info_dialog, "additional_information")
            and self.info_dialog.additional_information
        ):
            self.info_var.set(0)
            return True
        self.info_var.set(0)
        return False


class AddCategory(tk.Toplevel):
    """
    A dialog box for selecting categories.

    Args:
        show_categories: The list of available categories.
        categories_dialog: The list of selected categories.
    """

    def __init__(self, show_categories: Any, categories_dialog: Any):
        super().__init__()
        self.show_categories = show_categories
        self.categories_dialog: Any = categories_dialog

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
        self.master.categories_dialog = selected_categories
        self.destroy()

    def _close(self) -> None:
        """Close the dialog without adding categories."""
        self.destroy()
