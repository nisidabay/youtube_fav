#!/usr/bin/env python3
import tkinter as tk
import ttkbootstrap as ttk  # type: ignore
from tkinter import messagebox
from ttkbootstrap.tooltip import ToolTip  # type: ignore
from create_widgets import UI_FONT_SMALL
from manage_clipboard import ClipboardSupport
from typing import Any
from video_info_dialog import VideoInfoDialog
from modify_categories import AddSubcategoryDialog


class ModifyVideos:
    """A dialog box allowing users to modify videos in the database."""

    def __init__(self, master, video_data: list) -> None:
        """
        Initialize the ModifyVideos dialog box.

        Args:
            master: The master create_widgets.py script.
                    It has some methods that we need.
            video_data: List with the video data extracted from the Treeview.
        """
        self.master = master
        self.video_data = video_data
        self.info_dialog = None
        self.video_info = None
        self.video_id = self.video_data[0]["video_id"]

        # -- Create dialog
        self.modifyvideos_dialog = tk.Toplevel(self.master)
        self.modifyvideos_dialog.attributes("-topmost", True)
        self.modifyvideos_dialog.title("Modify Video")
        self.modifyvideos_dialog.geometry(self.master.center_window(550, 620))
        self.modifyvideos_dialog.resizable(False, False)

        self._create_widgets()

    def _create_widgets(self) -> None:
        """
        Create the widgets for the ModifyVideos dialog.

        Populate the widgets with the video_data extracted from the Treeview.
        """
        # -- video_title Label
        self.video_title_label = ttk.Label(
            self.modifyvideos_dialog, text="Title")
        self.video_title_label.pack(pady=5)

        # -- video_title Entry
        self.video_title = tk.StringVar(value=self.video_data[0]["title"])

        self.video_title_entry = ttk.Entry(
            self.modifyvideos_dialog, width=60, textvariable=self.video_title
        )
        self.video_title_entry.pack()
        self.video_title_entry.focus_set()
        # -- Enable clipboard support on the widget
        ClipboardSupport(self.video_title_entry)

        # -- video_link Label
        video_link_label = ttk.Label(self.modifyvideos_dialog, text="Link")
        video_link_label.pack(pady=5)

        # --video_link Entry
        self.video_link = tk.StringVar(value=self.video_data[0]["link"])

        self.video_link_entry = ttk.Entry(
            self.modifyvideos_dialog, width=60, textvariable=self.video_link
        )
        self.video_link_entry.pack()
        # -- Enable clipboard support on the widget
        ClipboardSupport(self.video_link_entry)

        # --video_channel_label
        video_channel_label = ttk.Label(
            self.modifyvideos_dialog, text="Channel")
        video_channel_label.pack(pady=5)

        # --video_channel Combobox
        # --get the video channel as a string
        self.video_channel_var = tk.StringVar(
            value=self.video_data[0]["channel"])

        # --store all the channels avaiable
        channels = self.master.db._show_channels()
        self.cb_video_channels = ttk.Combobox(
            self.modifyvideos_dialog,
            textvariable=self.video_channel_var,
            values=channels,
        )
        self.cb_video_channels.pack(pady=5)

        # -- Enable clipboard support on the widget
        ClipboardSupport(self.cb_video_channels)

        # --video_categories Label
        video_categories_label = ttk.Label(
            self.modifyvideos_dialog, text="Category")
        video_categories_label.pack(pady=5)

        # --video_categories Combobox
        # --get the video category as a string
        self.category_var = tk.StringVar(
            value=(
                str(self.video_data[0]["categories"][0])
                if self.video_data[0]["categories"]
                else ""
            )
        )

        # --store all the categories available
        categories = self.master.db._show_categories()
        self.cb_video_categories = ttk.Combobox(
            self.modifyvideos_dialog,
            textvariable=self.category_var,
            values=categories,
        )
        self.cb_video_categories.pack(pady=5)

        # -- Enable clipboard support on the widget
        ClipboardSupport(self.cb_video_categories)

        # --subcategories Label
        # subcategory_label = ttk.Label(
        #     self.modifyvideos_dialog, text="Subcategories"
        # )
        # subcategory_label.pack(pady=(10, 0))

        # -- Two-pane subcategory selector
        subcat_frame = ttk.LabelFrame(
            self.modifyvideos_dialog, text="Subcategories")
        subcat_frame.pack(pady=5, padx=20, fill=tk.X)

        # Current subcategories (left)
        left_frame = ttk.Frame(subcat_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(5, 0))
        ttk.Label(
            left_frame, text="Linked:", font=UI_FONT_SMALL, foreground="gray"
        ).pack(anchor=tk.W, pady=(2, 0))
        self.current_subcat_listbox = tk.Listbox(
            left_frame,
            selectmode=tk.SINGLE,
            height=6,
            exportselection=False,
        )
        current_scroll = ttk.Scrollbar(
            left_frame,
            orient=tk.VERTICAL,
            command=self.current_subcat_listbox.yview,
        )
        self.current_subcat_listbox.configure(
            yscrollcommand=current_scroll.set)
        self.current_subcat_listbox.pack(
            side=tk.LEFT, fill=tk.BOTH, expand=True)
        current_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        # Move buttons (middle)
        btn_frame = ttk.Frame(subcat_frame)
        btn_frame.pack(side=tk.LEFT, padx=10)
        self.add_subcat_btn = ttk.Button(
            btn_frame,
            text="→",
            width=3,
            command=self._add_selected_subcategory,
            bootstyle="success-outline",
        )
        self.add_subcat_btn.pack(pady=2)
        ToolTip(self.add_subcat_btn, text="Add to video")

        self.remove_subcat_btn = ttk.Button(
            btn_frame,
            text="←",
            width=3,
            command=self._remove_selected_subcategory,
            bootstyle="danger-outline",
        )
        self.remove_subcat_btn.pack(pady=2)
        ToolTip(self.remove_subcat_btn, text="Remove from video")

        # Available subcategories (right)
        right_frame = ttk.Frame(subcat_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(0, 5))
        ttk.Label(
            right_frame, text="Available:", font=UI_FONT_SMALL, foreground="gray"
        ).pack(anchor=tk.W, pady=(2, 0))
        self.available_subcat_listbox = tk.Listbox(
            right_frame,
            selectmode=tk.SINGLE,
            height=6,
            exportselection=False,
        )
        avail_scroll = ttk.Scrollbar(
            right_frame,
            orient=tk.VERTICAL,
            command=self.available_subcat_listbox.yview,
        )
        self.available_subcat_listbox.configure(
            yscrollcommand=avail_scroll.set)
        self.available_subcat_listbox.pack(
            side=tk.LEFT, fill=tk.BOTH, expand=True)
        avail_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        # Add new subcategory button
        ttk.Separator(self.modifyvideos_dialog, orient=tk.HORIZONTAL).pack(
            fill=tk.X, padx=20, pady=(10, 8)
        )
        self.add_new_subcat_btn = ttk.Button(
            self.modifyvideos_dialog,
            text="+ New",
            command=self._show_add_subcategory_dialog,
            bootstyle="info-outline",
        )
        self.add_new_subcat_btn.pack(fill=tk.X, ipadx=40)

        # -- Populate subcategories when category changes
        self.category_var.trace_add("write", self._update_subcategory_lists)
        self._update_subcategory_lists()
        # -- Pre-select the video's current subcategories
        self._preselect_current_subcategories()

        # --add_info Checkbutton
        self.info_var = tk.BooleanVar()
        add_info = ttk.Checkbutton(
            self.modifyvideos_dialog,
            text="Additional info",
            width=12,
            variable=self.info_var,
            bootstyle="round-toggle",
            command=self.toggle_info_dialog,
        )
        add_info.pack(pady=10)

        ToolTip(
            add_info,
            text="Add additional video information or resources",
            bootstyle="danger",
        )

        # --add_button Button
        add_button = ttk.Button(
            self.modifyvideos_dialog, text="Save changes", command=self._save_values
        )
        add_button.pack(padx=10, side=tk.LEFT, fill=tk.X,
                        anchor=tk.CENTER, expand=True)

        ToolTip(
            add_button,
            text="Save and close",
            bootstyle="danger",
        )

        # --close_button Button
        close_button = ttk.Button(
            self.modifyvideos_dialog,
            text="Cancel",
            command=self.modifyvideos_dialog.destroy,
        )
        close_button.pack(
            padx=10, side=tk.LEFT, fill=tk.X, anchor=tk.CENTER, expand=True
        )

        ToolTip(
            close_button,
            text="Cancel without saving",
            bootstyle="danger",
        )

        # Wait until dialog is destroyed
        self.master.wait_window(self.modifyvideos_dialog)

    def toggle_info_dialog(self) -> None:
        """Toggle the Additional info dialog — open on check, close on uncheck."""
        if self.info_var.get():
            self.video_info = self.master.db.get_info_text(self.video_id)
            self.info_dialog = VideoInfoDialog(
                prefill_text=self.video_info or "")
        else:
            if self.info_dialog is not None and self.info_dialog.winfo_exists():
                self.info_dialog.destroy()
            self.info_dialog = None

    def _update_subcategory_lists(self, *args: object) -> None:
        """Populate both the current and available subcategory lists."""
        # Clear lists
        self.current_subcat_listbox.delete(0, tk.END)
        self.available_subcat_listbox.delete(0, tk.END)

        category = self.category_var.get()
        if not category:
            return

        # Get all subcategories for this category
        all_subs = self.master.db.get_subcategories_for_category(category)
        video_subs = set(
            self.master.db.get_subcategories_for_video(self.video_id))

        for sub in sorted(all_subs):
            if sub in video_subs:
                self.current_subcat_listbox.insert(tk.END, sub)
            else:
                self.available_subcat_listbox.insert(tk.END, sub)

    def _preselect_current_subcategories(self) -> None:
        """No longer needed - lists are populated in _update_subcategory_lists."""
        pass

    def _add_selected_subcategory(self) -> None:
        """Move selected subcategory from Available to Current."""
        selected = self.available_subcat_listbox.curselection()
        if not selected:
            messagebox.showwarning(
                "No Selection",
                "Please select a subcategory from Available.",
            )
            return
        for i in reversed(selected):
            name = self.available_subcat_listbox.get(i)
            self.available_subcat_listbox.delete(i)
            self.current_subcat_listbox.insert(tk.END, name)

    def _remove_selected_subcategory(self) -> None:
        """Move selected subcategory from Current to Available."""
        selected = self.current_subcat_listbox.curselection()
        if not selected:
            messagebox.showwarning(
                "No Selection",
                "Please select a subcategory from Current.",
            )
            return
        for i in reversed(selected):
            name = self.current_subcat_listbox.get(i)
            self.current_subcat_listbox.delete(i)
            self.available_subcat_listbox.insert(tk.END, name)

    def _show_add_subcategory_dialog(self) -> None:
        """Show dialog to create a new subcategory under the current category."""
        category = self.category_var.get()
        if not category:
            messagebox.showwarning(
                "No category",
                "Please select a category first.",
            )
            return

        dialog = AddSubcategoryDialog(self.modifyvideos_dialog, category)
        self.modifyvideos_dialog.wait_window(dialog)

        if name := dialog.result:
            category_id = self.master.db.get_category_id(category)
            if category_id is None:
                messagebox.showerror(
                    "Error", f"Category '{category}' not found.")
                return

            # Check for duplicates
            existing = self.master.db.get_subcategories_for_category(category)
            if name in existing:
                messagebox.showinfo(
                    "Already exists",
                    f"Subcategory '{name}' already exists under '{category}'.",
                )
                return

            # Insert into database
            new_id = self.master.db.insert_subcategory(category_id, name)
            if new_id is None:
                messagebox.showerror("Error", "Failed to create subcategory.")
                return

            # Refresh lists
            self._update_subcategory_lists()
            messagebox.showinfo("Added", f"Subcategory '{name}' created.")

    def _add_inline_subcategory(self) -> None:
        """Create a new subcategory inline and add it to the video."""
        name = self.new_subcategory_var.get().strip()
        if not name:
            messagebox.showwarning(
                "Empty name", "Please enter a subcategory name.")
            return

        category = self.category_var.get()
        if not category:
            messagebox.showwarning(
                "No category", "Please select a category first.")
            return

        category_id = self.master.db.get_category_id(category)
        if category_id is None:
            messagebox.showerror("Error", f"Category '{category}' not found.")
            return

        # Check for duplicates
        existing = self.master.db.get_subcategories_for_category(category)
        if name in existing:
            messagebox.showinfo(
                "Already exists",
                f"Subcategory '{name}' already exists under '{category}'.",
            )
            self.new_subcategory_var.set("")
            self._update_subcategory_lists()
            return

        # Insert into database
        new_id = self.master.db.insert_subcategory(category_id, name)
        if new_id is None:
            messagebox.showerror("Error", "Failed to create subcategory.")
            return

        # Add to current list
        self.current_subcat_listbox.insert(tk.END, name)
        self.new_subcategory_var.set("")
        self._update_subcategory_lists()

    def _get_selected_subcategories(self) -> list[str]:
        """Return list of subcategory names currently linked to the video."""
        return [
            self.current_subcat_listbox.get(i)
            for i in range(self.current_subcat_listbox.size())
        ]

    def _save_values(self) -> None:
        """
        Show the values of the current video

        """
        if self._validate_fields():
            self._update_values()

    def _update_values(self) -> None:
        """
        Update the values of the current video in the database.
        """
        title: str = self.video_title.get()
        link: str = self.video_link.get()
        channel: str = self.video_channel_var.get()
        category: str = self.category_var.get()

        self.master.db.update_video(
            self.video_id,
            title,
            link,
            channel,
            category,
            subcategories=self._get_selected_subcategories(),
        )

        # Update notes (inline in videos.notes)
        if self._check_video_info():
            self.master.db.update_video_notes(
                self.video_id, self.info_dialog.additional_information
            )  # type: ignore
        else:
            self.master.db.update_video_notes(self.video_id, None)

        # -- Refresh and display the new video in the Treeview
        self.master.update_data(query="all")

        # -- Video modified
        messagebox.showinfo(
            title="Information modified",
            message="The video information has been modified",
        )
        # -- Close AddVideos dialog
        self.modifyvideos_dialog.destroy()

    def _insert_video_information(self) -> None:
        """
        Insert the additional information for the video into the database.
        """
        info_text = self.info_dialog.additional_information  # type: ignore
        self.master.db.update_video_notes(self.video_id, info_text)

    def _validate_fields(self) -> bool:
        """
        Validate the video details before inserting into "video_table".

        Returns:
            bool: True if all fields are valid, False otherwise.
        """
        fields_to_validate = [
            self.video_title.get(),
            self.video_link.get(),
            self.video_channel_var.get(),
            self.category_var.get(),
        ]

        for field in fields_to_validate:
            if field == "":
                messagebox.showerror(
                    title="Empty fields", message="Empty field not allowed"
                )
                return False

        return True

    def _check_video_info(self) -> bool:
        """
        Check if the video has additional information.

        Returns:
            bool: True if the video has additional information, False otherwise.
        """
        if self.info_dialog is not None and self.info_dialog.additional_information:
            return True
        return False
