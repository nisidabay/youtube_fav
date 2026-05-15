#!/usr/bin/env python3
import tkinter as tk
import ttkbootstrap as ttk  # type:ignore
from tkinter import messagebox
from tkinter.scrolledtext import ScrolledText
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
        self.geometry("550x350")
        self.resizable(False, False)
        self.additional_information = ""
        self._create_widgets()

        # -- Enable clipboard support on the widget
        ClipboardSupport(self.video_info_text)

    def _create_widgets(self) -> None:
        """Create the widgets for the VideoInfo dialog."""
        label_info = ttk.Label(self, text="Additional information for the video")
        label_info.pack(pady=5)

        # -- Create the frames
        scrolled_text_frame = ttk.Frame(self, padding=(5, 5))
        buttons_frame = ttk.Frame(self, padding=(5, 5))

        # -- ScrolledText
        self.video_info_text = ScrolledText(scrolled_text_frame)
        self.video_info_text.pack()

        # -- Buttons
        add_button = ttk.Button(buttons_frame, text="Add", command=self._get_info)
        add_button.pack(side=tk.LEFT, padx=5)

        ToolTip(
            add_button,
            text="Save video information or resources",
            bootstyle="danger",
        )

        close_button = ttk.Button(buttons_frame, text="Close", command=self._cancel)
        close_button.pack(side=tk.LEFT, padx=5)

        ToolTip(
            close_button,
            text="Close without saving video information or resources",
            bootstyle="danger",
        )

        # -- Pack the frames
        buttons_frame.pack(pady=10)
        scrolled_text_frame.pack(padx=5, pady=5)

    def _get_info(self) -> None:
        """
        Retrieve the additional information entered in the ScrolledText widget.

        Returns:
            The text entered in the ScrolledText widget.
        """
        self.additional_information = self.video_info_text.get("1.0", tk.END).strip()
        if len(self.additional_information) > 0:
            self.additional_information = self.video_info_text.get("1.0", tk.END)

        # -- Close the VideoInfo dialog
        self.destroy()

    def _cancel(self) -> None:
        """Close the dialog without storing the information."""
        # -- Close the VideoInfo dialog
        self.destroy()


class ModifyVideos:
    """A dialog box allowing users to modify videos in the database."""

    def __init__(self, master, video_data: list) -> None:
        """
        Initialize the ModifyVideos dialog box.

        Args:
            master: The master create_widgets.py script.
                    It has some methods that we need.
            video_data: List with the video data extracted from the Treeview.
        """
        self.master = master
        self.video_data = video_data
        self.info_dialog = Any
        self.video_info = None
        self.video_id = self.video_data[0]["video_id"]

        # -- Create dialog
        self.modifyvideos_dialog = tk.Toplevel(self.master)
        self.modifyvideos_dialog.attributes("-topmost", True)
        self.modifyvideos_dialog.title("Modify Video")
        self.modifyvideos_dialog.geometry(self.master.center_window(550, 350))
        self.modifyvideos_dialog.resizable(False, False)

        self._create_widgets()

    def _create_widgets(self) -> None:
        """
        Create the widgets for the ModifyVideos dialog.

        Populate the widgets with the video_data extracted from the Treeview.
        """
        # -- video_title Label
        self.video_title_label = ttk.Label(self.modifyvideos_dialog, text="Title")
        self.video_title_label.pack(pady=5)

        # -- video_title Entry
        self.video_title = tk.StringVar(value=self.video_data[0]["title"])

        self.video_title_entry = ttk.Entry(
            self.modifyvideos_dialog, width=60, textvariable=self.video_title
        )
        self.video_title_entry.pack()
        self.video_title_entry.focus_set()
        # -- Enable clipboard support on the widget
        ClipboardSupport(self.video_title_entry)

        # -- video_link Label
        video_link_label = ttk.Label(self.modifyvideos_dialog, text="Link")
        video_link_label.pack(pady=5)

        # --video_link Entry
        self.video_link = tk.StringVar(value=self.video_data[0]["link"])

        self.video_link_entry = ttk.Entry(
            self.modifyvideos_dialog, width=60, textvariable=self.video_link
        )
        self.video_link_entry.pack()
        # -- Enable clipboard support on the widget
        ClipboardSupport(self.video_link_entry)

        # --video_channel_label
        video_channel_label = ttk.Label(self.modifyvideos_dialog, text="Channel")
        video_channel_label.pack(pady=5)

        # --video_channel Combobox
        # --get the video channel as a string
        self.video_channel_var = tk.StringVar(value=self.video_data[0]["channel"])

        # --store all the channels avaiable
        channels = self.master.db._show_channels()
        self.cb_video_channels = ttk.Combobox(
            self.modifyvideos_dialog,
            textvariable=self.video_channel_var,
            values=channels,
        )
        self.cb_video_channels.pack(pady=5)

        # -- Enable clipboard support on the widget
        ClipboardSupport(self.cb_video_channels)

        # --video_categories Label
        video_categories_label = ttk.Label(self.modifyvideos_dialog, text="Categories (select multiple)")
        video_categories_label.pack(pady=5)

        # --video_categories Listbox with scrollbar for multiple selection
        categories_frame = ttk.Frame(self.modifyvideos_dialog)
        categories_frame.pack(pady=5)
        
        # --store all the categories available
        categories = self.master.db._show_categories()
        self.categories_listbox = tk.Listbox(
            categories_frame, 
            selectmode=tk.MULTIPLE, 
            height=6,
            width=50
        )
        
        scrollbar = ttk.Scrollbar(categories_frame, orient=tk.VERTICAL, command=self.categories_listbox.yview)
        self.categories_listbox.configure(yscrollcommand=scrollbar.set)
        
        # -- Get current video categories
        current_categories = self.video_data[0]["categories"]
        
        for idx, category in enumerate(categories):
            self.categories_listbox.insert(tk.END, category.strip())
            # Pre-select categories that belong to this video
            if category.strip() in current_categories:
                self.categories_listbox.selection_set(idx)
        
        self.categories_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # --add_info Checkbutton
        self.info_var = tk.BooleanVar()
        add_info = ttk.Checkbutton(
            self.modifyvideos_dialog,
            text="Additional info",
            width=12,
            variable=self.info_var,
            bootstyle="round-toggle",
            command=self.toggle_info_dialog,
        )
        add_info.pack(pady=10)

        ToolTip(
            add_info,
            text="Add additional video information or resources",
            bootstyle="danger",
        )

        # --add_button Button
        add_button = ttk.Button(
            self.modifyvideos_dialog, text="Save changes", command=self._save_values
        )
        add_button.pack(padx=10, side=tk.LEFT, fill=tk.X, anchor=tk.CENTER, expand=True)

        ToolTip(
            add_button,
            text="Save and close",
            bootstyle="danger",
        )

        # --close_button Button
        close_button = ttk.Button(
            self.modifyvideos_dialog,
            text="Cancel",
            command=self.modifyvideos_dialog.destroy,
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
        self.master.wait_window(self.modifyvideos_dialog)

    def toggle_info_dialog(self) -> None:
        """Toggle the Additional info dialog."""
        self.info_dialog = VideoInfo() if self.info_var.get() == True else False

        self.video_info = self.master.db.get_info_text(self.video_id)
        if self.info_dialog and self.video_info:
            self.info_dialog.video_info_text.insert(tk.END, self.video_info)

        self.info_var.set(False)

    def _save_values(self) -> None:
        """
        Show the values of the current video

        """
        if self._validate_fields():
            self._update_values()

    def _update_values(self) -> None:
        """
        Update the values of the current video in the database.
        """
        title: str = self.video_title.get()
        link: str = self.video_link.get()
        channel: str = self.video_channel_var.get()
        
        # Get selected categories from listbox
        selected_indices = self.categories_listbox.curselection()
        if not selected_indices:
            messagebox.showerror(
                title="No category selected", 
                message="Please select at least one category"
            )
            return
        
        categories = [self.categories_listbox.get(i) for i in selected_indices]

        self.master.db.update_video(self.video_id, title, link, channel, categories)

        # Update, Insert, Delete information
        if self._check_video_info():
            self.info_id = self.master.db.get_info_id(self.video_id)
            if self.info_id is None:
                self._insert_video_information()
            elif self.info_id:
                self.master.db.delete_video_info(self.video_id)
                self.master.db.delete_info(self.info_id)
                self._insert_video_information()
        else:
            self.master.db.delete_video_info(self.video_id)

        # -- Refresh and display the new video in the Treeview
        self.master.update_data(query="all")

        # -- Video modified
        messagebox.showinfo(
            title="Information modified",
            message="The video information has been modified",
        )
        # -- Close AddVideos dialog
        self.modifyvideos_dialog.destroy()

    def _insert_video_information(self) -> None:
        """
        Insert the additional information for the video into the database.
        """
        info_text = self.info_dialog.additional_information  # type:ignore
        self.info_id = self.master.db.insert_info(info_text)
        if self.info_id:
            # -- Link video and info in the database
            self.master.db.insert_video_info(self.video_id, self.info_id)

    def _validate_fields(self) -> bool:
        """
        Validate the video details before inserting into "video_table".

        Returns:
            bool: True if all fields are valid, False otherwise.
        """
        # Check categories first
        selected_indices = self.categories_listbox.curselection()
        if not selected_indices:
            messagebox.showerror(
                title="No category selected", 
                message="Please select at least one category"
            )
            return False
        
        fields_to_validate = [
            self.video_title.get(),
            self.video_link.get(),
            self.video_channel_var.get(),
        ]

        for field in fields_to_validate:
            if field == "":
                messagebox.showerror(
                    title="Empty fields", message="Empty field not allowed"
                )
                return False

        return True

    def _check_video_info(self) -> bool:
        """
        Check if the video has additional information.

        Returns:
            bool: True if the video has additional information, False otherwise.
        """
        if (
            hasattr(self.info_dialog, "additional_information")
            and self.info_dialog.additional_information  # type:ignore
        ):
            self.info_var.set(False)
            return True
        self.info_var.set(False)
        return False
