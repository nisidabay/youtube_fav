import sqlite3
import csv
from tkinter import messagebox

"""This module will import the data of the tables after upgrading version.
This must be down after initialising the GUI with the new database structure
"""


def import_tables_after_upgrade(
    db_file: str,
    table_name: str,
    input_file: str,
    table_structure_query: str,
    field_names: list,
) -> None:
    """Import data from input_file to table_name"""

    # -- Open a connection to the database
    # -- Create the dabase if it doesn't exist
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


def videos_table_structure() -> str:
    """Create the videos table structure"""
    return """
        CREATE TABLE IF NOT EXISTS videos_table (
            video_id INTEGER PRIMARY KEY AUTOINCREMENT,
            video_title TEXT NOT NULL,
            video_link TEXT NOT NULL,
            video_channel TEXT NOT NULL,
            video_info TEXT 
        )
        """


def video_categories_table_structure() -> str:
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


def categories_table_structure() -> str:
    """Create the categories_table"""

    return """
        CREATE TABLE IF NOT EXISTS categories_table (
            category_id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_name TEXT NOT NULL UNIQUE
        )
        """


if __name__ == "__main__":
    db_file = "videos.db"

    # Load videos_table
    table_name = "videos_table"
    input_file = "exported_videos_table.csv"
    table_structure = videos_table_structure()
    field_names = ["video_title", "video_link", "video_channel", "video_info"]
    import_tables_after_upgrade(
        db_file, table_name, input_file, table_structure, field_names
    )

    # Load video_categories_table
    table_name = "video_categories_table"
    input_file = "exported_video_categories_table.csv"
    table_structure = video_categories_table_structure()
    field_names = ["video_id", "category_id"]
    import_tables_after_upgrade(
        db_file, table_name, input_file, table_structure, field_names
    )

    # Load categories_table
    table_name = "categories_table"
    input_file = "exported_categories_table.csv"
    table_structure = categories_table_structure()
    field_names = ["category_id", "category_name"]
    import_tables_after_upgrade(
        db_file, table_name, input_file, table_structure, field_names
    )
    messagebox.showinfo(
        title="Data imported", message="Data imported to the new database"
    )
