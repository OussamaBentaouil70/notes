# NotePad

A lightweight desktop note-taking application built with Python, PyQt5, and SQLite. It provides full CRUD, in-app search, and export capabilities. The project includes a Windows packaging workflow that builds a portable distribution (directory) containing an executable, a local data folder, and a launcher script. The executable uses its own data folder when run from the distribution, making it easy to run on another machine without relying on the source machine's data.

Key features
- Create, Read, Update, Delete notes
- Live search filtering by title or content
- Export a single note to text/markdown
- Windows packaging workflow with an icon (app.ico)
- Portable, directory-based distribution (NotePad.exe + data/)

Tech stack
- Python
- PyQt5 for UI
- SQLite for storage
- PyInstaller for packaging
- Icon: app.ico

How it works
- Notes are stored in a local SQLite database named notes.db.
- When packaged with onedir, the database is stored next to the executable in a data/ folder (dist/NotePad/data/notes.db).
- On first run, notes.db is created automatically.
- In single-file packaging (onefile), data persistence typically goes to the user profile (APPDATA on Windows). If you need true portability with a single .exe, we use the onedir approach by default.

Getting started (local development)
1) Create and activate a virtual environment
- Windows (PowerShell):
  - python -m venv venv
  - .\venv\Scripts\Activate.ps1
- Windows (cmd):
  - python -m venv venv
  - venv\Scripts\activate
- macOS/Linux:
  - python3 -m venv venv
  - source venv/bin/activate
2) Install dependencies
- pip install -r requirements.txt
3) Run the app
- python app.py

Packaging into a Windows executable (onedir, with icon)
- Ensure app.ico exists in the project root
- Build with the provided script or directly with PyInstaller:
  - Using the provided script:
    - build_notes.bat
  - Direct PyInstaller command (from project root):
    - pyinstaller --onedir --windowed --name NotePad --icon app.ico app.py
- The distribution folder will be dist/NotePad containing:
  - NotePad.exe
  - data/ (initially empty; notes.db will be created on first run)
  - start_notepad.bat (launcher)
  - README.txt (usage notes)
- To run on a target machine: copy dist/NotePad to the target machine and run NotePad.exe (or use start_notepad.bat).

Important notes
- If you run as a onefile executable, database persistence is generally in APPDATA. For portable data next to the exe, use the onedir layout as described above.
- This guide is Windows-focused. Cross-platform packaging requires corresponding changes per platform.

Project layout (selected)
- app.py: Core application (UI and DB logic)
- requirements.txt: Python dependencies (only PyQt5; sqlite3 is in the Python stdlib)
- README.md: this file
- build_notes.bat: packaging helper that builds an onedir distribution and teases out a launcher and readme
- PACKAGING_GUIDE.md: packaging notes for onedir with icon
- PORTABLE.md: portable-mode notes and configuration
- PACKAGING_GUIDE.md: packaging guide (duplicate mention)
- PORTABLE.md: portable-related notes (if applicable)
- app.ico: Windows icon for the executable

Data transfer between machines
- By default, each distribution contains its own data/notes.db. You can transfer by moving the entire dist/NotePad folder.
- You can also export/import notes using the app’s UI (export a single note as text/markdown). A future enhancement could add bulk export/import for more robust transfers.

License
- Replace with your preferred license; this project is provided as a starting point.
