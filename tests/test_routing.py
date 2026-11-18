import pytest
from src.routing import load_graph, dijkstra, nearest_neighbor, cheapest_insertion

def test_load_graph():
    graph = load_graph()

    # print(f"Graph geladen: {len(graph)} Startknoten")

    assert len(graph) > 0, "Der Graph ist leer."

    # Prüfen, ob mindestens eine Kante vorhanden ist
    anzahl_kanten = sum(len(nachbarn) for nachbarn in graph.values())

    # print(f"Anzahl gerichteter Kanten: {anzahl_kanten}")

    assert anzahl_kanten > 0, "Der Graph enthält keine Kanten."

    # Eine Beispielkante ausgeben
    start = next(iter(graph))
    ziel, laenge = graph[start][0]

    # print(f"Beispielkante: {start} -> {ziel}, {laenge:.2f} m")

def test_dijkstra():
    # Künstlicher Graph mit drei Knoten
    graph = {
        1: [(2, 100.0), (3, 300.0)],
        2: [(3, 50.0)],
        3: []
    }

    entfernung, weg = dijkstra(graph, 1, 3)

    assert entfernung == 150.0
    assert weg == [1, 2, 3]

    # print("Dijkstra-Test erfolgreich!")

# Test für nicht erreichbaren Knoten mit Dijkstra
def test_dijkstra_unreachable_target():
    graph = {
        1: [(2, 10.0)],
        2: [],
        3: []
    }

    entfernung, weg = dijkstra(graph, 1, 3)

    assert entfernung == float("inf")
    assert weg == []


def test_nearest_neighbor():
    # Künstliches Straßennetz mit gerichteten Kanten
    graph = {
        1: [(2, 100.0), (3, 300.0)],
        2: [(1, 100.0), (3, 50.0), (4, 200.0)],
        3: [(1, 300.0), (2, 50.0), (4, 80.0)],
        4: [(2, 200.0), (3, 80.0)]
    }

    start = 1
    stops = [2, 3, 4]

    tour, full_route, total_distance, dist_matrix, path_matrix = nearest_neighbor(graph, start, stops)

    # print(f"Nearest-Neighbor-Tour: {tour}")
    # print(f"Distanz: {total_distance}")

    assert tour[0] == start
    assert tour[-1] == start
    assert tour == [1, 2, 3, 4, 1]
    assert set(tour[1:-1]) == set(stops)
    assert len(tour) == len(stops) + 2
    # assert total_distance > 0
    assert total_distance == 460.0              # Distanz für den Beispielgraphen

# Prüft, ob Rundtour korrekt berechnet wird, obwohl der Rückweg über einen zusätzlichen Knoten führt
def test_nearest_neighbor_return_path():
    graph = {
        1: [(2, 10.0)],
        2: [(3, 5.0)],
        3: [(1, 7.0)]
    }

    tour, full_route, total_distance, dist_matrix, path_matrix = nearest_neighbor(
        graph, 1, [2]
    )

    assert tour == [1, 2, 1]
    assert total_distance == 22.0

# Mindestens ein Lieferstopp ist nicht erreichbar in Nearest Neighbor
def test_nearest_neighbor_unreachable_stop():
    graph = {
        1: [(2, 10.0)],
        2: [],
        3: []
    }

    with pytest.raises(ValueError):
        nearest_neighbor(graph, 1, [2, 3],)

# Leere Stoppliste
def test_nearest_neighbor_no_stops():
    graph = {
        1: [(2, 10.0)],
        2: []
    }

    tour, full_route, total_distance, dist_matrix, path_matrix = nearest_neighbor(graph, 1, [])

    assert tour == [1, 1]
    assert total_distance == 0.0

# Startpunkt nicht im Graph
def test_nearest_neighbor_start_not_in_graph():
    graph = {
        1: [(2, 10.0)],
        2: []
    }

    with pytest.raises(ValueError):
        nearest_neighbor(graph, 99, [2],)

# Startknoten nicht im Graph und leere Stoppliste
def test_nearest_neighbor_missing_start_no_stops():
    graph = {
        1: [(2, 10.0)],
        2: []
    }

    with pytest.raises(ValueError):
        nearest_neighbor(graph, 99, [],)

def test_nearest_neighbor_full_route():
    graph = {
        1: [(2, 10.0)],
        2: [(3, 5.0)],
        3: [(4, 8.0)],
        4: [(5, 4.0)],
        5: [(1, 7.0)]
    }

    start = 1
    stops = [3, 5]

    tour, full_route, total_distance, dist_matrix, path_matrix= nearest_neighbor(graph, start, stops)

    assert tour == [1, 3, 5, 1]                 # Tour enthält nur Start/Ende und Lieferpunkte

    assert full_route == [1, 2, 3, 4, 5, 1]     # Full_route enthält alle betretenen Knoten

    assert total_distance == 34.0

# Test für Cheapest Insertion Algorithmus
def test_cheapest_insertion():
    graph = {
        1: [(2, 100.0), (3, 300.0), (4, 200.0)],
        2: [(1, 100.0), (3, 50.0), (4, 200.0)],
        3: [(1, 300.0), (2, 50.0), (4, 80.0)],
        4: [(1, 200.0), (2, 200.0), (3, 80.0)]
    }

    start = 1
    stops = [2, 3, 4]

    tour, full_route , total_distance, dist_matrix, path_matrix = cheapest_insertion(
        graph, start, stops
    )

    #print(f"Cheapest Insertion Tour: {tour}")
    #print(f"Total Distance: {total_distance}")

    assert tour[0] == start
    assert tour[-1] == start
    assert set(tour[1:-1]) == set(stops)
    assert len(tour) == len(stops) + 2
    assert total_distance > 0

# Test für Cheapest Insertion Algorithmus ohne Zwischenstopps
def test_cheapest_insertion_no_stops():
    graph = {
        1: [(2, 10.0)],
        2: []
    }

    tour, full_route, total_distance, dist_matrix, path_matrix = cheapest_insertion(
        graph, 1, []
    )

    assert tour == [1, 1]
    assert full_route == [1]
    assert total_distance == 0.0

# Test für Cheapest Insertion Algorithmus mit einem Lieferstopp
def test_cheapest_insertion_one_stop():
    graph = {
        1: [(2, 10.0)],
        2: [(1, 10.0)]
    }

    tour, full_route, total_distance, dist_matrix, path_matrix = cheapest_insertion(
        graph, 1, [2]
    )

    assert tour == [1, 2, 1]
    assert full_route == [1, 2, 1]
    assert total_distance == 20.0

# Test für Cheapest Insertion Algorithmus mit einem nicht erreichbaren Lieferstopp
def test_cheapest_insertion_unreachable_stop():
    graph = {
        1: [(2, 10.0)],
        2: [(1, 10.0)],
        3: []
    }

    with pytest.raises(ValueError):
        cheapest_insertion(graph, 1, [2, 3],)


# Test für Cheapest Insertion Algorithmus mit ungültigem Startknoten
def test_cheapest_insertion_start_not_in_graph():
    graph = {
        1: [(2, 10.0)],
        2: [(1, 10.0)]
    }

    with pytest.raises(ValueError):
        cheapest_insertion(graph, 99, [2],)
