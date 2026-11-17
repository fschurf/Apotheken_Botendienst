from src.database import get_connection
from src.routing import load_graph, nearest_neighbor, get_nearest_road_node, cheapest_insertion
from src.visualization import visualize

def setup_test_data():
    conn = get_connection()

    try:
        with conn.cursor() as cur:
            with open("test_data.sql", "r", encoding="utf-8") as file:
                cur.execute(file.read())

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def test_visualization_with_nearest_neighbor():
    conn = get_connection()

    try:
        graph = load_graph()

        start_address_id = 1
        delivery_address_ids = [2]  # Beispielhafte Lieferadressen (können Duplikate enthalten)

        # Startknoten ermitteln
        start_node = get_nearest_road_node(conn, start_address_id)

        # Lieferadressen ihren Road-Nodes zuordnen
        stop_data = []

        for address_id in delivery_address_ids:
            road_node_id = get_nearest_road_node(conn, address_id)

            stop_data.append({
                "adresseid": address_id,
                "node_id": road_node_id
            })

        # Road-Nodes für den Routing-Algorithmus
        delivery_nodes = [
            stop["node_id"] for stop in stop_data
        ]

        # Doppelte Road-Nodes für die Routenberechnung vermeiden
        delivery_nodes = list(dict.fromkeys(delivery_nodes))

        tour, full_route, total_distance = nearest_neighbor(
            graph, start_node, delivery_nodes
        )

        #print(f"Gesamtdistanz: {total_distance / 1000:.2f} km")

        visualize(
            conn,
            full_route,
            tour,
            "test_route_nearest_neighbor.html",
            stop_data=stop_data,
            total_distance=total_distance,
            algorithm_name="Nearest Neighbor"
        )

        print("Karte erstellt: test_route_nearest_neighbor.html")

    finally:
        conn.close()

def test_visualization_with_cheapest_insertion():
    conn = get_connection()

    try:
        graph = load_graph()

        start_address_id = 1
        delivery_address_ids = [2]  # Beispielhafte Lieferadressen (können Duplikate enthalten)

        # Startknoten ermitteln
        start_node = get_nearest_road_node(conn, start_address_id)

        # Lieferadressen ihren Road-Nodes zuordnen
        stop_data = []

        for address_id in delivery_address_ids:
            road_node_id = get_nearest_road_node(conn, address_id)

            stop_data.append({
                "adresseid": address_id,
                "node_id": road_node_id
            })

        # Road-Nodes für den Routing-Algorithmus
        delivery_nodes = [
            stop["node_id"] for stop in stop_data
        ]

        # Doppelte Road-Nodes für die Routenberechnung vermeiden
        delivery_nodes = list(dict.fromkeys(delivery_nodes))

        tour, full_route, total_distance = cheapest_insertion(
            graph, start_node, delivery_nodes
        )

        #print(f"Gesamtdistanz: {total_distance / 1000:.2f} km")

        visualize(
            conn,
            full_route,
            tour,
            "test_route_cheapest_insertion.html",
            stop_data=stop_data,
            total_distance=total_distance,
            algorithm_name="Cheapest Insertion"
        )

        print("Karte erstellt: test_route_cheapest_insertion.html")

    finally:
        conn.close()

if __name__ == "__main__":
    setup_test_data()

    test_visualization_with_nearest_neighbor()
    test_visualization_with_cheapest_insertion()
