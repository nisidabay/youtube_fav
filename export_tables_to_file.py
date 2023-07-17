import csv
import shutil
import sqlite3
from pathlib import Path
from tkinter import messagebox


def create_backup() -> None:
    """Create a backup directory and copy videos.db and move CSV files to it."""

    # Get the script directory
    script_dir = Path(__file__).resolve().parent

    # Create the backup directory path
    backup_dir = script_dir / "backup"

    # Create the backup directory if it doesn't exist
    backup_dir.mkdir(exist_ok=True)

    # Copy videos.db to the backup directory
    source_db = script_dir / "videos.db"
    destination_db = backup_dir / "videos.db"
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
        db_file (str): The path to the SQLite database file.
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


if __name__ == "__main__":
    db_file = "videos.db"

    # Export videos_table
    table_name = "videos_table"
    output_file = "exported_videos_table.csv"
    export_tables(db_file, table_name, output_file)

    # Export rating table
    table_name = "rating_table"
    output_file = "exported_rating_table.csv"
    export_tables(db_file, table_name, output_file)

    # Export categories_table
    table_name = "categories_table"
    output_file = "exported_categories_table.csv"
    export_tables(db_file, table_name, output_file)

    # Export info_table
    table_name = "info_table"
    output_file = "exported_info_table.csv"
    export_tables(db_file, table_name, output_file)

    # Export video_categories_table
    table_name = "video_categories_table"
    output_file = "exported_video_categories_table.csv"
    export_tables(db_file, table_name, output_file)

    # Export video_rating_table
    table_name = "video_rating_table"
    output_file = "exported_video_rating_table.csv"
    export_tables(db_file, table_name, output_file)

    create_backup()
