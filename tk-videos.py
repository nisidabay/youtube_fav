#!/usr/local/bin/python3
# type: ignore
# A GUI application to manage Youtube videos
# Author: nisidabay

# type: ignore
import subprocess
import tkinter as tk
import threading
import ttkbootstrap as ttk
from tkinter import messagebox
from chatty_crud import MyDatabase


class Application(ttk.Window):
    """
    A GUI application to manage Youtube videos
    """

    def __init__(self) -> None:
        """
        Initialize the Application object.
        """
        super().__init__(themename="cerculean")
        self.title("Youtube videos management")
        self.geometry("1000x600")

        # -- Store the database
        self.dbu = MyDatabase()
        self.dbu.create_tables()

        self.create_widgets()
        self.mainloop()

    def create_widgets(self) -> None:
        """
        Create the widgets for the GUI
        """

        # -- frames
        buttons_frame = ttk.Frame(self)
        buttons_frame.pack(side=tk.LEFT, padx=10, fill=tk.Y)
        main_frame = ttk.Frame(self)
        main_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        # -- treeview
        self.style.configure(
            "Treeview",
            font=("Arial", 12),
        )
        self.treeview = ttk.Treeview(
            main_frame,
            columns=("video_id", "video_title", "video_link", "video_channel"),
            show="headings",
            bootstyle="info",
        )
        # self.treeview.configure(style="Treeview")

        self.treeview.heading("#0", text="Video", anchor=tk.W)
        self.treeview.heading("video_id", text="Video", anchor=tk.W)
        self.treeview.heading("video_title", text="Title", anchor=tk.W)
        self.treeview.heading("video_link", text="Link", anchor=tk.W)
        self.treeview.heading("video_channel", text="Channel", anchor=tk.W)

        # -- Configure the behaviour of the columns. This is nor really
        #    necessary for the treeview to work
        self.treeview.column(
            "video_id", width=50, minwidth=50, anchor=tk.W, stretch=False
        )
        self.treeview.column(
            "video_title", width=400, minwidth=150, anchor=tk.W, stretch=True
        )
        self.treeview.column(
            "video_link", width=400, minwidth=150, anchor=tk.W, stretch=True
        )
        self.treeview.column(
            "video_channel", width=150, minwidth=50, anchor=tk.W, stretch=False
        )

        self.treeview.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # -- buttons

        self.add_button = ttk.Button(
            buttons_frame,
            text="Add video",
            width=12,
            command=lambda: threading.Thread(target=self.add_videos()).start(),
        )
        self.add_button.pack(pady=10)

        self.modify_button = ttk.Button(
            buttons_frame,
            text="Modify video",
            width=12,
            command=self.modify_selected_video,
        )
        self.modify_button.pack(pady=10)

        self.delete_button = ttk.Button(
            buttons_frame,
            text="Delete video",
            width=12,
            command=self.delete_record,
        )
        self.delete_button.pack(pady=10)

        self.read_button = ttk.Button(
            buttons_frame,
            text="Refresh",
            width=12,
            command=self.read_data,
        )
        self.read_button.pack(pady=10)

        self.filter_button = ttk.Button(
            buttons_frame, text="Filter videos", width=12, command=self.filter_videos
        )
        self.filter_button.pack(pady=10)

        # -- Separator
        self.separator = ttk.Separator(buttons_frame)
        self.separator.pack(fill=tk.X, pady=10)

        self.preview_button = ttk.Button(
            buttons_frame,
            text="Preview video",
            width=12,
            command=self.preview_video,
        )
        self.preview_button.pack(pady=10)

        self.mail_button = ttk.Button(
            buttons_frame,
            text="Mail video",
            width=12,
            command=self.mail_video,
        )
        self.mail_button.pack(pady=10)

        # -- Separator
        self.separator = ttk.Separator(buttons_frame)
        self.separator.pack(fill=tk.X, pady=10)

        self.exit_button = ttk.Button(
            buttons_frame, text="Exit", width=12, command=self.quit
        )
        self.exit_button.pack(pady=10)

        # -- Refresh the data to display
        self.read_data()

    def read_data(self, query: str = "all", query_arg: str = ""):
        """
        Read data from the tables in the database based on the query_arg
        and update the treeview to display the data.
        """

        if query == "all":
            self.query_videos = self.dbu.get_videos()
        elif query == "category":
            self.query_videos = self.dbu.filter_videos_by_category(query_arg)
        elif query == "channel":
            self.query_videos = self.dbu.filter_videos_by_channel(query_arg)
        else:
            messagebox.showwarning(
                title="No records", message="Database contains no records"
            )
            return

        self._update_treeview()

    def _update_treeview(self) -> None:
        """
        Update the treeview to display the videos data from the database.
        """

        # Delete fields from treeview
        for child in self.treeview.get_children():
            self.treeview.delete(child)

        # self.query_videos = self.dbu.get_videos()

        if self.query_videos:
            for video in self.query_videos:
                video_id = video["video_id"]
                title = video["title"]
                link = video["link"]
                channel = video["channel"]
                self.treeview.insert(
                    "", tk.END, values=(video_id, title, link, channel)
                )
        else:
            messagebox.showwarning(
                title="Filter warning", message="No videos maching the criteria"
            )

    def add_videos(self):
        """
        Create a simple dialog box to prompt the user for new videos data.
        """

        # --Toplevel
        self.dialog = tk.Toplevel(self)
        self.dialog.title("Add Video")
        self.dialog.geometry("550x350")
        self.dialog.resizable(False, False)

        # --video_title Label
        self.video_title = ttk.Label(self.dialog, text="Title")
        self.video_title.pack(pady=5)

        # --video_title Entry
        self.video_title_var = tk.StringVar()
        self.video_title_entry = ttk.Entry(
            self.dialog, width=60, textvariable=self.video_title_var
        )
        self.video_title_entry.pack()

        # --video_link Label
        video_link = ttk.Label(self.dialog, text="Link")
        video_link.pack(pady=5)

        # --video_link Entry
        self.video_link_var = tk.StringVar()
        self.video_link_entry = ttk.Entry(
            self.dialog, width=60, textvariable=self.video_link_var
        )
        self.video_link_entry.pack()

        # --video_channel Label
        video_channel_label = ttk.Label(self.dialog, text="Channel")
        video_channel_label.pack(pady=5)

        # --video_channel Entry
        self.video_channel_var = tk.StringVar()
        self.video_channel_entry = ttk.Entry(
            self.dialog, width=30, textvariable=self.video_channel_var
        )
        self.video_channel_entry.pack()

        # --video_categories_label Label
        video_categories_label = ttk.Label(self.dialog, text="Category")
        video_categories_label.pack(pady=5)

        # --Combobox
        items = self.dbu._show_categories()
        self.combo_var = tk.StringVar(value=items[0])
        self.video_categories = ttk.Combobox(
            self.dialog, textvariable=self.combo_var, values=items
        )
        self.video_categories.pack(pady=5)

        add_button = ttk.Button(
            self.dialog,
            text="Add video",
            style="Accent.TButton",
            command=lambda: threading.Thread(target=self._add_video()).start,
        )
        add_button.pack(
            pady=10, padx=10, side=tk.LEFT, fill=tk.X, anchor=tk.CENTER, expand=True
        )

        cancel_button = ttk.Button(
            self.dialog,
            text="Cancel",
            style="Accent.TButton",
            command=self.dialog.destroy,
        )
        cancel_button.pack(
            padx=10, side=tk.LEFT, fill=tk.X, anchor=tk.CENTER, expand=True
        )

        self.video_title_entry.focus_set()

        # Wait until dialog is destroyed
        self.wait_window(self.dialog)

    def _add_video(self) -> None:
        """
        Add the new video to the videos table in the database and update the treeview to display the new data.
        """

        _fields_to_validate = [
            self.video_title_var.get(),
            self.video_link_var.get(),
            self.video_channel_var.get(),
            self.combo_var.get()[0],
        ]

        for validate in _fields_to_validate:
            if validate == "":
                messagebox.showerror(
                    title="Empty fields", message="Empty fields not allowed"
                )
                return

        self.query_insert_video = self.dbu.insert_video(
            self.video_title_var.get(),
            self.video_link_var.get(),
            self.video_channel_var.get(),
            self.combo_var.get().split(),
        )

        # -- Refresh data to display
        self.read_data()
        # Close dialog
        self.dialog.destroy()

    def delete_record(self):
        """
        Delete the selected record in the treeview and from the database.
        """

        if selected_item := self.treeview.selection():
            video_id = self.treeview.item(
                selected_item,
            )[
                "values"
            ][0]
        else:
            messagebox.showwarning(
                title="No video selected",
                message="Please select a video to delete.",
            )
            return

        if messagebox.askyesno(
            title="Delete record?", message="Do you want to delete the video?"
        ):
            self.dbu.delete_video(video_id)
            self.treeview.delete(selected_item)
            self.read_data()
        else:
            return

    def modify_selected_video(self):
        """
        Modify the selected video in the treeview.
        """

        if selected_item := self.treeview.selection():
            # Retrieve the record data
            video_id = self.treeview.item(selected_item, "values")[0]
            video_data = self.dbu.get_videos(video_id)
            self._modify_video(video_data)
        else:
            messagebox.showwarning(
                title="No selection", message="Please select a record to modify"
            )
            return

    def _modify_video(self, video_data):
        """
        Create a simple dialog box to prompt the user to modify an existing video.

        Args:
            video_data (tuple): A tuple containing the data for the video to modify.

        Returns:
            None.
        """
        # --Toplevel
        self.dialog = tk.Toplevel(self)
        self.dialog.title("Modify Video")
        self.dialog.geometry("550x350")
        self.dialog.resizable(False, False)

        # --video_title Label
        self.video_title_label = ttk.Label(self.dialog, text="Title")
        self.video_title_label.pack(pady=5)

        # --video_title Entry
        self.video_title = tk.StringVar(value=video_data[0]["title"])
        self.video_title_entry = ttk.Entry(
            self.dialog, width=60, textvariable=self.video_title
        )
        self.video_title_entry.pack()
        self.video_title_entry.focus_set()

        # --video_link Label
        video_link_label = ttk.Label(self.dialog, text="Link")
        video_link_label.pack(pady=5)

        # --video_link Entry
        self.video_link = tk.StringVar(value=video_data[0]["link"])
        self.video_link_entry = ttk.Entry(
            self.dialog, width=60, textvariable=self.video_link
        )
        self.video_link_entry.pack()

        # --video_channel Label
        video_channel_label = ttk.Label(self.dialog, text="Channel")
        video_channel_label.pack(pady=5)

        # --video_channel Entry
        self.video_channel = tk.StringVar(value=video_data[0]["channel"])
        self.video_channel_entry = ttk.Entry(
            self.dialog, width=30, textvariable=self.video_channel
        )
        self.video_channel_entry.pack()

        # --video_categories_label Label
        video_categories_label = ttk.Label(self.dialog, text="Category")
        video_categories_label.pack(pady=5)

        # --Combobox video_categories
        categories = self.dbu._show_categories()

        self.combo_var = tk.StringVar(value=video_data[0]["categories"])

        self.video_categories = ttk.Combobox(
            self.dialog, textvariable=self.combo_var, values=categories
        )
        self.video_categories.pack(pady=5)

        add_button = ttk.Button(
            self.dialog,
            text="Save changes",
            style="Accent.TButton",
            # command=lambda: threading.Thread(
            #     target=self._get_new_values(video_data[0]["video_id"]).start()
            command=lambda: self._get_new_values(video_data[0]["video_id"]),
        )

        add_button.pack(
            pady=10, padx=10, side=tk.LEFT, fill=tk.X, anchor=tk.CENTER, expand=True
        )

        cancel_button = ttk.Button(
            self.dialog,
            text="Cancel",
            style="Accent.TButton",
            command=self.dialog.destroy,
        )
        cancel_button.pack(
            padx=10, side=tk.LEFT, fill=tk.X, anchor=tk.CENTER, expand=True
        )

        # Wait until dialog is destroyed
        self.wait_window(self.dialog)

    def _get_new_values(self, video_id):
        """
        Modify an existing video record in the database with the new data entered by the user.

        Args:
            video_id (int): The ID of the video record to modify.

        Returns:
            None.
        """
        title = self.video_title.get()
        link = self.video_link.get()
        channel = self.video_channel.get()
        category = self.combo_var.get().split()

        self.dbu.update_video(video_id, title, link, channel, category)
        self.read_data(query="all")

        self.dialog.destroy()

    def filter_videos(self):
        """Open a dilog to filter videos by category or channel"""
        self.fd_create_widgets()

    def preview_video(self):
        """Show video in mpv video player"""

        if selected_item := self.treeview.selection():
            # Retrieve the video data
            video_id = self.treeview.item(selected_item, "values")[0]
            video_data = self.dbu.get_videos(video_id)
            self.video_link = video_data[0]["link"]

        else:
            messagebox.showwarning(
                title="No selection", message="Please select a record to modify"
            )
            return

        try:
            # Start the subprocess in a new thread
            threading.Thread(
                target=subprocess.Popen, args=(["mpv", self.video_link],)
            ).start()
        except (IndexError, subprocess.SubprocessError):
            messagebox.showerror("Error", "Failed to preview video")

    def mail_video(self):
        """Mail the video link"""

        if selected_item := self.treeview.selection():
            # Retrieve the selected video data
            video_id = self.treeview.item(selected_item, "values")[0]
            video_data = self.dbu.get_videos(video_id)
            self.video_link = video_data[0]["link"]
        else:
            messagebox.showwarning(
                title="No selection", message="Please select a record to mail"
            )
            return

        # -- Create a new Toplevel window to prompt the user for the subject and email address

        # -- Toplevel
        self.mail_window = tk.Toplevel(self)
        self.mail_window.transient()
        self.mail_window.title("Mail video")
        self.mail_window.geometry("500x185")
        self.mail_window.resizable(False, False)

        # -- Label
        ttk.Label(self.mail_window, text="Subject:").grid(
            row=0, column=0, padx=10, pady=5, sticky="w"
        )
        ttk.Label(self.mail_window, text="Email address:").grid(
            row=1, column=0, padx=10, pady=15, sticky="w"
        )

        # -- Entry
        self.subject_entry = ttk.Entry(self.mail_window, width=40)
        self.subject_entry.grid(row=0, column=1, columnspan=2, padx=10, pady=15)
        self.subject_entry.focus_set()

        self.email_entry = ttk.Entry(self.mail_window, width=40)
        self.email_entry.grid(row=1, column=1, columnspan=2, padx=10, pady=15)

        # -- Button
        ttk.Button(
            self.mail_window,
            text="Send",
            command=self.send_email,
        ).grid(row=2, column=1, padx=10, pady=5, sticky="w")

        ttk.Button(
            self.mail_window,
            text="Cancel",
            command=self.on_mail_window_close,
        ).grid(row=2, column=2, padx=10, pady=5, sticky="e")

        self.wait_window(self.mail_window)

    def send_email(self) -> None:
        """Send email with video link"""

        # Retrieve the subject and email address from the entries in the Toplevel window
        subject = self.subject_entry.get()
        mail = self.email_entry.get()

        if not subject or not mail:
            messagebox.showwarning(
                title="Missing data", message="Please fill in the fields"
            )
            return

        # -- Call the Bash script with the video link, subject, and email address as arguments in a separate thread
        def _send_email():
            """Run the bash script to mail the video"""
            try:
                command = ["bash", "mail.sh", self.video_link, subject, mail]
                is_mail_sent = subprocess.run(command, stdout=subprocess.PIPE)
                if is_mail_sent.returncode == 0:
                    messagebox.showinfo(
                        title="Message sent", message="Video link successfully sent"
                    )
                    self.on_mail_window_close()

            except (IndexError, subprocess.SubprocessError):
                messagebox.showerror("Error", "Failed to mail video")

        threading.Thread(target=_send_email).start()

    def on_mail_window_close(self):
        """Close the Toplevel window"""
        self.mail_window.destroy()

    def fd_create_widgets(self):
        """Filter videos on Category or Channel"""
        fd = FilterDialog(tk.Toplevel, self)

    def center_window(self, width, height) -> str:
        """Center the window on the screen"""

        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        xpos = screen_width // 2 - width // 2
        ypos = screen_height // 2 - height // 2

        return f"{width}x{height}+{xpos}+{ypos}"


class FilterDialog:
    """Class to filter videos based on selected criteria"""

    def __init__(self, parent, master):
        """
        self: Instance variable
        parent: tk.Toplevel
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
        categories = self.master.dbu._show_categories()
        channels = self.master.dbu._show_channels()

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
        self.rb_channel = ttk.Radiobutton(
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

    def selection(self) -> list:
        """Show the videos by filter"""

        if self.radios_var.get() == 1:
            category = self.category_var.get()
            self.master.read_data("category", category)
        elif self.radios_var.get() == 2:
            channel = self.channel_var.get()
            self.master.read_data("channel", channel)

    def cancel(self):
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


if __name__ == "__main__":
    Application()
