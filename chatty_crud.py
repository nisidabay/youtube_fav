# type: ignore
import contextlib
import sqlite3
from tkinter import messagebox
from typing import Optional


class ManageDB:
    """Manage the sqlite3 'videos.db'"""

    def __init__(self) -> None:
        """
        Initialize the 'videos.db' connection and cursor, and create the necessary
        tables.

        Returns:
            None
        """
        self.conn = sqlite3.connect("videos.db")
        self.cursor = self.conn.cursor()
        self.create_tables()

    def create_tables(self) -> None:
        """
        Create tables in the 'videos.db'.

        Returns:
            None
        """
        self.cursor.execute(self.create_videos_table())
        self.cursor.execute(self.create_info_table())
        self.cursor.execute(self.create_video_categories_table())
        self.cursor.execute(self.create_rating_table())
        self.cursor.execute(self.create_video_rating_table())
        self.cursor.execute(self.create_video_info_table())
        self.cursor.execute(self.create_categories_table())
        self.cursor.execute(self.create_subcategories_table())
        self.cursor.execute(self.create_video_subcategories_table())

        self.conn.commit()

    def _insert_categories(self) -> None:
        """
        Insert initial default categories into the 'categories_table' in the 'videos.db'.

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
        Fetch and return all distinct categories from the 'categories_table' in the 'videos.db'.

        Returns:
            list: A sorted list of unique category names or empty list.
        """
        try:
            self.cursor.execute("SELECT DISTINCT category_name FROM categories_table")
            return sorted(list(self.cursor))
        except sqlite3.Error as e:
            print(f"An error occurred while fetching categories: {e}")
            return []

    def _show_channels(self) -> list:
        """
        Fetch and return all distinct channels from the 'videos_table' in the 'videos.db'.

        Returns:
            list: A sorted list of unique channel names or empty list.
        """
        try:
            self.cursor.execute("SELECT DISTINCT video_channel FROM videos_table")
            return sorted([row[0] for row in self.cursor])
        except sqlite3.Error as e:
            print(f"An error occurred while fetching channels: {e}")
            return []

    def insert_video(
        self, title: str, link: str, channel: str, categories: list[str], subcategories: list[str] = None
    ) -> int | None:
        """
        Insert a new video record into the 'videos_table' and 'video_categories_table'.

        Args:
            title (str): The title of the video.
            link (str): The URL link to the video.
            channel (str): The channel that the video belongs to.
            categories (list[str]): A list of categories the video belongs to.
            subcategories (list[str]): Optional list of subcategories the video belongs to.

        Returns:
            int: video_id or None if an error occurs.
        """

        try:
            # --Insert into videos_table and get the video_id
            self.cursor.execute(
                "INSERT INTO videos_table (video_title, video_link, video_channel) VALUES (?, ?, ?)",
                (title, link, channel),
            )
            # --Get the video_id
            video_id: int | None = self.cursor.lastrowid

            for category in categories:
                category_id = self.get_or_add_category_id(category)
                self.cursor.execute(
                    "INSERT INTO video_categories_table (video_id, category_id) VALUES (?, ?)",
                    (video_id, category_id),
                )

            # Handle subcategories if provided
            if subcategories:
                for subcategory in subcategories:
                    subcategory_id = self.get_or_add_subcategory_id(subcategory)
                    self.cursor.execute(
                        "INSERT INTO video_subcategories_table (video_id, subcategory_id) VALUES (?, ?)",
                        (video_id, subcategory_id),
                    )

            self.conn.commit()
            return video_id

        except sqlite3.Error as e:
            print(f"An error occurred while inserting video: {e}")

        return None

    def insert_info(self, info: str) -> Optional[int]:
        """
        Insert new video information into the 'info_table'

        Args:
            info (str): The info of the video

        Returns:
            info_id(int) or None if an error occurs.
        """
        try:
            self.cursor.execute(
                "INSERT INTO info_table (info_text) VALUES (?)",
                (info,),
            )

            info_id = self.cursor.lastrowid
            self.conn.commit()
            if info_id is not None:
                return info_id

        except sqlite3.Error as e:
            print(f"An error ocurred while inserting info_text: {e}")

            return None

    def get_info_id(self, video_id: int) -> Optional[int]:
        """
        Get the info_id from the 'video_info_table'

        Args:
            video_id (int): The video_id associated with the info

        Returns:
            info_id(int) or None if an error occurs.
        """
        try:
            self.cursor.execute(
                "SELECT info_id FROM video_info_table WHERE video_id=?",
                (video_id,),
            )
            result = self.cursor.fetchone()

            if result is not None:
                return result[0]

        except sqlite3.Error as e:
            messagebox.showinfo(
                message=f"An error occurred while retrieving info_id: {e}"
            )
            print(f"An error occurred while retrieving info_id: {e}")

            return None

    def insert_video_info(self, video_id: int, info_id: int) -> None:
        """Link the video with its info_id in the 'video_info_table'.

        Args:
            video_id (int): The id of the video.
            info_id (int): The id of the info.

        Returns:
            None
        """
        try:
            self.cursor.execute(
                "INSERT INTO video_info_table (video_id, info_id) VALUES (?,?)",
                (video_id, info_id),
            )
            self.conn.commit()
        except sqlite3.Error as e:
            print(f"An error ocurred while linking video_id and info_id: {e}")
            messagebox.showinfo(
                title="Failed to Link video_info", message=f"Linked video-info{e}"
            )

    def delete_video_info(self, video_id: int) -> None:
        """Delete video_id from 'video_info_table'

        Args:
            video_id (int)

        Returns:
            None
        """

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
            messagebox.showerror(
                title="Delete video_info",
                message="Couln't delete video_id from video_info_table",
            )
            self.conn.rollback()

    def delete_info(self, info_id: int) -> None:
        """Delete info_id from 'info_table'

        Args:
            info_id: (int)

        Returns:
            None
        """

        # -- Start a transaction
        self.conn.execute("BEGIN TRANSACTION;")

        try:
            self.cursor.execute("DELETE FROM info_table WHERE info_id=?", (info_id,))

            # -- Commit the transaction
            self.conn.commit()

        except sqlite3.Error:
            # -- Something went wrong, rollback the transaction
            messagebox.showerror(
                title="Delete info_id", message="Couln't delete info_id"
            )
            self.conn.rollback()

    def get_info_text(self, video_id: str) -> str:
        """Get the video information linked to video_id

        Args:
            video_id (int)

        Returns:
            info_text (str)
        """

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
        if self.cursor.lastrowid:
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
            """
            SELECT vt.video_title
            FROM videos_table vt
            JOIN video_categories_table vc ON vt.video_id = vc.video_id
            JOIN categories_table ct ON vc.category_id = ct.category_id
            WHERE ct.category_name = ?""",
            (category_name,),
        )
        return self.cursor.fetchall()

    def insert_subcategory(self, category_id: int, subcategory_name: str) -> int | None:
        """
        Create a new subcategory and insert it into the subcategories_table.

        Args:
            category_id (int): The ID of the parent category.
            subcategory_name (str): The name of the subcategory.

        Returns:
            int: The ID of the newly created subcategory or None if an error occurs.
        """
        try:
            self.cursor.execute(
                "INSERT INTO subcategories_table (category_id, subcategory_name) VALUES (?, ?)",
                (category_id, subcategory_name),
            )
            self.conn.commit()
            return self.cursor.lastrowid
        except sqlite3.Error as e:
            print(f"An error occurred while creating a subcategory: {e}")
        return None

    def get_categories_with_subcategories(self) -> list:
        """
        Retrieve categories along with their corresponding subcategories.

        Returns:
            list: A list of dictionaries, where each dictionary represents a category
                  and contains 'category_id', 'category_name', and
                  'subcategories_name'.
                  The 'subcategories_name' key holds a list of subcategory names.
        """
        try:
            self.cursor.execute(
                """
                SELECT ct.category_id, ct.category_name, st.subcategory_name
                FROM categories_table ct
                LEFT JOIN subcategories_table st ON ct.category_id = st.category_id
                ORDER BY ct.category_id, st.subcategory_id
                """
            )

            categories: list[dict] = []

            for row in self.cursor.fetchall():
                category_id, category_name, subcategory_name = row

                current_category_data: dict[str, str] = {
                    "category_id": category_id,
                    "category_name": category_name,
                    "subcategories_name": subcategory_name,
                }

                categories.append(current_category_data)

            return categories

        except sqlite3.Error as e:
            print(
                f"An error occurred while retrieving categories with subcategories: {e}"
            )
        return []

    def update_video(
        self, video_id: int, title: str, link: str, channel: str, categories: list[str]
    ) -> None:
        """
        Update a video's details in the 'videos_table' and it's categories
        in the 'video_categories_table'.

        This function updates the title, link, and channel of a video in the
        'videos_table' if the new values are provided.
        If new categories are provided, it also updates the associated categories
        of the video in the 'video_categories_table'.

        Args:
            video_id: The ID of the video to be updated.
            title (str): The new title for the video.
            link (str): The new link for the video.
            channel (str): The new channel for the video.
            categories (list[str]): A list of new categories for the video.

        Returns:
            None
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

        if categories:
            self._update_categories(video_id, categories)

    def _update_categories(self, video_id: int, categories: list[str]) -> None:
        """
        Update or insert categories in the 'video_categories_table' and
        'categories_table'.

        This method updates the categories associated with a specific video in the
        'video_categories_table'.
        It removes existing associations and adds new ones for all provided categories.
        If any category does not exist in 'categories_table', it inserts it.

        Args:
            video_id (int): The ID of the video for which to update the categories.
            categories (list[str]): A list of categories for the video.

        Returns:
            None
        """
        try:
            self._update_video_categories_table(video_id, categories)
        except sqlite3.Error as e:
            print(f"An error occurred while updating categories: {e}")

    def _update_video_categories_table(self, video_id: int, categories: list[str]) -> None:
        """
        Update the categories in the 'video_categories_table' when the user modifies
        the categories.

        This method deletes all existing category associations for the video and
        inserts new associations for each category in the provided list.

        Args:
            video_id (int): The ID of the video for which to update the categories.
            categories (list[str]): A list of categories for the video.

        Returns:
            None
        """
        # -- Delete all existing category associations for this video
        self.cursor.execute(
            "DELETE FROM video_categories_table WHERE video_id=?",
            (video_id,),
        )
        
        # -- Insert new category associations
        for category in categories:
            category_id = self.get_or_add_category_id(category)
            self.cursor.execute(
                "INSERT INTO video_categories_table (video_id, category_id) VALUES (?, ?)",
                (video_id, category_id),
            )
        
        self.conn.commit()

    def delete_video(self, video_id: int) -> None:
        """
        Delete a video from both 'video_categories_table' and 'videos_table'.

        Args:
            video_id (int): The ID of the video to be deleted.

        Raises:
            sqlite3.Error: If an error occurs while deleting the video. The exception
            is caught and the transaction is rolled back.

        Return:
            None
        """
        try:
            # -- Start a transaction
            self.conn.execute("BEGIN TRANSACTION")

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

    def _delete_category(self, category_id: int) -> bool:
        # sourcery skip: extract-method
        """
        Delete a category from both 'video_categories_table' and 'categories_table'.

        Args:
            category_id (int): The ID of the category to be deleted.

        Raises:
            sqlite3.Error: If an error occurs while deleting the video. The exception
            is caught and the transaction is rolled back.

        Returns:
            True if the category has been removed, False otherwise
        """
        # -- Start a transaction
        self.conn.execute("BEGIN TRANSACTION")

        try:
            # -- Check if the category has a video associated to it
            self.cursor.execute(
                "SELECT * FROM video_categories_table WHERE category_id=?",
                (category_id,),
            )
            cat_has_video = self.cursor.fetchall()
            if len(cat_has_video) > 0:
                # -- There are videos linked with this category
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

        Args:
            video_id (Optional[int]): The ID of the video to retrieve. If None, retrieves all videos.

        Raises:
            sqlite3.Error: If an error occurs during the 'videos.db' operations. The error is logged
            and an empty list is returned.

        Returns:
            List[dict]: A list of dictionaries representing videos.

            Each dictionary contains the keys: video_id (int), title (str), link (str), channel (str),
            and categories (List[str]).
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
            rating_id = self.get_rating_id_for_video(video_id)
            rating = self.get_rating_value_for_video(rating_id)

            videos.append(
                {
                    "video_id": video_id,
                    "title": title,
                    "link": link,
                    "channel": channel,
                    "categories": categories,
                    "rating": rating,
                }
            )

        return videos

    def get_video_categories(self, video_id: int) -> list:
        """
        Retrieve the category names associated with a specific video by its video_id.

        Args:
            video_id (int)

        Raises:
            sqlite3.Error: If an error occurs during the 'videos.db' operations. The error is logged
            and an empty list is returned.

        Returns:
            List[str]: A list of category names associated with the provided video_id.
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

        Args:
            category_name (str): The name of the category to filter videos by.

        Returns:
            list[dict]: A list of dictionaries, where each dictionary contains
            information about a video: 'video_id', 'title', 'link', and 'channel'.
            If no videos are associated returns an empty list.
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

        Args:
            video_channel (str): The name of the video channel to filter videos by.

        Raises:
            sqlite3.Error: If an error occurs during the 'videos.db' operations. The error is logged
            and an empty list is returned.

        Returns:
            list[dict]: A list of dictionaries, where each dictionary contains information about a video:
                  'video_id', 'title', 'link', and 'channel'.
                  If no videos are associated the function returns an empty list.
        """
        # -- Supress errors. The channel maybe inserted manually and does not
        # -- exist
        with contextlib.suppress(TypeError):
            videos_by_channel = self.cursor.execute(
                """SELECT vt.video_id, vt.video_title, vt.video_link, vt.video_channel
            FROM videos_table vt WHERE vt.video_channel=?""",
                (video_channel,),
            ).fetchall()

            return self._filtered_videos_list(videos_by_channel)

    def filter_videos_by_rating(self, video_rating: str) -> list:
        """
        Retrieve videos associated with a specific rating.

        Args:
            video_rating (str): The rating to filter videos by.

        Raises:
            sqlite3.Error: If an error occurs during the query.
            and an empty list is returned.

        Returns:
            list[tuple]: A list of tuples, where each tuple contains information about a video:
                  'video_id', 'title', 'link', and 'channel'.
        """

        try:
            rating_id = self.cursor.execute(
                """SELECT rating_id FROM rating_table WHERE rating_value = ?""",
                (video_rating,),
            ).fetchall()

            videos_by_rating = []
            for item in rating_id:
                rating_id_value = item[0]  # Extract the rating_id value from the tuple
                videos = self.cursor.execute(
                    """SELECT vt.video_id, vt.video_title, vt.video_link, vt.video_channel
                    FROM videos_table vt
                    JOIN video_rating_table AS vrt ON vt.video_id = vrt.video_id
                    JOIN rating_table AS rt ON vrt.rating_id = rt.rating_id
                    WHERE rt.rating_id = ?""",
                    (rating_id_value,),
                ).fetchall()
                videos_by_rating.extend(videos)

            return self._filtered_videos_list(videos_by_rating)

        except sqlite3.Error as e:
            print(f"An error occurred while getting video rating: {e}")

    def _filtered_videos_list(self, filtered_videos: list) -> list:
        """
        Retrieves a list of dictionaries representing videos filtered by category
        or channel.

        Args:
            filtered_videos (list): A list of tuples, each containing information about a video.
                                    Each tuple consists of video_id, title, link, and channel.
        Raises:
            TypeError: If category or channel might not yet exist in the 'videos.db'.

        Returns:
            list: A list of dictionaries containing 'video_id', 'title', 'link'
            and 'channel'.
            If no videos are in the provided list the function returns an empty list.
        """
        # -- Supress errors. The category or channel might not exist
        with contextlib.suppress(TypeError):
            if filtered_videos:
                videos = []

                for row in filtered_videos:
                    video_id, title, link, channel = row
                    # -- Apply the rating if any for the video
                    rating_id = self.get_rating_id_for_video(video_id)
                    rating = self.get_rating_value_for_video(rating_id)
                    videos.append(
                        {
                            "video_id": video_id,
                            "title": title,
                            "link": link,
                            "channel": channel,
                            "rating": rating,
                        }
                    )
                return videos

    # RATINGS FOR THE VIDEO
    def insert_rating_for_video(self, video_id: int, rating_value: str) -> int | None:
        """
        Insert a rating for a video and update the necessary tables.

        Args:
            video_id (int): The ID of the video for which to insert the rating.
            rating_value (str): The value of the rating.

        Returns:
            int: The ID of the inserted rating or None if an error occurs.
        """
        try:
            # Insert the rating into the rating_table
            self.cursor.execute(
                "INSERT INTO rating_table (rating_value) VALUES (?)",
                (rating_value,),
            )
            rating_id = self.cursor.lastrowid

            # Insert the video and rating into the video_rating_table
            self.cursor.execute(
                "INSERT INTO video_rating_table (video_id, rating_id) VALUES (?, ?)",
                (video_id, rating_id),
            )

            self.conn.commit()
            return rating_id

        except sqlite3.Error as e:
            print(f"An error occurred while inserting rating: {e}")

        return None

    def get_rating_id_for_video(self, video_id: int) -> int | None:
        """
        Get the rating_id for a specific video based on the video_id.

        Args:
            video_id (int): The ID of the video.

        Returns:
            int: The rating_id if found, None otherwise.
        """
        try:
            self.cursor.execute(
                "SELECT rating_id FROM video_rating_table WHERE video_id=?",
                (video_id,),
            )
            result = self.cursor.fetchone()

            if result is not None:
                return result[0]

        except sqlite3.Error as e:
            print(f"An error occurred while retrieving rating_id: {e}")

        return None

    def get_rating_value_for_video(self, rating_id: int) -> int | str:
        """
        Get the rating_id for a specific video based on the rating_id.

        Args:
            rating_id (int): The rating_id of the rating_value.

        Returns:
            str: The rating_value if found, None otherwise.
        """
        try:
            self.cursor.execute(
                "SELECT rating_value FROM rating_table WHERE rating_id=?",
                (rating_id,),
            )
            result = self.cursor.fetchone()

            if result is not None:
                return result[0]

        except sqlite3.Error as e:
            print(f"An error occurred while retrieving rating_value: {e}")

        return ""

    def delete_rating_for_video(self, video_id: int, rating_id: int) -> bool:
        """
        Delete a rating from a video and update the necessary tables.

        Args:
            video_id (int): The ID of the video from which to delete the rating.
            rating_id (int): The ID of the rating to delete.

        Returns:
            bool: True if the delete operation was successful, False otherwise.
        """
        try:
            # Start a transaction
            with self.conn:
                # Delete the rating from the video_rating_table
                self.cursor.execute(
                    "DELETE FROM video_rating_table WHERE video_id=? AND rating_id=?",
                    (video_id, rating_id),
                )

                # Check if the video_id is still associated with a rating
                self.cursor.execute(
                    "SELECT COUNT(*) FROM video_rating_table WHERE video_id=?",
                    (video_id,),
                )
                count = self.cursor.fetchone()[0]

                if count == 0:
                    # If the rating is not associated with any other videos, delete it from rating_table
                    self.cursor.execute(
                        "DELETE FROM rating_table WHERE rating_id=?",
                        (rating_id,),
                    )

            return True

        except sqlite3.Error as e:
            # Something went wrong, log the error
            print(f"An error occurred while deleting the rating: {e}")

        return False

    def update_rating_for_video(self, video_id: int, rating_value: str) -> bool:
        """
        Update the rating value for a specific video based on the video_id.

        Args:
            video_id (int): The ID of the video.
            rating_value (str): The new rating value.

        Returns:
            bool: True if the update operation was successful, False otherwise.
        """
        try:
            rating_id = self.get_rating_id_for_video(video_id)

            if rating_id is not None:
                if rating_value:
                    self.cursor.execute(
                        "UPDATE rating_table SET rating_value=? WHERE rating_id=?",
                        (rating_value, rating_id),
                    )
                else:
                    self.cursor.execute(
                        "UPDATE rating_table SET rating_value=? WHERE rating_id=?",
                        ("-", rating_id),
                    )
                self.conn.commit()

                return True
        except sqlite3.Error as e:
            print(f"An error occurred while updating rating value: {e}")

        return False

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

    def create_subcategories_table(self) -> str:
        """
        This method will create a table named 'subcategories_table' to manage subcategories.


        Returns:
            str: A SQL command string that creates 'subcategories_table' if it does not already exist.
        """
        return """
            CREATE TABLE IF NOT EXISTS subcategories_table (
                subcategory_id INTEGER PRIMARY KEY AUTOINCREMENT,
                subcategory_name TEXT NOT NULL,
                category_id INTEGER,
                FOREIGN KEY (category_id) REFERENCES categories_table (category_id)
            )
            """

    def create_video_subcategories_table(self) -> str:
        """
        This method will create a junction table named 'video_subcategories_table' 
        to link videos with their subcategories.

        Returns:
            str: A SQL command string that creates 'video_subcategories_table' if it does not already exist.
        """
        return """
            CREATE TABLE IF NOT EXISTS video_subcategories_table (
                video_id INTEGER NOT NULL,
                subcategory_id INTEGER NOT NULL,
                PRIMARY KEY (video_id, subcategory_id),
                FOREIGN KEY (video_id) REFERENCES videos_table(video_id) ON DELETE CASCADE,
                FOREIGN KEY (subcategory_id) REFERENCES subcategories_table(subcategory_id) ON DELETE CASCADE
            )
            """


if __name__ == "__main__":
    # --This is for creating initial default categories that can later be
    # deleted with the modify_categories module inside the GUI.

    db = ManageDB()
    default_categories = db._insert_categories()
    print(default_categories)
    show_categories = db._show_categories()
    print(show_categories)
