import tkinter as tk

import ttkbootstrap as ttk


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

    def show_popup_menu(self, event) -> None:
        """Create a context menu with a delay before showing."""

        self._menu = ttk.Menu(self, tearoff=0, font=("Arial", 12))
        self._menu.add_command(
            label="Add video", command=self.parent.link_operations.add_links
        )
        self._menu.add_command(
            label="Delete video", command=self.parent.link_operations.delete_link
        )
        self._menu.add_command(
            label="Filter videos", command=self.parent.link_operations.filter_links
        )
        self._menu.add_command(
            label="Modify video", command=self.parent.link_operations.edit_selected_link
        )
        self._menu.add_command(
            label="Rate videos", command=self.parent.link_operations.rate_selected_video
        )

        # define the delay time in milliseconds (adjust as needed)
        popup_menu_delay_time = 200

        # schedule the showing of the popup menu after the delay
        self.after(
            popup_menu_delay_time,
            lambda: self._menu.tk_popup(event.x_root, event.y_root),
        )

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
<<<<<<< HEAD
        self.tag_configure("validating", foreground="#8B008B")
=======
        self.tag_configure("validating", foreground="orange")
>>>>>>> development
