#!/usr/bin/env python3
"""Manage categories and subcategories with a clear tree view."""

import tkinter as tk
import ttkbootstrap as ttk  # type: ignore
from tkinter import messagebox
from typing import Optional, Any


class AddCategoryDialog(tk.Toplevel):
    """Create a Dialog to insert new categories"""

    def __init__(self, parent) -> None:
        super().__init__(parent)
        self.title("Add Category")
        self.geometry("300x150")
        self.resizable(False, False)
        self.result: Optional[str] = None
        self.create_widgets()

    def create_widgets(self):
        label = tk.Label(self, text="Enter the new category")
        label.pack(pady=10)

        self.entry = tk.Entry(self)
        self.entry.pack(pady=5)
        self.entry.focus()

        button_frame = tk.Frame(self)
        button_frame.pack(pady=10)

        ttk.Button(button_frame, text="Add", command=self.add).pack(
            side=tk.LEFT, padx=5, ipadx=5
        )
        ttk.Button(button_frame, text="Close", command=self.cancel).pack(
            side=tk.LEFT, padx=5
        )

    def add(self) -> None:
        self.result = self.entry.get()
        self.destroy()

    def cancel(self) -> None:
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

        ttk.Button(button_frame, text="Add", command=self.add).pack(
            side=tk.LEFT, padx=5, ipadx=5
        )
        ttk.Button(button_frame, text="Close", command=self.cancel).pack(
            side=tk.LEFT, padx=5
        )

    def add(self) -> None:
        self.result = self.entry.get()
        self.destroy()

    def cancel(self) -> None:
        self.destroy()


class ModifyCategories:
    """Manage categories and subcategories with a clear tree view."""

    def __init__(self, master) -> None:
        self.master: Any = master

        self.dialog = tk.Toplevel(self.master)
        self.dialog.attributes("-topmost", True)
        self.dialog.title("Manage Categories")
        self.dialog.geometry(self.master.center_window(700, 400))
        self.dialog.resizable(False, False)

        self._create_widgets()
        self._item_meta: dict[str, dict] = {}  # item_id -> {cat_id, sub_id}
        self._build_tree()

    def _create_widgets(self) -> None:
        """Create the dialog widgets with a clear two-pane layout."""
        # Left pane: treeview
        tree_frame = ttk.Frame(self.dialog)
        tree_frame.pack(side=tk.LEFT, fill=tk.BOTH,
                        expand=True, padx=(10, 5), pady=10)

        self.treeview = ttk.Treeview(
            tree_frame,
            columns=("_type", "_videos"),
            show="tree",
            selectmode="extended",
        )
        self.treeview.heading("#0", text="", anchor=tk.W)
        self.treeview.heading("_type", text="", anchor=tk.W)
        self.treeview.heading("_videos", text="", anchor=tk.W)
        self.treeview.column("#0", width=400, stretch=False)
        self.treeview.column("_type", width=0, stretch=False, minwidth=0)
        self.treeview.column("_videos", width=0, stretch=False, minwidth=0)

        scrollbar = ttk.Scrollbar(
            tree_frame, orient=tk.VERTICAL, command=self.treeview.yview
        )
        self.treeview.configure(yscrollcommand=scrollbar.set)
        self.treeview.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Right pane: action buttons
        btn_frame = ttk.Frame(self.dialog)
        btn_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=(5, 10), pady=10)

        # Add section
        add_frame = ttk.LabelFrame(btn_frame, text="Add")
        add_frame.pack(fill=tk.X, pady=(0, 15))
        self.add_cat_btn = ttk.Button(
            add_frame,
            text="+ Category",
            command=self._add_category,
            bootstyle="success-outline",
        )
        self.add_cat_btn.pack(fill=tk.X, pady=3, padx=5)
        self.add_sub_btn = ttk.Button(
            add_frame,
            text="++ Subcategory",
            command=self._add_subcategory,
            bootstyle="success-outline",
        )
        self.add_sub_btn.pack(fill=tk.X, pady=3, padx=5)

        # Clear separator
        ttk.Separator(btn_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=20)

        # Delete section
        del_frame = ttk.LabelFrame(btn_frame, text="Delete")
        del_frame.pack(fill=tk.X, pady=(0, 15))
        self.del_btn = ttk.Button(
            del_frame,
            text="Delete Selected",
            command=self._delete_selected,
            bootstyle="danger-outline",
        )
        self.del_btn.pack(fill=tk.X, pady=3, padx=5)

        # Close button
        ttk.Button(
            btn_frame,
            text="Close",
            command=self.dialog.destroy,
            bootstyle="primary",
        ).pack(fill=tk.X, pady=(10, 0))

    def _build_tree(self) -> None:
        """Build the tree: Category → Subcategories → Videos."""
        # Clear existing items
        for child in self.treeview.get_children():
            self.treeview.delete(child)
        self._item_meta.clear()

        categories = self.master.db._show_categories()
        for cat in sorted(categories):
            cat_id = self.master.db.get_category_id(cat)
            item = self.treeview.insert(
                "",
                "end",
                text=cat,
                values=("Category", ""),
                open=True,
            )
            # Store category_id for later
            self._item_meta[item] = {"cat_id": cat_id}

            # Subcategories under this category
            subs = self.master.db.get_subcategories_for_category(cat)
            subcat_video_titles: set[str] = set()  # track to avoid duplicates
            for sub in sorted(subs):
                sub_id = self._get_subcategory_id(sub)
                sub_item = self.treeview.insert(
                    item,
                    "end",
                    text=sub,
                    values=("Subcategory", ""),
                    open=False,
                )
                self._item_meta[sub_item] = {"sub_id": sub_id}

                # Videos under this subcategory
                titles = self.master.db.get_video_title_by_subcategory(sub)
                for title in titles:
                    subcat_video_titles.add(title[0])
                    self.treeview.insert(
                        sub_item,
                        "end",
                        text=title[0],
                        values=("Video", ""),
                    )

            # Videos directly under category (no subcategory)
            titles = self.master.db.get_video_title_by_category(cat)
            for title in titles:
                if title[0] not in subcat_video_titles:
                    self.treeview.insert(
                        item,
                        "end",
                        text=title[0],
                        values=("Video", ""),
                    )

        # Explicitly expand all categories (open=True in insert() is unreliable)
        for child in self.treeview.get_children():
            self.treeview.item(child, open=True)

    def _get_subcategory_id(self, name: str) -> Optional[int]:
        self.master.db.cursor.execute(
            "SELECT id FROM subcategories WHERE name=?", (name,)
        )
        row = self.master.db.cursor.fetchone()
        return row[0] if row else None

    def _get_selected_item_meta(self) -> Optional[dict]:
        """Return metadata for the first selected item."""
        selected = self.treeview.selection()
        if not selected:
            return None
        return self._item_meta.get(selected[0])

    def _add_category(self) -> None:
        dialog = AddCategoryDialog(self.dialog)
        self.dialog.wait_window(dialog)

        if category := dialog.result:
            if self.master.db.get_category_id(category):
                messagebox.showinfo(
                    "Existing", f"Category '{category}' already exists")
            else:
                self.master.db.get_or_add_category_id(category)
                messagebox.showinfo("Added", f"Category '{category}' added")
                self._build_tree()

    def _add_subcategory(self) -> None:
        selected = self.treeview.selection()
        if not selected:
            messagebox.showwarning(
                "No Selection", "Please select a category first.")
            return

        item = selected[0]
        item_type = self.treeview.item(item)["values"][0]

        if item_type != "Category":
            messagebox.showwarning(
                "Wrong Selection",
                "Please select a category (not a subcategory or video).",
            )
            return

        category = self.treeview.item(item)["text"]
        cat_id = int(self._item_meta[item]["cat_id"])

        dialog = AddSubcategoryDialog(self.dialog, category)
        self.dialog.wait_window(dialog)

        if name := dialog.result:
            self.master.db.insert_subcategory(cat_id, name)
            messagebox.showinfo(
                "Added", f"Subcategory '{name}' added to '{category}'")
            self._build_tree()

    def _delete_selected(self) -> None:
        selected = self.treeview.selection()
        if not selected:
            messagebox.showwarning(
                "No Selection", "Please select an item to delete.")
            return

        item = selected[0]
        item_type = self.treeview.item(item)["values"][0]
        item_name = self.treeview.item(item)["text"]
        meta = self._item_meta.get(item, {})

        if item_type == "Category":
            self._delete_category(item_name, meta.get("cat_id"))
        elif item_type == "Subcategory":
            self._delete_subcategory(item_name, meta.get("sub_id"))
        else:
            messagebox.showwarning(
                "Cannot Delete",
                f"Cannot delete '{item_name}' (it's a video).",
            )

    def _delete_category(self, name: str, cat_id: Optional[int]) -> None:
        if not cat_id:
            messagebox.showerror("Error", "Category ID not found.")
            return
        if not messagebox.askyesno(
            "Confirm Delete",
            f"Delete category '{name}'?\nVideos will not be deleted.",
        ):
            return

        if self.master.db.delete_category(cat_id):
            messagebox.showinfo("Deleted", f"Category '{name}' deleted")
            self._build_tree()
            self.dialog.update()
        else:
            messagebox.showwarning(
                "Cannot Delete",
                f"Category '{name}' has linked videos. Videos will remain.",
            )

    def _delete_subcategory(self, name: str, sub_id: Optional[int]) -> None:
        if not sub_id:
            messagebox.showerror("Error", "Subcategory ID not found.")
            return
        if not messagebox.askyesno(
            "Confirm Delete",
            f"Delete subcategory '{name}'?\nVideos linked to it will remain.",
        ):
            return

        if self.master.db.delete_subcategory(sub_id):
            messagebox.showinfo("Deleted", f"Subcategory '{name}' deleted")
            self._build_tree()
            self.dialog.update()
        else:
            messagebox.showwarning(
                "Cannot Delete",
                f"Subcategory '{name}' has linked videos. Unlink videos first.",
            )
