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


class AddSubcategoryDialog(tk.Toplevel):
    """Create a Dialog to insert new subcategories"""

    def __init__(self, parent, category_name: str) -> None:
        super().__init__(parent)
        self.title(f"Add Subcategory to {category_name}")
        self.geometry("300x150")
        self.resizable(False, False)
        self.result: Optional[str] = None

        self.create_widgets()

    def create_widgets(self):
        label = tk.Label(self, text="Enter the new subcategory name")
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
        self.result = self.entry.get()
        self.destroy()

    def cancel(self) -> None:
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

        add_category_button = ttk.Button(
            self.dialog, text="Add category", command=self.open_add_category_dialog
        )
        add_category_button.pack(
            pady=10, padx=10, side=tk.LEFT, fill=tk.X, anchor=tk.CENTER, expand=True
        )
        delete_category_button = ttk.Button(
            self.dialog, text="Delete category", command=self.delete_category
        )
        delete_category_button.pack(
            padx=10, side=tk.LEFT, fill=tk.X, anchor=tk.CENTER, expand=True
        )
        add_subcategory_button = ttk.Button(
            self.dialog, text="Add subcategory", command=self.open_add_subcategory_dialog
        )
        add_subcategory_button.pack(
            padx=10, side=tk.LEFT, fill=tk.X, anchor=tk.CENTER, expand=True
        )
        delete_subcategory_button = ttk.Button(
            self.dialog, text="Delete subcategory", command=self.delete_subcategory
        )
        delete_subcategory_button.pack(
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
        """Display the categories, subcategories, and video titles associated"""

        categories = self.master.db._show_categories()
        for category in categories:
            item = self.treeview.insert("", "end", text=category[0])

            # Show subcategories under this category
            subcategories = self.master.db.get_subcategories_for_category(category[0])
            if subcategories:
                for subcategory in subcategories:
                    sub_item = self.treeview.insert(
                        item, "end", text=f"  [{subcategory}]", values=("", "")
                    )
                    self._link_subcategory_videos(subcategory, sub_item)

            # Show videos directly under the category (without subcategory)
            self._link_category_videos(category[0], item)

    def _link_subcategory_videos(self, subcategory: str, parent="") -> None:
        """Display video titles under a subcategory."""

        titles = self.master.db.get_video_title_by_subcategory(subcategory)
        for title in titles:
            self.treeview.insert(
                parent,
                "end",
                values=(
                    "",
                    f"{title[0]}",
                ),
            )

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
            if category_id is None:
                messagebox.showinfo(
                    title="Already deleted",
                    message=f"Category {category_text} no longer exists",
                )
                continue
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

    def open_add_subcategory_dialog(self) -> None:
        """Open dialog to add a subcategory to the selected category."""

        selected = self.treeview.selection()
        if not selected:
            messagebox.showwarning(
                title="No category selected",
                message="Please select a category first.",
            )
            return

        # Get the top-level category (parent item)
        category_item = selected[0]
        category_text = self.treeview.item(category_item)["text"]
        # If a child item is selected, find its parent category
        parent = self.treeview.parent(category_item)
        if parent:
            category_text = self.treeview.item(parent)["text"]

        if not category_text:
            messagebox.showinfo(
                title="Invalid selection", message="Please select a category"
            )
            return

        dialog = AddSubcategoryDialog(self.dialog, category_text)
        self.dialog.wait_window(dialog)

        if subcategory_name := dialog.result:
            category_id = self.master.db.get_category_id(category_text)
            if category_id is not None:
                self.master.db.insert_subcategory(category_id, subcategory_name)
                messagebox.showinfo(
                    title="New subcategory",
                    message=f"Subcategory '{subcategory_name}' added to '{category_text}'",
                )
                self._update_treeview()

    def delete_subcategory(self) -> None:
        """Delete the selected subcategory from the database."""

        selected = self.treeview.selection()
        if not selected:
            messagebox.showwarning(
                title="No subcategory selected",
                message="Please select a subcategory to delete.",
            )
            return

        subcategory_item = selected[0]
        subcategory_text = self.treeview.item(subcategory_item)["text"]

        # Check if it's a subcategory (starts with "  [")
        if not subcategory_text.startswith("  [") or not subcategory_text.endswith("]"):
            messagebox.showinfo(
                title="Invalid selection",
                message="Please select a subcategory (indented with brackets).",
            )
            return

        # Extract subcategory name from "  [name]"
        subcategory_name = subcategory_text.strip(" []")

        if not messagebox.askyesno(
            title="Delete subcategory?",
            message=f"Do you want to delete subcategory '{subcategory_name}'?",
        ):
            return

        # Find the subcategory ID
        self.master.db.cursor.execute(
            "SELECT subcategory_id FROM subcategories_table WHERE subcategory_name=?",
            (subcategory_name,),
        )
        result = self.master.db.cursor.fetchone()
        if result:
            subcategory_id = result[0]
            if self.master.db.delete_subcategory(subcategory_id):
                messagebox.showinfo(
                    title="Deleted subcategory",
                    message=f"Subcategory '{subcategory_name}' deleted",
                )
                self._update_treeview()
