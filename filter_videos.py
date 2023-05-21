# type: ignore
import tkinter as tk
import ttkbootstrap as ttk


class FilterVideos:
    """Class to filter videos based on selected criteria"""

    def __init__(self, master):
        """
        self: Instance variable
        master: main Application
        """

        self.master = master
        self.create_widgets()

    def create_widgets(self) -> None:
        """Create the widgets for the Toplevel"""

        # -- Create Toplevel
        self.filter_dialog = tk.Toplevel(self.master)
        self.filter_dialog.title("Filter Dialog")
        self.filter_dialog.geometry(self.master.center_window(305, 200))
        self.filter_dialog.resizable(False, False)
        self.filter_dialog.columnconfigure((0, 1, 2), weight=1)

        # -- Combobox values
        # -- Get values from database
        categories = self.master.db._show_categories()
        channels = self.master.db._show_channels()

        # -- tk variables
        self.category_var = tk.StringVar(value=categories[0])
        self.channel_var = tk.StringVar(value=channels[0])

        # -- tk variable shared among Radiobuttons
        self.radios_var = tk.IntVar()

        # -- Radiobutton category
        self.rb_category = ttk.Radiobutton(
            self.filter_dialog,
            text="Categories",
            variable=self.radios_var,
            value=1,
            command=self.enable_combobox,
        )
        self.rb_category.grid(row=0, column=0, sticky=tk.W, padx=10)

        # -- Combobox category
        self.cb_category = ttk.Combobox(
            self.filter_dialog,
            values=categories,
            state="disabled",
            textvariable=self.category_var,
        )
        self.cb_category.grid(row=0, column=1, sticky=tk.E, padx=5, pady=15)

        # -- Radiobutton channel
        self.rb_channel: tk.Radiobutton = ttk.Radiobutton(
            self.filter_dialog,
            text="Channels",
            variable=self.radios_var,
            value=2,
            command=self.enable_combobox,
        )
        self.rb_channel.grid(row=1, column=0, sticky=tk.W, padx=10)

        # -- Combobox channel
        self.cb_channel = ttk.Combobox(
            self.filter_dialog,
            values=channels,
            state="disabled",
            textvariable=self.channel_var,
        )
        self.cb_channel.grid(row=1, column=1, sticky=tk.E, padx=5, pady=15)

        # -- Button select
        self.btn_select = ttk.Button(
            self.filter_dialog, text="Select", command=self.selection
        )
        self.btn_select.grid(row=3, column=0, columnspan=1, padx=5, pady=15)

        # -- Button cancel
        self.btn_cancel = ttk.Button(
            self.filter_dialog, text="Cancel", command=self.cancel
        )
        self.btn_cancel.grid(row=3, column=1, padx=5, pady=15, sticky=tk.E)

    def selection(self) -> None:
        """Show the videos by filter"""

        if self.radios_var.get() == 1:
            category = self.category_var.get()
            self.master.read_data("category", category)
        elif self.radios_var.get() == 2:
            channel = self.channel_var.get()
            self.master.read_data("channel", channel)

    def cancel(self) -> None:
        """Quit Toplevel"""
        self.filter_dialog.destroy()

    def enable_combobox(self) -> None:
        """Switch between comboboxes"""

        if self.radios_var.get() == 1:
            self.cb_category.configure(state="normal")
            self.cb_channel.configure(state="disabled")
        elif self.radios_var.get() == 2:
            self.cb_channel.configure(state="normal")
            self.cb_category.configure(state="disabled")
