from src.database import get_connection

def create_order(kundenid, auftragsdatum, kuehlware):
    conn = get_connection()

    try:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO lieferauftrag (
                    zugestellt,
                    auftragsdatum,
                    kuehlware,
                    kundenid,
                    tourid
                )
                VALUES (FALSE, %s, %s, %s, NULL)
                RETURNING auftragsid;
            """, (auftragsdatum, kuehlware, kundenid))

            auftragsid = cur.fetchone()[0]

        conn.commit()
        return auftragsid

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def get_all_orders():

    conn = get_connection()

    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    l.auftragsid,
                    k.vorname || ' ' || k.nachname AS kundenname,
                    l.auftragsdatum,
                    l.kuehlware,
                    l.zugestellt
                FROM lieferauftrag l
                JOIN kunde k 
                    ON l.kundenid = k.kundenid
                ORDER BY l.auftragsdatum DESC, l.auftragsid DESC;
            """)

            return cur.fetchall()

    finally:
        conn.close()


def delete_order(auftragsid):
    conn = get_connection()

    try:
        with conn.cursor() as cur:
            cur.execute("""
                DELETE FROM lieferauftrag
                WHERE auftragsid = %s;
            """, (auftragsid,))

            geloescht = cur.rowcount

        conn.commit()
        return geloescht

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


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