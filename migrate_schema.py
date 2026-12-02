#!/usr/bin/env python3
"""Schema migration: 9 tables → 5 tables.

Migrates:
  videos_table → videos (adds category_id, rating, notes columns)
  categories_table → categories (renamed)
  video_categories_table → (merged into videos.category_id)
  rating_table → (replaced by videos.rating)
  video_rating_table → (merged into videos.rating)
  info_table → (merged into videos.notes)
  video_info_table → (merged into videos.notes)
  subcategories_table → subcategories (renamed)
  video_subcategories_table → video_subcategories (renamed)
"""

import sqlite3
import sys
from pathlib import Path

DB_PATH = Path(__file__).parent / "videos.db"


def migrate():
    conn = sqlite3.connect(str(DB_PATH))
    conn.execute("PRAGMA foreign_keys = OFF")
    cur = conn.cursor()

    # 1. Create new tables
    cur.executescript("""
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE
        );

        CREATE TABLE IF NOT EXISTS subcategories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category_id INTEGER,
            FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS videos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            link TEXT NOT NULL UNIQUE,
            channel TEXT NOT NULL,
            category_id INTEGER,
            rating INTEGER CHECK(rating >= 0 AND rating <= 5),
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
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

    # 2. Migrate categories
    cur.execute("SELECT category_id, category_name FROM categories_table")
    old_cats = cur.fetchall()
    for old_id, name in old_cats:
        cur.execute("INSERT OR IGNORE INTO categories (name) VALUES (?)", (name,))
    cur.execute("SELECT id, name FROM categories")
    new_cats = {name: id for id, name in cur.fetchall()}
    cat_map = {}
    for old_id, name in old_cats:
        cat_map[old_id] = new_cats[name]

    # 3. Migrate subcategories
    cur.execute(
        "SELECT subcategory_id, subcategory_name, category_id FROM subcategories_table"
    )
    old_subs = cur.fetchall()
    for old_id, name, cat_id in old_subs:
        cat_id_new = cat_map.get(cat_id) if cat_id else None
        cur.execute(
            "INSERT OR IGNORE INTO subcategories (name, category_id) VALUES (?, ?)",
            (name, cat_id_new),
        )
    cur.execute("SELECT id, name FROM subcategories")
    sub_map = {name: id for id, name in cur.fetchall()}
    sub_map_old = {}
    for old_id, name, _ in old_subs:
        sub_map_old[old_id] = sub_map[name]

    # 4. Migrate videos with notes and rating
    cur.execute(
        "SELECT video_id, video_title, video_link, video_channel FROM videos_table"
    )
    old_videos = cur.fetchall()

    # Build info lookup: video_id → info_text
    cur.execute(
        "SELECT vit.video_id, info_t.info_text FROM video_info_table vit JOIN info_table info_t ON vit.info_id = info_t.info_id"
    )
    info_map = {vid: text for vid, text in cur.fetchall()}

    # Build rating lookup: video_id → rating_value
    cur.execute(
        "SELECT vrt.video_id, rt.rating_value FROM video_rating_table vrt JOIN rating_table rt ON vrt.rating_id = rt.rating_id"
    )
    rating_map = {vid: val for vid, val in cur.fetchall()}

    # Build category lookup: video_id → category_name (first category)
    cur.execute("""
        SELECT vc.video_id, ct.category_name
        FROM video_categories_table vc
        JOIN categories_table ct ON vc.category_id = ct.category_id
    """)
    cat_by_video = {}
    for vid, name in cur.fetchall():
        if vid not in cat_by_video:
            cat_by_video[vid] = name

    for old_vid, title, link, channel in old_videos:
        notes = info_map.get(old_vid)
        rating = rating_map.get(old_vid, 0)
        cat_name = cat_by_video.get(old_vid)
        cat_id_new = new_cats.get(cat_name) if cat_name else None

        cur.execute(
            "INSERT OR IGNORE INTO videos (title, link, channel, category_id, rating, notes) VALUES (?, ?, ?, ?, ?, ?)",
            (title, link, channel, cat_id_new, rating, notes),
        )

    # 5. Migrate video_subcategories
    cur.execute("SELECT video_id, subcategory_id FROM video_subcategories_table")
    old_video_subs = cur.fetchall()
    for vid_old, sub_old in old_video_subs:
        # Find new video_id by link
        cur.execute(
            "SELECT id FROM videos WHERE link = (SELECT video_link FROM videos_table WHERE video_id = ?)",
            (vid_old,),
        )
        row = cur.fetchone()
        if row:
            vid_new = row[0]
            sub_new = sub_map_old.get(sub_old)
            if sub_new:
                cur.execute(
                    "INSERT OR IGNORE INTO video_subcategories (video_id, subcategory_id) VALUES (?, ?)",
                    (vid_new, sub_new),
                )

    # 6. Drop old tables
    cur.executescript("""
        DROP TABLE IF EXISTS video_categories_table;
        DROP TABLE IF EXISTS video_rating_table;
        DROP TABLE IF EXISTS video_info_table;
        DROP TABLE IF EXISTS video_subcategories_table;
        DROP TABLE IF EXISTS rating_table;
        DROP TABLE IF EXISTS info_table;
        DROP TABLE IF EXISTS videos_table;
        DROP TABLE IF EXISTS categories_table;
        DROP TABLE IF EXISTS subcategories_table;
    """)

    conn.commit()
    conn.close()
    print(
        "Migration complete. New schema: videos, categories, subcategories, video_subcategories"
    )


if __name__ == "__main__":
    migrate()
