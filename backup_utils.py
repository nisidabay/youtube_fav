import os
import shutil
from pathlib import Path
from tkinter import messagebox

DB_FILE = "videos.db"
script_dir = Path(__file__).resolve().parent
backup_dir = script_dir / "backup"


class Backup:
    """Backup and restore database with confirmation dialogs."""

    @staticmethod
    def backup() -> None:
        """Backup the database after user confirmation."""
        confirmation = messagebox.askquestion(
            "Confirmation",
            message="This will backup the database.\n\nContinue?",
        )
        if confirmation == "yes":
            create_backup()

    @staticmethod
    def restore() -> None:
        """Restore the database after user confirmation."""
        confirmation = messagebox.askquestion(
            "Confirmation",
            message="This will restore the database.\n\nContinue?",
        )
        if confirmation == "yes":
            restore_backup()


def create_backup() -> None:
    """Create a backup directory.
    Copy videos.db to it."""

    # Create the backup directory if it doesn't exist
    backup_dir.mkdir(exist_ok=True)

    # Copy videos.db to the backup directory
    source_db = script_dir / DB_FILE
    destination_db = backup_dir / DB_FILE
    shutil.copy2(source_db, destination_db)

    messagebox.showinfo(
        title="Database exported", message="Backup created successfully!"
    )
