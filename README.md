# youtube_fav

YouTube video library manager — desktop GUI for organizing, rating, and downloading your YouTube video collection.

## Features

- **CRUD operations** — add, edit, delete video entries with title, URL, channel, category, subcategories, and notes
- **Smart filtering** — filter by category, channel, rating (1–5 stars), or subcategory
- **Link validation** — non-blocking URL checking via aiohttp + AsyncWorker, broken links highlighted in red
- **Video download** — download videos via yt-dlp to `~/Downloads/youtube_videos/`
- **Star ratings** — rate videos 1–5 stars
- **Category management** — add/delete categories and subcategories, inline creation from dialogs
- **Theme switching** — theme chooser dialog with dark (vapor) and light (minty) presets
- **Dark mode toggle** — quick swap between dark and light themes from the sidebar
- **Database backup** — one-click SQLite backup and restore
- **Right-click context menu** — add, edit, delete, watch, download, validate, rate, filter, categories, refresh (selection-dependent items disabled when nothing selected)
- **Keyboard shortcuts** — Delete (delete selected), Ctrl+N (add link), Ctrl+F (filter)
- **Column sorting** — click any heading to toggle ascending/descending sort
- **Status bar** — shows video count and active filter (e.g. "5 of 20 videos — filtered by category: Python")
- **Clipboard** — Wayland-aware copy/cut/paste on all text fields via wl-copy/wl-paste
- **Collapsible sidebar** — accordion sections for Videos, Appearance, and Database; state persisted to `ui_state.yaml` across sessions
- **Open in browser** — watch selected video in your default browser

## Requirements

### System
- Linux with Wayland compositor
- `wl-copy` and `wl-paste` (from `wl-clipboard` package)
- `yt-dlp` (for video downloads)

### Python
- Python 3.11+
- Virtual environment recommended

### Dependencies

```
Pillow
aiohttp>=3.9
ttkbootstrap==1.10.1
yt-dlp
pyyaml
```

## Installation

```bash
git clone <repo-url> ~/git_projects/youtube_fav
cd ~/git_projects/youtube_fav
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

```bash
# Launch via the wrapper script
~/bin/weblinks.sh

# Or directly
cd ~/git_projects/youtube_fav
source .venv/bin/activate
python weblinks.py
```

The database (`videos.db`) is auto-created on first run. Categories are pre-populated.

### Sidebar Sections

| Section | Actions |
|---|---|
| **CRUD** | Add video, Edit video, Delete video |
| **Media** | Watch video, Browse YouTube, Download video, Validate videos |
| **Metadata** | Rate video, Filter videos, Categories |
| **Data** | Refresh |
| **Appearance** | Themes..., Dark mode |
| **Database** | Backup DB, Restore DB |

A standalone **Exit** button sits at the bottom of the sidebar, outside collapsible sections. Clicking it or the window close button saves sidebar state and quits the application.

### Treeview

- **Double-click** a row to edit it
- **Right-click** for context menu (selection-dependent items disabled when nothing selected)
- Links with notes shown in **green**, broken links in **red**
- **Double-click** a row to edit it
- **Click column heading** to sort by that column (toggles ascending → descending)
- Column headings: `#`, `Title`, `Link`, `Channel`, `Rating`

### Keyboard Shortcuts

| Shortcut | Action |
|---|---|
| Delete | Delete selected video(s) |
| Ctrl+N | Add new link |
| Ctrl+F | Filter links |

## Architecture

```
weblinks.py             → Entry point
make_gui.py             → Main window, async polling, theme/backup
├── link_operations.py    → Action dispatcher (all button clicks)
├── chatty_crud.py        → SQLite CRUD layer (4 tables)
├── async_worker.py       → asyncio event loop on daemon thread
├── create_widgets.py     → Widget factory + Treeview
└── collap_frame.py       → Accordion sidebar

Dialogs:
├── add_videos.py          → Add new video
├── modify_videos.py       → Edit existing video
├── modify_categories.py   → Manage categories & subcategories
├── filter_videos.py       → Filter collection
├── rate_videos.py         → Star rating
├── download_link.py       → yt-dlp download (async)
├── url_validator.py       → aiohttp link checker (async, one GET per URL)
├── player.py              → Open in browser
├── choose_themes.py       → Theme picker
├── progressbar_dialog.py  → Progress bar (indeterminate + determinate)
└── video_info_dialog.py   → Additional video notes/info (shared by add/edit)

Infrastructure:
├── manage_clipboard.py   → Wayland clipboard (wl-copy/wl-paste)
├── backup_utils.py       → DB backup/restore
├── default_themes.yaml   → Theme config (dark: "vapor", light: "minty")
├── ui_state.yaml         → Sidebar section expanded/collapsed state
└── .gitignore
```

### Async Worker

Long-running I/O (downloads, URL validation) runs on a daemon thread with its own asyncio event loop. Results are streamed back to the main thread via a thread-safe `queue.Queue`, polled at 100ms intervals. The GUI never blocks.

### Database

SQLite3 with 4 tables: `videos` (id, title, link, channel, category_id, rating 0-5, notes), `categories` (id, name), `subcategories` (id, name, category_id), `video_subcategories` (video_id, subcategory_id). Foreign keys enforced; `video_subcategories` cascades on delete.

## Testing

```bash
pytest tests/ -v
```

47 tests covering async worker lifecycle, URL validation, and CRUD operations.

## Configuration

- **yt-dlp config**: `~/.config/yt-dlp/config` (stow-managed from `~/dotfiles`)
- **Download path**: `~/Downloads/youtube_videos/`
- **Theme**: `default_themes.yaml` (dark: "vapor", light: "minty")
- **UI state**: `ui_state.yaml` (sidebar section expanded/collapsed state; auto-saved on exit, restored on launch)

## License

MIT
