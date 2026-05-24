# youtube_fav

YouTube video library manager — desktop GUI for organizing, rating, and downloading your YouTube video collection.

## Features

- **CRUD operations** — add, edit, delete video entries with title, URL, channel, category, subcategories, and notes
- **Smart filtering** — filter by category, channel, rating (1–5 stars), or subcategory
- **Link validation** — concurrent URL checking via aiohttp, broken links highlighted in red
- **Video download** — download videos via yt-dlp to `~/Downloads/youtube_videos/`
- **Star ratings** — rate videos 1–5 stars
- **Category management** — add/delete categories and subcategories, inline creation from dialogs
- **Theme switching** — dark (vapor) and light (minty) ttkbootstrap themes
- **Database backup** — one-click SQLite backup and restore
- **Right-click context menu** — add, edit, delete, watch, download, validate, filter, refresh
- **Clipboard** — Wayland-aware copy/cut/paste on all text fields via wl-copy/wl-paste
- **Collapsible sidebar** — accordion-style sidebar with CRUD, Utilities, Backup, and Quit sections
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

The database (`videos.db`) is auto-created on first run. 20 default categories are pre-populated.

### Sidebar Sections

| Section | Actions |
|---|---|
| **CRUD** | Add video, Edit video, Delete video, Refresh |
| **Utilities** | Validate links (check all URLs), Download video, Watch video, Filter by…, Rate video |
| **Backup** | Backup database, Restore database |
| **Quit** | Exit application |

### Treeview

- **Double-click** a row to edit it
- **Right-click** for context menu (12 actions)
- Links with notes shown in **green**, broken links in **red**
- **Ctrl+click** or **Shift+click** for multi-select (delete multiple videos at once)

## Architecture

```
weblinks.py           → Entry point
make_gui.py           → Main window, async polling, theme/backup
├── link_operations.py  → Action dispatcher (all button clicks)
├── chatty_crud.py      → SQLite CRUD layer (8 tables)
├── async_worker.py     → asyncio event loop on daemon thread
├── create_widgets.py   → Widget factory + Treeview
└── collap_frame.py     → Accordion sidebar

Dialogs:
├── add_videos.py         → Add new video
├── modify_videos.py      → Edit existing video
├── modify_categories.py  → Manage categories & subcategories
├── filter_videos.py      → Filter collection
├── rate_videos.py        → Star rating
├── download_link.py      → yt-dlp download (async)
├── url_validator.py      → aiohttp link checker (async)
├── player.py             → Open in browser
├── choose_themes.py      → Theme picker
└── progressbar_dialog.py → Progress bar

Infrastructure:
├── manage_clipboard.py   → Wayland clipboard (wl-copy/wl-paste)
├── backup_utils.py       → DB backup/restore
├── default_themes.yaml   → Theme config
└── .gitignore
```

### Async Worker

Long-running I/O (downloads, URL validation) runs on a daemon thread with its own asyncio event loop. Results are streamed back to the main thread via a thread-safe queue, polled at 100ms intervals. The GUI never blocks.

### Database

SQLite3 with 8 tables: videos, categories, video-categories (M:1), info, video-info (1:1), ratings, video-ratings (M:1), subcategories, video-subcategories (M:N). Full cascading deletes on video removal.

## Testing

```bash
pytest tests/ -v
```

22 tests covering async worker lifecycle and URL validation.

## Configuration

- **yt-dlp config**: `~/.config/yt-dlp/config` (stow-managed from `~/dotfiles`)
- **Download path**: `~/Downloads/youtube_videos/`
- **Theme**: `default_themes.yaml` (dark: "vapor", light: "minty")

## License

MIT
