import tkinter as tk
from tkinter import messagebox

import ttkbootstrap as ttk
from ttkbootstrap.tooltip import ToolTip

from backup_utils import create_backup, restore_backup
from chatty_crud import ManageDB
from link_operations import LinkOperations
from url_validator import UrlValidator


class MakeGui(ttk.Window):
    """
    Create the graphical display.
    """

    def __init__(self) -> None:
        super().__init__(themename="darkly")
        self.title("Video Links Management")
        self.geometry("1000x600")

        # Check if video_link validation is active and abort exiting the App
        self.validating_links_active: bool = False

        self.db = Database()
        self._pack_widgets()

        self._update_treeview()
        self.bind("<Button-3>", self.show_popup_menu)

        # Apply styling for Treeview
        self._apply_font_size()

        self.mainloop()

    def _pack_widgets(self) -> None:
        """Creates and packs all the widgets."""

        # Frames
        buttons_frame = FrameCreator()
        buttons_frame.pack(side=tk.LEFT, padx=10, fill=tk.Y)
        main_frame = FrameCreator()
        main_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        # Treeview
        self.treeview = TreeViewSetup(main_frame)

        self.link_operations = LinkOperations(self)

        # Scrollbar
        scrollbar = ScrollbarCreator(
            main_frame, orient="vertical", command=self.treeview.yview
        )
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Configure treeview to use the scrollbar
        self.treeview.configure(yscrollcommand=scrollbar.set)

        # Crud label
        LabelCreator(
            master=buttons_frame, text="CRUD", anchor=tk.CENTER, font=("bold")
        ).pack(pady=10)

        # -- Crud buttons
        self.add_button = ButtonCreator(
            buttons_frame,
            text="Add link",
            width=12,
            command=self.link_operations.add_links,
        )
        self.add_button.pack(pady=10)

        ToolTip(
            self.add_button, text="Add new link to the database", bootstyle="danger"
        )

        self.modify_button = ButtonCreator(
            buttons_frame,
            text="Edit link",
            width=12,
            command=self.link_operations.edit_selected_link,
        )
        self.modify_button.pack(pady=10)

        ToolTip(self.modify_button, text="Edit selected link", bootstyle="danger")

        self.delete_button = ButtonCreator(
            buttons_frame,
            text="Delete link",
            width=12,
            command=self.link_operations.delete_link,
        )
        self.delete_button.pack(pady=10)

        ToolTip(self.delete_button, text="Delete selected links", bootstyle="danger")

        self.filter_button = ButtonCreator(
            buttons_frame,
            text="Filter links",
            width=12,
            command=self.link_operations.filter_links,
        )
        self.filter_button.pack(pady=10)

        ToolTip(
            self.filter_button,
            text="Apply filters",
            bootstyle="danger",
        )

        self.rate_button = ButtonCreator(
            buttons_frame,
            text="Rate links",
            width=12,
            command=self.link_operations.rate_selected_video,
        )
        self.rate_button.pack(pady=10)

        ToolTip(
            self.rate_button,
            text="Apply rating to links",
            bootstyle="danger",
        )

        self.manage_categories_button = ButtonCreator(
            buttons_frame,
            text="Categories",
            width=12,
            command=self.link_operations.modify_categories,
        )
        self.manage_categories_button.pack(pady=10)

        ToolTip(
            self.manage_categories_button,
            text="Add or delete link categories",
            bootstyle="danger",
        )

        self.refresh_button = ButtonCreator(
            buttons_frame,
            text="Refresh",
            width=12,
            command=self.update_data,
        )
        self.refresh_button.pack(pady=10)

        ToolTip(self.refresh_button, text="Reset filters", bootstyle="danger")

        # -- Separator
        self.separator = SeparatorCreator(master=buttons_frame).pack(fill=tk.X, pady=10)

        # Utilities label
        LabelCreator(
            buttons_frame, text="UTILITIES", width=12, anchor=tk.CENTER, font=("bold")
        ).pack(pady=10)

        # -- Utilities buttons
        self.check_links_button = ButtonCreator(
            buttons_frame,
            text="Validate links",
            width=12,
            command=self.link_operations.check_link,
        )
        self.check_links_button.pack(pady=10)

        ToolTip(
            self.check_links_button,
            text="Check for invalid links",
            bootstyle="danger",
        )

        self.watch_button = ButtonCreator(
            buttons_frame,
            text="Watch video",
            width=12,
            command=self.link_operations.watch_link,
        )
        self.watch_button.pack(pady=10)

        ToolTip(
            self.watch_button,
            text="Watch video in the browser",
            bootstyle="danger",
        )

        self.mail_button = ButtonCreator(
            buttons_frame,
            text="Mail video",
            width=12,
            command=self.link_operations.mail_link,
        )
        self.mail_button.pack(pady=10)

        ToolTip(
            self.mail_button,
            text="Mail the selected video",
            bootstyle="danger",
        )

        self.swap_var = tk.IntVar()
        self.swap_theme_button = CheckButtonCreator(
            master=buttons_frame,
            text="Swap theme",
            width=12,
            variable=self.swap_var,
            bootstyle="round-toggle",
            command=self.swap_theme,
        )
        self.swap_theme_button.pack(pady=10)

        ToolTip(
            self.swap_theme_button,
            text="Change appearance",
            bootstyle="danger",
        )

        # Separator
        SeparatorCreator(master=buttons_frame).pack(fill=tk.X, pady=10)

        # -- backup label
        LabelCreator(
            buttons_frame, text="BACKUP", width=12, anchor=tk.CENTER, font=("bold")
        ).pack(pady=10)

        self.backup_button = ButtonCreator(
            buttons_frame, text="Db backup", width=12, command=Backup.backup
        )
        self.backup_button.pack(pady=10)

        ToolTip(
            self.backup_button,
            text="Backup database",
            bootstyle="danger",
        )

        self.restore_button = ButtonCreator(
            buttons_frame, text="Db restore", width=12, command=Backup.restore
        )
        self.restore_button.pack(pady=10)

        ToolTip(
            self.restore_button,
            text="Restore database",
            bootstyle="danger",
        )

        # Separator
        SeparatorCreator(master=buttons_frame).pack(fill=tk.X, pady=10)

        self.exit_button = ButtonCreator(
            buttons_frame, text="Exit", width=12, command=self.exit
        )
        self.exit_button.pack(pady=10)

        ToolTip(
            self.exit_button,
            text="Exit the application",
            bootstyle="danger",
        )

        # Separator
        SeparatorCreator(master=buttons_frame).pack(fill=tk.X, pady=10)

        LabelCreator(
            buttons_frame,
            text="version: 1.3.2",
            width=12,
            anchor=tk.W,
            foreground="red",
        ).pack(pady=10)

        # Update the data to display
        self.update_data()

    def update_data(self, query: str = "all", query_arg: str = "") -> None:
        """
        Updates the data to be display based on the query.

        Args:
            query (str, optional): determines the type of query to perform. default is 'all'.
            query_arg (str, optional): argument for the query if required. default is an empty string.

        Returns:
            None
        """

        if query == "all":
            self.query_videos = self.db.get_videos()
        elif query == "category":
            self.query_videos = self.db.filter_videos_by_category(query_arg)
        elif query == "channel":
            self.query_videos = self.db.filter_videos_by_channel(query_arg)
        elif query == "rating":
            self.query_videos = self.db.filter_videos_by_rating(query_arg)

        self._update_treeview()

    def _update_treeview(self) -> None:
        """update the treeview to display videos based on the queries."""

        # -- delete fields from treeview
        for child in self.treeview.get_children():
            self.treeview.delete(child)

        if self.query_videos:
            for video in self.query_videos:
                video_id: str = video["video_id"]
                title: str = video["title"]
                link: str = video["link"]
                channel: str = video["channel"]
                rating: str = video["rating"]
                self.treeview.insert(
                    "", tk.END, values=(video_id, title, link, channel, rating)
                )

        else:
            messagebox.showwarning(
                title="No videos found", message="The database has no videos!"
            )

        self.color_link_with_info()


    def color_link_with_info(self) -> None:
        """Color the links that have additional information."""

        for item in self.treeview.get_children():
            video_id: int = self.treeview.item(item)["values"][0] # type:ignore
            if self.db.get_info_id(video_id):
                self.treeview.item(item, tags=("information",))
            else:
                self.treeview.item(item, tags=())

    def show_popup_menu(self, event) -> None:
        """Create a context menu with a delay before showing."""

        self._menu = ttk.Menu(self, tearoff=0, font=("Arial", 12))
        self._menu.add_command(
            label="Add video", command=self.link_operations.add_links
        )
        self._menu.add_command(
            label="Delete video", command=self.link_operations.delete_link
        )
        self._menu.add_command(
            label="Filter videos", command=self.link_operations.filter_links
        )
        self._menu.add_command(
            label="Modify video", command=self.link_operations.edit_selected_link
        )
        self._menu.add_command(
            label="Rate videos", command=self.link_operations.rate_selected_video
        )

        # define the delay time in milliseconds (adjust as needed)
        popup_menu_delay_time = 200

        # schedule the showing of the popup menu after the delay
        self.after(
            popup_menu_delay_time,
            lambda: self._menu.tk_popup(event.x_root, event.y_root),
        )

    def swap_theme(self) -> None:
        """Change the application appearance

        returns:
            None
        """

        if self.swap_var.get():
            self.style.theme_use("sandstone")
        else:
            self.style.theme_use("darkly")

        self._apply_font_size()

    def _apply_font_size(self) -> None:
        """Set persistent font size accross themes"""

        self.style.configure("Treeview", font=("Arial", 12))
        self.style.configure("Treeview.Heading", font=("Arial", 12, "bold"))

    def center_window(self, width, height) -> str:
        """
        Centers the application window on the screen.

        Args:
            width (int): the width of the window.
            height (int): the height of the window.

        Returns:
            str: the geometry string representing the desired window size and
            position.
        """

        screen_width: int = self.winfo_screenwidth()
        screen_height: int = self.winfo_screenheight()
        xpos: int = screen_width // 2 - width // 2
        ypos: int = screen_height // 2 - height // 2

        return f"{width}x{height}+{xpos}+{ypos}"

    def exit(self) -> None:
        """Allow or prevent the application to quit if check_video_availability"""

        if self.validating_links_active and UrlValidator.validation_flag:
            messagebox.showwarning(
                title="Process running",
                message="Wait for the links validation to finished!",
            )
        else:
            self.quit()


class Database(ManageDB):
    """Create the tables and connection for the database"""

    def __init__(self):
        super().__init__()


class FrameCreator(ttk.Frame):
    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)


class ButtonCreator(ttk.Button):
    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)


class LabelCreator(ttk.Label):
    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)


class CheckButtonCreator(ttk.Checkbutton):
    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)


class SeparatorCreator(ttk.Separator):
    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)


class ScrollbarCreator(ttk.Scrollbar):
    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)


class TreeViewSetup(ttk.Treeview):
    def __init__(self, main_frame):
        super().__init__(
            main_frame,
            columns=(
                "video_id",
                "video_title",
                "video_link",
                "video_channel",
                "video_rating",
            ),
            show="headings",
            style="primary",
        )
        self.setup_headings()
        self.setup_columns()
        self.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.setup_tags()

    def setup_headings(self):
        headings = {
            "video_id": "Link_id",
            "video_title": "Title",
            "video_link": "Link",
            "video_channel": "Channel/Site",
            "video_rating": "Rating",
        }
        for key, value in headings.items():
            self.heading(key, text=value, anchor=tk.W)

    def setup_columns(self):
        column_configs = {
            "video_id": {"width": 15, "minwidth": 15},
            "video_title": {"width": 400, "minwidth": 150},
            "video_link": {"width": 400, "minwidth": 150},
            "video_channel": {"width": 150, "minwidth": 50},
            "video_rating": {"width": 150, "minwidth": 50},
        }
        for key, value in column_configs.items():
            self.column(key, anchor=tk.W, stretch=True, **value)

    def setup_tags(self):
        self.tag_configure("unavailable", foreground="red")
        self.tag_configure("information", foreground="#008000")
        self.tag_configure("validating", foreground="#8B008B")


class Backup:
    """Backup and restore database"""

    @staticmethod
    def backup() -> None:
        """backup database"""

        confirmation = messagebox.askquestion(
            "Confirmation",
            message="This will backup the database.\n\nContinue?",
        )

        if confirmation == "yes":
            create_backup()

    @staticmethod
    def restore() -> None:
        confirmation = messagebox.askquestion(
            "Confirmation",
            message="This will restore the database.\n\nContinue?",
        )

        if confirmation == "yes":
            restore_backup()
