#import sqlite3
from models import Track

class TrackRepository:

    def __init__(self, db_service):
        self.db = db_service

    def _row_to_track(self, row):
        return Track(
            id=row["id"],
            name=row["name"],
            layout=row["layout"]
        )

    def add(self, track: Track) -> int:
        with self.db.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute(
                """
                INSERT INTO tracks (name, layout)
                VALUES (?, ?)
                """,
                (track.name,track.layout)
            )

            conn.commit()

            return cursor.lastrowid

    def get_all(self) -> list[Track]:
        with self.db.get_connection() as conn:
            cursor = conn.cursor()

            rows = cursor.execute(
                """
                SELECT id, name, layout
                FROM tracks
                ORDER BY name, layout
                """
            ).fetchall()

        return [
            self._row_to_track(row)
            for row in rows
        ]

    def get_all_layouts(self, name: str) -> list:
            with self.db.get_connection() as conn:
                cursor = conn.cursor()
    
                rows = cursor.execute(
                    """
                    SELECT layout
                    FROM tracks
                    WHERE name = ?
                    ORDER BY layout
                    """,
                    (name,)
                ).fetchall()
    
            return [row["layout"] for row in rows]

    def get_by_id(self, id: int) -> Track | None:
        with self.db.get_connection() as conn:
            cursor = conn.cursor()

            row = cursor.execute(
                """
                SELECT id, name, layout
                FROM tracks
                WHERE id = ?
                """,
                (id,)
            ).fetchone()

        if row is None:
            return None

        return self._row_to_track(row)

    def update(self, track: Track) -> None:
        with self.db.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("""
                
                UPDATE tracks
                SET name = ?,
                    layout = ?
                WHERE id = ?
                """,
                (
                    track.name,
                    track.layout,
                    track.id
                ))
            conn.commit()

    def delete(self, track_id: int) -> None:
        with self.db.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute(
                """
                DELETE FROM tracks
                WHERE id = ?
                """,
                (track_id,)
            )

            conn.commit()

    def exists(self, name: str, layout: str) -> bool:
        with self.db.get_connection() as conn:
            cursor = conn.cursor()

            row = cursor.execute(
                """
                SELECT 1
                FROM tracks
                WHERE LOWER(name) = LOWER(?) AND LOWER(layout) = LOWER(?)
                LIMIT 1
                """,
                (name,layout)
            ).fetchone()

        return row is not None

    def track_exists(self, name: str) -> bool:
        with self.db.get_connection() as conn:
            cursor = conn.cursor()

            row = cursor.execute(
                """
                SELECT 1
                FROM tracks
                WHERE LOWER(name) = LOWER(?)
                LIMIT 1
                """,
                (name,)
            ).fetchone()

        return row is not None

    def get_by_name(self, name: str) -> list[Track]:
        with self.db.get_connection() as conn:
            cursor = conn.cursor()

            rows = cursor.execute(
                """
                SELECT id, name, layout
                FROM tracks
                WHERE name = ?
                """,
                (name,)
            ).fetchall()

        return [
            self._row_to_track(row)
            for row in rows
        ]

    def get_by_name_layout(self, name: str, layout: str) -> Track:
        with self.db.get_connection() as conn:
            cursor = conn.cursor()

            row = cursor.execute(
                """
                SELECT id, name, layout
                FROM tracks
                WHERE LOWER(name) = LOWER(?) AND LOWER(layout) = LOWER(?)
                LIMIT 1
                """,
                (name,layout)
            ).fetchone()

        return self._row_to_track(row)