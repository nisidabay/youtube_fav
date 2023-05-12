#!/usr/bin/python3
#
# Useful utility functions
# Helper Clases and functions for the script
# Author: Carlos Lacaci Moya
# Description: Helper Clases and functions for the script
# Date: sáb 06 may 2023 05:33:40 CEST
################################################################################

import os
import subprocess
from pathlib import Path as path

"""Useful utility functions"""


def abspath(file: str, dir: str = ".") -> str:
    """Returns the absolute path of a resource.
    Default dir current working directory"""

    file_path = path(__file__).parent.absolute().joinpath(dir).joinpath(file)
    return str(file_path) if file_path.exists() else ""


def clear_screen() -> None:
    """Clear the screen"""

    os.system("clear")


def is_process_running(self, process_name: str) -> bool:
    """Check if a process is running"""

    command = ["pgrep", process_name]
    result = subprocess.run(command, stdout=subprocess.PIPE)
    return result.returncode == 0


def kill_process(self, process_name: str) -> None:
    """Kill process_name"""

    command = ["pkill", process_name]
    result = subprocess.run(command, stdout=subprocess.PIPE)
    if result.returncode != 0:
        print(f"Process: {process_name} not killed")


if __name__ == "__main__":
    print(abspath("caca.dba", "."))
