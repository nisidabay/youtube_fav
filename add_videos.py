#!/usr/bin/env python3
import tkinter as tk
from tkinter import messagebox
import ttkbootstrap as ttk  # type:ignore
from ttkbootstrap.tooltip import ToolTip  # type:ignore
from manage_clipboard import ClipboardSupport
from typing import Any


class VideoInfo(tk.Toplevel):
    """A dialog box for entering additional information for a video."""

    def __init__(self) -> None:
        """Initialize the VideoInfo dialog box."""
        super().__init__()

        self.title("Add Video")
        self.attributes("-topmost", True)
        self.geometry("550x400")
        self.resizable(False, False)
        self.additional_information: str
        self._create_widgets()

        # -- Enable clipboard support on the widget
        ClipboardSupport(self.video_info_text)

    def _create_widgets(self) -> None:
        """Create the widgets for the VideoInfo dialog."""
        label_info = ttk.Label(
            self, text="Additional information for the video")
        label_info.pack(pady=5)

        scrolled_text_frame = ttk.Frame(self, padding=(5, 5))
        buttons_frame = ttk.Frame(self, padding=(5, 5))

        self.video_info_text = ttk.ScrolledText(scrolled_text_frame)
        self.video_info_text.pack()

        add_button = ttk.Button(
            buttons_frame, text="Add", command=self._get_info)
        add_button.pack(side=tk.LEFT, padx=5)

        ToolTip(
            add_button,
            text="Save video information or resources",
            bootstyle="danger",
        )

        close_button = ttk.Button(
            buttons_frame, text="Close", command=self._cancel)
        close_button.pack(side=tk.LEFT, padx=5)

        ToolTip(
            close_button,
            text="Close without saving video information or resources",
            bootstyle="danger",
        )

        buttons_frame.pack(pady=10)
        scrolled_text_frame.pack(padx=5, pady=5)

    def _get_info(self) -> None:
        """
        Retrieve the additional information entered in the ScrolledText widget.

        Returns:
            The text entered in the ScrolledText widget.
        """
        additional_information = self.video_info_text.get(
            "1.0", tk.END).strip()
        if len(additional_information) > 0:
            self.additional_information = self.video_info_text.get(
                "1.0", tk.END)

        # -- Close the VideoInfo dialog
        self.destroy()

    def _cancel(self):
        """Close the dialog without storing the information."""
        # -- Close the VideoInfo dialog
        self.destroy()


class AddVideos:
    """A dialog box allowing users to add new videos to the database."""

    def __init__(self, master) -> None:
        """
        Initialize the AddVideos dialog box.

        Args:
            master: The master create_widgets.py instance.
                    It has some methods that we need.
        """
        self.master = master
        self.info_dialog: Any = None
        self.selected_categories: list[str] = []

        # -- Create dialog
        self.addvideos_dialog = tk.Toplevel(self.master)
        self.addvideos_dialog.attributes("-topmost", True)
        self.addvideos_dialog.title("Add Video")
        self.addvideos_dialog.geometry(self.master.center_window(550, 450))
        self.addvideos_dialog.resizable(False, False)

        self._create_widgets()

    def _create_widgets(self) -> None:
        """Create the widgets for the AddVideos dialog"""
        # -- video_title Label
        self.video_title_label = ttk.Label(self.addvideos_dialog, text="Title")
        self.video_title_label.pack(pady=5)

        # -- video_title Entry
        self.video_title_var = tk.StringVar()
        self.video_title_entry = ttk.Entry(
            self.addvideos_dialog, width=60, textvariable=self.video_title_var
        )
        self.video_title_entry.pack()
        self.video_title_entry.focus_set()
        # -- Enable clipboard support for the entry widgets
        ClipboardSupport(self.video_title_entry)

        # -- video_link Label
        video_link = ttk.Label(self.addvideos_dialog, text="Link")
        video_link.pack(pady=5)

        # --video_link Entry
        self.video_link_var = tk.StringVar()
        self.video_link_entry = ttk.Entry(
            self.addvideos_dialog, width=60, textvariable=self.video_link_var
        )
        self.video_link_entry.pack()
        # -- Enable clipboard support for the entry widgets
        ClipboardSupport(self.video_link_entry)

        # --video_channel_label
        video_channel_label = ttk.Label(self.addvideos_dialog, text="Channel")
        video_channel_label.pack(pady=5)

        # -- video_channel Combobox
        channels = self.master.db._show_channels()
        # --video_channel Entry
        self.video_channel_var = tk.StringVar(value=channels[0])

        self.cb_video_channel = ttk.Combobox(
            self.addvideos_dialog, textvariable=self.video_channel_var, values=channels
        )
        # -- Enable clipboard support on the widget
        ClipboardSupport(self.cb_video_channel)

        # Set default value
        self.cb_video_channel.current(0)
        self.cb_video_channel.pack(pady=5)

        # --video_categories Label
        video_categories_label = ttk.Label(
            self.addvideos_dialog, text="Categories (select multiple)")
        video_categories_label.pack(pady=5)

        # --video_categories Listbox with scrollbar for multiple selection
        categories_frame = ttk.Frame(self.addvideos_dialog)
        categories_frame.pack(pady=5)
        
        categories = self.master.db._show_categories()
        self.categories_listbox = tk.Listbox(
            categories_frame, 
            selectmode=tk.MULTIPLE, 
            height=6,
            width=50
        )
        
        scrollbar = ttk.Scrollbar(categories_frame, orient=tk.VERTICAL, command=self.categories_listbox.yview)
        self.categories_listbox.configure(yscrollcommand=scrollbar.set)
        
        for category in categories:
            self.categories_listbox.insert(tk.END, category.strip())
        
        self.categories_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # --add_info Checkbutton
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

        # --add_button Button
        add_button = ttk.Button(
            self.addvideos_dialog,
            text="Add video",
            command=self._add_video,
        )

        add_button.pack(padx=10, side=tk.LEFT, fill=tk.X,
                        anchor=tk.CENTER, expand=True)

        ToolTip(
            add_button,
            text="Save and close",
            bootstyle="danger",
        )

        # --close_button Button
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
        # -- Get selected categories from listbox
        selected_indices = self.categories_listbox.curselection()
        if not selected_indices:
            messagebox.showerror(
                title="No category selected", 
                message="Please select at least one category"
            )
            return
        
        self.selected_categories = [
            self.categories_listbox.get(i) for i in selected_indices
        ]
        
        _fields_to_validate = [
            self.video_title_var.get(),
            self.video_link_var.get(),
            self.video_channel_var.get(),
        ] + self.selected_categories

        for validate in _fields_to_validate:
            if validate == "" or not isinstance(validate, str):
                messagebox.showerror(
                    title="Empty fields", message="Empty fields not allowed"
                )
                return

        # -- Insert video in the database with multiple categories
        self.video_id = self.master.db.insert_video(
            self.video_title_var.get(),
            self.video_link_var.get(),
            self.video_channel_var.get(),
            self.selected_categories,
        )
        # -- The video contains additional information
        if self._check_video_info():
            # -- Insert additional information in the database
            self.info_id = self.master.db.insert_info(
                self.info_dialog.additional_information
            )
            # -- Link video and info in the database
            self.master.db.insert_video_info(
                self.video_id,
                self.info_id,
            )

        # -- Refresh and display the new video in the Treeview
        self.master.update_data(query="all")

        # -- Video added
        messagebox.showinfo(
            title="Video added",
            message="New video has been added",
        )
        # -- Close AddVideos dialog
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
