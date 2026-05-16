# Youtube Favorites DB

## Description

YouTube Favorites is a Python program built with Tkinter and Bootstrap themes
that allows users to save and manage their favorite YouTube videos through an
SQL database.

The program offers the following features:

- **Add Videos:** Add your favorite YouTube videos by providing details such as
the title, link, YouTube channel name, category, and additional information like
a description.

- **Modify Videos:** Modify the information of previously added videos, allowing
them to update details as needed.

- **Delete Videos:** Remove videos from your collection, providing flexibility
in managing your favorites.

- **Filter Videos:** Filter videos based on categories, channels, subcategories,
and ratings, making it easy to search and organize your collection.

- **Rate Videos:** Rate videos to express your preferences and help prioritize
the most liked content.

- **Manage Categories:** Add, rename, or delete categories and subcategories to
organize your video library hierarchically.

- **Subcategories:** Refine your organization by assigning subcategories to
videos. Subcategories belong to a parent category and can be managed via the
**Categories** dialog. In the **Add/Modify** video dialogs, select the parent
category first, then choose from the available subcategories (multi-select with
click-to-toggle). You can also **create new subcategories inline** — type a
name in the entry field below the listbox and click the **+** button to
immediately create it under the current category and select it.

- **Refresh View:** Refresh the view to ensure they have the most up-to-date
information and layout.

- **Preview Video:** Directly open and preview selected videos on YouTube,
allowing for easy access and enjoyment of content.

- **Mail Video:** Share videos by sending them via email, specifying the subject
and recipient's email address for easy sharing.

- **Theme Switching:** Switch between two themes, providing a customizable
interface.

## Table of Contents

- [Installation](#installation)
- [Usage](#usage)
- [Screenshots](#screenshots)
- [License](#license)

## Installation

1. Clone the project repo into your 'bin' folder
2. Create a symbolic link in the 'bin' folder:

    `ln -s youtube_fav/tk-videos.py`

3. Make the script executable:

    `chmod +x tk-videos.py`

4. Run tk-videos.py

## Usage

When running the program for the first name, a DB named 'videos.db' will be
created. If the repo gets updated and you decide to update your program, make
sure to temporarily back up your 'videos.db' file just in case. Once you have
the latest version installed, rename your DB file to 'videos.db' again.

## Screenshots

![Screenshot 1](screenshots/screenshot1.png)

![Screenshot 2](screenshots/screenshot2.png)

## License

This project is licensed under the [MIT
License](https://opensource.org/licenses/MIT). See the [LICENSE](LICENSE) file
for more details.

