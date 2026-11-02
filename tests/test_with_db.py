from src.database import get_connection
from src.routing import load_graph, get_nearest_road_node, get_route_between_addresses

# Testadressen
# Entsprechend der Datenlage muss gegebenenfalls "Düsseldorf" geändert werden
def get_test_addresses(conn):
    query = """
        SELECT adresseid
        FROM adresse a
        JOIN ort o ON a.ortsid = o.ortsid
        WHERE a.koordinaten IS NOT NULL
        ORDER BY a.adresseid
        LIMIT 2;
    """

    with conn.cursor() as cursor:
        cursor.execute(query)
        results = cursor.fetchall()

    if len(results) < 2:
        raise ValueError("Es werden mindestens zwei Düsseldorfer Adressen benötigt.")

    return results[0][0], results[1][0]

# Knoten zur Adresse finden
def test_get_nearest_road_node():
    conn = get_connection()

    try:
        start_address_id, _ = get_test_addresses(conn)

        node_id = get_nearest_road_node(conn, start_address_id)

        assert node_id is not None

    finally:
        conn.close()



# Sicherstellen, dass der Knoten auch der nächste ist
# expected_node_id muss beim Import von neuen Daten eventuell geändert werden
def test_nearest_road_node_with_known_result():
    conn = get_connection()

    try:
        # Die ID kommt aus dem Straßennetz von OSM
        # node_id |     distance_m          Distanz zu Adresse mit der ID 1
        #  410214 |  72.86529327145699
        #  410219 |   76.6368864134539
        #  410222 | 102.95940526284015
        expected_node_id = 410214

        result = get_nearest_road_node(conn, 1)

        assert result == expected_node_id

    finally:
        conn.close()



# Sicherstellen, dass der Knoten auch der nächste ist
def test_nearest_road_node_with_known_result():
    conn = get_connection()

    try:
        start_address_id, _ = get_test_addresses(conn)

        node_id = get_nearest_road_node(conn, start_address_id)

        query = """
            SELECT node_id
            FROM road_nodes
            ORDER BY geom <-> (
                SELECT ST_Transform(koordinaten, 25832)
                FROM adresse
                WHERE adresseid = %s
            )
            LIMIT 1;
        """

        with conn.cursor() as cursor:
            cursor.execute(query, (start_address_id,))
            expected_node_id = cursor.fetchone()[0]

        assert node_id == expected_node_id

    finally:
        conn.close()


# Sicherstellen, dass die Route zwischen zwei Adressen korrekt berechnet wird
def test_get_route_between_addresses():
    conn = get_connection()

    try:
        start_address_id, ziel_address_id = get_test_addresses(conn)

        graph = load_graph()

        distance, path, street_names = get_route_between_addresses(
            conn,
            graph,
            start_address_id,
            ziel_address_id
        )

        assert distance > 0
        assert len(path) >= 2
        assert len(street_names) <= len(path) - 1
        assert len(street_names) > 0

        print(f"Distanz: {distance} m")
        print(f"Straßennamen: {street_names}")


    finally:
        conn.close()