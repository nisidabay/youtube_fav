import tkinter as tk
from tkinter import ttk

categories = [
    ["Fruits", ["Apple", "Banana", "Mango"]],
    ["Vegetables", ["Carrot", "Broccoli", "Spinach"]],
    ["Meat", ["Chicken", "Beef", "Pork"]],
]


def populate_treeview():
    # Clear the treeview
    category_treeview.delete(*category_treeview.get_children())

    # Populate the treeview with categories and subcategories
    for category in categories:
        category_name = category[0]
        subcategories = category[1]
        category_id = category_treeview.insert("", "end", text=category_name)
        for subcategory in subcategories:
            category_treeview.insert(category_id, "end", text=subcategory)


# Create the main window
root = tk.Tk()

# Create the category treeview
category_treeview = ttk.Treeview(root)
category_treeview.pack()

# Populate the treeview
populate_treeview()

# Start the main event loop
root.mainloop()
