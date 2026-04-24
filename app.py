#!/usr/bin/env python3
"""NotePad: lightweight desktop note-taking app (PyQt5 + SQLite).

Features:
- Create, Read, Update, Delete notes (CRUD)
- Simple UI: left list of notes, right editor with title and content
- Database stored in a platform-appropriate user data directory
- Database schema stored in a local SQLite file (notes.db)
"""
from __future__ import annotations

import os
import sqlite3
from datetime import datetime
from pathlib import Path
import sys

from PyQt5.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QPlainTextEdit,
    QSplitter,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)
from PyQt5.QtCore import Qt


def get_db_path() -> Path:
    # Default behavior: place DB next to the executable if possible.
    # If run as a PyInstaller one-file exe, fall back to APPDATA for persistence,
    # since next-to-executable storage would be in a temporary extraction dir.
    exe_dir = Path(sys.executable).resolve().parent
    onefile = getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS')
    if onefile:
        appdata = os.getenv("APPDATA")
        base = Path(appdata) if appdata else Path.home()
        app_dir = base / ".notes_app"
        app_dir.mkdir(parents=True, exist_ok=True)
        return app_dir / "notes.db"
    # Not onefile: store data next to the executable (in a data/ folder)
    data_dir = exe_dir / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir / "notes.db"


def get_conn() -> sqlite3.Connection:
    db_path = str(get_db_path())
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_conn() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                content TEXT,
                created_at TEXT,
                updated_at TEXT
            )
            """
        )
        conn.commit()


def current_ts() -> str:
    return datetime.utcnow().isoformat(timespec="seconds")


def create_note(title: str, content: str) -> int:
    ts = current_ts()
    with get_conn() as conn:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO notes (title, content, created_at, updated_at) VALUES (?, ?, ?, ?)",
            (title, content, ts, ts),
        )
        conn.commit()
        return cur.lastrowid


def get_notes() -> list:
    with get_conn() as conn:
        cur = conn.cursor()
        cur.execute("SELECT id, title, updated_at, content FROM notes ORDER BY updated_at DESC")
        return cur.fetchall()


def get_note_by_id(note_id: int) -> sqlite3.Row | None:
    with get_conn() as conn:
        cur = conn.cursor()
        cur.execute("SELECT * FROM notes WHERE id = ?", (note_id,))
        row = cur.fetchone()
        return row


def update_note(note_id: int, title: str, content: str) -> None:
    ts = current_ts()
    with get_conn() as conn:
        conn.execute(
            "UPDATE notes SET title = ?, content = ?, updated_at = ? WHERE id = ?",
            (title, content, ts, note_id),
        )
        conn.commit()


def delete_note(note_id: int) -> None:
    with get_conn() as conn:
        conn.execute("DELETE FROM notes WHERE id = ?", (note_id,))
        conn.commit()


class NotePad(QWidget):
    def __init__(self):
        super().__init__()
        init_db()
        self.current_id = None
        self.all_notes = []
        self._build_ui()
        self._apply_styles()
        self._load_notes()

    def _build_ui(self) -> None:
        self.setWindowTitle("NotePad - Lightweight Desktop Notes")
        self.resize(800, 600)

        main_layout = QHBoxLayout(self)
        splitter = QSplitter(Qt.Horizontal)
        main_layout.addWidget(splitter)

        # Left pane: list of notes
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(6, 6, 6, 6)
        left_label = QLabel("Notes")
        self.list_widget = QListWidget()
        self.list_widget.itemClicked.connect(self._on_select_note)
        left_layout.addWidget(left_label)
        # Search bar above the list
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("Search notes...")
        self.search_edit.textChanged.connect(self._refresh_note_list)
        left_layout.addWidget(self.search_edit)
        left_layout.addWidget(self.list_widget)
        splitter.addWidget(left_widget)

        # Right pane: editor
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(6, 6, 6, 6)

        self.title_edit = QLineEdit()
        self.title_edit.setPlaceholderText("Note title")
        self.content_edit = QPlainTextEdit()
        self.content_edit.setPlaceholderText("Write your note here...")
        right_layout.addWidget(self.title_edit)
        right_layout.addWidget(self.content_edit)

        # action buttons
        btn_layout = QHBoxLayout()
        self.new_btn = QPushButton("New")
        self.new_btn.clicked.connect(self._new_note)
        self.save_btn = QPushButton("Save")
        self.save_btn.clicked.connect(self._save_note)
        self.delete_btn = QPushButton("Delete")
        self.delete_btn.clicked.connect(self._delete_note)
        self.export_btn = QPushButton("Export")
        self.export_btn.clicked.connect(self._export_note)
        btn_layout.addWidget(self.new_btn)
        btn_layout.addWidget(self.save_btn)
        btn_layout.addWidget(self.delete_btn)
        btn_layout.addWidget(self.export_btn)
        right_layout.addLayout(btn_layout)

        splitter.addWidget(right_widget)
        splitter.setStretchFactor(1, 1)

    def _load_notes(self) -> None:
        # Load all notes and keep them for in-memory filtering
        self.all_notes = get_notes()
        self._refresh_note_list()

    def _on_select_note(self, item: QListWidgetItem) -> None:
        note_id = item.data(Qt.UserRole)
        row = get_note_by_id(note_id)
        if row:
            self.current_id = int(row["id"])
            self.title_edit.setText(row["title"] or "")
            self.content_edit.setPlainText(row["content"] or "")

    def _new_note(self) -> None:
        self.current_id = None
        self.title_edit.clear()
        self.content_edit.clear()
        self.title_edit.setFocus()

    def _save_note(self) -> None:
        title = self.title_edit.text().strip()
        content = self.content_edit.toPlainText()
        if not title:
            QMessageBox.warning(self, "Validation", "Title cannot be empty.")
            return
        if self.current_id is None:
            new_id = create_note(title, content)
            self.current_id = new_id
        else:
            update_note(self.current_id, title, content)
        # Clear fields after save to allow quick entry of new notes
        self._load_notes()
        self._new_note()
        # Ensure notes list is refreshed after clearing fields
        self._load_notes()
        # No current note selected after save; user can start a new note

    def _delete_note(self) -> None:
        if self.current_id is None:
            return
        reply = QMessageBox.question(
            self,
            "Delete Note",
            "Are you sure you want to delete this note?",
            QMessageBox.Yes | QMessageBox.No,
        )
        if reply == QMessageBox.Yes:
            delete_note(self.current_id)
            self._new_note()
            self._load_notes()

    def _clear_fields(self) -> None:
        self.current_id = None
        self.title_edit.clear()
        self.content_edit.clear()
        self.title_edit.setFocus()

    def _sanitize_filename(self, name: str) -> str:
        # Basic filesystem-safe filename
        keep = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-"
        return "".join(ch if ch in keep else "_" for ch in name).strip("_")

    def _export_note(self) -> None:
        if self.current_id is None:
            QMessageBox.information(self, "Export", "No note selected to export.")
            return
        row = get_note_by_id(self.current_id)
        if not row:
            QMessageBox.warning(self, "Export", "Selected note could not be found.")
            return
        default_name = self._sanitize_filename((row["title"] or "note").strip())
        if not default_name:
            default_name = "note"
        from PyQt5.QtWidgets import QFileDialog

        fname, _ = QFileDialog.getSaveFileName(
            self,
            "Export Note",
            f"{default_name}.txt",
            "Text Files (*.txt);;Markdown (*.md);;All Files (*)",
        )
        if not fname:
            return
        try:
            content = (row["content"] or "").rstrip()
            title = (row["title"] or "Note").strip()
            with open(fname, "w", encoding="utf-8") as f:
                f.write(f"# {title}\n\n{content}\n")
            QMessageBox.information(self, "Export", f"Note exported to: {fname}")
        except Exception as e:
            QMessageBox.critical(self, "Export Failed", f"Could not export note: {e}")

    def _refresh_note_list(self) -> None:
        # Apply search over titles and content
        query = (self.search_edit.text() or "").lower()
        self.list_widget.clear()
        if not hasattr(self, 'all_notes') or self.all_notes is None:
            return
        for n in self.all_notes:
            title = (n["title"] or "").lower()
            content = (n["content"] or "").lower()
            if query in title or query in content:
                item = QListWidgetItem(n["title"] or "Untitled")
                item.setData(Qt.UserRole, int(n["id"]))
                self.list_widget.addItem(item)

    def _apply_styles(self) -> None:
        # Modern, lightweight stylesheet for a cleaner UI
        style = '''
        * { font-family: Segoe UI, Roboto, Arial, sans-serif; }
        QWidget { background: #f5f7fa; color: #1e1e2d; }
        QLineEdit, QPlainTextEdit {
            background: #ffffff; border: 1px solid #d0d4da; border-radius: 8px; padding: 8px; font-size: 14px;
        }
        QListWidget {
            background: #ffffff; border: 1px solid #d0d4da; border-radius: 8px;
        }
        QListWidget::item {
            padding: 6px 8px; border-radius: 6px;
        }
        QListWidget::item:selected {
            background: #e8f0ff; color: #0b355a;
        }
        QPushButton {
            border: none; border-radius: 8px; padding: 8px 12px; background: #4a90e2; color: white; font-weight: 600;
        }
        QPushButton:hover { background: #3b7bd5; }
        QPushButton:pressed { background: #2f66b3; }
        QSplitter::handle { background: #d8dde3; width: 5px; }
        '''
        self.setStyleSheet(style)


def main():
    app = QApplication(sys.argv)
    window = NotePad()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
