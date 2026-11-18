
from src.database import get_connection


def create_apotheke(name, strasse, hausnummer, plz, ortsname):
    with get_connection() as conn:
        try:
            with conn.cursor() as cur:

                # Prüfen, ob bereits eine Apotheke existiert
                cur.execute("""
                    SELECT 1
                    FROM apotheke
                    WHERE apothekenid = 1;
                """)

                if cur.fetchone() is not None:
                    raise ValueError(
                        "Es ist bereits eine Apotheke eingetragen."
                    )

                # Adresse anlegen und Adresse-ID wiedergeben
                cur.execute("""
                    SELECT adresse_anlegen(%s, %s, %s, %s);
                """, (strasse, hausnummer, plz, ortsname))

                adresseid = cur.fetchone()[0]

                if not isinstance(adresseid, int):
                    raise ValueError("Die Adresse konnte nicht angelegt werden.")

                # Apotheke mit der neuen Adresse speichern
                cur.execute("""
                    INSERT INTO apotheke (
                        apothekenid, name, adresseid
                    )
                    VALUES (1, %s, %s);
                """, (name, adresseid))

            conn.commit()

        except Exception:
            conn.rollback()
            raise


def get_apotheke():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    ap.name,
                    a.strasse,
                    a.hausnummer,
                    o.plz,
                    o.ortsname
                FROM apotheke ap
                JOIN adresse a ON ap.adresseid = a.adresseid
                JOIN ort o ON a.ortsid = o.ortsid
                WHERE ap.apothekenid = 1;
            """)

            return cur.fetchone()



def delete_apotheke():
    with get_connection() as conn:
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    DELETE FROM apotheke
                    WHERE apothekenid = 1;
                """)

                geloescht = cur.rowcount

            conn.commit()
            return geloescht

        except Exception:
            conn.rollback()
            raise

