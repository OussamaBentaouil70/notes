NotePad Packaging Guide (Onedir + Icon)

Goal
- Produce a distribution that includes an executable and a local data folder so notes are stored alongside the app, independent of the source machine.

What you’ll get
- dist/NotePad/NotePad.exe
- dist/NotePad/data/ (created at runtime; will contain notes.db on first run)
- NotePad.exe will use data/notes.db when available; otherwise it creates it on first launch.
- The icon app.ico will be used for the Windows executable.

Prerequisites
- Python installed in your dev environment (for PyInstaller)
- PyInstaller installed: pip install pyinstaller
- app.ico exists in the project root (or adjust the path accordingly)

Packaging command (windows, onedir, with icon)
- pyinstaller --onedir --windowed --name NotePad --icon app.ico app.py
  - This creates a dist/NotePad/ folder containing the executable and a data/ subfolder.
  - Use app.ico to set the executable icon in Windows.

Notes
- If you want to ship with a pre-populated database, you can pre-create dist/NotePad/data/notes.db before sending, or write a small bootstrap script to copy a seed DB on first run.
- For a truly portable single-file exe (not recommended for this setup), persistent data may not be stored next to the exe; in that case, you’ll rely on APPDATA and you’ll need to adapt packaging accordingly.
