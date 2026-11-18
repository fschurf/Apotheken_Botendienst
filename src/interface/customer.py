from src.database import get_connection

def create_customer(vorname, nachname, telefonnummer, strasse, hausnummer, plz, ortsname):
    with get_connection() as conn:
        try:
            with conn.cursor() as cur:

                #print("Straße:", repr(strasse))
                #print("Hausnummer:", repr(hausnummer))
                #print("PLZ:", repr(plz))
                #print("Ortsname:", repr(ortsname))

                # 1. Adresse über die SQL-Funktion anlegen
                cur.execute("""
                    SELECT adresse_anlegen(%s, %s, %s, %s);
                """, (strasse, hausnummer, plz, ortsname))

                adresseid = cur.fetchone()[0]

                if not isinstance(adresseid, int): 
                    raise ValueError(f"Ungültige Adresse-ID zurückgegeben: {adresseid!r}")
                #print("Adresse-ID:", repr(adresseid))
                #print("Typ:", type(adresseid))

                # 2. Kunden mit der neuen adresseid anlegen
                cur.execute("""
                    INSERT INTO kunde (
                        vorname,
                        nachname,
                        telefonnummer,
                        adresseid
                    )
                    VALUES (%s, %s, %s, %s)
                    RETURNING kundenid;
                """, (
                    vorname,
                    nachname,
                    telefonnummer,
                    adresseid
                ))

                kundenid = cur.fetchone()[0]

            # Beide Änderungen gemeinsam bestätigen
            conn.commit()

            return kundenid

        except Exception:
            conn.rollback()
            raise


def get_all_customers():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    k.kundenid,
                    k.vorname,
                    k.nachname,
                    k.telefonnummer,
                    a.strasse,
                    a.hausnummer,
                    o.plz,
                    o.ortsname
                FROM kunde k
                JOIN adresse a ON k.adresseid = a.adresseid
                JOIN ort o ON a.ortsid = o.ortsid
                ORDER BY k.nachname, k.vorname;
            """)

            return cur.fetchall()


def delete_kunde(kundenid):
    with get_connection() as conn:
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    DELETE FROM kunde
                    WHERE kundenid = %s;
                """, (kundenid,))

                geloescht = cur.rowcount

            conn.commit()
            return geloescht

        except Exception:
            conn.rollback()
            raise


def hat_kunde_auftraege(kundenid):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT EXISTS (
                    SELECT 1
                    FROM lieferauftrag
                    WHERE kundenid = %s
                );
            """, (kundenid,))

            return cur.fetchone()[0]