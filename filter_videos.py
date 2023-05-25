# type: ignore
import tkinter as tk
import ttkbootstrap as ttk


class FilterVideos:

    """
    A dialog box allowing users to filter videos by category or channel.

    This class creates a tkinter dialog box where users can select either 'category' or 'channel' as the
    filter type using radio buttons. The 'category' and 'channel' options for the filter value are populated
    from the 'categories_table' and 'videos_table' in the database, respectively. When the user clicks the
    "Select" button, the main application's treeview is updated to display only videos that match the selected
    filter. The dialog box can be closed without applying a filter by clicking the "Close" button.

    Attributes:
        master: The parent tkinter widget.
        filter_dialog: The tkinter dialog box for selecting the filter.
        category_var: The tkinter StringVar storing the selected category filter value.
        channel_var: The tkinter StringVar storing the selected channel filter value.
        radios_var: The tkinter IntVar shared among the radio buttons.

    Methods:
        create_widgets: Creates the tkinter widgets for the dialog box.
        selection: Applies the selected filter and updates the main application's treeview.
        close: Closes the dialog box.
        enable_combobox: Enables the combobox corresponding to the selected filter type and disables the other.
    """

    def __init__(self, master):
        """
        self: Instance variable.
        master: The parent tkinter widget.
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

        # -- tk variables. Store the values from the database
        self.category_var = tk.StringVar(value=categories[0])
        self.channel_var = tk.StringVar(value=channels[0])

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

        # -- Combobox category. Enable by default
        self.cb_category = ttk.Combobox(
            self.filter_dialog,
            values=categories,
            state="normal",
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

        # -- Combobox channel. Disabled by default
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

        # -- Button close
        self.btn_close = ttk.Button(
            self.filter_dialog, text="Close", command=self.close
        )
        self.btn_close.grid(row=3, column=1, padx=5, pady=15, sticky=tk.E)

    def selection(self) -> None:
        """selection: Applies the selected filter and updates the main
        application's treeview."""

        if self.radios_var.get() == 1:
            category = self.category_var.get()
            self.master.read_data("category", category)
        elif self.radios_var.get() == 2:
            channel = self.channel_var.get()
            self.master.read_data("channel", channel)

    def enable_combobox(self) -> None:
        """Switch between comboboxes"""
        if self.radios_var.get() == 1:
            self.cb_category.configure(state="normal")
            self.category_var.get()
            self.cb_channel.configure(state="disabled")
        elif self.radios_var.get() == 2:
            self.cb_channel.configure(state="normal")
            self.channel_var.get()
            self.cb_category.configure(state="disabled")

    def close(self) -> None:
        """Quit Toplevel"""
        self.filter_dialog.destroy()
