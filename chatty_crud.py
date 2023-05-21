# type: ignore
import contextlib
import sqlite3


class MyDatabase:
    """Manage the Database for the application"""

    def __init__(self) -> None:
        """Initialize connection, cursor and create tables"""

        self.conn = sqlite3.connect("videos.db")
        self.cursor = self.conn.cursor()
        self.create_tables()

        # -- Insert initial categories
        self._insert_categories()

    def create_tables(self) -> None:
        """Create Database Tables"""

        self.cursor.execute(self.videos_table_structure())
        self.cursor.execute(self.categories_table_structure())
        self.cursor.execute(self.video_categories_table_structure())
        self.conn.commit()

    def _insert_categories(self) -> None:
        """Insert initial categories if not already in the database"""

        _initial_categories = [
            "Awk",
            "Bash",
            "C",
            "Go",
            "IA",
            "Python",
            "Ruby",
            "Rust",
            "Sed",
            "Tkinter",
            "Vim",
        ]
        with contextlib.suppress(sqlite3.IntegrityError):
            for category in _initial_categories:
                self.cursor.execute(
                    "INSERT OR IGNORE INTO categories_table (category_name) VALUES (?)",
                    (category,),
                )

    def _show_categories(self) -> list:
        """Show all the categories"""

        categories = self.cursor.execute(
            "SELECT DISTINCT category_name FROM categories_table"
        ).fetchall()

        return [category[0] for category in categories]

    def _show_channels(self) -> list:
        """Show all the channels"""

        channels = self.cursor.execute(
            "SELECT DISTINCT video_channel FROM videos_table"
        ).fetchall()

        return [channel[0] for channel in channels]

    def insert_video(
        self, title: str, link: str, channel: str, categories: list
    ) -> None:
        """Insert records into videos_table"""

        self.cursor.execute(
            "INSERT INTO videos_table (video_title, video_link, video_channel) VALUES (?, ?, ?)",
            (title, link, channel),
        )
        # -- Get the video_id
        self.video_id: int | None = self.cursor.lastrowid

        # -- Insert category into categories_table and get the category_id
        self.category_ids = []
        for category in categories:
            category_id = self.get_or_add_category_id(category)
            self.category_ids.append(category_id)

        # -- Insert into video_categories_table
        for category_id in self.category_ids:
            self.cursor.execute(
                "INSERT INTO video_categories_table (video_id, category_id) VALUES (?, ?)",
                (self.video_id, category_id),
            )

        self.conn.commit()

    def get_or_add_category_id(self, category_name: str) -> int:
        """Check if category exists in categories_table"""

        self.cursor.execute(
            "SELECT category_id FROM categories_table WHERE category_name=?",
            (category_name,),
        )
        row = self.cursor.fetchone()
        # TODO: REMOVE PRINT STATEMENT
        print(f"category_name row is: {row}")
        if row is not None:
            # -- Category already exists, get its category_id
            # TODO: REMOVE PRINT STATEMENT
            print(f"returning: {row[0]}")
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
        """Update the tables after modifications"""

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

    def _update_categories(self, video_id, categories) -> None:
        """Update or insert new categories in the modified videos"""

        # VIDEO_CATEGORIES_TABLE. MANAGE FOREIGN KEYS
        # -- Get the current category_id associated with the video
        old_category_id = self.cursor.execute(
            "SELECT category_id FROM video_categories_table WHERE video_id=?",
            (video_id,),
        ).fetchone()[0]

        # -- Check if the new category exists already
        check_new_category = self.cursor.execute(
            "SELECT category_id FROM categories_table WHERE category_name=?",
            (categories[0],),
        ).fetchone()

        get_all_categories = self.cursor.execute(
            "SELECT category_id FROM categories_table",
        ).fetchall()

        if check_new_category in get_all_categories:
            # DEBUG: DELETE IN PRODUCTION
            print(f"new_category: {check_new_category}")
            print(f"current_video_category_id: {old_category_id}")

            # -- The category exists so it must be an update
            self.cursor.execute(
                "UPDATE video_categories_table SET video_id=?, category_id=? WHERE video_id=? AND category_id=?",
                (video_id, check_new_category[0], video_id, old_category_id),
            )
            # DEBUG: DELETE IN PRODUCTION
            print(f"Updated category: {check_new_category}")

        else:
            # -- The category does not exists, Insert in the categories_table
            # and update the video_categories_table
            self.cursor.execute(
                "INSERT OR IGNORE INTO categories_table (category_name) VALUES (?)",
                (categories[0],),
            )
            self.cursor.execute(
                "SELECT category_id FROM categories_table WHERE category_name=?",
                (categories[0],),
            )
            if category_id := self.cursor.fetchone()[0]:
                # DEBUG: DELETE IN PRODUCTION
                print(f"Inserted new category: {category_id}")

                self.cursor.execute(
                    "UPDATE video_categories_table SET video_id=?, category_id=? WHERE video_id=? AND category_id=?",
                    (video_id, category_id, video_id, old_category_id),
                )

        self.conn.commit()

    def delete_video(self, video_id: int):
        """Delete selected video from video_categories and videos_table"""

        # -- Delete from video_categories_table
        self.cursor.execute(
            "DELETE FROM video_categories_table WHERE video_id=?", (video_id,)
        )

        # -- Delete from videos_table
        self.cursor.execute("DELETE FROM videos_table WHERE video_id=?", (video_id,))

        self.conn.commit()

    def get_videos(self, video_id=None) -> list:
        """Return all videos from the videos_table or videos filtered by video_id"""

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
        """Return the categories from the selected video_id"""

        return self.cursor.execute(
            """SELECT category_name 
            FROM categories_table 
            INNER JOIN video_categories_table 
            ON categories_table.category_id=video_categories_table.category_id
            WHERE video_categories_table.video_id=?""",
            (video_id,),
        ).fetchone()

    def filter_videos_by_category(self, category_name: str) -> list:
        """Return a list of videos by category"""

        with contextlib.suppress(TypeError):
            category_id = self.cursor.execute(
                """SELECT category_id FROM categories_table
                WHERE category_name=?""",
                (category_name,),
            ).fetchone()

            filtered_videos = self.cursor.execute(
                """SELECT vt.video_id, vt.video_title, vt.video_link, vt.video_channel
                FROM videos_table vt
                INNER JOIN video_categories_table vc ON vt.video_id = vc.video_id
                WHERE vc.category_id=?""",
                (category_id[0],),
            ).fetchall()

            return self._filtered_videos(filtered_videos)

    def filter_videos_by_channel(self, video_channel: str) -> list:
        """List of videos by channel"""

        with contextlib.suppress(TypeError):
            filtered_videos = self.cursor.execute(
                """SELECT vt.video_id, vt.video_title, vt.video_link, vt.video_channel
            FROM videos_table vt WHERE vt.video_channel=?""",
                (video_channel,),
            ).fetchall()

            return self._filtered_videos(filtered_videos)

    def _filtered_videos(self, filtered_videos):
        """Return the filtered videos by category or channel"""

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
        """Create the videos table structure"""

        return """
            CREATE TABLE IF NOT EXISTS videos_table (
                video_id INTEGER PRIMARY KEY AUTOINCREMENT,
                video_title TEXT NOT NULL,
                video_link TEXT NOT NULL,
                video_channel TEXT NOT NULL
            )
            """

    def categories_table_structure(self) -> str:
        """Create the categories table structure"""

        return """
            CREATE TABLE IF NOT EXISTS categories_table (
                category_id INTEGER PRIMARY KEY AUTOINCREMENT,
                category_name TEXT NOT NULL UNIQUE
            )
            """

    def video_categories_table_structure(self) -> str:
        """Create the foreign keys table structure"""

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
    new_categories = db._insert_categories()
    print(new_categories)
    show_categories = db._show_categories()
    print(show_categories)
    # insert a video with categories
    # db.insert_video(
    #     "Title 1", "http://www.example1.com", "Channel 1", ["Python", "Awk"]
    # )
    # assert len(db.get_videos()) == 1
    # assert db.get_video_categories(1) == ["Python", "Awk"]

    # update the video title and categories
    # db.update_video(video_id=1, title="New Title", categories=["Sed", "Python"])
    # assert db.get_videos()[0]["title"] == "New Title"
    # assert db.get_video_categories(1) == ["C", "Sed"]

    # delete the video
    # db.video_id = 1
    # db.delete_video()
    # assert len(db.get_videos()) == 0
