#!/usr/bin/env python3
from pathlib import Path

import ttkbootstrap as ttk  # type:ignore

from ttkbootstrap.style import Bootstyle


IMG_PATH = Path(__file__).parent / "assets"


class CollapsingFrame(ttk.Frame):
    """A collapsible frame widget that opens and closes with a click."""

    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.columnconfigure(0, weight=1)
        self.cumulative_rows = 0
        self._sections: dict[str, ttk.Frame] = {}

        # widget images
        self.images = [
            ttk.PhotoImage(file=IMG_PATH / "icons8_double_up_24px.png"),
            ttk.PhotoImage(file=IMG_PATH / "icons8_double_right_24px.png"),
        ]

    def add(self, child, title="", bootstyle="primary", **kwargs):
        """Add a child to the collapsible frame

        Parameters:

            child (Frame):
                The child frame to add to the widget.

            title (str):
                The title appearing on the collapsible section header.

            bootstyle (str):
                The style to apply to the collapsible section header.

            **kwargs (Dict):
                Other optional keyword arguments.
        """
        if child.winfo_class() != "TFrame":
            return

        style_color = Bootstyle.ttkstyle_widget_color(bootstyle)
        frm = ttk.Frame(self, bootstyle=style_color)
        frm.grid(row=self.cumulative_rows, column=0, sticky="ew")

        # header title
        header = ttk.Label(master=frm, text=title, bootstyle=(style_color, "inverse"))
        if kwargs.get("textvariable"):
            header.configure(textvariable=kwargs.get("textvariable"))
        header.pack(side=ttk.LEFT, fill=ttk.BOTH, padx=10)

        # header toggle button
        def _func(c=child):
            return self._toggle_open_close(c)

        btn = ttk.Button(
            master=frm, image=self.images[0], bootstyle=style_color, command=_func
        )
        btn.pack(side=ttk.RIGHT)

        # assign toggle button to child so that it can be toggled
        child.btn = btn
        child.grid(row=self.cumulative_rows + 1, column=0, sticky="nsew")
        self._sections[title] = child

        child.grid_remove()
        # increment the row assignment
        self.cumulative_rows += 2

    def _toggle_open_close(self, child):
        """Open or close the section and change the toggle button
        image accordingly.

        Parameters:

            child (Frame):
                The child element to add or remove from grid manager.
        """
        if child.winfo_viewable():
            child.grid_remove()
            child.btn.configure(image=self.images[1])
        else:
            child.grid()
            child.btn.configure(image=self.images[0])

    def get_expanded_state(self) -> dict[str, bool]:
        """Return {title: is_expanded} for all added sections."""
        return {title: child.winfo_viewable() for title, child in self._sections.items()}

    def apply_expanded_state(self, state: dict[str, bool]) -> None:
        """Restore expanded/collapsed state for matching sections."""
        for title, child in self._sections.items():
            should_expand = state.get(title, False)
            is_expanded = child.winfo_viewable()
            if should_expand != is_expanded:
                self._toggle_open_close(child)


if __name__ == "__main__":
    app = ttk.Window(minsize=(300, 1))

    cf = CollapsingFrame(app)
    cf.pack(fill=ttk.Y)

    # option group 1
    group1 = ttk.Frame(cf, padding=10)
    for x in range(5):
        ttk.Checkbutton(group1, text=f"Option {x + 1}").pack(fill=ttk.Y)
    cf.add(child=group1, title="Option Group 1", bootstyle="info")

    # option group 2
    group2 = ttk.Frame(cf, padding=10)
    for x in range(5):
        ttk.Checkbutton(group2, text=f"Option {x + 1}").pack(fill=ttk.Y)
    cf.add(group2, title="Option Group 2", bootstyle="danger")

    # option group 3
    group3 = ttk.Frame(cf, padding=10)
    for x in range(5):
        ttk.Checkbutton(group3, text=f"Option {x + 1}").pack(fill=ttk.X)
    cf.add(group3, title="Option Group 3", bootstyle="success")

    app.mainloop()
