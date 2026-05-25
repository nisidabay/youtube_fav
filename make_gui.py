#!/usr/bin/env python3
"""Main GUI window for youtube_fav."""

import tkinter as tk
from pathlib import Path
from tkinter import messagebox

import ttkbootstrap as ttk  # type:ignore
import yaml
from ttkbootstrap.tooltip import ToolTip

from backup_utils import create_backup, restore_backup
from chatty_crud import ManageDB
from choose_themes import ChooseThemes
from collap_frame import CollapsingFrame
from create_widgets import *  # noqa: F401,F403
from create_widgets import UI_FONT, UI_FONT_BOLD
from async_worker import AsyncWorker
from link_operations import LinkOperations
from progressbar_dialog import ProgressDialog

script_dir = Path(__file__).resolve().parent
UI_STATE_FILE = script_dir / "ui_state.yaml"


class MakeGui(ttk.Window):
    """Create the graphical display."""

    def __init__(self) -> None:
        # Return self.themes
        self._get_default_themes()
        primary_theme: str = self.themes["dark_theme"]

        super().__init__(themename=primary_theme)
        self.title("YouTube Favorites")
        self.geometry("1000x600")

        # Async worker for downloads and validation
        self.worker = AsyncWorker()
        self.worker.start()
        self._poll_timer_id: str | None = None

        # Track active progress dialogs for result handling
        self._validation_progress: ProgressDialog | None = None
        self._download_progress: ProgressDialog | None = None

        # Filter state for status bar
        self._filter_query: str = "all"
        self._filter_arg: str = ""
        # Cached total count (no filter) for "X of Y" display
        self._total_count: int = 0

        self.db = Database()

        # Column sort state (must be before _pack_widgets — init tree update needs it)
        self._sort_column: str | None = None
        self._sort_reverse: bool = False

        self._pack_widgets()

        # Bind column heading clicks to sort
        for col in ("video_id", "video_title", "video_link", "video_channel", "video_rating"):
            self.treeview.heading(col, command=lambda c=col: self._on_heading_click(c))

        # Restore saved UI state (expanded sections)
        self._restore_ui_state()

        # Ensure window-close (X button) saves state too
        self.protocol("WM_DELETE_WINDOW", self.exit)

        # Keyboard shortcuts
        self.bind("<Delete>", lambda _e: self.link_operations.delete_link())
        self.bind("<Control-n>", lambda _e: self.link_operations.add_links())
        self.bind("<Control-f>", lambda _e: self.link_operations.filter_links())

        self._update_treeview()

        # Apply styling for Treeview
        self._apply_font_size()

        self.mainloop()

    def _poll_async_tasks(self) -> None:
        """Poll worker result queue at 100ms intervals and dispatch results.

        All widget updates happen on the main thread by construction.
        Timer auto-starts when a task is submitted (via link_operations)
        and auto-cancels when queue is empty with no pending tasks.
        """
        results = self.worker.get_results()
        for result in results:
            self._handle_result(result)

        # Continue polling if there are pending tasks
        if self.worker.has_pending_tasks():
            self._poll_timer_id = self.after(100, self._poll_async_tasks)
        else:
            self._poll_timer_id = None

    def _handle_result(self, result: dict) -> None:
        """Dispatch a result from the worker to the appropriate handler.

        Args:
            result: Dict with at least a "type" key.
        """
        result_type = result.get("type", "")

        if result_type == "validation":
            item = result.get("item", "")
            status = result.get("status", "")
            if item and item in self.treeview.get_children():
                if status == "unavailable":
                    self.treeview.item(item, tags=("unavailable",))
                else:
                    self.treeview.item(item, tags=("validating",))

        elif result_type == "validation_done":
            # Close progress dialog
            if self._validation_progress is not None:
                self._validation_progress.stop()
                self._validation_progress = None

            broken_count = result.get("broken_count", 0)
            if broken_count == 0:
                _msg = "All links are valid!"
            elif broken_count == 1:
                _msg = f"{broken_count} invalid link found!"
            else:
                _msg = f"{broken_count} invalid links found!"
            messagebox.showinfo(title="Checking links", message=_msg)

        elif result_type == "download_progress":
            if self._download_progress is not None:
                percent = result.get("percent", 0)
                self._download_progress.set_progress(percent)

        elif result_type == "download_done":
            if self._download_progress is not None:
                self._download_progress.stop()
                self._download_progress = None
            messagebox.showinfo(
                title="Link Downloaded",
                message=result.get("message", "Video link downloaded!"),
            )

        elif result_type == "download_error":
            if self._download_progress is not None:
                self._download_progress.stop()
                self._download_progress = None
            messagebox.showerror(
                title="Error",
                message=result.get("message", "Failed to download link"),
            )

        elif result_type == "error":
            if self._download_progress is not None:
                self._download_progress.stop()
                self._download_progress = None
            if self._validation_progress is not None:
                self._validation_progress.stop()
                self._validation_progress = None
            messagebox.showerror(
                title="Worker Error",
                message=result.get("message", "An internal error occurred"),
            )

    def _pack_widgets(self) -> None:
        """Creates and packs all the widgets."""

        # Frames
        sidebar_frame = ttk.Frame(self, width=180)
        sidebar_frame.pack(side=tk.LEFT, fill=tk.Y)
        sidebar_frame.pack_propagate(False)

        # Scrollable canvas area (top part of sidebar)
        sidebar_top = ttk.Frame(sidebar_frame)
        sidebar_top.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        sidebar_canvas = tk.Canvas(sidebar_top, highlightthickness=0, width=180)
        sidebar_scrollbar = ttk.Scrollbar(
            sidebar_top, orient="vertical", command=sidebar_canvas.yview
        )
        sidebar_canvas.configure(yscrollcommand=sidebar_scrollbar.set)

        self.buttons_frame = CollapsingFrame(sidebar_canvas)
        sidebar_canvas.create_window(
            (0, 0), window=self.buttons_frame, anchor="nw", width=180,
        )

        # Update scroll region when contents change
        def _update_scroll_region(*_args):
            sidebar_canvas.configure(scrollregion=sidebar_canvas.bbox("all"))
        self.buttons_frame.bind("<Configure>", _update_scroll_region)

        sidebar_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sidebar_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Wire mousewheel scrolling on the canvas (cross-platform)
        def _on_mousewheel(event):
            sidebar_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        sidebar_canvas.bind("<MouseWheel>", _on_mousewheel)
        # Linux (Button-4/5) scroll
        sidebar_canvas.bind("<Button-4>", lambda _e: sidebar_canvas.yview_scroll(-1, "units"))
        sidebar_canvas.bind("<Button-5>", lambda _e: sidebar_canvas.yview_scroll(1, "units"))

        # Exit button — always visible at bottom of sidebar
        exit_btn = ButtonCreator(
            sidebar_frame,
            text="Exit",
            width=12,
            command=self.exit,
            bootstyle="secondary",
        )
        exit_btn.pack(side=tk.BOTTOM, pady=6)

        main_frame = FrameCreator()
        main_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        # Treeview
        self.treeview = TreeViewSetup(main_frame, parent=self)

        self.link_operations = LinkOperations(self)

        # Scrollbar
        scrollbar = ScrollbarCreator(
            main_frame, orient="vertical", command=self.treeview.yview
        )
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Configure treeview to use the scrollbar
        self.treeview.configure(yscrollcommand=scrollbar.set)

        # Status bar at the bottom
        self._status_label = ttk.Label(self, text="", font=UI_FONT_SMALL, padding=(8, 3))
        self._status_label.pack(side=tk.BOTTOM, fill=tk.X)

        crud_frame = ttk.Frame(self.buttons_frame, padding=10)
        # -- Video management buttons
        self.add_button = ButtonCreator(
            crud_frame,
            text="Add link",
            width=12,
            command=self.link_operations.add_links,
        )
        self.add_button.pack(pady=10)

        ToolTip(
            self.add_button, text="Add new link to the database", bootstyle="info"
        )

        self.modify_button = ButtonCreator(
            crud_frame,
            text="Edit link",
            width=12,
            command=self.link_operations.edit_selected_link,
        )
        self.modify_button.pack(pady=10)

        ToolTip(self.modify_button, text="Edit selected link", bootstyle="info")

        self.delete_button = ButtonCreator(
            crud_frame,
            text="Delete link",
            width=12,
            command=self.link_operations.delete_link,
        )
        self.delete_button.pack(pady=10)

        ToolTip(self.delete_button,
                text="Delete selected links", bootstyle="danger")

        self.filter_button = ButtonCreator(
            crud_frame,
            text="Filter links",
            width=12,
            command=self.link_operations.filter_links,
        )
        self.filter_button.pack(pady=10)

        ToolTip(
            self.filter_button,
            text="Apply filters",
            bootstyle="info",
        )

        self.rate_button = ButtonCreator(
            crud_frame,
            text="Rate video",
            width=12,
            command=self.link_operations.rate_selected_video,
        )
        self.rate_button.pack(pady=10)

        ToolTip(
            self.rate_button,
            text="Apply rating to links",
            bootstyle="info",
        )

        self.manage_categories_button = ButtonCreator(
            crud_frame,
            text="Categories",
            width=12,
            command=self.link_operations.modify_categories,
        )
        self.manage_categories_button.pack(pady=10)

        ToolTip(
            self.manage_categories_button,
            text="Add or delete link categories",
            bootstyle="info",
        )

        self.refresh_button = ButtonCreator(
            crud_frame,
            text="Refresh",
            width=12,
            command=self.update_data,
        )
        self.refresh_button.pack(pady=10)

        ToolTip(self.refresh_button, text="Reset filters", bootstyle="info")

        self.download_button = ButtonCreator(
            crud_frame,
            text="Download link",
            width=12,
            command=self.link_operations.download_link,
        )
        self.download_button.pack(pady=10)

        ToolTip(
            self.download_button,
            text="Download the selected video",
            bootstyle="info",
        )

        self.check_links_button = ButtonCreator(
            crud_frame,
            text="Validate links",
            width=12,
            command=self.link_operations.check_link,
        )
        self.check_links_button.pack(pady=10)

        ToolTip(
            self.check_links_button,
            text="Check for invalid links",
            bootstyle="info",
        )

        self.watch_button = ButtonCreator(
            crud_frame,
            text="Watch video",
            width=12,
            command=self.link_operations.watch_link,
        )
        self.watch_button.pack(pady=10)

        ToolTip(
            self.watch_button,
            text="Watch video in the browser",
            bootstyle="info",
        )
        self.buttons_frame.add(child=crud_frame, title="Videos")

        # -- Appearance section (theme controls)
        appearance_frame = ttk.Frame(self.buttons_frame, padding=10)

        self.change_theme_button = ButtonCreator(
            appearance_frame,
            text="Themes...",
            width=12,
            command=lambda: ChooseThemes(self),
            bootstyle="info",
        )
        self.change_theme_button.pack(pady=10)

        ToolTip(
            self.change_theme_button,
            text="Change the appearance of the GUI",
            bootstyle="info",
        )

        self.swap_var = tk.IntVar()
        self.swap_theme_button = CheckButtonCreator(
            master=appearance_frame,
            text="Dark mode",
            width=12,
            variable=self.swap_var,
            bootstyle="round-toggle" "info",
            command=self.swap_theme,
        )
        self.swap_theme_button.pack(pady=10)

        ToolTip(
            self.swap_theme_button,
            text="Change theme",
            bootstyle="primary",
        )
        self.buttons_frame.add(child=appearance_frame, title="Appearance",
                          bootstyle="info")

        backup_frame = ttk.Frame(self.buttons_frame, padding=10)

        self.backup_button = ButtonCreator(
            backup_frame,
            text="Db backup",
            width=12,
            command=Backup.backup,
            bootstyle="warning",
        )
        self.backup_button.pack(pady=10)

        ToolTip(
            self.backup_button,
            text="Backup database",
            bootstyle="warning",
        )

        self.restore_button = ButtonCreator(
            backup_frame,
            text="Db restore",
            width=12,
            command=Backup.restore,
            bootstyle="warning",
        )
        self.restore_button.pack(pady=10)

        ToolTip(
            self.restore_button,
            text="Restore database",
            bootstyle="warning",
        )
        self.buttons_frame.add(child=backup_frame, title="Database",
                          bootstyle="warning")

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

        self._filter_query = query
        self._filter_arg = query_arg

        if query == "all":
            self.query_videos = self.db.get_videos()
        elif query == "category":
            self.query_videos = self.db.filter_videos_by_category(query_arg)
        elif query == "channel":
            self.query_videos = self.db.filter_videos_by_channel(query_arg)
        elif query == "rating":
            self.query_videos = self.db.filter_videos_by_rating(query_arg)
        elif query == "subcategory":
            self.query_videos = self.db.filter_videos_by_subcategory(query_arg)

        # Cache total count on initial/all loads
        if query == "all":
            self._total_count = len(self.query_videos or [])

        self._update_treeview()

    def _on_heading_click(self, column: str) -> None:
        """Toggle sort by column: ascending → descending → ascending."""
        if self._sort_column == column:
            self._sort_reverse = not self._sort_reverse
        else:
            self._sort_column = column
            self._sort_reverse = False
        self._update_treeview()

    def _update_treeview(self) -> None:
        """update the treeview to display videos based on the queries."""

        # -- delete fields from treeview
        for child in self.treeview.get_children():
            self.treeview.delete(child)

        if self.query_videos:
            videos = list(self.query_videos)
            # Apply active sort if set
            if self._sort_column is not None:
                col_map = {
                    "video_id": "video_id",
                    "video_title": "title",
                    "video_link": "link",
                    "video_channel": "channel",
                    "video_rating": "rating",
                }
                sort_key = col_map.get(self._sort_column, "title")
                try:
                    videos.sort(
                        key=lambda v, k=sort_key: (v.get(k) or "").lower(),
                        reverse=self._sort_reverse,
                    )
                except AttributeError:
                    videos.sort(
                        key=lambda v, k=sort_key: str(v.get(k) or ""),
                        reverse=self._sort_reverse,
                    )

            for video in videos:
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
        self._update_status_label()

    def _update_status_label(self) -> None:
        """Update the status bar with video count and filter state."""
        count = len(self.treeview.get_children())
        if self._filter_query == "all":
            self._status_label.configure(
                text=f"  {count} video{'s' if count != 1 else ''}"
            )
        else:
            total = self._total_count
            desc_map = {
                "category": f"category: {self._filter_arg}",
                "channel": f"channel: {self._filter_arg}",
                "rating": f"rating: {self._filter_arg}",
                "subcategory": f"subcategory: {self._filter_arg}",
            }
            desc = desc_map.get(self._filter_query, self._filter_query)
            self._status_label.configure(
                text=f"  {count} of {total} video{'s' if total != 1 else ''}  —  filtered by {desc}"
            )

    def color_link_with_info(self) -> None:
        """Color the links that have additional information."""

        for item in self.treeview.get_children():
            video_id: int = self.treeview.item(
                item)["values"][0]  # type:ignore
            if self.db.get_info_id(video_id):
                self.treeview.item(item, tags=("information",))
            else:
                self.treeview.item(item, tags=())

    def swap_theme(self) -> None:
        """Change the application appearance

        returns:
            None
        """

        # Get the default themes
        self._get_default_themes()

        if self.swap_var.get() == 0:
            self.primary_theme: str = self.themes["dark_theme"]
            self.style.theme_use(self.primary_theme)
        else:
            secondary_theme: str = self.themes["light_theme"]
            self.style.theme_use(secondary_theme)

        self._apply_font_size()
        self.update_idletasks()

    def _get_default_themes(self) -> dict:
        """Get the default themes from yaml_file"""

        yaml_file = script_dir.joinpath("default_themes.yaml")
        with open(yaml_file, "r") as yf:
            self.themes: dict = yaml.safe_load(yf)

        return self.themes

    def _apply_font_size(self) -> None:
        """Set persistent font size across themes"""

        self.style.configure("Treeview", font=UI_FONT)
        self.style.configure("Treeview.Heading", font=UI_FONT_BOLD)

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
        """Allow or prevent the application to quit if async tasks are pending."""

        if self.worker.has_pending_tasks():
            messagebox.showwarning(
                title="Process running",
                message="Wait for the active operation to finish!",
            )
        else:
            self._save_ui_state()
            self.worker.shutdown()
            self.quit()

    def _save_ui_state(self) -> None:
        """Save expanded/collapsed sidebar sections to a YAML file."""
        state = self.buttons_frame.get_expanded_state()
        try:
            with open(UI_STATE_FILE, "w") as f:
                yaml.dump(state, f)
        except OSError:
            pass  # non-fatal — just skip persistence

    def _restore_ui_state(self) -> None:
        """Restore sidebar section expanded/collapsed state from YAML file."""
        try:
            if UI_STATE_FILE.exists():
                with open(UI_STATE_FILE) as f:
                    state = yaml.safe_load(f) or {}
                self.buttons_frame.apply_expanded_state(state)
        except (OSError, yaml.YAMLError):
            pass  # non-fatal — use defaults


class Database(ManageDB):
    """Create the tables and connection for the database"""

    def __init__(self):
        super().__init__()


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
