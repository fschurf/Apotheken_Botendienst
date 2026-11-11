from src.database import get_connection
from src.routing import load_graph, nearest_neighbor, get_nearest_road_node
from src.visualization import visualize


def test_visualization():
    conn = get_connection()

    try:
        graph = load_graph()

        start_address_id = 1
        delivery_address_ids = [2,3,6,7,3,2]  # Beispielhafte Lieferadressen (können Duplikate enthalten)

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

        print(f"Gesamtdistanz: {total_distance / 1000:.2f} km")

        visualize(
            conn,
            full_route,
            tour,
            "test_route.html",
            stop_data=stop_data,
            total_distance=total_distance
        )

        print("Karte erstellt: test_route.html")

    finally:
        conn.close()


if __name__ == "__main__":
    test_visualization()
