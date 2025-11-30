import sqlite3
import os
import json
from datetime import datetime
from typing import Dict, List, Optional, Any
from .versioning import BaseVersionStore, TemplateVersion


class DatabaseVersionStore(BaseVersionStore):
    """Database-based version store adapter using SQLite."""

    def __init__(self, db_path: str = "jinja_template_versions.db"):
        """Initialize the database version store.

        Args:
            db_path: Path to the SQLite database file.
        """
        self.db_path = db_path
        self._init_database()

    def _init_database(self) -> None:
        """Initialize the database schema."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Create versions table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS template_versions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                template_name TEXT NOT NULL,
                version TEXT NOT NULL,
                source TEXT NOT NULL,
                created_at TEXT NOT NULL,
                author TEXT,
                message TEXT,
                previous_version TEXT,
                meta TEXT,
                UNIQUE(template_name, version)
            )
        """)

        conn.commit()
        conn.close()

    def create_version(
        self,
        template_name: str,
        source: str,
        author: Optional[str] = None,
        message: Optional[str] = None,
        previous_version: Optional[str] = None,
        meta: Optional[Dict[str, Any]] = None,
    ) -> str:
        """Create a new version of a template in the database."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Generate version number
        version = self._generate_version_number(template_name, previous_version)
        created_at = datetime.utcnow().isoformat()
        meta_json = json.dumps(meta or {})

        # Insert version into database
        cursor.execute("""
            INSERT INTO template_versions
            (template_name, version, source, created_at, author, message, previous_version, meta)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            template_name, version, source, created_at, author, message, 
            previous_version, meta_json
        ))

        conn.commit()
        conn.close()
        return version

    def get_version(
        self,
        template_name: str,
        version: str
    ) -> Optional[TemplateVersion]:
        """Get a specific version of a template from the database."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT template_name, version, source, created_at, author, message, previous_version, meta
            FROM template_versions
            WHERE template_name = ? AND version = ?
        """, (template_name, version))

        row = cursor.fetchone()
        conn.close()

        if row:
            return TemplateVersion(
                template_name=row[0],
                version=row[1],
                source=row[2],
                created_at=datetime.fromisoformat(row[3]),
                author=row[4],
                message=row[5],
                previous_version=row[6],
                meta=json.loads(row[7])
            )
        return None

    def get_versions(
        self,
        template_name: str,
        limit: int = 100,
        offset: int = 0
    ) -> List[TemplateVersion]:
        """Get version history for a template from the database."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT template_name, version, source, created_at, author, message, previous_version, meta
            FROM template_versions
            WHERE template_name = ?
            ORDER BY created_at DESC
            LIMIT ? OFFSET ?
        """, (template_name, limit, offset))

        rows = cursor.fetchall()
        conn.close()

        return [
            TemplateVersion(
                template_name=row[0],
                version=row[1],
                source=row[2],
                created_at=datetime.fromisoformat(row[3]),
                author=row[4],
                message=row[5],
                previous_version=row[6],
                meta=json.loads(row[7])
            )
            for row in rows
        ]

    def delete_version(
        self,
        template_name: str,
        version: str
    ) -> bool:
        """Delete a specific version of a template from the database."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            DELETE FROM template_versions
            WHERE template_name = ? AND version = ?
        """, (template_name, version))

        deleted = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return deleted

    def get_latest_version(
        self,
        template_name: str
    ) -> Optional[TemplateVersion]:
        """Get the latest version of a template from the database."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT template_name, version, source, created_at, author, message, previous_version, meta
            FROM template_versions
            WHERE template_name = ?
            ORDER BY created_at DESC
            LIMIT 1
        """, (template_name,))

        row = cursor.fetchone()
        conn.close()

        if row:
            return TemplateVersion(
                template_name=row[0],
                version=row[1],
                source=row[2],
                created_at=datetime.fromisoformat(row[3]),
                author=row[4],
                message=row[5],
                previous_version=row[6],
                meta=json.loads(row[7])
            )
        return None

    def _generate_version_number(
        self,
        template_name: str,
        previous_version: Optional[str] = None
    ) -> str:
        """Generate a new version number."""
        if previous_version:
            return self._increment_version(previous_version)

        # Get latest version
        latest = self.get_latest_version(template_name)
        if latest:
            return self._increment_version(latest.version)

        # First version
        return "1.0.0"