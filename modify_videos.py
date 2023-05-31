import tkinter as tk
import ttkbootstrap as ttk
from tkinter import Menu
import contextlib


class ModifyVideos:
    """Class to modify videos.

    This class creates a tkinter dialog box where users can modify existing video
    details. The dialog box displays the current details of the video, including
    title, link, channel, and category. Users can edit these details and save the
    changes to update the video record in the database.

    Attributes:
        master: The parent tkinter widget.
        dialog: The tkinter dialog box for modifying video details.
        video_title_label: The label widget displaying the title label.
        video_title: The tkinter StringVar storing the video title.
        video_title_entry: The entry widget for editing the video title.
        video_link: The tkinter StringVar storing the video link.
        video_link_entry: The entry widget for editing the video link.
        video_channel: The tkinter StringVar storing the video channel.
        video_channel_entry: The entry widget for editing the video channel.
        video_categories_label: The label widget displaying the category label.
        video_categories: The combobox widget for selecting the video category.
        combo_var: The tkinter StringVar storing the selected video category.

    Methods:
        __init__: Initializes the ModifyVideos dialog box.
        _get_new_values: Modifies the existing video record in the database with
            the new data entered by the user.
        enable_clipboard: Enables clipboard operations on the Entry widgets.
        show_popup_menu: Displays the popup menu when right-clicked on an Entry widget.
        copy: Copies the selected text to the clipboard.
        cut: Cuts the selected text and copies it to the clipboard.
        paste: Pastes the clipboard content at the cursor position in the widget.
    """

    def __init__(self, master, video_data: list) -> None:
        """
        Initializes the ModifyVideos dialog box.

        Args:
            master: The parent tkinter widget.
            video_data: List with the video data extracted from the Treeview.
        """
        self.master = master

        self.dialog = tk.Toplevel(self.master)
        self.dialog.title("Modify Video")
        self.dialog.geometry(self.master.center_window(550, 350))
        self.dialog.resizable(False, False)

        self.video_title_label = ttk.Label(self.dialog, text="Title")
        self.video_title_label.pack(pady=5)

        self.video_title = tk.StringVar(value=video_data[0]["title"])
        self.video_title_entry = ttk.Entry(
            self.dialog, width=60, textvariable=self.video_title
        )
        self.video_title_entry.pack()
        self.video_title_entry.focus_set()

        video_link_label = ttk.Label(self.dialog, text="Link")
        video_link_label.pack(pady=5)

        self.video_link = tk.StringVar(value=video_data[0]["link"])
        self.video_link_entry = ttk.Entry(
            self.dialog, width=60, textvariable=self.video_link
        )
        self.video_link_entry.pack()

        video_channel_label = ttk.Label(self.dialog, text="Channel")
        video_channel_label.pack(pady=5)

        self.video_channel = tk.StringVar(value=video_data[0]["channel"])
        self.video_channel_entry = ttk.Entry(
            self.dialog, width=30, textvariable=self.video_channel
        )
        self.video_channel_entry.pack()

        video_categories_label = ttk.Label(self.dialog, text="Category")
        video_categories_label.pack(pady=5)

        categories = self.master.db._show_categories()
        self.combo_var = tk.StringVar(value=video_data[0]["categories"])
        self.video_categories = ttk.Combobox(
            self.dialog, textvariable=self.combo_var, values=categories
        )
        self.video_categories.pack(pady=5)

        add_button = ttk.Button(
            self.dialog,
            text="Save changes",
            command=lambda: self._get_new_values(video_data[0]["video_id"]),
        )
        add_button.pack(
            pady=10, padx=10, side=tk.LEFT, fill=tk.X, anchor=tk.CENTER, expand=True
        )

        close_button = ttk.Button(
            self.dialog,
            text="Cancel",
            command=self.dialog.destroy,
        )
        close_button.pack(
            padx=10, side=tk.LEFT, fill=tk.X, anchor=tk.CENTER, expand=True
        )

        self.video_title_entry.focus_set()

        # Enable clipboard operations on Entry widgets
        self.enable_clipboard()

        # Wait until dialog is destroyed
        self.master.wait_window(self.dialog)

    def _get_new_values(self, video_id) -> None:
        """
        Modifies an existing video record in the database with the new data entered by the user.

        Args:
            video_id (int): The ID of the video record to modify.
        """
        title = self.video_title.get()
        link = self.video_link.get()
        channel = self.video_channel.get()
        category = self.combo_var.get()

        self.master.db.update_video(video_id, title, link, channel, category)
        self.master.read_data(query="all")

        self.dialog.destroy()

    def enable_clipboard(self) -> None:
        """
        Enables clipboard operations on the Entry widgets.
        """
        self.popup_menu = Menu(self.dialog, tearoff=0)
        self.popup_menu.add_command(label="Copy", command=self.copy)
        self.popup_menu.add_command(label="Cut", command=self.cut)
        self.popup_menu.add_command(label="Paste", command=self.paste)

        # Bind the right-click event to Entry widgets
        self.video_title_entry.bind("<Button-3>", self.show_popup_menu)
        self.video_link_entry.bind("<Button-3>", self.show_popup_menu)
        self.video_channel_entry.bind("<Button-3>", self.show_popup_menu)

    def show_popup_menu(self, event) -> None:
        """
        Displays the popup menu when right-clicked on an Entry widget.

        Args:
            event: The event object containing information about the event.
        """
        self.widget = event.widget

        # Set the focus to the widget
        self.widget.focus_set()

        # Display the popup menu
        self.popup_menu.post(event.x_root, event.y_root)

    def copy(self) -> None:
        """
        Copies the selected text to the clipboard.
        """
        # Get the selected text
        selected_text = self.widget.selection_get()

        # Set the selected text to the clipboard
        self.master.clipboard_clear()
        self.master.clipboard_append(selected_text)

    def cut(self) -> None:
        """
        Cuts the selected text and copies it to the clipboard.
        """
        self.copy()

        # Delete the selected text
        self.widget.delete("sel.first", "sel.last")

    def paste(self) -> None:
        """
        Pastes the clipboard content at the cursor position in the widget.
        """
        with contextlib.suppress(tk.TclError):
            if clipboard_text := self.master.clipboard_get():
                # Insert the clipboard content at the currentcursor position
                self.widget.insert("insert", clipboard_text)
