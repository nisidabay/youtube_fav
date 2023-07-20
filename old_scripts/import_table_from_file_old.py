import csv
import shutil
import sqlite3
from pathlib import Path
from tkinter import messagebox
import os


"""This module will import the data from the tables to the database"""

# Get the script directory
script_dir = Path(__file__).resolve().parent

# backup directory path
backup_dir = script_dir / "backup"


def chdir_backup_dir() -> None:
    """Change dir to backup directory"""

    # Change dir to backup directory
    os.chdir(script_dir / backup_dir)


def restore_database(db_file: str) -> None:
    """Move the database to the script directory"""

    chdir_backup_dir()
    shutil.copy2(db_file, script_dir)
    messagebox.showinfo(
        title="Database imported", message="Database restore successfully!"
    )


def create_database(db_file: str) -> None:
    """Open a connection to the database and create the dabase if it doesn't exist"""

    conn = sqlite3.connect(db_file)

    conn.close()


def load_table_from_file(
    db_file: str,
    table_name: str,
    input_file: str,
    table_structure_query: str,
    field_names: list,
) -> None:
    """Import data from input_file to table_name"""

    # -- Open a connection to the database
    conn = sqlite3.connect(db_file)
    cursor = conn.cursor()

    # Drop the table if it exists
    cursor.execute(f"DROP TABLE IF EXISTS {table_name}")

    # Create the table
    cursor.execute(table_structure_query)

    # Open the CSV file and insert its contents into the table
    with open(input_file, "r") as file:
        reader = csv.reader(file)
        next(reader)  # Skip the header row
        for row in reader:
            cursor.execute(
                f"INSERT INTO {table_name}({', '.join(field_names)}) VALUES ({', '.join(['?'] * len(field_names))})",
                row,
            )

    # Commit the changes and close the connection
    conn.commit()
    conn.close()


def create_videos_table_structure() -> str:
    """Create the videos table structure"""

    return """
            CREATE TABLE IF NOT EXISTS videos_table (
                video_id INTEGER PRIMARY KEY AUTOINCREMENT,
                video_title TEXT NOT NULL,
                video_link TEXT NOT NULL,
                video_channel TEXT NOT NULL
            )
            """


def create_rating_table_structure() -> str:
    """Create the rating_table"""

    return """
        CREATE TABLE IF NOT EXISTS rating_table (
            rating_id INTEGER PRIMARY KEY AUTOINCREMENT,
            rating_value TEXT
        )
        """


def create_info_table_structure() -> str:
    """Create info table"""

    return """
        CREATE TABLE IF NOT EXISTS info_table (
            info_id INTEGER PRIMARY KEY AUTOINCREMENT,
            info_text TEXT
        )
        """


def create_categories_table_structure() -> str:
    """Create the categories_table"""

    return """
        CREATE TABLE IF NOT EXISTS categories_table (
            category_id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_name TEXT NOT NULL UNIQUE
        )
        """


def create_video_categories_table_structure() -> str:
    """Create the video categories table structure"""

    return """
        CREATE TABLE IF NOT EXISTS video_categories_table (
            video_id INTEGER,
            category_id INTEGER,
            PRIMARY KEY (video_id, category_id),
            FOREIGN KEY (video_id) REFERENCES videos_table (video_id),
            FOREIGN KEY (category_id) REFERENCES categories_table (category_id)
        )
        """


def create_video_rating_structure() -> str:
    """Create the video_rating_table"""

    return """
            CREATE TABLE IF NOT EXISTS video_rating_table (
                video_id INTEGER,
                rating_id INTEGER,
                PRIMARY KEY (video_id, rating_id),
                FOREIGN KEY (video_id) REFERENCES videos_table (video_id),
                FOREIGN KEY (rating_id) REFERENCES rating_table (rating_id)
            )
            """


def create_video_info_table_structure() -> str:
    """Create the video_info_table"""

    return """
        CREATE TABLE IF NOT EXISTS video_info_table (
            video_id INTEGER,
            info_id INTEGER,
            PRIMARY KEY (video_id, info_id),
            FOREIGN KEY (video_id) REFERENCES videos_table (video_id),
            FOREIGN KEY (info_id) REFERENCES info_table (info_id)
        )
        """


if __name__ == "__main__":
    db_file = "videos.db"
    chdir_backup_dir()
    create_database(db_file)

    # Load videos_table
    table_name = "videos_table"
    input_file = "exported_videos_table.csv"
    table_structure = create_videos_table_structure()
    field_names = ["video_id", "video_title", "video_link", "video_channel"]
    load_table_from_file(db_file, table_name, input_file, table_structure, field_names)

    # load rating_table
    table_name = "rating_table"
    input_file = "exported_rating_table.csv"
    table_structure = create_rating_table_structure()
    field_names = ["rating_id", "rating_value"]
    load_table_from_file(db_file, table_name, input_file, table_structure, field_names)

    # Load categories_table
    table_name = "categories_table"
    input_file = "exported_categories_table.csv"
    table_structure = create_categories_table_structure()
    field_names = ["category_id", "category_name"]
    load_table_from_file(db_file, table_name, input_file, table_structure, field_names)

    # load info_table
    table_name = "info_table"
    input_file = "exported_info_table.csv"
    table_structure = create_info_table_structure()
    field_names = ["info_id", "info_text"]
    load_table_from_file(db_file, table_name, input_file, table_structure, field_names)

    # Load video_categories_table
    table_name = "video_categories_table"
    input_file = "exported_video_categories_table.csv"
    table_structure = create_video_categories_table_structure()
    field_names = ["video_id", "category_id"]
    load_table_from_file(db_file, table_name, input_file, table_structure, field_names)

    # Load video_rating_table
    table_name = "video_rating_table"
    input_file = "exported_video_rating_table.csv"
    table_structure = create_video_rating_structure()
    field_names = ["video_id", "rating_id"]
    load_table_from_file(db_file, table_name, input_file, table_structure, field_names)

    restore_database(db_file)
