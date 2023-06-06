import tkinter as tk
import ttkbootstrap as ttk
from tkinter import messagebox


class ModifyCategories:
    def __init__(self, master) -> None:
        """
        Initializes the ModifyCategories dialog box.

        Args:
            master: The parent tkinter widget from create_widgets.
        """
        self.master = master
        # self.categories = self.master.db._show_categories()
        # self.videos = self.master.db.filter_videos_by_category()

        # -- Create dialog
        self.dialog = tk.Toplevel(self.master)
        self.dialog.title("Modify categories")
        self.dialog.geometry(self.master.center_window(750, 350))
        self.dialog.resizable(False, False)

        self.create_widgets()
        self.loop_categories()

    def create_widgets(self) -> None:
        self.treeview = ttk.Treeview(self.dialog, columns=("Category", "Video title"))
        self.treeview.pack(expand=True, fill=tk.BOTH)

        self.treeview.heading("#0", text="Categories", anchor=tk.W)
        self.treeview.heading("#1", text="Video title", anchor=tk.W)
        # self.treeview.column("Category", width=20, minwidth=20, anchor=tk.W, stretch=True)
        self.treeview.column("Category", anchor=tk.W, stretch=True)
        self.treeview.column("Video title", anchor=tk.W, stretch=True)

        add_button = ttk.Button(self.dialog, text="Add category")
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
        print(f"category: {category}")
        titles = self.master.db.get_video_title_by_category(category)
        print(f"titles: {titles}")
        for title in titles:
            self.treeview.insert(parent, "end", values=(title))

    def loop_categories(self):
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

        categories_to_delete = [
            self.treeview.item(category)["text"] for category in selected_categories
        ]

        for category in categories_to_delete:
            category_id = self.master.db.get_category_id(category)
            if self.master.db.delete_category(category_id):
                messagebox.showinfo(message=f"{category} deleted!")

        self._update_treeview()

    def _update_treeview(self) -> None:
        """
        Update the treeview to refresh the categories
        """

        # -- Delete fields from treeview
        for child in self.treeview.get_children():
            self.treeview.delete(child)
        self.loop_categories()
