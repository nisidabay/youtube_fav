#!/usr/bin/env python3
"""Unified dialog for entering additional information about a video.

Used by both AddVideos and ModifyVideos — replaces the duplicate
VideoInfo classes that were previously in add_videos.py and modify_videos.py.
"""

import tkinter as tk

import ttkbootstrap as ttk  # type: ignore
from ttkbootstrap.tooltip import ToolTip  # type: ignore

from create_widgets import UI_FONT_SMALL
from manage_clipboard import ClipboardSupport


class VideoInfoDialog(tk.Toplevel):
    """A dialog box for entering additional information for a video.

    Optional prefill_text populates the text area (used when editing
    an existing video that already has additional info).
    """

    def __init__(self, prefill_text: str = "") -> None:
        """Initialize the VideoInfo dialog box.

        Args:
            prefill_text: Text to pre-populate in the text area.
        """
        super().__init__()

        self.title("Video Information")
        self.attributes("-topmost", True)
        self.geometry("550x400")
        self.resizable(False, False)
        self.additional_information: str = ""

        self._create_widgets()

        if prefill_text:
            self.video_info_text.insert("1.0", prefill_text)

        # Enable clipboard support on the text widget
        ClipboardSupport(self.video_info_text)

    def _create_widgets(self) -> None:
        """Create the widgets for the VideoInfo dialog."""
        label_info = ttk.Label(
            self, text="Additional information for the video",
            font=UI_FONT_SMALL,
        )
        label_info.pack(pady=5)

        scrolled_text_frame = ttk.Frame(self, padding=(5, 5))
        buttons_frame = ttk.Frame(self, padding=(5, 5))

        self.video_info_text = ttk.ScrolledText(scrolled_text_frame)
        self.video_info_text.pack()

        add_button = ttk.Button(
            buttons_frame, text="Add", command=self._get_info,
        )
        add_button.pack(side=tk.LEFT, padx=5)

        ToolTip(
            add_button,
            text="Save video information or resources",
            bootstyle="info",
        )

        close_button = ttk.Button(
            buttons_frame, text="Close", command=self._cancel,
        )
        close_button.pack(side=tk.LEFT, padx=5)

        ToolTip(
            close_button,
            text="Close without saving video information or resources",
            bootstyle="info",
        )

        buttons_frame.pack(pady=10)
        scrolled_text_frame.pack(padx=5, pady=5)

    def _get_info(self) -> None:
        """Retrieve the additional information from the text widget and close."""
        text = self.video_info_text.get("1.0", tk.END).strip()
        if text:
            self.additional_information = text
        self.destroy()

    def _cancel(self) -> None:
        """Close the dialog without saving."""
        self.destroy()
