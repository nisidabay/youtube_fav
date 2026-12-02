"""Tests for ManageDB CRUD operations.

Uses a temporary in-memory SQLite database to avoid touching the real DB.
"""

import sqlite3
import pytest

from chatty_crud import ManageDB


def _make_db() -> ManageDB:
    """Create a ManageDB instance backed by a temporary in-memory DB."""
    db = ManageDB.__new__(ManageDB)
    db.conn = sqlite3.connect(":memory:")
    db.conn.execute("PRAGMA foreign_keys = ON")
    db.cursor = db.conn.cursor()

    # Create the schema
    db.cursor.executescript("""
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL
        );
        CREATE TABLE IF NOT EXISTS subcategories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category_id INTEGER NOT NULL,
            FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS videos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            link TEXT NOT NULL,
            channel TEXT,
            category_id INTEGER,
            rating INTEGER DEFAULT 0,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP,
            FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE SET NULL
        );
        CREATE TABLE IF NOT EXISTS video_subcategories (
            video_id INTEGER NOT NULL,
            subcategory_id INTEGER NOT NULL,
            PRIMARY KEY (video_id, subcategory_id),
            FOREIGN KEY (video_id) REFERENCES videos(id) ON DELETE CASCADE,
            FOREIGN KEY (subcategory_id) REFERENCES subcategories(id) ON DELETE CASCADE
        );
    """)
    db.conn.commit()
    return db


class TestVideoCRUD:
    """Test insert, get, update, delete for videos."""

    def test_insert_and_get_video(self):
        db = _make_db()
        vid = db.insert_video("Test Video", "https://example.com/v1", "Channel A", "Tech")
        assert vid is not None

        videos = db.get_videos(vid)
        assert len(videos) == 1
        assert videos[0]["title"] == "Test Video"
        assert videos[0]["link"] == "https://example.com/v1"
        assert videos[0]["channel"] == "Channel A"
        assert videos[0]["rating"] == 0
        assert videos[0]["categories"] == ["Tech"]

    def test_get_all_videos(self):
        db = _make_db()
        db.insert_video("Video 1", "https://example.com/v1", "Ch A", "Tech")
        db.insert_video("Video 2", "https://example.com/v2", "Ch B", "Music")

        all_videos = db.get_videos()
        assert len(all_videos) == 2

    def test_update_video(self):
        db = _make_db()
        vid = db.insert_video("Old Title", "https://example.com/v1", "Ch A", "Tech")

        db.update_video(vid, "New Title", "https://example.com/v1", "Ch A", "Music")

        videos = db.get_videos(vid)
        assert videos[0]["title"] == "New Title"
        assert videos[0]["categories"] == ["Music"]

    def test_delete_video(self):
        db = _make_db()
        vid = db.insert_video("To Delete", "https://example.com/v1", "Ch A", "Tech")

        db.delete_video(vid)
        assert db.get_videos(vid) == []

    def test_get_nonexistent_video(self):
        db = _make_db()
        assert db.get_videos(99999) == []


class TestCategoryManagement:
    """Test category CRUD operations."""

    def test_get_or_add_category(self):
        db = _make_db()
        id1 = db.get_or_add_category_id("Tech")
        id2 = db.get_or_add_category_id("Tech")
        assert id1 == id2  # same category, same id

    def test_get_category_id(self):
        db = _make_db()
        db.get_or_add_category_id("Tech")
        assert db.get_category_id("Tech") is not None
        assert db.get_category_id("Nonexistent") is None

    def test_delete_category_with_videos(self):
        db = _make_db()
        cat_id = db.get_or_add_category_id("Tech")
        db.insert_video("Video", "https://example.com/v1", "Ch A", "Tech")

        assert db.delete_category(cat_id) is False  # has videos

    def test_delete_category_without_videos(self):
        db = _make_db()
        cat_id = db.get_or_add_category_id("Tech")
        assert db.delete_category(cat_id) is True

    def test_show_categories(self):
        db = _make_db()
        db.get_or_add_category_id("Tech")
        db.get_or_add_category_id("Music")
        cats = db._show_categories()
        assert "Tech" in cats
        assert "Music" in cats


class TestSubcategoryManagement:
    """Test subcategory CRUD operations."""

    def test_insert_subcategory(self):
        db = _make_db()
        cat_id = db.get_or_add_category_id("Tech")
        sub_id = db.insert_subcategory(cat_id, "Python")
        assert sub_id is not None

    def test_get_subcategories_for_category(self):
        db = _make_db()
        cat_id = db.get_or_add_category_id("Tech")
        db.insert_subcategory(cat_id, "Python")
        db.insert_subcategory(cat_id, "Rust")

        subs = db.get_subcategories_for_category("Tech")
        assert "Python" in subs
        assert "Rust" in subs

    def test_delete_subcategory_in_use(self):
        db = _make_db()
        cat_id = db.get_or_add_category_id("Tech")
        sub_id = db.insert_subcategory(cat_id, "Python")
        vid = db.insert_video("Video", "https://example.com/v1", "Ch A", "Tech", ["Python"])

        assert db.delete_subcategory(sub_id) is False  # in use

    def test_delete_subcategory_not_in_use(self):
        db = _make_db()
        cat_id = db.get_or_add_category_id("Tech")
        sub_id = db.insert_subcategory(cat_id, "Python")
        assert db.delete_subcategory(sub_id) is True


class TestRatings:
    """Test rating operations."""

    def test_insert_rating(self):
        db = _make_db()
        vid = db.insert_video("Video", "https://example.com/v1", "Ch A", "Tech")

        db.insert_rating_for_video(vid, "***")
        rating = db.get_rating_id_for_video(vid)
        assert rating == 3

    def test_update_rating(self):
        db = _make_db()
        vid = db.insert_video("Video", "https://example.com/v1", "Ch A", "Tech")
        db.insert_rating_for_video(vid, "*")

        db.update_rating_for_video(vid, "**")
        rating = db.get_rating_id_for_video(vid)
        assert rating == 2

    def test_unrated_video(self):
        db = _make_db()
        vid = db.insert_video("Video", "https://example.com/v1", "Ch A", "Tech")
        assert db.get_rating_id_for_video(vid) is None


class TestNotes:
    """Test notes operations."""

    def test_update_notes(self):
        db = _make_db()
        vid = db.insert_video("Video", "https://example.com/v1", "Ch A", "Tech")

        db.update_video_notes(vid, "Some notes")
        notes = db.get_info_text(vid)
        assert notes == "Some notes"

    def test_get_notes_nonexistent(self):
        db = _make_db()
        vid = db.insert_video("Video", "https://example.com/v1", "Ch A", "Tech")
        assert db.get_info_text(vid) is None


class TestFilters:
    """Test filter operations."""

    def test_filter_by_category(self):
        db = _make_db()
        db.insert_video("Video 1", "https://example.com/v1", "Ch A", "Tech")
        db.insert_video("Video 2", "https://example.com/v2", "Ch B", "Tech")
        db.insert_video("Video 3", "https://example.com/v3", "Ch C", "Music")

        results = db.filter_videos_by_category("Tech")
        assert len(results) == 2
        assert all(r["categories"] == ["Tech"] for r in results)

    def test_filter_by_channel(self):
        db = _make_db()
        db.insert_video("Video 1", "https://example.com/v1", "Ch A", "Tech")
        db.insert_video("Video 2", "https://example.com/v2", "Ch A", "Music")
        db.insert_video("Video 3", "https://example.com/v3", "Ch B", "Tech")

        results = db.filter_videos_by_channel("Ch A")
        assert len(results) == 2

    def test_filter_by_rating(self):
        db = _make_db()
        vid1 = db.insert_video("Video 1", "https://example.com/v1", "Ch A", "Tech")
        vid2 = db.insert_video("Video 2", "https://example.com/v2", "Ch B", "Music")
        db.insert_rating_for_video(vid1, "***")
        db.insert_rating_for_video(vid2, "*****")

        results = db.filter_videos_by_rating("***")
        assert len(results) == 1
        assert results[0]["video_id"] == vid1

    def test_filter_by_rating_star(self):
        """Filter by '*' shows all rated videos."""
        db = _make_db()
        vid1 = db.insert_video("Video 1", "https://example.com/v1", "Ch A", "Tech")
        vid2 = db.insert_video("Video 2", "https://example.com/v2", "Ch B", "Music")
        db.insert_rating_for_video(vid1, "*")
        db.insert_rating_for_video(vid2, "**")

        results = db.filter_videos_by_rating("*")
        assert len(results) == 2

    def test_filter_by_subcategory(self):
        db = _make_db()
        cat_id = db.get_or_add_category_id("Tech")
        sub_id = db.insert_subcategory(cat_id, "Python")
        vid = db.insert_video("Video", "https://example.com/v1", "Ch A", "Tech", ["Python"])

        results = db.filter_videos_by_subcategory("Python")
        assert len(results) == 1
        assert results[0]["video_id"] == vid

    def test_filter_by_nonexistent_category(self):
        db = _make_db()
        results = db.filter_videos_by_category("Nonexistent")
        assert results == []
