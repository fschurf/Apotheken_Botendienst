from src.database import get_connection


def create_address(strasse, hausnummer, plz, ortsname):

    with get_connection() as conn:
        try:
            with conn.cursor() as cur:

                cur.execute("""
                    SELECT adresse_anlegen(%s, %s, %s, %s);
                """, (strasse, hausnummer, plz, ortsname))

                adresseid = cur.fetchone()[0]

            conn.commit()
            return adresseid

        except Exception:
            conn.rollback()
            raise
