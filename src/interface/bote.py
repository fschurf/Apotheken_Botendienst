from src.database import get_connection

def create_bote(vorname, nachname):
    with get_connection() as conn:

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



def get_all_boten():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT botenid, vorname, nachname
                FROM bote
                ORDER BY nachname, vorname;
            """)
            return cur.fetchall()
    

def delete_bote(botenid):
    with get_connection() as conn:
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
