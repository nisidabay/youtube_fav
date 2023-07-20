#!/usr/bin/python3
# Author: nisidabay
# A GUI application to manage Youtube videos

from create_widgets import MakeGui


class Application:
    """
    Manage YouTube videos.
    Provides functionalities to add, modify, delete, filter, watch videos
    and send video links via mail.
    The data is stored and managed using an sqlite3 database.
    """

    def __init__(self) -> None:
        """
        Initializes the GUI for the application.
        """

        # -- Create the graphical display
        MakeGui()


if __name__ == "__main__":
    Application()
