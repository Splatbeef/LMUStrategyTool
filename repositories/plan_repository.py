from models import RacePlan

class RacePlanRepository:
    def __init__(self, db_service):
        self.db = db_service

    def _row_to_raceplan(self, row) -> RacePlan:
        return RacePlan(
            id=row["id"],
            strategy_id=row["strategy_id"],
            name=row["name"],
            race_laps=row["race_laps"],
            pit_stops=row["pit_stops"],
            make_home_lap = row["make_home_lap"],
            stints = []
        )

    def add(self, plan: RacePlan) -> int:
        with self.db.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute(
                """
                INSERT INTO raceplans (strategy_id, name, race_laps, pit_stops, make_home_lap)
                VALUES (?, ?, ?, ?, ?)
                """,
                (plan.strategy_id, plan.name, plan.race_laps, plan.pit_stops, plan.make_home_lap)
            )

            conn.commit()

            return cursor.lastrowid
        
    def update(self, plan: RacePlan) -> None:
        with self.db.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("""
                
                UPDATE raceplans
                SET strategy_id = ?,
                    name = ?,
                    race_laps = ?,
                    pit_stops = ?,
                    make_home_lap = ?
                WHERE id = ?
                """,
                (plan.strategy_id, 
                 plan.name, 
                 plan.race_laps, 
                 plan.pit_stops, 
                 plan.make_home_lap, 
                 plan.id))
            conn.commit()

    def delete(self, plan_id: int) -> None:
        with self.db.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute(
                """
                DELETE FROM raceplans
                WHERE id = ?
                """,
                (plan_id,)
            )

            conn.commit()

    def exists(self, id: int) -> bool:
        with self.db.get_connection() as conn:
            cursor = conn.cursor()

            row = cursor.execute(
                """
                SELECT 1
                FROM raceplans
                WHERE id = ?
                LIMIT 1
                """,
                (id,)
            ).fetchone()

        return row is not None

    def get_all(self) -> list[RacePlan]:
        with self.db.get_connection() as conn:
            cursor = conn.cursor()

            rows = cursor.execute(
                """
                SELECT id, strategy_id, name, race_laps, pit_stops, make_home_lap
                FROM raceplans
                ORDER BY strategy_id, name
                """
            ).fetchall()

        return [
            self._row_to_raceplan(row)
            for row in rows
        ]

    def get_by_id(self, id: int) -> RacePlan | None:
        with self.db.get_connection() as conn:
            cursor = conn.cursor()

            row = cursor.execute(
                """
                SELECT id, strategy_id, name, race_laps, pit_stops, make_home_lap
                FROM raceplans
                WHERE id = ?
                """,
                (id,)
            ).fetchone()

        if row is None:
            return None

        return self._row_to_raceplan(row)

    def get_by_strategy(self, strategy_id: int) -> list[RacePlan] | None:
        with self.db.get_connection() as conn:
            cursor = conn.cursor()

            rows = cursor.execute(
                """
                SELECT id, strategy_id, name, race_laps, pit_stops, make_home_lap
                FROM raceplans
                WHERE strategy_id = ?
                ORDER BY name
                """,
                (strategy_id,)
            ).fetchall()

        if rows is None:
            return None

        return [
            self._row_to_raceplan(row)
            for row in rows
        ]