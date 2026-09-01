from models import RacePlan

class RacePlanRepository:
    def __init__(self, db_service):
        self.db = db_service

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
            RacePlan(
                id=row[0],
                strategy_id=row[1],
                value_str=row[2],
                name=row[3],
                race_laps=row[4],
                pit_stops=row[5],
                make_home_lap = row[6],
                stints = []
            )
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

        return RacePlan(
                id=row[0],
                strategy_id=row[1],
                value_str=row[2],
                name=row[3],
                race_laps=row[4],
                pit_stops=row[5],
                make_home_lap = row[6],
                stints = []
            )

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

        return [RacePlan(
                id=row[0],
                strategy_id=row[1],
                value_str=row[2],
                name=row[3],
                race_laps=row[4],
                pit_stops=row[5],
                make_home_lap = row[6],
                stints = []
            )
            for row in rows]