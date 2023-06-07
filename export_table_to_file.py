import sqlite3
import csv


def export_table_to_file(db_file, table_name, output_file):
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
    export_table_to_file(db_file, table_name, output_file)

    # Export video_categories_table
    table_name = "video_categories_table"
    output_file = "exported_video_categories_table.csv"
    export_table_to_file(db_file, table_name, output_file)

    # Export categories_table
    table_name = "categories_table"
    output_file = "categories_table.csv"
    export_table_to_file(db_file, table_name, output_file)
