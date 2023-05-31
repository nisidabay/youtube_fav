# type: ignore
import contextlib
import sqlite3


class MyDatabase:
    """Manage the sqlite3 database"""

    def __init__(self) -> None:
        """
        Initialize the database connection and cursor, and create the necessary tables.

        This method is responsible for establishing a connection with the SQLite database 'videos.db'.
        It initializes a cursor that can be used to execute SQL statements. Then, it calls the method
        to create the necessary tables. Finally, it inserts the initial categories.

        Returns:
            None
        """
        self.conn = sqlite3.connect("videos.db")
        self.cursor = self.conn.cursor()
        self.create_tables()

        # -- Insert initial categories
        self._insert_categories()

    def create_tables(self) -> None:
        """
        Create tables in the database.

        This method creates the 'videos_table', 'categories_table', and
        'video_categories_table' in the database. These tables are used to store
        video details, categories, and the relationships between videos and categories,
        respectively.

        Returns:
            None
        """
        self.cursor.execute(self.videos_table_structure())
        self.cursor.execute(self.categories_table_structure())
        self.cursor.execute(self.video_categories_table_structure())
        self.conn.commit()

    def _insert_categories(self) -> None:
        """
        Insert initial default categories into the 'categories_table' in the database.

        This method populates the 'categories_table' with a predefined list of
        categories. It uses the 'INSERT OR IGNORE' statement to ensure that no
        duplicate entries are created. Therefore, it is safe to run even if
        some or all of the categories already exist in the database.

        Returns:
            None
        """
        _initial_categories = [
            "Awk",
            "Bash",
            "C",
            "Django",
            "Flask",
            "Git",
            "Go",
            "IA",
            "Numpy",
            "Pandas",
            "Python",
            "Ruby",
            "Rust",
            "SQL",
            "Scrapy",
            "Sed",
            "Tkinter",
            "Vim",
        ]
        # --Supress errors if the category exists
        with contextlib.suppress(sqlite3.IntegrityError):
            for category in _initial_categories:
                self.cursor.execute(
                    "INSERT OR IGNORE INTO categories_table (category_name) VALUES (?)",
                    (category,),
                )

            self.conn.commit()

    def _show_categories(self) -> list:
        """
        Fetch and return all distinct categories from the 'categories_table' in the database.

        This method executes a SQL SELECT DISTINCT statement on the 'categories_table'
        to get all unique categories. The categories are then sorted in ascending order.

        In case of any error during execution of the SQL statement, an error message is printed
        and an empty list is returned.

        Returns:
            list: A sorted list of unique category names. Returns an empty list if any error occurs.
        """
        try:
            self.cursor.execute("SELECT DISTINCT category_name FROM categories_table")
            return sorted([row[0] for row in self.cursor])
        except sqlite3.Error as e:
            print(f"An error occurred while fetching categories: {e}")
            return []

    def _show_channels(self) -> list:
        """
        Fetch and return all distinct channels from the 'videos_table' in the database.

        This method executes a SQL SELECT DISTINCT statement on the 'videos_table'
        to get all unique video channels. The channels are then sorted in ascending order.

        In case of any error during the execution of the SQL statement, an error message is printed
        and an empty list is returned.

        Returns:
            list: A sorted list of unique channel names. Returns an empty list if any error occurs.
        """
        try:
            self.cursor.execute("SELECT DISTINCT video_channel FROM videos_table")
            return sorted([row[0] for row in self.cursor])
        except sqlite3.Error as e:
            print(f"An error occurred while fetching channels: {e}")
            return []

    def insert_video(
        self, title: str, link: str, channel: str, categories: list
    ) -> None:
        """
        Insert a new video record into the 'videos_table' and its corresponding categories into 'video_categories_table'.

        The method first inserts the new video into 'videos_table'. Then it inserts each category from the categories list
        into 'categories_table', if it doesn't already exist there. Finally, it associates the new video with its categories
        in the 'video_categories_table'.

        Args:
            title (str): The title of the video.
            link (str): The URL link to the video.
            channel (str): The channel that the video belongs to.
            categories (list): A list of categories the video belongs to.

        Returns:
            None
        """
        try:
            # Insert into videos_table and get the video_id
            self.cursor.execute(
                "INSERT INTO videos_table (video_title, video_link, video_channel) VALUES (?, ?, ?)",
                (title, link, channel),
            )
            video_id: int | None = self.cursor.lastrowid

            # Insert category into categories_table and get the category_ids
            self.category_ids = [
                self.get_or_add_category_id(category) for category in categories
            ]

            # Insert into video_categories_table
            for category_id in self.category_ids:
                self.cursor.execute(
                    "INSERT INTO video_categories_table (video_id, category_id) VALUES (?, ?)",
                    (video_id, category_id),
                )

            self.conn.commit()
        except sqlite3.Error as e:
            print(f"An error occurred while inserting video: {e}")

    def get_or_add_category_id(self, category_name: str) -> int:
        """
        Retrieve the ID of a category if it exists or add it to the 'categories_table' if not.

        This function first checks whether the given category name already exists
        in the 'categories_table'. If it does, the function retrieves its ID and returns it.
        If the category does not exist, the function inserts the new category into the
        'categories_table' and returns its newly generated ID.

        Args:
            category_name (str): The name of the category to be checked or added.

        Returns:
            int: The ID of the existing or newly added category.

        Raises:
            ValueError: If 'category_name' is None or an empty string.
        """
        # Check if category_name is None or empty
        if not category_name:
            raise ValueError("category_name cannot be None or an empty string")

        self.cursor.execute(
            "SELECT category_id FROM categories_table WHERE category_name=?",
            (category_name,),
        )
        row = self.cursor.fetchone()

        if row is not None:
            # -- Category already exists, get its category_id
            return row[0]

        # -- Category doesn't exist, insert a new category and get its category_id
        self.cursor.execute(
            "INSERT INTO categories_table (category_name) VALUES (?)",
            (category_name,),
        )

        self.conn.commit()
        return self.cursor.lastrowid

    def update_video(
        self, video_id, title=None, link=None, channel=None, categories=None
    ) -> None:
        """
        Update a video's details in the 'videos_table' and associated categories in the 'video_categories_table'.

        This function updates the title, link, and channel of a video in the 'videos_table' if the new
        values are provided. If a new list of categories is provided, it also updates the associated
        categories of the video in the 'video_categories_table'.

        Args:
            video_id: The ID of the video to be updated.
            title (Optional[str]): The new title for the video. If None, the title is not updated.
            link (Optional[str]): The new link for the video. If None, the link is not updated.
            channel (Optional[str]): The new channel for the video. If None, the channel is not updated.
            categories (Optional[List[str]]): The new list of categories for the video. If None, the categories are not updated.

        """
        # -- VIDEOS_TABLE
        if title is not None:
            self.cursor.execute(
                "UPDATE videos_table SET video_title=? WHERE video_id=?",
                (title, video_id),
            )
        if link is not None:
            self.cursor.execute(
                "UPDATE videos_table SET video_link=? WHERE video_id=?",
                (link, video_id),
            )
        if channel is not None:
            self.cursor.execute(
                "UPDATE videos_table SET video_channel=? WHERE video_id=?",
                (channel, video_id),
            )

        if categories is not None:
            self._update_categories(video_id, categories)

    def _update_categories(self, video_id, categories=None) -> None:
        # sourcery skip: extract-method, merge-else-if-into-elif, swap-if-else-branches
        """
        Update or insert video categories in the 'video_categories_table' and 'categories_table'.

        This method updates the categories associated with a specific video in the 'video_categories_table'
        after modifying the video in 'videos_table'. If the categories do not exist in 'categories_table',
        it inserts them.

        The method handles the case when a category is not associated with the video yet by inserting it into
        'video_categories_table'. If the category does not exist in 'categories_table', it also inserts it there.

        Args:
            video_id: The ID of the video for which to update the categories.
            categories (Optional[List[str]]): A list of new categories for the video. If None or an empty list,
                                              the method prints a message and returns without making changes.
        """
        if categories is None or len(categories) == 0:
            print("No categories provided")
            return

        try:
            # -- Get the current category associated with the video
            self.cursor.execute(
                "SELECT category_id FROM video_categories_table WHERE video_id=?",
                (video_id,),
            )
            old_category_id_row = self.cursor.fetchone()

            old_category_id = (
                old_category_id_row[0] if old_category_id_row is not None else None
            )

            # -- Check if the new category already exists
            # TRYING  TO FIX SINGLE CHARACTERS CATEGORY
            self.cursor.execute(
                "SELECT category_id FROM categories_table WHERE category_name=?",
                # (categories[0],),
                (categories,),
            )
            new_category_row = self.cursor.fetchone()
            new_category_id = (
                new_category_row[0] if new_category_row is not None else None
            )

            if new_category_id is not None:
                # -- The new_category already exists, so we update the video's category if necessary
                if old_category_id is not None and old_category_id != new_category_id:
                    self.cursor.execute(
                        "UPDATE video_categories_table SET category_id=? WHERE video_id=? AND category_id=?",
                        (new_category_id, video_id, old_category_id),
                    )
                elif old_category_id is None:
                    self.cursor.execute(
                        "INSERT INTO video_categories_table (video_id, category_id) VALUES (?, ?)",
                        (video_id, new_category_id),
                    )

            else:
                # --The new_category does not exist, so we insert it in the 'categories_table' and update the video's category
                # TRYING TO FIX SINGLE CHARACTERS CATEGORY
                self.cursor.execute(
                    "INSERT INTO categories_table (category_name) VALUES (?)",
                    # (categories[0],),
                    (categories,),
                )
                new_category_id = self.cursor.lastrowid

                if old_category_id is not None:
                    self.cursor.execute(
                        "UPDATE video_categories_table SET category_id=? WHERE video_id=? AND category_id=?",
                        (new_category_id, video_id, old_category_id),
                    )
                else:
                    self.cursor.execute(
                        "INSERT INTO video_categories_table (video_id, category_id) VALUES (?, ?)",
                        (video_id, new_category_id),
                    )

            self.conn.commit()
        except sqlite3.Error as e:
            print(f"An error occurred while updating categories: {e}")

    def delete_video(self, video_id: int) -> None:
        """
        Delete a video record from both 'video_categories_table' and 'videos_table'.

        This method deletes the record corresponding to the specified video_id from both
        'video_categories_table' and 'videos_table' in a single transaction. The operation
        is atomic: if deletion fails in one table, the changes to the other table will be
        rolled back, maintaining data integrity.

        Args:
            video_id (int): The ID of the video to be deleted.

        Raises:
            sqlite3.Error: If an error occurs while deleting the video. The exception
            is caught and logged, and the transaction is rolled back.
        """
        try:
            # -- Start a transaction
            self.conn.execute("BEGIN TRANSACTION;")

            # -- Delete from video_categories_table
            self.cursor.execute(
                "DELETE FROM video_categories_table WHERE video_id=?", (video_id,)
            )

            # -- Delete from videos_table
            self.cursor.execute(
                "DELETE FROM videos_table WHERE video_id=?", (video_id,)
            )

            # -- Commit the transaction
            self.conn.commit()
        except sqlite3.Error as e:
            # -- Something went wrong, rollback the transaction
            self.conn.rollback()
            print(f"An error occurred while deleting the video: {e}")

    def get_videos(self, video_id=None) -> list:
        """
        Retrieve video records from the 'videos_table' optionally filtered by a specific video_id.

        This method retrieves all video records from 'videos_table' and associated categories
        for each video from 'categories_table' through 'video_categories_table'.

        If video_id is provided, the function returns a list with only that specific video's data;
        if it's not provided, the function returns a list of all videos in the database.

        The method returns a list of dictionaries. Each dictionary represents a video and contains
        the following keys: video_id, title, link, channel, and categories. The categories key
        holds a list of all categories associated with that video.

        Args:
            video_id (Optional[int]): The ID of the video to retrieve. If None, retrieves all videos.

        Returns:
            List[Dict[str, Union[int, str, List[str]]]]: A list of dictionaries representing videos.
            Each dictionary contains the keys: video_id (int), title (str), link (str), channel (str),
            and categories (List[str]).

        Raises:
            sqlite3.Error: If an error occurs during the database operations. The error is logged
            and an empty list is returned.
        """
        if video_id is None:
            self.cursor.execute("SELECT * FROM videos_table")
        else:
            self.cursor.execute(
                "SELECT * FROM videos_table WHERE video_id=?", (video_id,)
            )

        videos = []
        for row in self.cursor.fetchall():
            video_id, title, link, channel = row
            categories = self.get_video_categories(video_id)
            videos.append(
                {
                    "video_id": video_id,
                    "title": title,
                    "link": link,
                    "channel": channel,
                    "categories": categories,
                }
            )

        return videos

    def get_video_categories(self, video_id) -> list:
        """
        Retrieve the category names associated with a specific video by its video_id.

        This method uses a SQL query to join 'categories_table' and 'video_categories_table'
        and filter by the provided video_id to retrieve the corresponding category names.

        The method returns a list of category names associated with the provided video_id. If no
        categories are associated with the video, the function returns an empty list.

        Args:
            video_id (int): The ID of the video for which to retrieve the associated categories.

        Returns:
            List[str]: A list of category names associated with the provided video_id.

        Raises:
            sqlite3.Error: If an error occurs during the database operations. The error is logged
            and an empty list is returned.
        """

        self.cursor.execute(
            """SELECT category_name 
            FROM categories_table 
            INNER JOIN video_categories_table 
            ON categories_table.category_id=video_categories_table.category_id
            WHERE video_categories_table.video_id=?""",
            (video_id,),
        )

        rows = self.cursor.fetchall()
        return [category[0] for category in rows if category[0] is not None]

    def filter_videos_by_category(self, category_name: str) -> list:
        """
        Retrieve videos associated with a specific category name.

        This method queries the 'categories_table' to retrieve the ID of the provided category_name,
        then retrieves the videos associated with this category ID from 'videos_table'.

        This method suppresses TypeError exceptions, which may arise if the category does not exist
        in 'categories_table'. The suppression is intended to handle cases where the category might
        be manually inserted and not yet exist in 'categories_table'.

        Args:
            category_name (str): The name of the category to filter videos by.

        Returns:
            list: A list of dictionaries, where each dictionary contains information about a video:
                  'video_id', 'title', 'link', and 'channel'. If no videos are associated with the
                  provided category_name, the function returns an empty list.

        Raises:
            sqlite3.Error: If an error occurs during the database operations. The error is logged
            and an empty list is returned.
        """

        # -- Supress errors. The category maybe inserted manually and does not
        # exist
        with contextlib.suppress(TypeError):
            category_id = self.cursor.execute(
                """SELECT category_id FROM categories_table
                WHERE category_name=?""",
                (category_name,),
            ).fetchone()

            videos_by_category = self.cursor.execute(
                """SELECT vt.video_id, vt.video_title, vt.video_link, vt.video_channel
                FROM videos_table vt
                INNER JOIN video_categories_table vc ON vt.video_id = vc.video_id
                WHERE vc.category_id=?""",
                (category_id[0],),
            ).fetchall()

            return self._filtered_videos(videos_by_category)

    def filter_videos_by_channel(self, video_channel: str) -> list:
        """
        Retrieve videos associated with a specific channel name.

        This method queries the 'videos_table' to retrieve videos associated with the provided video_channel.

        This method suppresses TypeError exceptions, which may arise if the video channel does not exist
        in 'videos_table'. The suppression is intended to handle cases where the channel might
        be manually inserted and not yet exist in 'videos_table'.

        Args:
            video_channel (str): The name of the video channel to filter videos by.

        Returns:
            list: A list of dictionaries, where each dictionary contains information about a video:
                  'video_id', 'title', 'link', and 'channel'. If no videos are associated with the
                  provided video_channel, the function returns an empty list.

        Raises:
            sqlite3.Error: If an error occurs during the database operations. The error is logged
            and an empty list is returned.
        """
        # -- Supress errors. The channel maybe inserted manually and does not
        # exist
        with contextlib.suppress(TypeError):
            videos_by_channel = self.cursor.execute(
                """SELECT vt.video_id, vt.video_title, vt.video_link, vt.video_channel
            FROM videos_table vt WHERE vt.video_channel=?""",
                (video_channel,),
            ).fetchall()

            return self._filtered_videos(videos_by_channel)

    def _filtered_videos(self, filtered_videos: list) -> list:
        """
        Construct a list of dictionaries representing videos filtered by category or channel.

        This private method takes a list of tuples representing videos (each tuple contains a video_id,
        title, link, and channel), and converts them into a list of dictionaries for easier usage.

        Note: This method suppresses TypeError exceptions which may arise if the category or channel
        does not exist. The suppression is intended to handle cases where the category or channel
        might be manually inserted and not yet exist in the corresponding tables.

        Args:
            filtered_videos (list): A list of tuples, each containing information about a video.
                                    Each tuple consists of video_id, title, link, and channel.

        Returns:
            list: A list of dictionaries, each representing a video. Each dictionary contains
                  'video_id', 'title', 'link', and 'channel'. If no videos are in the provided list,
                  the function returns an empty list.

        Raises:
            TypeError: This error is suppressed to handle cases where a category or channel is manually
                       inserted and does not yet exist in the database.
        """
        # -- Supress errors. The category or channel maybe inserted manually and does not
        # exist

        with contextlib.suppress(TypeError):
            if filtered_videos:
                videos = []

                for row in filtered_videos:
                    video_id, title, link, channel = row
                    videos.append(
                        {
                            "video_id": video_id,
                            "title": title,
                            "link": link,
                            "channel": channel,
                        }
                    )
                return videos

    def videos_table_structure(self) -> str:
        """
        Return a string representing the SQL command to create the 'videos_table'.

        This method returns a SQL command string that when executed will create a table called 'videos_table'
        with the following structure:
            - 'video_id': An integer column serving as the primary key. It auto-increments, meaning that each
                          new row will automatically be assigned an id one greater than the id of the previous row.
            - 'video_title': A text column that must be filled (NOT NULL) containing the title of the video.
            - 'video_link': A text column that must be filled (NOT NULL) containing the link to the video.
            - 'video_channel': A text column that must be filled (NOT NULL) containing the name of the channel
                               the video belongs to.

        The purpose of this method is to encapsulate the SQL command string creation, keeping the code
        that actually executes this command cleaner.

        Returns:
            str: A SQL command string that creates 'videos_table' if it does not already exist.
        """
        return """
            CREATE TABLE IF NOT EXISTS videos_table (
                video_id INTEGER PRIMARY KEY AUTOINCREMENT,
                video_title TEXT NOT NULL,
                video_link TEXT NOT NULL,
                video_channel TEXT NOT NULL
            )
            """

    def categories_table_structure(self) -> str:
        """
        Return a string representing the SQL command to create the 'categories_table'.

        This method returns a SQL command string that when executed will create a table named 'categories_table'
        with the following structure:
            - 'category_id': An integer column serving as the primary key. It auto-increments, meaning that each
                             new row will automatically be assigned an id one greater than the id of the previous row.
            - 'category_name': A text column that must be filled (NOT NULL) and is unique, indicating that each category
                               name can only appear once in the table.

        The purpose of this method is to encapsulate the SQL command string creation, keeping the code
        that actually executes this command cleaner.

        Returns:
            str: A SQL command string that creates 'categories_table' if it does not already exist.
        """
        return """
            CREATE TABLE IF NOT EXISTS categories_table (
                category_id INTEGER PRIMARY KEY AUTOINCREMENT,
                category_name TEXT NOT NULL UNIQUE
            )
            """

    def video_categories_table_structure(self) -> str:
        """
        Return a string representing the SQL command to create the 'video_categories_table'.

        This method returns a SQL command string that when executed will create a table named 'video_categories_table'
        with the following structure:
            - 'video_id': An integer column that serves as a foreign key, referencing the 'video_id' column in
                          the 'videos_table'.
            - 'category_id': An integer column that also serves as a foreign key, referencing the 'category_id'
                             column in the 'categories_table'.
            - The primary key of the table is a composite of both 'video_id' and 'category_id', ensuring that
              each combination of a specific video and category is unique.

        The purpose of this table is to create a many-to-many relationship between the 'videos_table' and
        'categories_table'. This allows for one video to be associated with many categories and one category
        to be associated with many videos.

        Returns:
            str: A SQL command string that creates 'video_categories_table' if it does not already exist.
        """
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
    db = MyDatabase()
    default_categories = db._insert_categories()
    print(default_categories)
    show_categories = db._show_categories()
    print(show_categories)
