#!/usr/bin/python3
#
# A GUI application to manage Youtube videos
# Author: nisidabay

from create_widgets import MakeGui


class Application:
    """
    Application for managing YouTube videos. It provides functionalities
    to add, modify, delete, filter, and preview videos, and also send video links
    via mail. The data is stored and managed using a database.
    """

    def __init__(self) -> None:
        """
        Initializes the GUI for the application
        """

        # -- Create the graphical display
        self.gui = MakeGui()


if __name__ == "__main__":
    Application()
