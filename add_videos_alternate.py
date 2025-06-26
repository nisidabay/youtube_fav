#!/usr/bin/python3
import tkinter as tk
from tkinter import messagebox
from typing import Any

import ttkbootstrap as ttk  # type:ignore
from ttkbootstrap.tooltip import ToolTip  # type:ignore

from manage_clipboard import ClipboardSupport

class AddVideos:
    def __init__(self, master) -> None:
        self.master = master
        self.categories_dialog: Any = []  # Store selected categories locally
        self.selected_categories = self.master.db._show_categories()  # To communicate with the parent/master

        # Create dialog
        self.addvideos_dialog = tk.Toplevel(self.master)
        self.addvideos_dialog.attributes("-topmost", True)
        self.addvideos_dialog.title("Add Video")
        self.addvideos_dialog.geometry(self.master.center_window(550, 350))
        self.addvideos_dialog.resizable(False, False)

        self._create_widgets()

    def _create_widgets(self) -> None:
        # ... (other code for creating widgets)

    def set_selected_categories(self, categories):
        self.selected_categories = categories  # Method to set selected categories for parent

    # ... (other methods)

class AddCategory(tk.Toplevel):
    def __init__(self, show_categories: Any, add_videos_instance: AddVideos):
        super().__init__()
        self.show_categories = show_categories
        self.add_videos_instance = add_videos_instance  # Reference to AddVideos instance

        # ... (other code for creating widgets)

    def items_selected(self) -> None:
        selected_indices = self.listbox.curselection()
        selected_categories = [self.show_categories[index] for index in selected_indices]

        # Use the reference to AddVideos instance to set selected categories locally
        self.add_videos_instance.categories_dialog = selected_categories

        # Use the reference to AddVideos instance to set selected categories for parent
        self.add_videos_instance.set_selected_categories(selected_categories)

        self.destroy()

# ... (rest of the code remains the same)

def main():
    root = tk.Tk()
    app = AddVideos(root)
    root.mainloop()

if __name__ == "__main__":
    main()
