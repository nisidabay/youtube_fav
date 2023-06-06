import sqlite3
import csv


def load_table_from_file(
    db_file, table_name, input_file, table_structure_query, field_names
) -> None:
    # Open a connection to the database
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
            video_channel TEXT NOT NULL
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


if __name__ == "__main__":
    db_file = "videos.db"

    # Load videos_table
    table_name = "videos_table"
    input_file = "exported_videos_table.txt"
    table_structure = videos_table_structure()
    field_names = ["video_title", "video_link", "video_channel"]
    load_table_from_file(db_file, table_name, input_file, table_structure, field_names)

    # Load video_categories_table
    table_name = "video_categories_table"
    input_file = "exported_video_categories_table.txt"
    table_structure = video_categories_table_structure()
    field_names = ["video_id", "category_id"]
    load_table_from_file(db_file, table_name, input_file, table_structure, field_names)
