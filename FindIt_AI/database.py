"""SQLite database functions for FindIt AI."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

DB_PATH = Path(__file__).resolve().parent / "findit.db"


def get_connection() -> sqlite3.Connection:
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database() -> None:
    """Create the items table if it does not already exist."""
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                report_type TEXT NOT NULL CHECK(report_type IN ('Lost', 'Found')),
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                description TEXT NOT NULL,
                location TEXT NOT NULL,
                contact TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Open',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


def add_item(report_type: str, name: str, category: str, description: str,
             location: str, contact: str) -> int:
    """Save an item report and return its new database ID."""
    if report_type not in ("Lost", "Found"):
        raise ValueError("report_type must be 'Lost' or 'Found'.")

    values = [name, category, description, location, contact]
    if any(not str(value).strip() for value in values):
        raise ValueError("All fields are required.")

    with get_connection() as connection:
        cursor = connection.execute(
            """INSERT INTO items
               (report_type, name, category, description, location, contact)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (report_type, name.strip(), category.strip(), description.strip(),
             location.strip(), contact.strip()),
        )
        return int(cursor.lastrowid)


def get_items(report_type: str | None = None, status: str | None = None) -> list[dict[str, Any]]:
    """Return reports, optionally filtered by type and/or status."""
    query = "SELECT * FROM items WHERE 1=1"
    parameters: list[str] = []
    if report_type in ("Lost", "Found"):
        query += " AND report_type = ?"
        parameters.append(report_type)
    if status:
        query += " AND status = ?"
        parameters.append(status)
    query += " ORDER BY created_at DESC, id DESC"

    with get_connection() as connection:
        rows = connection.execute(query, parameters).fetchall()
    return [dict(row) for row in rows]


def update_status(item_id: int, status: str) -> None:
    """Update a report's status."""
    if status not in ("Open", "Resolved"):
        raise ValueError("status must be 'Open' or 'Resolved'.")
    with get_connection() as connection:
        connection.execute(
            "UPDATE items SET status = ? WHERE id = ?",
            (status, int(item_id)),
        )


def delete_item(item_id: int) -> None:
    """Delete a report by ID."""
    with get_connection() as connection:
        connection.execute("DELETE FROM items WHERE id = ?", (int(item_id),))
