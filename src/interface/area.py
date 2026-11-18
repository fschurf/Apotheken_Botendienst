from src.database import get_connection


def get_orte_by_plz(plz):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT ortsid, ortsname
                FROM ort
                WHERE plz = %s
                ORDER BY ortsname;
            """, (plz,))

            return cur.fetchall()

    