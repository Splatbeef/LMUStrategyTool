from models import Stint

class StintRepository:
    def __init__(self, db_service):
        self.db = db_service

    def _row_to_stint(self, row) -> Stint:
        return Stint(
            id=row["id"], 
            stint_number=row["stint_number"], 
            plan_id=row["plan_id"], 
            laps=row["laps"], 
            start_lap=row["start_lap"], 
            end_lap=row["end_lap"], 
            fuel_per_lap=row["fuel_per_lap"], 
            fuel_used=row["fuel_used"], 
            ve_per_lap=row["ve_per_lap"], 
            ve_used=row["ve_used"], 
            stint_time=row["stint_time"], 
            tire_change_id = row["tire_change_id"],
            tire_change = None, 
            fuel_ratio = row["fuel_ratio"], 
            driver = row["driver"]
        )

    def add(self, stint: Stint) -> int:
        with self.db.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute(
                """
                INSERT INTO stints (stint_number, plan_id, laps, start_lap, end_lap, fuel_per_lap, fuel_used, ve_per_lap, ve_used, stint_time, tire_change_id, fuel_ratio, driver)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (stint.stint_number, 
                 stint.plan_id, 
                 stint.laps, 
                 stint.start_lap, 
                 stint.end_lap, 
                 stint.fuel_per_lap, 
                 stint.fuel_used, 
                 stint.ve_per_lap, 
                 stint.ve_used, 
                 stint.stint_time, 
                 stint.tire_change.id, 
                 stint.fuel_ratio, 
                 stint.driver)
            )

            conn.commit()

            return cursor.lastrowid
        
    def update(self, stint: Stint) -> None:
        with self.db.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("""
                
                UPDATE stints
                SET stint_number = ?,
                    plan_id = ?, 
                    laps = ?, 
                    start_lap = ?, 
                    end_lap = ?, 
                    fuel_per_lap = ?, 
                    fuel_used = ?, 
                    ve_per_lap = ?, 
                    ve_used = ?, 
                    stint_time = ?, 
                    tire_change_id = ?, 
                    fuel_ratio = ?, 
                    driver = ?
                WHERE id = ?
                """,
                (stint.stint_number, 
                stint.plan_id, 
                stint.laps, 
                stint.start_lap, 
                stint.end_lap, 
                stint.fuel_per_lap, 
                stint.fuel_used, 
                stint.ve_per_lap, 
                stint.ve_used, 
                stint.stint_time, 
                stint.tire_change.id, 
                stint.fuel_ratio, 
                stint.driver,
                stint.id))
            conn.commit()

    def delete(self, stint_id: int) -> None:
        with self.db.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute(
                """
                DELETE FROM stints
                WHERE id = ?
                """,
                (stint_id,)
            )

            conn.commit()

    def exists(self, id: int) -> bool:
        with self.db.get_connection() as conn:
            cursor = conn.cursor()

            row = cursor.execute(
                """
                SELECT 1
                FROM stints
                WHERE id = ?
                LIMIT 1
                """,
                (id,)
            ).fetchone()

        return row is not None

    def get_all(self) -> list[Stint]:
        with self.db.get_connection() as conn:
            cursor = conn.cursor()

            rows = cursor.execute(
                """
                SELECT id, stint_number, plan_id, laps, start_lap, end_lap, fuel_per_lap, fuel_used, ve_per_lap, ve_used, stint_time, tire_change_id, fuel_ratio, driver
                FROM stints
                ORDER BY plan_id, stint_number
                """
            ).fetchall()

        return [
            self._row_to_stint(row)
            for row in rows
        ]

    def get_by_id(self, id: int) -> Stint | None:
        with self.db.get_connection() as conn:
            cursor = conn.cursor()

            row = cursor.execute(
                """
                SELECT id, stint_number, plan_id, laps, start_lap, end_lap, fuel_per_lap, fuel_used, ve_per_lap, ve_used, stint_time, tire_change_id, fuel_ratio, driver
                FROM stints
                WHERE id = ?
                """,
                (id,)
            ).fetchone()

        if row is None:
            return None

        return self._row_to_stint(row)

    def get_by_plan(self, plan_id: int) -> list[Stint] | None:
        with self.db.get_connection() as conn:
            cursor = conn.cursor()

            rows = cursor.execute(
                """
                SELECT id, stint_number, plan_id, laps, start_lap, end_lap, fuel_per_lap, fuel_used, ve_per_lap, ve_used, stint_time, tire_change_id, fuel_ratio, driver
                FROM stints
                WHERE plan_id = ?
                ORDER BY stint_number
                """,
                (plan_id,)
            ).fetchall()

        if rows is None:
            return None

        return [
            self._row_to_stint(row)
            for row in rows
        ]