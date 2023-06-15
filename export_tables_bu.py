import sqlite3
import csv
import os
from tkinter import messagebox

"""This module will export the data of the tables prior to modified the
videos.db table structure.
This must be done before upgrading version.
"""


def export_tables_before_upgrade(
    db_file: str, table_name: str, output_file: str
) -> None:
    """Export the data of the table_name as a csv file"""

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
    export_tables_before_upgrade(db_file, table_name, output_file)

    # Export categories_table
    table_name = "categories_table"
    output_file = "exported_categories_table.csv"
    export_tables_before_upgrade(db_file, table_name, output_file)

    # Export video_categories_table
    table_name = "video_categories_table"
    output_file = "exported_video_categories_table.csv"
    export_tables_before_upgrade(db_file, table_name, output_file)

    os.rename("videos.db", "videos.db.bu")
    messagebox.showinfo(
        title="Data exported",
        message="Data exported and database renamed as db.videos.bu",
    )
