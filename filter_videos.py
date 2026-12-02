#!/usr/bin/env python3

import tkinter as tk
import ttkbootstrap as ttk
from ttkbootstrap.tooltip import ToolTip


class FilterVideos:
    """A dialog box allowing users to filter videos by category, channel, rating, or subcategory"""

    def __init__(self, master) -> None:
        """
        self: Instance variable.
        master: The parent tkinter widget from create_widgets.py
        """

        self.master = master
        self.create_widgets()

    def create_widgets(self) -> None:
        """Create the widgets for the Toplevel"""

        # -- Create Toplevel
        self.filter_dialog = tk.Toplevel(self.master)
        self.filter_dialog.attributes("-topmost", True)
        self.filter_dialog.title("Filter Dialog")
        self.filter_dialog.geometry(self.master.center_window(330, 300))
        self.filter_dialog.resizable(False, False)
        self.filter_dialog.columnconfigure((0, 1, 2, 3), weight=1)

        # -- Combobox values
        # -- Get values from database
        categories = self.master.db._show_categories()
        channels = self.master.db._show_channels()
        subcategories = self.master.db.get_all_subcategories()

        # -- Get values from list
        ratings = ["*", "**", "***", "****", "*****"]

        # -- tk variables. Store the values from the database
        self.category_var = tk.StringVar(
            value=categories[0] if categories else "")
        self.channel_var = tk.StringVar(value=channels[0] if channels else "")
        self.subcategory_var = tk.StringVar(
            value=subcategories[0] if subcategories else ""
        )

        # -- Store the values from the list
        self.ratings_var = tk.StringVar(value=ratings[0])

        # -- tk variable shared among Radiobuttons
        # -- self.radios_var enable by default
        self.radios_var = tk.IntVar(value=1)

        # -- Radiobutton category
        self.rb_category = ttk.Radiobutton(
            self.filter_dialog,
            text="Categories",
            variable=self.radios_var,
            value=1,
            command=self.enable_combobox,
        )
        self.rb_category.grid(row=0, column=0, sticky=tk.W, padx=10)
        ToolTip(
            self.rb_category,
            text="Filter by category",
            bootstyle="danger",
        )

        # -- Combobox category. Enable by default
        self.cb_category = ttk.Combobox(
            self.filter_dialog,
            textvariable=self.category_var,
            values=categories,
            state="normal",
        )
        self.cb_category.grid(row=0, column=1, sticky=tk.E, padx=5, pady=15)
        # Set default value
        if categories:
            self.cb_category.current(0)

        # -- Radiobutton channel
        self.rb_channel: tk.Radiobutton = ttk.Radiobutton(
            self.filter_dialog,
            text="Channels",
            variable=self.radios_var,
            value=2,
            command=self.enable_combobox,
        )
        self.rb_channel.grid(row=1, column=0, sticky=tk.W, padx=10)
        ToolTip(
            self.rb_channel,
            text="Filter by channel",
            bootstyle="danger",
        )

        # -- Combobox channel. Disabled by default
        self.cb_channel = ttk.Combobox(
            self.filter_dialog,
            textvariable=self.channel_var,
            values=channels,
            state="disabled",
        )
        self.cb_channel.grid(row=1, column=1, sticky=tk.E, padx=5, pady=15)

        # -- Radiobutton rating
        self.rb_rating: tk.Radiobutton = ttk.Radiobutton(
            self.filter_dialog,
            text="Ratings",
            variable=self.radios_var,
            value=3,
            command=self.enable_combobox,
        )
        self.rb_rating.grid(row=2, column=0, sticky=tk.W, padx=10)
        ToolTip(
            self.rb_rating,
            text="Filter by rating",
            bootstyle="danger",
        )

        # -- Combobox rating. Disabled by default
        self.cb_rating = ttk.Combobox(
            self.filter_dialog,
            textvariable=self.ratings_var,
            values=ratings,
            state="disabled",
        )
        self.cb_rating.grid(row=2, column=1, sticky=tk.E, padx=5, pady=15)
        # Set default value
        self.cb_rating.current(0)

        # -- Radiobutton subcategory
        self.rb_subcategory: tk.Radiobutton = ttk.Radiobutton(
            self.filter_dialog,
            text="Subcategories",
            variable=self.radios_var,
            value=4,
            command=self.enable_combobox,
        )
        self.rb_subcategory.grid(row=3, column=0, sticky=tk.W, padx=10)
        ToolTip(
            self.rb_subcategory,
            text="Filter by subcategory",
            bootstyle="danger",
        )

        # -- Combobox subcategory. Disabled by default
        self.cb_subcategory = ttk.Combobox(
            self.filter_dialog,
            textvariable=self.subcategory_var,
            values=subcategories,
            state="disabled",
        )
        self.cb_subcategory.grid(row=3, column=1, sticky=tk.E, padx=5, pady=15)

        # -- Button select
        self.btn_select = ttk.Button(
            self.filter_dialog, text="Select", command=self.selection
        )
        self.btn_select.grid(
            row=4, column=0, columnspan=1, padx=5, pady=15, sticky=tk.W
        )
        ToolTip(
            self.btn_select,
            text="Apply selected filter",
            bootstyle="danger",
        )

        # -- Button close
        self.btn_close = ttk.Button(
            self.filter_dialog, text="Close", command=self.close
        )
        self.btn_close.grid(row=4, column=1, padx=5, pady=15, sticky=tk.E)
        ToolTip(
            self.btn_close,
            text="Close filter dialog",
            bootstyle="danger",
        )

    def selection(self) -> None:
        """Applies the selected filter and updates the main application's treeview."""

        if self.radios_var.get() == 1:
            category = self.category_var.get()
            self.master.update_data("category", category)
        elif self.radios_var.get() == 2:
            channel = self.channel_var.get()
            self.master.update_data("channel", channel)
        elif self.radios_var.get() == 3:
            rating = self.ratings_var.get()
            self.master.update_data("rating", rating)
        elif self.radios_var.get() == 4:
            subcategory = self.subcategory_var.get()
            self.master.update_data("subcategory", subcategory)

    def enable_combobox(self) -> None:
        """Switch between comboboxes"""
        if self.radios_var.get() == 1:
            self.cb_category.configure(state="normal")
            self.category_var.get()
            self.cb_channel.configure(state="disabled")
            self.cb_rating.configure(state="disabled")
            self.cb_subcategory.configure(state="disabled")
        elif self.radios_var.get() == 2:
            self.cb_channel.configure(state="normal")
            self.channel_var.get()
            self.cb_category.configure(state="disabled")
            self.cb_rating.configure(state="disabled")
            self.cb_subcategory.configure(state="disabled")
        elif self.radios_var.get() == 3:
            self.cb_rating.configure(state="normal")
            self.ratings_var.get()
            self.cb_channel.configure(state="disabled")
            self.cb_category.configure(state="disabled")
            self.cb_subcategory.configure(state="disabled")
        elif self.radios_var.get() == 4:
            self.cb_subcategory.configure(state="normal")
            self.subcategory_var.get()
            self.cb_category.configure(state="disabled")
            self.cb_channel.configure(state="disabled")
            self.cb_rating.configure(state="disabled")

    def close(self) -> None:
        """Quit Toplevel"""
        self.filter_dialog.destroy()
