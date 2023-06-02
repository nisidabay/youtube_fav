#!/usr/bin/python3
# Author: nisidabay
# A GUI application to manage Youtube videos

from create_widgets import MakeGui


class Application:
    """
    Class for managing YouTube videos. It provides functionalities to add,
    modify, delete, filter, and preview videos, and also send video links
    via mail. The data is stored and managed using a database.
    """

    def __init__(self) -> None:
        """
        Initializes the GUI for the application
        """

        # -- Create the graphical display
        MakeGui()


if __name__ == "__main__":
    Application()
