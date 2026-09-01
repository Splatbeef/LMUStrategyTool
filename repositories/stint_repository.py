from models import Stint

class StintRepository:
    def __init__(self, db_service):
        self.db = db_service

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
            Stint(
                id=row[0], 
                stint_number=row[1], 
                plan_id=row[2], 
                laps=row[3], 
                start_lap=row[4], 
                end_lap=row[5], 
                fuel_per_lap=row[6], 
                fuel_used=row[7], 
                ve_per_lap=row[8], 
                ve_used=row[9], 
                stint_time=row[10], 
                tire_change_id = row[11],
                tire_change = None, 
                fuel_ratio = row[12], 
                driver = row[13]
            )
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

        return Stint(
                id=row[0], 
                stint_number=row[1], 
                plan_id=row[2], 
                laps=row[3], 
                start_lap=row[4], 
                end_lap=row[5], 
                fuel_per_lap=row[6], 
                fuel_used=row[7], 
                ve_per_lap=row[8], 
                ve_used=row[9], 
                stint_time=row[10], 
                tire_change_id = row[11],
                tire_change = None, 
                fuel_ratio = row[12], 
                driver = row[13]
            )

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

        return [Stint(
                id=row[0], 
                stint_number=row[1], 
                plan_id=row[2], 
                laps=row[3], 
                start_lap=row[4], 
                end_lap=row[5], 
                fuel_per_lap=row[6], 
                fuel_used=row[7], 
                ve_per_lap=row[8], 
                ve_used=row[9], 
                stint_time=row[10], 
                tire_change_id = row[11],
                tire_change = None, 
                fuel_ratio = row[12], 
                driver = row[13]
            )
            for row in rows]