import os
import shutil
from pathlib import Path
from tkinter import messagebox


"""Import the database"""
db_file = "videos.db"
# Get the script directory
script_dir = Path(__file__).resolve().parent

# backup directory path
backup_dir = script_dir / "backup"


def _chdir_backup_dir() -> None:
    """Change dir to backup directory"""

    # Change dir to backup directory
    os.chdir(script_dir / backup_dir)


def restore_backup() -> None:
    """Move the database to the script directory"""

    _chdir_backup_dir()

    if os.path.exists(script_dir / db_file):
        os.remove(script_dir / db_file)

    shutil.copy2(db_file, script_dir / db_file)
    messagebox.showinfo(
        title="Database imported",
        message="Database restore successfully!\n\nReopen the application to load the database",
    )


"""Export the database"""


def create_backup() -> None:
    """Create a backup directory.
    Copy videos.db to it."""

    # Create the backup directory if it doesn't exist
    backup_dir.mkdir(exist_ok=True)

    # Copy videos.db to the backup directory
    source_db = script_dir / db_file
    destination_db = backup_dir / f"{db_file}"
    shutil.copy2(source_db, destination_db)

    messagebox.showinfo(
        title="Database exported", message="Backup created successfully!"
    )
