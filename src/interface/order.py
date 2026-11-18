from src.database import get_connection

def create_order(kundenid, auftragsdatum, kuehlware):
    with get_connection() as conn:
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


def get_all_orders():
    with get_connection() as conn:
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


def delete_order(auftragsid):
    with get_connection() as conn:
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


def get_unassigned_orders():
    with get_connection() as conn:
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
