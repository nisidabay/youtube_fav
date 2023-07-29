# type: ignore
import tkinter as tk
from pathlib import Path

import ttkbootstrap as ttk
import yaml
from ttkbootstrap.tooltip import ToolTip

from create_widgets import ButtonCreator, LabelCreator

script_dir = Path(__file__).resolve().parent


class ChooseThemes:
    def __init__(self, master) -> None:
        """A dialog box to change themes

        self: Instance variable.
        master: The parent tkinter widget from create_widgets.py
        """

        self.master = master
        self.create_widgets()

    def create_widgets(self) -> None:
        """Create the widgets for the Toplevel"""

        # -- Create Toplevel
        self.theme_dialog = tk.Toplevel(self.master)
        self.theme_dialog.attributes("-topmost", True)
        self.theme_dialog.title("Filter Dialog")
        self.theme_dialog.geometry(self.master.center_window(305, 250))
        self.theme_dialog.resizable(False, False)
        self.theme_dialog.columnconfigure((0, 1, 2, 3), weight=1)

        # -- Combobox values
        dark_themes = ["solar", "superhero", "darkly", "cyborg", "vapor"]
        light_themes = [
            "cosmo",
            "flatly",
            "journal",
            "litera",
            "lumen",
            "minty",
            "pulse",
            "sandstone",
            "united",
            "yeti",
            "morph",
            "simplex",
            "cerulean",
        ]

        # -- Labels
        LabelCreator(self.theme_dialog, text="Theme chooser", font=("Arial", 12)).grid(
            row=0, column=0, columnspan=3
        )
        LabelCreator(self.theme_dialog, text="Dark themes").grid(row=1, column=0)
        LabelCreator(self.theme_dialog, text="Light themes").grid(row=2, column=0)

        # -- tk variables. Store the values of the themes
        self.dark_theme_var = tk.StringVar(value=dark_themes[0])
        self.light_theme_var = tk.StringVar(value=light_themes[0])

        # -- Combobox dark_themes.
        self.cb_dark_themes = ttk.Combobox(
            self.theme_dialog,
            textvariable=self.dark_theme_var,
            values=dark_themes,
        )
        self.cb_dark_themes.grid(row=1, column=1, sticky=tk.E, padx=5, pady=15)
        # Set default value
        self.cb_dark_themes.current(0)

        # -- Combobox light_themes.
        self.cb_light_themes = ttk.Combobox(
            self.theme_dialog,
            textvariable=self.light_theme_var,
            values=light_themes,
        )
        self.cb_light_themes.grid(row=2, column=1, sticky=tk.E, padx=5, pady=15)
        # Set default value
        self.cb_light_themes.current(0)

        # -- Button select
        self.btn_select = ButtonCreator(
            self.theme_dialog, text="Apply", command=self.apply_theme
        )
        self.btn_select.grid(row=3, column=0, padx=5, pady=15)
        ToolTip(
            self.btn_select,
            text="Apply selected themes",
            bootstyle="danger",
        )

        # -- Button close
        self.btn_close = ButtonCreator(
            self.theme_dialog, text="Close", command=self.close
        )
        self.btn_close.grid(row=3, column=1, padx=5, pady=15, sticky=tk.E)
        ToolTip(
            self.btn_close,
            text="Close themes dialog",
            bootstyle="danger",
        )

        self.lbl_themes_change = LabelCreator(
            self.theme_dialog,
            text="",
            font=("Arial", 12),
            bootstyle="info",
        )
        self.lbl_themes_change.grid(row=4, column=0, columnspan=3)

    def apply_theme(self) -> None:
        """Write selected themes to file"""

        data: dict[str, str] = {
            "dark_theme": self.dark_theme_var.get(),
            "light_theme": self.light_theme_var.get(),
        }

        yaml_file = script_dir.joinpath("default_themes.yaml")
        with open(yaml_file, "w") as yf:
            yaml.dump(data, yf)

        self.lbl_themes_change.config(text="Use swap button!")

    def close(self) -> None:
        """Close dialog"""
        self.theme_dialog.destroy()


if __name__ == "__main__":
    app = ttk.Window()
    ct = ChooseThemes(app)
    app.mainloop()
