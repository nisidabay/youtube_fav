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
        self.categories = self.master.db._show_categories()
        self.videos = self.master.db.filter_videos_by_category()

        # -- Create dialog
        self.dialog = tk.Toplevel(self.master)
        self.dialog.title("Modify categories")
        self.dialog.geometry(self.master.center_window(550, 350))
        self.dialog.resizable(False, False)

        self.create_widgets()
        self.loop_categories()

    def create_widgets(self) -> None:
        self.tv = ttk.Treeview(self.dialog, columns=("Category"))
        self.tv.heading("#0", text="Categories and Associated videos", anchor=tk.W)
        self.tv.column("Category", width=50, minwidth=50, anchor=tk.W, stretch=False)
        self.tv.pack(expand=True, fill=tk.BOTH)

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

    def _link_category_videos(self, parent=""):
        videos = self.videos
        for video in videos:
            self.tv.insert(parent, "end", text=video[0])

    # Insertar las categorías como nodos principales
    def loop_categories(self):
        for category in self.categories:
            item = self.tv.insert("", "end", text=category[0])
            self._link_category_videos(item)

    def delete_category(self) -> None:
        """Delete the selected categories from the database"""

        selected_categories = self.tv.selection()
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
            self.tv.item(category)["values"][0] for category in selected_categories
        ]

        for category in categories_to_delete:
            self.master.get_category_id(category)

        # self.read_data()
