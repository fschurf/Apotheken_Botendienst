from src.database import get_connection


def get_unassigned_orders():
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    l.auftragsid,
                    k.vorname || ' ' || k.nachname AS kundenname,
                    l.auftragsdatum,
                    l.kuehlware
                FROM lieferauftrag l
                JOIN kunde k
                    ON l.kundenid = k.kundenid
                WHERE l.tourid IS NULL
                ORDER BY l.auftragsdatum, l.auftragsid;
            """)
            return cur.fetchall()
    finally:
        conn.close()


def create_tour(lieferdatum, botenid, auftragsids):
    if not auftragsids:
        raise ValueError("Es muss mindestens ein Auftrag ausgewählt werden.")

    conn = get_connection()

    try:
        with conn.cursor() as cur:

            # Neue Tour erstellen
            cur.execute("""
                INSERT INTO tour (
                    lieferdatum,
                    beendet,
                    botenid
                )
                VALUES (%s, FALSE, %s)
                RETURNING tourid;
            """, (lieferdatum, botenid))

            tourid = cur.fetchone()[0]

            # Aufträge der neuen Tour zuordnen
            for auftragsid in auftragsids:
                cur.execute("""
                    UPDATE lieferauftrag
                    SET tourid = %s
                    WHERE auftragsid = %s
                      AND tourid IS NULL;
                """, (tourid, auftragsid))

                if cur.rowcount != 1:
                    raise ValueError(
                        f"Auftrag {auftragsid} existiert nicht "
                        "oder ist bereits einer Tour zugeordnet."
                    )

        conn.commit()
        return tourid

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def get_all_tours():
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    t.tourid,
                    t.lieferdatum,
                    b.vorname || ' ' || b.nachname AS botenname,
                    t.beendet,
                    COUNT(l.auftragsid) AS anzahl_auftraege
                FROM tour t
                JOIN bote b
                    ON t.botenid = b.botenid
                LEFT JOIN lieferauftrag l
                    ON t.tourid = l.tourid
                GROUP BY
                    t.tourid,
                    t.lieferdatum,
                    b.vorname,
                    b.nachname,
                    t.beendet
                ORDER BY t.lieferdatum DESC, t.tourid DESC;
            """)
            return cur.fetchall()
    finally:
        conn.close()


def get_tour_details(tourid):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    l.auftragsid,
                    k.vorname,
                    k.nachname,
                    a.strasse,
                    a.hausnummer,
                    o.plz,
                    o.ortsname,
                    l.kuehlware,
                    l.zugestellt,
                    a.koordinaten
                FROM lieferauftrag l
                JOIN kunde k
                    ON l.kundenid = k.kundenid
                JOIN adresse a
                    ON k.adresseid = a.adresseid
                JOIN ort o
                    ON a.ortsid = o.ortsid
                WHERE l.tourid = %s
                ORDER BY l.auftragsid;
            """, (tourid,))
            return cur.fetchall()
    finally:
        conn.close()
