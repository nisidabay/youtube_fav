#!/usr/bin/env python3
"""Sidebar layout for the YouTube Favorites GUI.

Extracted from make_gui.py to reduce its size and improve readability.
"""

import tkinter as tk
from tkinter import ttk

import ttkbootstrap as ttk  # type: ignore
from ttkbootstrap.tooltip import ToolTip

from choose_themes import ChooseThemes
from collap_frame import CollapsingFrame
from create_widgets import (
    ButtonCreator,
    CheckButtonCreator,
    FrameCreator,
    ScrollbarCreator,
    TreeViewSetup,
    UI_FONT,
    UI_FONT_BOLD,
    UI_FONT_SMALL,
)
from backup_utils import Backup


class SidebarBuilder:
    """Build and manage the sidebar UI for MakeGui."""

    def __init__(self, master) -> None:
        self.master = master
        self._build()

    def _build(self) -> None:
        """Create and pack all sidebar widgets."""
        self._build_sidebar_frame()
        self._build_main_area()
        self._build_status_bar()
        self._build_buttons()
        self._build_appearance_section()
        self._build_backup_section()

    def _build_sidebar_frame(self) -> None:
        """Create the scrollable sidebar frame on the left."""
        sidebar_frame = ttk.Frame(self.master, width=220)
        sidebar_frame.pack(side=tk.LEFT, fill=tk.Y)
        sidebar_frame.pack_propagate(False)

        sidebar_top = ttk.Frame(sidebar_frame)
        sidebar_top.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        sidebar_canvas = tk.Canvas(sidebar_top, highlightthickness=0, width=220)
        sidebar_scrollbar = ttk.Scrollbar(
            sidebar_top, orient="vertical", command=sidebar_canvas.yview
        )
        sidebar_canvas.configure(yscrollcommand=sidebar_scrollbar.set)

        self.buttons_frame = CollapsingFrame(sidebar_canvas)
        self.master.buttons_frame = self.buttons_frame
        sidebar_canvas.create_window(
            (0, 0),
            window=self.buttons_frame,
            anchor="nw",
            width=220,
        )

        def _update_scroll_region(*_args):
            sidebar_canvas.configure(scrollregion=sidebar_canvas.bbox("all"))

        self.buttons_frame.bind("<Configure>", _update_scroll_region)

        sidebar_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sidebar_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        def _on_mousewheel(event):
            sidebar_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        sidebar_canvas.bind("<MouseWheel>", _on_mousewheel)
        sidebar_canvas.bind(
            "<Button-4>", lambda _e: sidebar_canvas.yview_scroll(-1, "units")
        )
        sidebar_canvas.bind(
            "<Button-5>", lambda _e: sidebar_canvas.yview_scroll(1, "units")
        )

        # Exit button at bottom of sidebar
        exit_btn = ButtonCreator(
            sidebar_frame,
            text="Exit",
            width=12,
            command=self.master.exit,
            bootstyle="secondary",
        )
        exit_btn.pack(side=tk.BOTTOM, pady=6)

    def _build_main_area(self) -> None:
        """Create the main content area (treeview + scrollbar)."""
        main_frame = FrameCreator()
        main_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        self.master.treeview = TreeViewSetup(main_frame, parent=self.master)

        scrollbar = ScrollbarCreator(
            main_frame, orient="vertical", command=self.master.treeview.yview
        )
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.master.treeview.configure(yscrollcommand=scrollbar.set)

    def _build_status_bar(self) -> None:
        """Create the status bar at the bottom."""
        self.master._status_label = ttk.Label(
            self.master, text="", font=UI_FONT_SMALL, padding=(8, 3)
        )
        self.master._status_label.pack(side=tk.BOTTOM, fill=tk.X)

    def _build_buttons(self) -> None:
        """Build all button groups in the sidebar."""
        self._build_crud_group()
        self._build_media_group()
        self._build_metadata_group()
        self._build_data_group()

    def _build_crud_group(self) -> None:
        """Create the CRUD button group."""
        crud_frame = ttk.Frame(self.buttons_frame, padding=10, relief="sunken", borderwidth=1)

        self.master.add_button = ButtonCreator(
            crud_frame, text="Add video", width=12,
            command=self.master.link_operations.add_videos,
        )
        self.master.add_button.pack(pady=10)
        ToolTip(self.master.add_button, text="Add a new video to the database", bootstyle="info")

        self.master.modify_button = ButtonCreator(
            crud_frame, text="Edit video", width=12,
            command=self.master.link_operations.edit_selected_video,
        )
        self.master.modify_button.pack(pady=10)
        ToolTip(self.master.modify_button, text="Edit selected video", bootstyle="info")

        self.master.delete_button = ButtonCreator(
            crud_frame, text="Delete video", width=12,
            command=self.master.link_operations.delete_video,
        )
        self.master.delete_button.pack(pady=10)
        ToolTip(self.master.delete_button, text="Delete selected videos", bootstyle="danger")

        self.buttons_frame.add(child=crud_frame, title="CRUD")

    def _build_media_group(self) -> None:
        """Create the Media button group."""
        media_frame = ttk.Frame(self.buttons_frame, padding=10, relief="sunken", borderwidth=1)

        self.master.watch_button = ButtonCreator(
            media_frame, text="Watch video", width=12,
            command=self.master.link_operations.watch_video,
        )
        self.master.watch_button.pack(pady=10)
        ToolTip(self.master.watch_button, text="Watch video in the browser", bootstyle="info")

        self.master.browse_youtube_button = ButtonCreator(
            media_frame, text="Browse YouTube", width=16,
            command=self.master.link_operations.browse_youtube,
        )
        self.master.browse_youtube_button.pack(pady=10)
        ToolTip(self.master.browse_youtube_button, text="Open YouTube homepage in the browser", bootstyle="info")

        self.master.download_button = ButtonCreator(
            media_frame, text="Download video", width=12,
            command=self.master.link_operations.download_video,
        )
        self.master.download_button.pack(pady=10)
        ToolTip(self.master.download_button, text="Download the selected video", bootstyle="info")

        self.master.check_links_button = ButtonCreator(
            media_frame, text="Validate videos", width=16,
            command=self.master.link_operations.check_videos,
        )
        self.master.check_links_button.pack(pady=10)
        ToolTip(self.master.check_links_button, text="Check for invalid videos", bootstyle="info")

        self.buttons_frame.add(child=media_frame, title="Media")

    def _build_metadata_group(self) -> None:
        """Create the Metadata button group."""
        metadata_frame = ttk.Frame(self.buttons_frame, padding=10, relief="sunken", borderwidth=1)

        self.master.rate_button = ButtonCreator(
            metadata_frame, text="Rate video", width=12,
            command=self.master.link_operations.rate_selected_video,
        )
        self.master.rate_button.pack(pady=10)
        ToolTip(self.master.rate_button, text="Apply rating to video", bootstyle="info")

        self.master.filter_button = ButtonCreator(
            metadata_frame, text="Filter videos", width=12,
            command=self.master.link_operations.filter_videos,
        )
        self.master.filter_button.pack(pady=10)
        ToolTip(self.master.filter_button, text="Apply filters", bootstyle="info")

        self.master.manage_categories_button = ButtonCreator(
            metadata_frame, text="Categories", width=12,
            command=self.master.link_operations.modify_categories,
        )
        self.master.manage_categories_button.pack(pady=10)
        ToolTip(self.master.manage_categories_button, text="Add or delete video categories", bootstyle="info")

        self.buttons_frame.add(child=metadata_frame, title="Metadata")

    def _build_data_group(self) -> None:
        """Create the Data button group (Refresh)."""
        data_frame = ttk.Frame(self.buttons_frame, padding=10, relief="sunken", borderwidth=1)

        self.master.refresh_button = ButtonCreator(
            data_frame, text="Refresh", width=12,
            command=self.master.update_data,
        )
        self.master.refresh_button.pack(pady=10)
        ToolTip(self.master.refresh_button, text="Reset filters", bootstyle="info")

        self.buttons_frame.add(child=data_frame, title="Data")

    def _build_appearance_section(self) -> None:
        """Create the Appearance section."""
        appearance_frame = ttk.Frame(self.buttons_frame, padding=10)

        self.master.change_theme_button = ButtonCreator(
            appearance_frame, text="Themes...", width=12,
            command=lambda: ChooseThemes(self.master),
            bootstyle="info",
        )
        self.master.change_theme_button.pack(pady=10)
        ToolTip(self.master.change_theme_button, text="Change the appearance of the GUI", bootstyle="info")

        self.master.swap_var = tk.IntVar()
        self.master.swap_theme_button = CheckButtonCreator(
            master=appearance_frame, text="Dark mode", width=12,
            variable=self.master.swap_var,
            bootstyle=("round-toggle", "info"),
            command=self.master.swap_theme,
        )
        self.master.swap_theme_button.pack(pady=10)
        ToolTip(self.master.swap_theme_button, text="Change theme", bootstyle="primary")

        self.buttons_frame.add(child=appearance_frame, title="Appearance", bootstyle="info")

    def _build_backup_section(self) -> None:
        """Create the Database backup/restore section."""
        backup_frame = ttk.Frame(self.buttons_frame, padding=10)

        self.master.backup_button = ButtonCreator(
            backup_frame, text="Backup DB", width=12,
            command=Backup.backup, bootstyle="warning",
        )
        self.master.backup_button.pack(pady=10)
        ToolTip(self.master.backup_button, text="Backup database", bootstyle="warning")

        self.master.restore_button = ButtonCreator(
            backup_frame, text="Restore DB", width=12,
            command=Backup.restore, bootstyle="warning",
        )
        self.master.restore_button.pack(pady=10)
        ToolTip(self.master.restore_button, text="Restore database", bootstyle="warning")

        self.buttons_frame.add(child=backup_frame, title="Database", bootstyle="warning")
