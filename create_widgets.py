#!/usr/bin/env python3

import tkinter as tk

import ttkbootstrap as ttk

# App-wide font configuration
UI_FONT = ("Fira Sans", 11)
UI_FONT_BOLD = ("Fira Sans", 11, "bold")
UI_FONT_SMALL = ("Fira Sans", 9, "italic")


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


class ScrollbarCreator(ttk.Scrollbar):
    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)


class ScrolledtextCreator(ttk.ScrolledText):
    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)


class TreeViewSetup(ttk.Treeview):
    def __init__(self, main_frame, parent):
        self.parent = parent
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

        self.bind("<Button-3>", self.show_popup_menu)
        self.bind("<Double-Button-1>", self._on_double_click)
        self._ctx_menu = None  # Built lazily when needed

    def _build_context_menu(self) -> None:
        """Build the right-click context menu (built lazily after all init is done)."""
        if self._ctx_menu is not None:
            return
        self._ctx_menu = tk.Menu(self, tearoff=0)
        self._ctx_menu.add_command(
            label="Add link", command=self.parent.link_operations.add_links
        )
        self._ctx_menu.add_command(
            label="Edit link", command=self.parent.link_operations.edit_selected_link
        )
        self._ctx_menu.add_command(
            label="Delete link", command=self.parent.link_operations.delete_link
        )
        self._ctx_menu.add_separator()
        self._ctx_menu.add_command(
            label="Watch video", command=self.parent.link_operations.watch_link
        )
        self._ctx_menu.add_command(
            label="Download link", command=self.parent.link_operations.download_link
        )
        self._ctx_menu.add_command(
            label="Validate links", command=self.parent.link_operations.check_link
        )
        self._ctx_menu.add_separator()
        self._ctx_menu.add_command(
            label="Rate video", command=self.parent.link_operations.rate_selected_video
        )
        self._ctx_menu.add_command(
            label="Filter links", command=self.parent.link_operations.filter_links
        )
        self._ctx_menu.add_command(
            label="Categories", command=self.parent.link_operations.modify_categories
        )
        self._ctx_menu.add_separator()
        self._ctx_menu.add_command(
            label="Refresh", command=self.parent.update_data
        )

    def show_popup_menu(self, event) -> None:
        """Show the context menu, disabling selection-dependent items when nothing is selected."""
        self._build_context_menu()
        has_selection = bool(self.selection())
        state = "normal" if has_selection else "disabled"
        for label in ("Edit link", "Delete link", "Watch video", "Download link", "Rate video"):
            self._ctx_menu.entryconfigure(label, state=state)
        self._ctx_menu.tk_popup(event.x_root, event.y_root)

    def _on_double_click(self, event) -> None:
        """Double-click opens edit dialog for the selected row."""
        if self.selection():
            self.parent.link_operations.edit_selected_link()

    def setup_headings(self):
        headings = {
            "video_id": "#",
            "video_title": "Title",
            "video_link": "Link",
            "video_channel": "Channel",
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
        self.tag_configure("information", foreground="#2ecc71")
        self.tag_configure("validating", foreground="orange")
