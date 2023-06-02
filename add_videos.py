import tkinter as tk
from tkinter import messagebox, Menu
import ttkbootstrap as ttk
import contextlib


class AddVideos:
    """
    A dialog box allowing users to add new videos to the database.

    Attributes:
        master: The parent tkinter widget from create_widgets.py
        dialog: The tkinter dialog box for inputting new video details.
        video_title: The tkinter StringVar storing the inputted video title.
        video_link: The tkinter StringVar storing the inputted video link.
        video_channel: The tkinter StringVar storing the inputted video channel.
        category_var: The tkinter StringVar storing the selected video category.

    Methods:
        __init__: Initializes the AddVideos dialog box.
        _add_video: Validates the inputted video details and adds the new video
                    to the 'videos_table' in the database if all details are valid.
        enable_clipboard: Enables clipboard operations on the Entry widgets.
        show_popup_menu: Displays the popup menu when right-clicked on an Entry widget.
        copy: Copies the selected text to the clipboard.
        cut: Cuts the selected text and copies it to the clipboard.
        paste: Pastes the clipboard content at the cursor position in the widget.
    """

    def __init__(self, master) -> None:
        """
        Initializes the AddVideos dialog box.

        Args:
            master: The parent tkinter widget from create_widgets.py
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

        # --video_categories Combobox
        categories = self.master.db._show_categories()
        self.category_var = tk.StringVar(value=categories[0])

        self.cb_video_categories = ttk.Combobox(
            self.dialog, textvariable=self.category_var, values=categories
        )
        self.cb_video_categories.pack(pady=5)
        # DEBUG
        # messagebox.showinfo(
        #     "", message=f"add_videos getting categories:{self.category_var.get()}"
        # )
        add_button = ttk.Button(
            self.dialog,
            text="Add video",
            command=self._add_video,
        )
        add_button.pack(
            pady=10, padx=10, side=tk.LEFT, fill=tk.X, anchor=tk.CENTER, expand=True
        )

        close_button = ttk.Button(
            self.dialog,
            text="Close",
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

    def _add_video(self):
        """
        Validates the inputted video details and adds the new video to the
        'vide os_table' in the database if all details are valid.
        """
        _validate_fields = [
            self.video_title_var.get(),
            self.video_link_var.get(),
            self.video_channel_var.get(),
            self.category_var.get(),
        ]
        # DEBUG
        # messagebox.showinfo("", message=f"add video:{self.category_var.get()}")
        for validate in _validate_fields:
            if validate == "" or not isinstance(validate, str):
                messagebox.showerror(
                    title="Empty fields", message="Empty fields not allowed"
                )
                return

        # Insert videos
        self.master.db.insert_video(
            self.video_title_var.get(),
            self.video_link_var.get(),
            self.video_channel_var.get(),
            self.category_var.get(),
        )
        # DEBUG
        # messagebox.showinfo("", message=f"inserted video:{self.category_var.get()}")

        # Refresh the new video information in the Treeview
        self.master.read_data(query="all")

        # Close dialog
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
                # Delete the selected text
                self.widget.delete("sel.first", "sel.last")
                # Insert the clipboard content at the current cursor position
                self.widget.insert("insert", clipboard_text)
