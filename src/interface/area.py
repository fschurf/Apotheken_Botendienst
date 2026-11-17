from src.database import get_connection


def get_orte_by_plz(plz):

    conn = get_connection()

    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT ortsid, ortsname
                FROM ort
                WHERE plz = %s
                ORDER BY ortsname;
            """, (plz,))

            return cur.fetchall()

    finally:
        conn.close()