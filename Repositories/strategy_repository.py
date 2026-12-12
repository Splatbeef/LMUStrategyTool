#import sqlite3
from models import Strategy

class StrategyRepository:

    def __init__(self, db_service):
        self.db = db_service

    def _row_to_strategy(self, row) -> Strategy:
        return Strategy(
            id=row["id"],
            name=row["name"],
            track_id = row["track_id"], 
            car_id = row["car_id"],
            race_minutes = row["race_minutes"],
            qual_minutes = row["qual_minutes"], 
            laptime_override = row["laptime_override"], 
            laps_override = row["laps_override"], 
            usage_multiplier = row["usage_multiplier"], 
            fuel_capacity_override = row["fuel_capacity_override"], 
            ve_capacity_override = row["ve_capacity_override"],
            tire_limit=row["tire_limit"]
        )

    def add(self, strat: Strategy) -> int:
        with self.db.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute(
                """
                INSERT INTO strategies (name, track_id, car_id, race_minutes, qual_minutes, laptime_override, laps_override, usage_multiplier, fuel_capacity_override, ve_capacity_override, tire_limit)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (strat.name, strat.track_id, strat.car_id, strat.race_minutes, strat.qual_minutes, strat.laptime_override, strat.laps_override, strat.usage_multiplier, strat.fuel_capacity_override, strat.ve_capacity_override, strat.tire_limit)
            )

            conn.commit()

            return cursor.lastrowid

    def get_all(self) -> list[Strategy]:
        with self.db.get_connection() as conn:
            cursor = conn.cursor()

            rows = cursor.execute(
                """
                SELECT id, name, track_id, car_id, race_minutes, qual_minutes, laptime_override, laps_override, usage_multiplier, fuel_capacity_override, ve_capacity_override, tire_limit
                FROM strategies
                ORDER BY name
                """
            ).fetchall()

        return [
            self._row_to_strategy(row)
            for row in rows
        ]

    def get_by_id(self, id: int) -> Strategy | None:
        with self.db.get_connection() as conn:
            cursor = conn.cursor()

            row = cursor.execute(
                """
                SELECT id, name, track_id, car_id, race_minutes, qual_minutes, laptime_override, laps_override, usage_multiplier, fuel_capacity_override, ve_capacity_override, tire_limit
                FROM strategies
                WHERE id = ?
                """,
                (id,)
            ).fetchone()

        if row is None:
            return None

        return self._row_to_strategy(row)

    def update(self, strat: Strategy) -> None:
        with self.db.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("""
                
                UPDATE strategies
                SET name = ?,
                    track_id = ?, 
                    car_id = ?,
                    race_minutes = ?, 
                    qual_minutes = ?,
                    laptime_override = ?, 
                    laps_override = ?, 
                    usage_multiplier = ?, 
                    fuel_capacity_override = ?, 
                    ve_capacity_override = ?,
                    tire_limit = ?
                WHERE id = ?
                """,
                (strat.name, 
                 strat.track_id, 
                 strat.car_id, 
                 strat.race_minutes,
                 strat.qual_minutes, 
                 strat.laptime_override, 
                 strat.laps_override, 
                 strat.usage_multiplier, 
                 strat.fuel_capacity_override, 
                 strat.ve_capacity_override,
                 strat.tire_limit, 
                 strat.id))
            conn.commit()

    def delete(self, strat_id: int) -> None:
        with self.db.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute(
                """
                DELETE FROM strategies
                WHERE id = ?
                """,
                (strat_id,)
            )

            conn.commit()

    def exists(self, name: str) -> bool:
        with self.db.get_connection() as conn:
            cursor = conn.cursor()

            row = cursor.execute(
                """
                SELECT 1
                FROM strategies
                WHERE LOWER(name) = LOWER(?)
                LIMIT 1
                """,
                (name,)
            ).fetchone()

        return row is not None

    def get_by_name(self, name: str) -> Strategy | None:
        with self.db.get_connection() as conn:
            cursor = conn.cursor()

            row = cursor.execute(
                """
                SELECT id, name, track_id, car_id, race_minutes, qual_minutes, laptime_override, laps_override, usage_multiplier, fuel_capacity_override, ve_capacity_override, tire_limit
                FROM strategies
                WHERE name = ?
                """,
                (name,)
            ).fetchone()

        if row is None:
            return None

        return self._row_to_strategy(row)

    def get_by_car(self, car_id: int) -> list[Strategy]:
        with self.db.get_connection() as conn:
            cursor = conn.cursor()

            rows = cursor.execute(
                """
                SELECT id, name, track_id, car_id, race_minutes, qual_minutes, laptime_override, laps_override, usage_multiplier, fuel_capacity_override, ve_capacity_override, tire_limit
                FROM strategies
                WHERE car_id = ?
                ORDER BY name
                """,
                (car_id,)
            ).fetchall()

        return [
            self._row_to_strategy(row)
            for row in rows
        ]

    def get_by_track(self, track_id: int) -> list[Strategy]:
        with self.db.get_connection() as conn:
            cursor = conn.cursor()

            rows = cursor.execute(
                """
                SELECT id, name, track_id, car_id, race_minutes, qual_minutes, laptime_override, laps_override, usage_multiplier, fuel_capacity_override, ve_capacity_override, tire_limit
                FROM strategies
                WHERE track_id = ?
                ORDER BY name
                """,
                (track_id,)
            ).fetchall()

        return [
            self._row_to_strategy(row)
            for row in rows
        ]

    def get_by_car_track(self, car_id: int, track_id: int) -> list[Strategy]:
        with self.db.get_connection() as conn:
            cursor = conn.cursor()

            rows = cursor.execute(
                """
                SELECT id, name, track_id, car_id, race_minutes, qual_minutes, laptime_override, laps_override, usage_multiplier, fuel_capacity_override, ve_capacity_override, tire_limit
                FROM strategies
                WHERE track_id = ?
                AND car_id = ?
                ORDER BY name
                """,
                (track_id,car_id)
            ).fetchall()

        return [
            self._row_to_strategy(row)
            for row in rows
        ]