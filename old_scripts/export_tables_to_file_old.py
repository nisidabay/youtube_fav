import csv
import shutil
import sqlite3
from pathlib import Path
from tkinter import messagebox


tables_definition: dict[str, str] = {
    "videos_table": "exported_videos_table",
    "rating_table": "exported_rating_table.csv",
    "categories_table": "exported_categories_table.csv",
    "info_table": "exported_info_table.csv",
    "video_categories_table": "exported_video_categories_table.csv",
    "video_rating_table": "exported_video_rating_table.csv",
}

db_file = "videos.db"


def _mv_files_to_backup_dir(db_file: str) -> None:
    """Create a backup directory.
    Copy videos.db and CSV files to it."""

    # Get the script directory
    script_dir = Path(__file__).resolve().parent

    # Create the backup directory path
    backup_dir = script_dir / "backup"

    # Create the backup directory if it doesn't exist
    backup_dir.mkdir(exist_ok=True)

    # Copy videos.db to the backup directory
    source_db = script_dir / db_file
    destination_db = backup_dir / f"{db_file}"
    shutil.copy2(source_db, destination_db)

    # Find all CSV files in the script directory
    csv_files = script_dir.glob("*.csv")

    # Copy each CSV file to the backup directory
    for file in csv_files:
        destination_path = backup_dir / file.name
        shutil.move(file, destination_path)

    messagebox.showinfo(
        title="Database exported", message="Backup created successfully!"
    )


def export_tables(db_file: str, table_name: str, output_file: str) -> None:
    """Export the data of the table_name as a CSV file.

    Args:
        db_file (str): The SQLite database file.
        table_name (str): The name of the table to export.
        output_file (str): The path to the output CSV file.
    """
    # Open a connection to the database
    conn = sqlite3.connect(db_file)
    cursor = conn.cursor()

    # Retrieve the table data
    cursor.execute(f"SELECT * FROM {table_name}")
    rows = cursor.fetchall()

    # Get the column names
    column_names = [description[0] for description in cursor.description]

    # Write the data to the CSV file
    with open(output_file, "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(column_names)
        writer.writerows(rows)

    # Close the connection
    conn.close()


def make_backup() -> None:
    """Performs the backup"""

    for table, file in tables_definition.items():
        export_tables(db_file, table, file)
    _mv_files_to_backup_dir(db_file)


if __name__ == "__main__":
    make_backup()
