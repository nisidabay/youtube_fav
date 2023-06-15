# type: ignore
import contextlib
import sqlite3
from tkinter import messagebox


class MyDatabase:
    """Manage the sqlite3 database"""

    def __init__(self) -> None:
        """
        Initialize the database connection and cursor, and create the necessary
        tables.

        This method is responsible for establishing a connection with the SQLite
        database 'videos.db'.
        It initializes a cursor that can be used to execute SQL statements.
        Then, it calls the method to create the necessary tables. Finally, it
        inserts the initial categories.

        Returns:
            None
        """
        self.conn = sqlite3.connect("videos.db")
        self.cursor = self.conn.cursor()
        self.create_tables()

        # -- Insert initial categories
        # self._insert_categories()

    def create_tables(self) -> None:
        """
        Create tables in the database.

        This method creates:
        'videos_table',
        'categories_table',
        'rating_table',
        'info_table',
        'video_categories_table'
        'video_rating_table'
        'video_info_table,'
        These tables are used to store video details, categories, ratings and
        information.

        Returns:
            None
        """
        self.cursor.execute(self.create_videos_table())
        self.cursor.execute(self.create_categories_table())
        # self.cursor.execute(self.create_rating_table())
        self.cursor.execute(self.create_info_table())
        self.cursor.execute(self.create_video_categories_table())
        self.cursor.execute(self.create_video_rating_table())
        self.cursor.execute(self.create_video_info_table())
        self.conn.commit()

    def _insert_categories(self) -> None:
        """
        Insert initial default categories into the 'categories_table' in the database.

        This method populates the 'categories_table' with a predefined list of
        categories. It uses the 'INSERT OR IGNORE' statement to ensure that no
        duplicate entries are created.

        Returns:
            None
        """
        _initial_categories = [
            "Awk",
            "Bash",
            "C",
            "Configuration",
            "Django",
            "Dwm",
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

        Returns:
            list: A sorted list of unique category names. Returns an empty list if any error occurs.
        """
        try:
            self.cursor.execute("SELECT DISTINCT category_name FROM categories_table")
            return sorted(list(self.cursor))
        except sqlite3.Error as e:
            print(f"An error occurred while fetching categories: {e}")
            return []

    def _show_channels(self) -> list:
        """
        Fetch and return all distinct channels from the 'videos_table' in the database.

        Returns:
            list: A sorted list of unique channel names. Returns an empty list if any error occurs.
        """
        try:
            self.cursor.execute("SELECT DISTINCT video_channel FROM videos_table")
            return sorted([row[0] for row in self.cursor])
        except sqlite3.Error as e:
            print(f"An error occurred while fetching channels: {e}")
            return []

    def insert_video(self, title: str, link: str, channel: str, category: str) -> int:
        """
        Insert a new video record into the 'videos_table' and 'video_categories_table'.

        The method first inserts the new video into 'videos_table'. Then it
        inserts the category into 'categories_table', if it doesn't already
        exist there.
        Finally, it associates the new video with its categories in the 'video_categories_table'.

        Args:
            title (str): The title of the video.
            link (str): The URL link to the video.
            channel (str): The channel that the video belongs to.
            category (str): The category the video belongs to.

        Returns:
            video_id(int)
        """
        try:
            # --Insert into videos_table and get the video_id
            self.cursor.execute(
                "INSERT INTO videos_table (video_title, video_link, video_channel) VALUES (?, ?, ?)",
                (title, link, channel),
            )
            # --Get the video_id
            video_id: int | None = self.cursor.lastrowid

            category_id = self.get_or_add_category_id(category)
            # DEBUG
            # messagebox.showinfo("", message=f"insert_video category:{category}")
            # messagebox.showinfo("", message=f"insert_video category_id{category_id}")

            self.cursor.execute(
                "INSERT INTO video_categories_table (video_id, category_id) VALUES (?, ?)",
                (video_id, category_id),
            )

            self.conn.commit()
        except sqlite3.Error as e:
            print(f"An error occurred while inserting video: {e}")

        return video_id

    def insert_info(self, info: str) -> int:
        """
        Insert new video information into the 'info_table'

        Args:
            info (str): The info of the video

        Returns:
            info_id(int)
        """
        try:
            self.cursor.execute(
                "INSERT INTO info_table (info_text) VALUES (?)",
                (info,),
            )

            info_id = self.cursor.lastrowid
            self.conn.commit()

        except sqlite3.Error as e:
            print(f"An error ocurred while inserting video: {e}")
            # messagebox.showerror(title="Info added", message=f"{info}")

        # messagebox.showinfo(title="Info added", message=f"{info}")

        return info_id

    def get_info_id(self, video_id: int) -> int:
        """
        Get the video_id from the 'video_info_table'

        Args:
            video_id (int): The video_id associated with the info

        Returns:
            info_id(int)
        """
        try:
            info_id = self.cursor.execute(
                "SELECT info_id FROM video_info_table WHERE video_id=(?)",
                (video_id,),
            )

        except sqlite3.Error as e:
            print(f"An error ocurred while retrieving info_id: {e}")

        # messagebox.showinfo(title="Info id", message=f"{info_id}")
        return info_id

    def insert_video_info(self, video_id: str, info_id: str) -> None:
        """Associates the new video with its info  in the 'video_info_table'."""
        try:
            self.cursor.execute(
                "INSERT INTO video_info_table (video_id, info_id) VALUES (?,?)",
                (video_id, info_id),
            )
            self.conn.commit()
        except sqlite3.Error as e:
            print(f"An error ocurred while inserting video: {e}")

        # messagebox.showinfo(title="Linked video-info", message="Linked video-info")

    def delete_video_info(self, video_id: int) -> None:
        """Delete video information"""

        # -- Start a transaction
        self.conn.execute("BEGIN TRANSACTION;")

        try:
            self.cursor.execute(
                "DELETE FROM video_info_table WHERE video_id=?", (video_id,)
            )
            # -- Commit the transaction
            self.conn.commit()

        except sqlite3.Error:
            # -- Something went wrong, rollback the transaction
            # messagebox.showerror(message="Couln't delete video information")
            self.conn.rollback()

    def delete_info(self, info_id: int) -> None:
        """Delete info from info_table"""

        # -- Start a transaction
        self.conn.execute("BEGIN TRANSACTION;")

        try:
            self.cursor.execute("DELETE FROM info_table WHERE info_id=?", (info_id,))

            # -- Commit the transaction
            self.conn.commit()

        except sqlite3.Error:
            # -- Something went wrong, rollback the transaction
            # messagebox.showerror(message="Couln't delete information")
            self.conn.rollback()

    def get_info_text(self, video_id: str) -> str:
        """Get the video information linked to video_id"""

        try:
            self.cursor.execute(
                """SELECT info_text 
                FROM info_table AS info_t
                WHERE info_t.info_id = (
                    SELECT vit.info_id
                    FROM video_info_table AS vit
                    JOIN info_table AS info_t ON vit.info_id = info_t.info_id
                    WHERE vit.video_id = ?
                )""",
                (video_id,),
            )
            return result[0] if (result := self.cursor.fetchone()) else ""
        except sqlite3.Error as e:
            print(f"An error occurred while getting video info: {e}")

    def get_or_add_category_id(self, category_name: str) -> int:
        """
        Retrieve the ID of a category if it exists or add it to the 'categories_table'
        'if not.

        This function first checks whether the given category name already exists
        in the 'categories_table'. If it does, the function retrieves its ID and
        returns it.
        If the category does not exist, the function inserts the new category into
        the 'categories_table' and returns its newly generated ID.

        Args:
            category_name (str): The name of the category to be checked or added.

        Returns:
            int: The ID of the existing or newly added category.
        """
        self.cursor.execute(
            "SELECT category_id FROM categories_table WHERE category_name=?",
            (category_name,),
        )
        category_id = self.cursor.fetchone()

        if category_id is not None:
            # -- Category already exists, get its category_id
            return category_id[0]

        # -- Category doesn't exist, insert a new category and get its category_id
        self.cursor.execute(
            "INSERT INTO categories_table (category_name) VALUES (?)",
            (category_name,),
        )

        self.conn.commit()
        return self.cursor.lastrowid

    def get_category_id(self, category_name: str) -> int:
        """
        Retrieve the ID of a category if it exists.

        Args:
            category_name (str): The name of the category to be checked.

        Returns:
            int: The ID of the existing category.
        """
        self.cursor.execute(
            "SELECT category_id FROM categories_table WHERE category_name=?",
            (category_name,),
        )
        category_id = self.cursor.fetchone()

        if category_id is not None:
            # -- Category already exists, get its category_id
            return category_id[0]

    def get_video_title_by_category(self, category_name: str) -> list:
        """
        Retrieve the video_title by category.

        Args:
            category_name (str): The name of the category to be checked.

        Returns:
            list: List with video_titles matching the category_name.
        """

        self.cursor.execute(
            "SELECT videos_table.video_title FROM videos_table "
            "JOIN video_categories_table ON videos_table.video_id = video_categories_table.video_id "
            "JOIN categories_table ON video_categories_table.category_id = categories_table.category_id "
            "WHERE categories_table.category_name = ?",
            (category_name,),
        )
        return self.cursor.fetchall()

    def update_video(
        self, video_id, title: str, link: str, channel: str, category: str
    ) -> None:
        """
        Update a video's details in the 'videos_table' and associated categories
        in the 'video_categories_table'.

        This function updates the title, link, and channel of a video in the
        'videos_table' if the new values are provided.
        If a new category is provided, it also updates the associated category
        of the video in the 'video_categories_table'.

        Args:
            video_id: The ID of the video to be updated.
            title (str): The new title for the video.
            link (str): The new link for the video.
            channel (str): The new channel for the video.
            categories (str): The new category for the video.

        """
        # -- VIDEOS_TABLE
        if title:
            self.cursor.execute(
                "UPDATE videos_table SET video_title=? WHERE video_id=?",
                (title, video_id),
            )
        if link:
            self.cursor.execute(
                "UPDATE videos_table SET video_link=? WHERE video_id=?",
                (link, video_id),
            )
        if channel:
            self.cursor.execute(
                "UPDATE videos_table SET video_channel=? WHERE video_id=?",
                (channel, video_id),
            )
        self.conn.commit()

        if category:
            self._update_category(video_id, category)

    def _update_category(self, video_id: int, category: str) -> None:
        """
        Update or insert the category in the 'video_categories_table' and
        'categories_table'.

        This method updates the category associated with a specific video in the
        'video_categories_table'.
        If the category does not exist in 'categories_table' it inserts it.
        If the category is new and is not associated with the video yet by inserting
        it into 'video_categories_table'.
        If the category does not exist in 'categories_table' it also inserts it there.

        Args:
            video_id (int): The ID of the video for which to update the categories.
            categories (str): A category for the video.
        """
        # DEBUG
        # messagebox.showinfo("", message=f"category is: {category}")
        # messagebox.showinfo("", message=f"type category is: {type(category)}")
        try:
            self._update_video_categories_table(video_id, category)
        except sqlite3.Error as e:
            print(f"An error occurred while updating categories: {e}")

    def _update_video_categories_table(self, video_id=int, category=str) -> None:
        """
        Update the category in the 'video_categories_table' when the user modify
        the category.
        """
        # -- Get the current category_id associated with the video
        self.cursor.execute(
            "SELECT category_id FROM video_categories_table WHERE video_id=?",
            (video_id,),
        )
        vct_current_category_id = self.cursor.fetchone()[0]

        if ct_current_category_id := self.get_or_add_category_id(category):
            if vct_current_category_id is None:
                # --For some reason the vct_current_category_id is NULL
                self.cursor.execute(
                    "UPDATE video_categories_table SET category_id=? WHERE video_id=?",
                    (ct_current_category_id, video_id),
                )
                self.conn.commit()
                # DEBUG
                # messagebox.showinfo(
                #     "",
                #     message=f"updated video_categories_table: {ct_current_category_id}",
                # )
            elif vct_current_category_id != ct_current_category_id:
                # --The user has modify the category of the video
                self.cursor.execute(
                    "UPDATE video_categories_table SET category_id=? WHERE video_id=? AND category_id=?",
                    (ct_current_category_id, video_id, vct_current_category_id),
                )
                self.conn.commit()
                # DEBUG
                # messagebox.showinfo(
                #     "",
                #     message=f"updated video_categories_table: {ct_current_category_id}",
                # )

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

    def delete_category(self, category_id: int) -> bool:
        """
        Delete a category.

        Args:
            category_id (int): The ID of the category to be deleted.

        Return:
            True if the category has been removed.
        """
        return self._delete_category(category_id)

    def _delete_category(self, category_id):  # sourcery skip: extract-method
        """
        Delete a category from both 'video_categories_table' and 'categories_table'.

        This method deletes the category from both 'video_categories_table' and
        'categories_table' in a single transaction.
        The operation is atomic: if deletion fails in one table, the changes to
        the other table will be rolled back, maintaining data integrity.

        Args:
            category_id (int): The ID of the category to be deleted.

        Raises:
            sqlite3.Error: If an error occurs while deleting the video. The exception
            is caught and logged, and the transaction is rolled back.
        """
        # -- Start a transaction
        self.conn.execute("BEGIN TRANSACTION;")

        try:
            # -- Check if the category has a video associated to it
            self.cursor.execute(
                "SELECT * FROM video_categories_table WHERE category_id=?",
                (category_id,),
            )
            cat_has_video = self.cursor.fetchall()
            if len(cat_has_video) > 0:
                raise sqlite3.Error

            # -- Delete from video_categories_table
            self.cursor.execute(
                "DELETE FROM video_categories_table WHERE category_id=?", (category_id,)
            )

            # -- Delete from categories_table
            self.cursor.execute(
                "DELETE FROM categories_table WHERE category_id=?", (category_id,)
            )

            # -- Commit the transaction
            self.conn.commit()
            return True

        except sqlite3.Error:
            # -- Something went wrong, rollback the transaction
            messagebox.showerror(message="The category has videos associated to it")
            print("The category has videos associated to it")
            self.conn.rollback()
            return False

    def get_videos(self, video_id=None) -> list:
        """
        Retrieve video records from the 'videos_table' optionally filtered by a specific video_id.

        If video_id is provided, the function returns a list with only that specific video's data;
        if it's not provided, the function returns a list of all videos in the database.

        The method returns a list of dictionaries. Each dictionary represents a video and contains
        the following keys: video_id, title, link, channel, and categories.
        The categories key holds a list of all categories associated with that video.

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

        Args:
            video_id (int): The ID of the video for which to retrieve the associated categories.

        Returns:
            List[str]: A list of category names associated with the provided video_id.

        Raises:
            sqlite3.Error: If an error occurs during the database operations. The error is logged
            and an empty list is returned.
        """

        self.cursor.execute(
            """SELECT DISTINCT ct.category_name 
            FROM categories_table ct
            INNER JOIN video_categories_table vct
            ON ct.category_id=vct.category_id
            WHERE vct.video_id=?""",
            (video_id,),
        )

        rows = self.cursor.fetchall()
        # FIXED
        return ["".join(category) for category in rows if category is not None]

    def filter_videos_by_category(self, category_name: str) -> list:
        """
        Retrieve videos associated with a specific category name.

        This method queries the 'categories_table' to retrieve the ID of the
        provided category_name, then retrieves the videos associated with this
        category ID from 'videos_table'.

        Args:
            category_name (str): The name of the category to filter videos by.

        Returns:
            list: A list of dictionaries, where each dictionary contains information about a video:
                  'video_id', 'title', 'link', and 'channel'. If no videos are associated with the
                  provided category_name, the function returns an empty list.
        """

        category_id = self.get_or_add_category_id(category_name)

        videos_by_category = self.cursor.execute(
            """SELECT vt.video_id, vt.video_title, vt.video_link, vt.video_channel
            FROM videos_table vt
            INNER JOIN video_categories_table vc ON vt.video_id = vc.video_id
            WHERE vc.category_id=?""",
            (category_id,),
        ).fetchall()

        return self._filtered_videos_list(videos_by_category)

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

            return self._filtered_videos_list(videos_by_channel)

    def _filtered_videos_list(self, filtered_videos: list) -> list:
        """
        Construct a list of dictionaries representing videos filtered by category
        or channel.

        This method takes a list of tuples representing videos (each tuple contains
        a video_id, title, link, and channel), and converts them into a list of
        dictionaries for easier usage.

        This method suppresses TypeError exceptions which may arise if the
        category or channel does not exist. The suppression is intended to
        handle cases where the category or channel might not yet exist in the
        corresponding tables.

        Args:
            filtered_videos (list): A list of tuples, each containing information about a video.
                                    Each tuple consists of video_id, title, link, and channel.

        Returns:
            list: A list of dictionaries, each representing a video. Each dictionary contains
                  'video_id', 'title', 'link', and 'channel'. If no videos are in the provided list,
                  the function returns an empty list.

        Raises:
            TypeError: This error is suppressed to handle cases where a category
                       or channel might not yet exist in the database.
        """
        # -- Supress errors. The category or channel might not exist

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

    def create_videos_table(self) -> str:
        """
        This method will create a table called 'videos_table' with the following structure:

            - 'video_id': An auto-increment integer column serving as the primary key.
            - 'video_title': A text column that must be filled (NOT NULL) containing the title of the video.
            - 'video_link': A text column that must be filled (NOT NULL) containing the link to the video.
            - 'video_channel': A text column that must be filled (NOT NULL) containing the name of the channel
                               the video belongs to.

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

    def create_categories_table(self) -> str:
        """
        This method will create a table named 'categories_table' with the following structure:

            - 'category_id': An auto-increment integer column serving as the primary key.
            - 'category_name': A text column that must be filled (NOT NULL) and is unique.

        Returns:
            str: A SQL command string that creates 'categories_table' if it does not already exist.
        """
        return """
            CREATE TABLE IF NOT EXISTS categories_table (
                category_id INTEGER PRIMARY KEY AUTOINCREMENT,
                category_name TEXT NOT NULL UNIQUE
            )
            """

    def create_rating_table(self) -> str:
        """
        This method will create a table named 'rating_table' with the following structure:
            - 'rating_id': An auto-increment integer column serving as the primary key.
            - 'rating_value': A text column with the value of the rating. Can be NULL.

        Returns:
            str: A SQL command string that creates 'rating_table' if it does not already exist.
        """
        return """
            CREATE TABLE IF NOT EXISTS rating_table (
                rating_id INTEGER PRIMARY KEY AUTOINCREMENT,
                rating_value TEXT
            )
            """

    def create_info_table(self) -> str:
        """
        This method will create a table named 'info_table'.

        with the following structure:
            - 'info_id': An auto-increment integer column serving as the primary key.
            - 'info_text': A text column with the value of the info. Can be NULL.

        Returns:
            str: A SQL command string that creates 'info_table' if it does not already exist.
        """
        return """
            CREATE TABLE IF NOT EXISTS info_table (
                info_id INTEGER PRIMARY KEY AUTOINCREMENT,
                info_text TEXT
            )
            """

    def create_video_categories_table(self) -> str:
        """
        This method will create a table named 'video_categories_table'.

            - 'video_id': An integer column that serves as a foreign key, referencing the 'video_id' column in
                          the 'videos_table'.
            - 'category_id': An integer column that also serves as a foreign key, referencing the 'category_id'
                             column in the 'categories_table'.
            - The primary key of the table is a composite of both 'video_id' and 'category_id', ensuring that
              each combination of a specific video and category is unique.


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

    def create_video_rating_table(self) -> str:
        """
        This method will create a table named 'video_rating_table'.

            - 'video_id': An auto-increment integer column that serves as a foreign key, referencing the 'video_id' column in
                          the 'videos_table'.
            - 'rating_id': An integer column that also serves as a foreign key, referencing the 'rating_id'
                             column in the 'rating_table'.
            - The primary key of the table is a composite of both 'video_id' and 'rating_id', ensuring that
              each combination of a specific video and rating is unique.


        Returns:
            str: A SQL command string that creates 'video_categories_table' if it does not already exist.
        """
        return """
            CREATE TABLE IF NOT EXISTS video_rating_table (
                video_id INTEGER,
                rating_id INTEGER,
                PRIMARY KEY (video_id, rating_id),
                FOREIGN KEY (video_id) REFERENCES videos_table (video_id),
                FOREIGN KEY (rating_id) REFERENCES rating_table (rating_id)
            )
            """

    def create_video_info_table(self) -> str:
        """
        This method will create a table named 'video_info_table'.

            - 'video_id': An auto-increment integer column that serves as a foreign key, referencing the 'video_id' column in
                          the 'videos_table'.
            - 'info_id': An integer column that also serves as a foreign key, referencing the 'info_id'
                             column in the 'info_table'.
            - The primary key of the table is a composite of both 'video_id' and 'info_id', ensuring that
              each combination of a specific video and rating is unique.

        The purpose of this table is to create a one-to-one relationship between the 'videos_table' and
        'info_table'.

        Returns:
            str: A SQL command string that creates 'video_categories_table' if it does not already exist.
        """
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
    # --This is for creating initial default categories that can later be
    # deleted with the modify_categories module inside the GUI.

    db = MyDatabase()
    default_categories = db._insert_categories()
    print(default_categories)
    show_categories = db._show_categories()
    print(show_categories)
