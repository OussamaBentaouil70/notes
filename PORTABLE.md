Portable distribution guidance for NotePad

Goal
- Run the Windows executable on another machine and have it create and use its own local database, independent of the source machine's notes.

How the app stores notes by default
- The SQLite database is stored in a platform-appropriate user-data directory by default:
  - Windows: %APPDATA%\.notes_app\notes.db (usually C:\Users\<User>\AppData\Roaming\.notes_app\notes.db)
- On first run, if the database does not exist, the app creates it automatically.

Portable mode option
- You can force the app to store its database next to the executable (portable mode), so it does not rely on the machine's user-data location.
- To enable portable mode at runtime:
  - Set an environment variable when launching the app: NOTES_PORTABLE=1 (Windows: set NOTES_PORTABLE=1 && dist\NotePad.exe)
  - Or place a file named .portable in the same directory as the executable
- In portable mode, the database path becomes <exe_dir>/data/notes.db. The app will create the data directory if it doesn't exist.
- Important: Portable mode requires a non-onefile distribution (pyinstaller --onedir) so that the data directory is writable and persists alongside the executable. In the single-file mode (pyinstaller --onefile), the program extracts to a temporary directory at runtime, and portable data won't persist across reboots. If you want true portable data across machines, package with onedir and distribute the entire folder containing the exe and the data folder.

Usage examples
- Default (no portable mode): Copy NotePad.exe to the target machine and run. A new notes.db will be created in the target machine's user data folder.
- Portable mode via env var:
  - On Windows PowerShell:
    - $env:NOTES_PORTABLE = '1'
    - & .\dist\NotePad.exe
  - On Windows CMD:
    - set NOTES_PORTABLE=1
    - dist\NotePad.exe
- Portable mode via .portable file:
  - In the same directory as the NotePad.exe, create an empty file named .portable
  - Run the executable; a data/notes.db will be created next to the exe

Notes
- If you plan to distribute for multiple platforms (Windows/macOS/Linux), you will need separate builds. Portable mode is a packaging concern and is most reliable with a dir-based distribution rather than a one-file binary.
- You can always export/import notes as JSON or other formats if you want to transfer data between machines without relying on the DB path.
