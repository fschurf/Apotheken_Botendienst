from src.database import get_connection

def create_bote(vorname, nachname):
    conn = get_connection()

    try:
        with conn.cursor() as cur:

            cur.execute("""
                INSERT INTO bote (
                    vorname,
                    nachname
                )
                VALUES (%s, %s)
                RETURNING botenid;
            """, (
                vorname,
                nachname
            ))

            botenid = cur.fetchone()[0]

        conn.commit()

        return botenid

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def get_all_boten():
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT botenid, vorname, nachname
                FROM bote
                ORDER BY nachname, vorname;
            """)
            return cur.fetchall()
    finally:
        conn.close()


def delete_bote(botenid):
    conn = get_connection()

    try:
        with conn.cursor() as cur:
            cur.execute("""
                DELETE FROM bote
                WHERE botenid = %s;
            """, (botenid,))

            geloescht = cur.rowcount

        conn.commit()
        return geloescht

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()
