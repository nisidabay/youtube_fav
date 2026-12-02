#!/usr/bin/env python3
"""Main GUI window for youtube_fav."""

import tkinter as tk
from pathlib import Path
from tkinter import messagebox

import ttkbootstrap as ttk  # type: ignore
import yaml
from ttkbootstrap.tooltip import ToolTip

from chatty_crud import ManageDB
from create_widgets import (
    TreeViewSetup,
    UI_FONT,
    UI_FONT_BOLD,
)
from async_worker import AsyncWorker
from link_operations import LinkOperations
from progressbar_dialog import ProgressDialog
from sidebar import SidebarBuilder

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
        self.geometry("1200x650")
        self.center_window(1200, 650)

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

        self.db = ManageDB()

        # Column sort state (must be before _pack_widgets — init tree update needs it)
        self._sort_column: str | None = None
        self._sort_reverse: bool = False

        # Build sidebar (treeview, buttons, status bar)
        self.link_operations = LinkOperations(self)
        SidebarBuilder(self)
        self.update_data()

        # Bind column heading clicks to sort
        for col in (
            "video_title",
            "video_link",
            "video_channel",
            "video_rating",
        ):
            self.treeview.heading(col, command=lambda c=col: self._on_heading_click(c))

        # Restore saved UI state (expanded sections)
        self._restore_ui_state()

        # Ensure window-close (X button) saves state too
        self.protocol("WM_DELETE_WINDOW", self.exit)

        # Keyboard shortcuts
        self.bind("<Delete>", lambda _e: self.link_operations.delete_video())
        self.bind("<Control-n>", lambda _e: self.link_operations.add_videos())
        self.bind("<Control-f>", lambda _e: self.link_operations.filter_videos())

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
                _msg = "All videos are valid!"
            elif broken_count == 1:
                _msg = f"{broken_count} invalid video found!"
            else:
                _msg = f"{broken_count} invalid videos found!"
            messagebox.showinfo(title="Checking videos", message=_msg)

        elif result_type == "download_progress":
            if self._download_progress is not None:
                percent = result.get("percent", 0)
                self._download_progress.set_progress(percent)

        elif result_type == "download_done":
            if self._download_progress is not None:
                self._download_progress.stop()
                self._download_progress = None
            messagebox.showinfo(
                title="Video Downloaded",
                message=result.get("message", "Video downloaded!"),
            )

        elif result_type == "download_error":
            if self._download_progress is not None:
                self._download_progress.stop()
                self._download_progress = None
            messagebox.showerror(
                title="Error",
                message=result.get("message", "Failed to download video"),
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
                    "", tk.END, iid=video_id, values=(title, link, channel, rating)
                )

        else:
            messagebox.showwarning(
                title="No videos found", message="The database has no videos!"
            )

        self.color_link_with_info()
        self._select_first_row()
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

    def _select_first_row(self) -> None:
        """Select the first row in the treeview so keyboard shortcuts work."""

        children = self.treeview.get_children()
        if children:
            self.treeview.selection_set(children[0])
            self.treeview.see(children[0])

    def color_link_with_info(self) -> None:
        """Color the links that have additional information."""

        # item_ids are the item IDs (video_ids) directly
        item_ids = self.treeview.get_children()
        if not item_ids:
            return

        # Build a set of video_ids that have notes (single query)
        # item_ids are strings from treeview; convert DB ints to str for comparison
        placeholders = ",".join("?" for _ in item_ids)
        query = f"SELECT id FROM videos WHERE notes IS NOT NULL AND notes != '' AND id IN ({placeholders})"
        self.db.cursor.execute(query, item_ids)
        info_video_ids = {str(row[0]) for row in self.db.cursor.fetchall()}

        # item_ids are the item IDs (video_ids) directly
        for item in item_ids:
            if item in info_video_ids:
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
