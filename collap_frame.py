#!/usr/bin/python3
from pathlib import Path
<<<<<<< HEAD
<<<<<<< HEAD
import ttkbootstrap as ttk  # type:ignore

=======
<<<<<<< HEAD
<<<<<<< HEAD
import ttkbootstrap as ttk
=======
import ttkbootstrap as ttk  # type:ignore

>>>>>>> development
=======
import ttkbootstrap as ttk  # type:ignore

>>>>>>> development
>>>>>>> f93ba3c (Squashed commit of the following:)
=======
import ttkbootstrap as ttk  # type:ignore

>>>>>>> 6f0eb8d (fix: merge problems with development)
# from ttkbootstrap.constants import *
from ttkbootstrap.style import Bootstyle


<<<<<<< HEAD
<<<<<<< HEAD
IMG_PATH = Path(__file__).parent / "assets"
=======
<<<<<<< HEAD
<<<<<<< HEAD
IMG_PATH = Path(__file__).parent / 'assets'
=======
IMG_PATH = Path(__file__).parent / "assets"
>>>>>>> development
=======
IMG_PATH = Path(__file__).parent / "assets"
>>>>>>> development
>>>>>>> f93ba3c (Squashed commit of the following:)
=======
IMG_PATH = Path(__file__).parent / "assets"
>>>>>>> 6f0eb8d (fix: merge problems with development)


class CollapsingFrame(ttk.Frame):
    """A collapsible frame widget that opens and closes with a click."""

    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
<<<<<<< HEAD
<<<<<<< HEAD
=======
<<<<<<< HEAD
<<<<<<< HEAD
        self.columnconfigure(0, weight=1)
=======
>>>>>>> development
=======
>>>>>>> development
>>>>>>> f93ba3c (Squashed commit of the following:)
=======
>>>>>>> 6f0eb8d (fix: merge problems with development)
        self.cumulative_rows = 0

        # widget images
        self.images = [
<<<<<<< HEAD
<<<<<<< HEAD
            ttk.PhotoImage(file=IMG_PATH / "icons8_double_up_24px.png"),
            ttk.PhotoImage(file=IMG_PATH / "icons8_double_right_24px.png"),
=======
<<<<<<< HEAD
<<<<<<< HEAD
            ttk.PhotoImage(file=IMG_PATH/'icons8_double_up_24px.png'),
            ttk.PhotoImage(file=IMG_PATH/'icons8_double_right_24px.png')
=======
            ttk.PhotoImage(file=IMG_PATH / "icons8_double_up_24px.png"),
            ttk.PhotoImage(file=IMG_PATH / "icons8_double_right_24px.png"),
>>>>>>> development
=======
            ttk.PhotoImage(file=IMG_PATH / "icons8_double_up_24px.png"),
            ttk.PhotoImage(file=IMG_PATH / "icons8_double_right_24px.png"),
>>>>>>> development
>>>>>>> f93ba3c (Squashed commit of the following:)
=======
            ttk.PhotoImage(file=IMG_PATH / "icons8_double_up_24px.png"),
            ttk.PhotoImage(file=IMG_PATH / "icons8_double_right_24px.png"),
>>>>>>> 6f0eb8d (fix: merge problems with development)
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
<<<<<<< HEAD
<<<<<<< HEAD
        if child.winfo_class() != "TFrame":
=======
<<<<<<< HEAD
<<<<<<< HEAD
        if child.winfo_class() != 'TFrame':
=======
        if child.winfo_class() != "TFrame":
>>>>>>> development
=======
        if child.winfo_class() != "TFrame":
>>>>>>> development
>>>>>>> f93ba3c (Squashed commit of the following:)
=======
        if child.winfo_class() != "TFrame":
>>>>>>> 6f0eb8d (fix: merge problems with development)
            return

        style_color = Bootstyle.ttkstyle_widget_color(bootstyle)
        frm = ttk.Frame(self, bootstyle=style_color)
        frm.grid(row=self.cumulative_rows, column=0, sticky="ew")

        # header title
<<<<<<< HEAD
<<<<<<< HEAD
=======
<<<<<<< HEAD
<<<<<<< HEAD
        header = ttk.Label(
            master=frm,
            text=title,
            bootstyle=(style_color, "inverse")
        )
        if kwargs.get('textvariable'):
            header.configure(textvariable=kwargs.get('textvariable'))
        header.pack(side=ttk.LEFT, fill=ttk.BOTH, padx=10)

        # header toggle button
        def _func(c=child): return self._toggle_open_close(c)

        btn = ttk.Button(
            master=frm,
            image=self.images[0],
            bootstyle=style_color,
            command=_func
=======
=======
>>>>>>> development
>>>>>>> f93ba3c (Squashed commit of the following:)
=======
>>>>>>> 6f0eb8d (fix: merge problems with development)
        header = ttk.Label(master=frm, text=title, bootstyle=(style_color, "inverse"))
        if kwargs.get("textvariable"):
            header.configure(textvariable=kwargs.get("textvariable"))
        header.pack(side=ttk.LEFT, fill=ttk.BOTH, padx=10)

        # header toggle button
        def _func(c=child):
            return self._toggle_open_close(c)

        btn = ttk.Button(
            master=frm, image=self.images[0], bootstyle=style_color, command=_func
<<<<<<< HEAD
<<<<<<< HEAD
        )
        header = ttk.Label(master=frm, text=title, bootstyle=(style_color, "inverse"))
        if kwargs.get("textvariable"):
            header.configure(textvariable=kwargs.get("textvariable"))
        header.pack(side=ttk.LEFT, fill=ttk.BOTH, padx=10)

        # header toggle button
        def _func(c=child):
            return self._toggle_open_close(c)

        btn = ttk.Button(
            master=frm, image=self.images[0], bootstyle=style_color, command=_func
=======
<<<<<<< HEAD
>>>>>>> development
=======
>>>>>>> development
>>>>>>> f93ba3c (Squashed commit of the following:)
=======
>>>>>>> 6f0eb8d (fix: merge problems with development)
        )
        btn.pack(side=ttk.RIGHT)

        # assign toggle button to child so that it can be toggled
        child.btn = btn
        child.grid(row=self.cumulative_rows + 1, column=0, sticky="nsew")

<<<<<<< HEAD
<<<<<<< HEAD
=======
<<<<<<< HEAD
<<<<<<< HEAD
=======
        child.grid_remove()
>>>>>>> development
=======
>>>>>>> f93ba3c (Squashed commit of the following:)
        child.grid_remove()
=======
        child.grid_remove()
>>>>>>> 6f0eb8d (fix: merge problems with development)
        # increment the row assignment
        self.cumulative_rows += 2

    def _toggle_open_close(self, child):
<<<<<<< HEAD
<<<<<<< HEAD
        """Open or close the section and change the toggle button
=======
<<<<<<< HEAD
<<<<<<< HEAD
        """Open or close the section and change the toggle button 
=======
        """Open or close the section and change the toggle button
>>>>>>> development
=======
        """Open or close the section and change the toggle button
>>>>>>> development
>>>>>>> f93ba3c (Squashed commit of the following:)
=======
        """Open or close the section and change the toggle button
>>>>>>> 6f0eb8d (fix: merge problems with development)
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


<<<<<<< HEAD
<<<<<<< HEAD
if __name__ == "__main__":
=======
<<<<<<< HEAD
<<<<<<< HEAD
if __name__ == '__main__':

=======
if __name__ == "__main__":
>>>>>>> development
=======
if __name__ == "__main__":
>>>>>>> development
>>>>>>> f93ba3c (Squashed commit of the following:)
=======
if __name__ == "__main__":
>>>>>>> 6f0eb8d (fix: merge problems with development)
    app = ttk.Window(minsize=(300, 1))

    cf = CollapsingFrame(app)
    cf.pack(fill=ttk.Y)

    # option group 1
    group1 = ttk.Frame(cf, padding=10)
    for x in range(5):
<<<<<<< HEAD
<<<<<<< HEAD
        ttk.Checkbutton(group1, text=f"Option {x + 1}").pack(fill=ttk.Y)
    cf.add(child=group1, title="Option Group 1", bootstyle="info")
=======
<<<<<<< HEAD
<<<<<<< HEAD
        ttk.Checkbutton(group1, text=f'Option {x + 1}').pack(fill=ttk.Y)
    cf.add(child=group1, title='Option Group 1')
=======
        ttk.Checkbutton(group1, text=f"Option {x + 1}").pack(fill=ttk.Y)
    cf.add(child=group1, title="Option Group 1", bootstyle="info")
>>>>>>> development
=======
        ttk.Checkbutton(group1, text=f"Option {x + 1}").pack(fill=ttk.Y)
    cf.add(child=group1, title="Option Group 1", bootstyle="info")
>>>>>>> development
>>>>>>> f93ba3c (Squashed commit of the following:)
=======
        ttk.Checkbutton(group1, text=f"Option {x + 1}").pack(fill=ttk.Y)
    cf.add(child=group1, title="Option Group 1", bootstyle="info")
>>>>>>> 6f0eb8d (fix: merge problems with development)

    # option group 2
    group2 = ttk.Frame(cf, padding=10)
    for x in range(5):
<<<<<<< HEAD
<<<<<<< HEAD
        ttk.Checkbutton(group2, text=f"Option {x + 1}").pack(fill=ttk.Y)
    cf.add(group2, title="Option Group 2", bootstyle="warning")
=======
<<<<<<< HEAD
<<<<<<< HEAD
        ttk.Checkbutton(group2, text=f'Option {x + 1}').pack(fill=ttk.Y)
    cf.add(group2, title='Option Group 2', bootstyle="danger")
=======
        ttk.Checkbutton(group2, text=f"Option {x + 1}").pack(fill=ttk.Y)
    cf.add(group2, title="Option Group 2", bootstyle="warning")
>>>>>>> development
=======
        ttk.Checkbutton(group2, text=f"Option {x + 1}").pack(fill=ttk.Y)
    cf.add(group2, title="Option Group 2", bootstyle="warning")
>>>>>>> development
>>>>>>> f93ba3c (Squashed commit of the following:)
=======
        ttk.Checkbutton(group2, text=f"Option {x + 1}").pack(fill=ttk.Y)
    cf.add(group2, title="Option Group 2", bootstyle="warning")
>>>>>>> 6f0eb8d (fix: merge problems with development)

    # option group 3
    group3 = ttk.Frame(cf, padding=10)
    for x in range(5):
<<<<<<< HEAD
<<<<<<< HEAD
        ttk.Checkbutton(group3, text=f"Option {x + 1}").pack(fill=ttk.X)
    cf.add(group3, title="Option Group 3", bootstyle="success")
=======
<<<<<<< HEAD
<<<<<<< HEAD
        ttk.Checkbutton(group3, text=f'Option {x + 1}').pack(fill=ttk.X)
    cf.add(group3, title='Option Group 3', bootstyle="success")
=======
        ttk.Checkbutton(group3, text=f"Option {x + 1}").pack(fill=ttk.X)
    cf.add(group3, title="Option Group 3", bootstyle="success")
>>>>>>> development
=======
        ttk.Checkbutton(group3, text=f"Option {x + 1}").pack(fill=ttk.X)
    cf.add(group3, title="Option Group 3", bootstyle="success")
>>>>>>> development
>>>>>>> f93ba3c (Squashed commit of the following:)
=======
        ttk.Checkbutton(group3, text=f"Option {x + 1}").pack(fill=ttk.X)
    cf.add(group3, title="Option Group 3", bootstyle="success")
>>>>>>> 6f0eb8d (fix: merge problems with development)

    app.mainloop()
