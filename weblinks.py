#!/home/nisidabay/git_projects/youtube_fav/.venv/bin/python

# type: ignore
# A GUI application to manage Youtube videos
# Author: nisidabay

import os
from pathlib import Path

from make_gui import MakeGui


def script_directory() -> None:
    """Change the working directory where the script is"""

    script_path = Path(__file__).resolve()
    script_directory = script_path.parent
    os.chdir(script_directory)


if __name__ == "__main__":
    script_directory()
    MakeGui()
