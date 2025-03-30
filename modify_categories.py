#!/usr/bin/env python3

import tkinter as tk
import ttkbootstrap as ttk  # type:ignore
from tkinter import messagebox
from typing import Optional, Any


class AddCategoryDialog(tk.Toplevel):
    """Create a Dialog to insert new categories"""

    def __init__(self, parent) -> None:
        """
        Initialize the AddCategoryDialog.

        Args:
            parent: The parent tkinter widget.
        """
        super().__init__(parent)
        self.title("Add Category")
        self.geometry("300x150")
        self.resizable(False, False)
        self.result: Optional[str] = None

        self.create_widgets()

    def create_widgets(self):
        """Widgets for the dialog"""

        label = tk.Label(self, text="Enter the new category")
        label.pack(pady=10)

        self.entry = tk.Entry(self)
        self.entry.pack(pady=5)
        self.entry.focus()

        button_frame = tk.Frame(self)
        button_frame.pack(pady=10)

        ok_button = ttk.Button(button_frame, text="Add", command=self.add)
        ok_button.pack(side=tk.LEFT, padx=5, ipadx=5)

        cancel_button = ttk.Button(button_frame, text="Close", command=self.cancel)
        cancel_button.pack(side=tk.LEFT, padx=5)

    def add(self) -> None:
        """
        Store the entered category and close the dialog.
        """
        self.result = self.entry.get()
        self.destroy()

    def cancel(self) -> None:
        """
        Close the dialog without storing the category.
        """

        self.destroy()


class ModifyCategories:
    def __init__(self, master) -> None:
        """
        Initializes the ModifyCategories dialog box.

        Args:
            master: The parent tkinter widget.
        """
        self.master: Any = master

        # -- Create dialog
        self.dialog = tk.Toplevel(self.master)
        self.dialog.attributes("-topmost", True)
        self.dialog.title("Modify categories")
        self.dialog.geometry(self.master.center_window(800, 350))
        self.dialog.resizable(False, False)

        self.create_widgets()
        self.loop_categories()

    def create_widgets(self) -> None:
        """
        Create widgets for the ModifyCategories dialog box.
        """

        self.treeview = ttk.Treeview(
            self.dialog,
            columns=("Category", "Video title"),
            bootstyle="primary",
            selectmode="extended",
        )

        self.treeview.heading("#0", text="Categories", anchor=tk.W)
        # --Fully display the video title
        self.treeview.heading("#2", text="Video title", anchor=tk.W)
        self.treeview.column("Category", anchor=tk.W, width=150, stretch=False)
        self.treeview.column(
            "Video title", anchor=tk.W, minwidth=200, width=600, stretch=False
        )
        self.treeview.pack(expand=True, fill=tk.BOTH)

        add_button = ttk.Button(
            self.dialog, text="Add category", command=self.open_add_category_dialog
        )
        add_button.pack(
            pady=10, padx=10, side=tk.LEFT, fill=tk.X, anchor=tk.CENTER, expand=True
        )
        delete_button = ttk.Button(
            self.dialog, text="Delete category", command=self.delete_category
        )
        delete_button.pack(
            padx=10, side=tk.LEFT, fill=tk.X, anchor=tk.CENTER, expand=True
        )
        close_button = ttk.Button(
            self.dialog, text="Close", command=self.dialog.destroy
        )
        close_button.pack(
            padx=10, side=tk.LEFT, fill=tk.X, anchor=tk.CENTER, expand=True
        )

    def _link_category_videos(self, category: str, parent="") -> None:
        """
        Display the video title with its category.

        Args:
            category: The category name.
            parent: The parent item identifier in the treeview.
        """

        titles = self.master.db.get_video_title_by_category(category)
        for title in titles:
            self.treeview.insert(
                parent,
                "end",
                values=(
                    "",
                    f"{title[0]}",
                ),
            )

    def loop_categories(self):
        """Display the categories and the video title associated"""

        categories = self.master.db._show_categories()
        for category in categories:
            item = self.treeview.insert("", "end", text=category[0])
            self._link_category_videos(category[0], item)

    def delete_category(self) -> None:
        """Delete the selected categories from the database"""

        selected_categories = self.treeview.selection()
        num_categories_to_delete = len(selected_categories)

        if num_categories_to_delete < 1:
            messagebox.showwarning(
                title="No category selected",
                message="Please select the range of categories to delete.",
            )
            return

        category_plural = "categories" if num_categories_to_delete > 1 else "category"

        if not messagebox.askyesno(
            title=f"Delete {category_plural}?",
            message=f"Do you want to delete {num_categories_to_delete} {category_plural}?",
        ):
            return

        for category in selected_categories:
            category_text = self.treeview.item(category)["text"]
            if not category_text:
                messagebox.showinfo(
                    title="Invalid selection", message="This is not a category"
                )
                return

            category_id = self.master.db.get_category_id(category_text)
            if self.master.db.delete_category(category_id):
                messagebox.showinfo(
                    title="Deleted categories",
                    message=f"Category {category_text} deleted",
                )

        self._update_treeview()

    def _update_treeview(self) -> None:
        """
        Update the treeview to refresh the categories
        """

        # -- Delete fields from treeview
        for child in self.treeview.get_children():
            self.treeview.delete(child)
        self.loop_categories()

    def open_add_category_dialog(self) -> None:
        """Show dialog"""

        dialog = AddCategoryDialog(self.dialog)
        self.dialog.wait_window(dialog)  # Wait for the dialog to be closed

        if category := dialog.result:
            # -- Add the category to the database if it does not exist
            category_id: Optional[int] = self.master.db.get_category_id(category)
            if category_id is None:
                self.master.db.get_or_add_category_id(category)
                messagebox.showinfo(
                    title="New category", message=f"Category {category} added"
                )
            else:
                messagebox.showinfo(
                    title="Existing category",
                    message=f"Category {category} already exist",
                )
            # -- Update the treeview
            self._update_treeview()
