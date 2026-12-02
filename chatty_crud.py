#!/usr/bin/env python3
"""SQLite CRUD layer for the new 4-table schema.

Tables:
    videos (id, title, link, channel, category_id, rating, notes, created_at, updated_at)
    categories (id, name)
    subcategories (id, name, category_id)
    video_subcategories (video_id, subcategory_id)
"""

import sqlite3
from pathlib import Path
from typing import Any, Optional

DB_PATH = Path(__file__).parent / "videos.db"


class ManageDB:
    def __init__(self) -> None:
        self.conn = sqlite3.connect(str(DB_PATH))
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.cursor = self.conn.cursor()

    # ------------------------------------------------------------------ #
    #  Videos                                                              #
    # ------------------------------------------------------------------ #

    def get_videos(self, video_id: Optional[int] = None):
        """Return list of video dicts.  If *video_id* is given, return a
        one-element list with that video (or empty list if not found).

        Each dict has keys: video_id, title, link, channel, rating (int 0-5),
        category, has_notes (bool).
        """
        if video_id is not None:
            self.cursor.execute(
                """
                  SELECT v.id, v.title, v.link, v.channel, v.rating,
                         c.name AS category, v.notes
                  FROM videos v
                  LEFT JOIN categories c ON v.category_id = c.id
                  WHERE v.id = ?
                """,
                (video_id,),
            )
            rows = self.cursor.fetchall()
            return [self._video_row_to_dict(r) for r in rows]
        else:
            self.cursor.execute("""
                SELECT v.id, v.title, v.link, v.channel, v.rating,
                       c.name AS category, v.notes
                FROM videos v
                LEFT JOIN categories c ON v.category_id = c.id
                ORDER BY v.id
                """)
            return [self._video_row_to_dict(r) for r in self.cursor.fetchall()]

    @staticmethod
    def _video_row_to_dict(row) -> dict:
        """Convert a DB row to the dict shape the GUI expects."""
        vid, title, link, channel, rating, category, notes = row
        return {
            "video_id": vid,
            "title": title,
            "link": link,
            "channel": channel,
            "rating": rating or 0,  # NULL → 0
            "categories": [category] if category else [],
            "has_notes": bool(notes) if notes else False,
        }

    def filter_videos_by_category(self, category_name: str):
        self.cursor.execute(
            """
            SELECT v.id, v.title, v.link, v.channel, v.rating,
                   c.name AS category, v.notes
            FROM videos v
            JOIN categories c ON v.category_id = c.id
            WHERE c.name = ?
            ORDER BY v.id
            """,
            (category_name,),
        )
        return [self._video_row_to_dict(r) for r in self.cursor.fetchall()]

    def filter_videos_by_channel(self, channel_name: str):
        self.cursor.execute(
            """
            SELECT id, title, link, channel, rating,
                   NULL AS category, notes
            FROM videos WHERE channel = ?
            ORDER BY id
            """,
            (channel_name,),
        )
        return [self._video_row_to_dict(r) for r in self.cursor.fetchall()]

    def filter_videos_by_rating(self, rating_str: str):
        """Filter by star string ('*', '**', …) or integer."""
        if rating_str == "*":
            # Show all rated videos (rating >= 1)
            self.cursor.execute("""
                SELECT id, title, link, channel, rating,
                       NULL AS category, notes
                FROM videos WHERE rating >= 1
                ORDER BY id
                """)
        else:
            n = rating_str.count("*")
            self.cursor.execute(
                """
                SELECT id, title, link, channel, rating,
                       NULL AS category, notes
                FROM videos WHERE rating = ?
                ORDER BY id
                """,
                (n,),
            )
        return [self._video_row_to_dict(r) for r in self.cursor.fetchall()]

    def filter_videos_by_subcategory(self, subcategory_name: str):
        self.cursor.execute(
            """
            SELECT v.id, v.title, v.link, v.channel, v.rating,
                   c.name AS category, v.notes
            FROM videos v
            JOIN video_subcategories vs ON v.id = vs.video_id
            JOIN subcategories s ON vs.subcategory_id = s.id
            LEFT JOIN categories c ON v.category_id = c.id
            WHERE s.name = ?
            ORDER BY v.id
            """,
            (subcategory_name,),
        )
        return [self._video_row_to_dict(r) for r in self.cursor.fetchall()]

    def insert_video(
        self,
        title: str,
        link: str,
        channel: str,
        category: str,
        subcategories: Optional[list[str]] = None,
    ) -> Optional[int]:
        cat_id = self.get_category_id(category)
        if cat_id is None:
            cat_id = self.get_or_add_category_id(category)
        self.cursor.execute(
            "INSERT INTO videos (title, link, channel, category_id) VALUES (?, ?, ?, ?)",
            (title, link, channel, cat_id),
        )
        video_id = self.cursor.lastrowid
        self.conn.commit()

        # Link subcategories
        if subcategories:
            for sub_name in subcategories:
                sub_id = self._get_subcategory_id_by_name(sub_name)
                if sub_id is not None:
                    self.cursor.execute(
                        "INSERT INTO video_subcategories (video_id, subcategory_id) VALUES (?, ?)",
                        (video_id, sub_id),
                    )
            self.conn.commit()

        return video_id

    def update_video(
        self,
        video_id: int,
        title: str,
        link: str,
        channel: str,
        category: str,
        subcategories: Optional[list[str]] = None,
    ) -> None:
        cat_id = self.get_category_id(category)
        if cat_id is None:
            cat_id = self.get_or_add_category_id(category)
        self.cursor.execute(
            """
            UPDATE videos
            SET title = ?, link = ?, channel = ?, category_id = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (title, link, channel, cat_id, video_id),
        )

        # Replace subcategories
        if subcategories is not None:
            self.cursor.execute(
                "DELETE FROM video_subcategories WHERE video_id = ?",
                (video_id,),
            )
            for sub_name in subcategories:
                sub_id = self._get_subcategory_id_by_name(sub_name)
                if sub_id is not None:
                    self.cursor.execute(
                        "INSERT INTO video_subcategories (video_id, subcategory_id) VALUES (?, ?)",
                        (video_id, sub_id),
                    )
        self.conn.commit()

    def delete_video(self, video_id: int) -> None:
        self.cursor.execute("DELETE FROM videos WHERE id = ?", (video_id,))
        self.conn.commit()

    # ------------------------------------------------------------------ #
    #  Categories                                                          #
    # ------------------------------------------------------------------ #

    def _show_categories(self) -> list[str]:
        self.cursor.execute("SELECT name FROM categories ORDER BY name")
        return [row[0] for row in self.cursor.fetchall()]

    def get_category_id(self, name: str) -> Optional[int]:
        self.cursor.execute("SELECT id FROM categories WHERE name = ?", (name,))
        row = self.cursor.fetchone()
        return row[0] if row else None

    def get_or_add_category_id(self, name: str) -> int:
        cat_id = self.get_category_id(name)
        if cat_id:
            return cat_id
        self.cursor.execute("INSERT INTO categories (name) VALUES (?)", (name,))
        self.conn.commit()
        return int(self.cursor.lastrowid)  # type: ignore[return-value]

    def delete_category(self, cat_id: int) -> bool:
        self.cursor.execute(
            "SELECT COUNT(*) FROM videos WHERE category_id = ?", (cat_id,)
        )
        count = self.cursor.fetchone()[0]
        if count > 0:
            return False  # has videos, can't delete
        self.cursor.execute("DELETE FROM categories WHERE id = ?", (cat_id,))
        self.conn.commit()
        return True

    def get_video_title_by_category(self, category_name: str) -> list[tuple]:
        self.cursor.execute(
            """
            SELECT v.title FROM videos v
            JOIN categories c ON v.category_id = c.id
            WHERE c.name = ?
            ORDER BY v.title
            """,
            (category_name,),
        )
        return self.cursor.fetchall()

    def get_video_title_by_subcategory(self, subcategory_name: str) -> list[tuple]:
        self.cursor.execute(
            """
            SELECT v.title FROM videos v
            JOIN video_subcategories vs ON v.id = vs.video_id
            JOIN subcategories s ON vs.subcategory_id = s.id
            WHERE s.name = ?
            ORDER BY v.title
            """,
            (subcategory_name,),
        )
        return self.cursor.fetchall()

    # ------------------------------------------------------------------ #
    #  Subcategories                                                       #
    # ------------------------------------------------------------------ #

    def get_subcategories_for_category(self, category_name: str) -> list[str]:
        self.cursor.execute(
            """
            SELECT s.name FROM subcategories s
            JOIN categories c ON s.category_id = c.id
            WHERE c.name = ?
            ORDER BY s.name
            """,
            (category_name,),
        )
        return [row[0] for row in self.cursor.fetchall()]

    def get_all_subcategories(self) -> list[str]:
        self.cursor.execute("SELECT name FROM subcategories ORDER BY name")
        return [row[0] for row in self.cursor.fetchall()]

    def insert_subcategory(self, category_id: int, name: str) -> Optional[int]:
        self.cursor.execute(
            "INSERT INTO subcategories (name, category_id) VALUES (?, ?)",
            (name, category_id),
        )
        self.conn.commit()
        return self.cursor.lastrowid

    def delete_subcategory(self, sub_id: int) -> bool:
        self.cursor.execute(
            "SELECT COUNT(*) FROM video_subcategories WHERE subcategory_id = ?",
            (sub_id,),
        )
        count = self.cursor.fetchone()[0]
        if count > 0:
            return False  # in use
        self.cursor.execute("DELETE FROM subcategories WHERE id = ?", (sub_id,))
        self.conn.commit()
        return True

    def _get_subcategory_id_by_name(self, name: str) -> Optional[int]:
        self.cursor.execute("SELECT id FROM subcategories WHERE name = ?", (name,))
        row = self.cursor.fetchone()
        return row[0] if row else None

    # ------------------------------------------------------------------ #
    #  Video–Subcategory links                                             #
    # ------------------------------------------------------------------ #

    def get_subcategories_for_video(self, video_id: int) -> list[str]:
        self.cursor.execute(
            """
            SELECT s.name FROM subcategories s
            JOIN video_subcategories vs ON s.id = vs.subcategory_id
            WHERE vs.video_id = ?
            ORDER BY s.name
            """,
            (video_id,),
        )
        return [row[0] for row in self.cursor.fetchall()]

    # ------------------------------------------------------------------ #
    #  Ratings — now stored inline in videos.rating                        #
    # ------------------------------------------------------------------ #

    def get_rating_id_for_video(self, video_id: int) -> Optional[int]:
        """Return the rating value (1-5) for a video, or None if unrated."""
        self.cursor.execute("SELECT rating FROM videos WHERE id = ?", (video_id,))
        row = self.cursor.fetchone()
        return row[0] if row and row[0] else None

    def insert_rating_for_video(self, video_id: int, rating_str: str) -> None:
        n = rating_str.count("*")
        self.cursor.execute(
            "UPDATE videos SET rating = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (n, video_id),
        )
        self.conn.commit()

    def update_rating_for_video(self, video_id: int, rating_str: str) -> None:
        if not rating_str:
            n = 0
        else:
            n = rating_str.count("*")
        self.cursor.execute(
            "UPDATE videos SET rating = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (n, video_id),
        )
        self.conn.commit()

    # ------------------------------------------------------------------ #
    #  Notes — now stored inline in videos.notes                           #
    # ------------------------------------------------------------------ #

    def get_info_id(self, video_id: int) -> Optional[str]:
        """Return the notes text for a video, or None if no notes."""
        self.cursor.execute("SELECT notes FROM videos WHERE id = ?", (video_id,))
        row = self.cursor.fetchone()
        return row[0] if row and row[0] else None

    def get_info_text(self, video_id: int) -> Optional[str]:
        self.cursor.execute("SELECT notes FROM videos WHERE id = ?", (video_id,))
        row = self.cursor.fetchone()
        return row[0] if row and row[0] else None

    def update_video_notes(self, video_id: int, text: Optional[str]) -> None:
        """Update the notes field inline on a video row."""
        self.cursor.execute(
            "UPDATE videos SET notes = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (text, video_id),
        )
        self.conn.commit()

    def delete_rating_for_video(self, video_id: int, rating_id: int) -> None:
        self.cursor.execute(
            "UPDATE videos SET rating = 0, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (video_id,),
        )
        self.conn.commit()

    # ------------------------------------------------------------------ #
    #  Channels                                                            #
    # ------------------------------------------------------------------ #

    def _show_channels(self) -> list[str]:
        self.cursor.execute("SELECT DISTINCT channel FROM videos ORDER BY channel")
        return [row[0] for row in self.cursor.fetchall()]

    # ------------------------------------------------------------------ #
    #  Cleanup                                                             #
    # ------------------------------------------------------------------ #

    def close(self) -> None:
        self.conn.close()
