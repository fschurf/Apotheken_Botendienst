from src.routing import load_graph, dijkstra

def test_load_graph():
    graph = load_graph()

    print(f"Graph geladen: {len(graph)} Startknoten")

    assert len(graph) > 0, "Der Graph ist leer."

    # Prüfen, ob mindestens eine Kante vorhanden ist
    anzahl_kanten = sum(len(nachbarn) for nachbarn in graph.values())

    print(f"Anzahl gerichteter Kanten: {anzahl_kanten}")

    assert anzahl_kanten > 0, "Der Graph enthält keine Kanten."

    # Eine Beispielkante ausgeben
    start = next(iter(graph))
    ziel, laenge = graph[start][0]

    print(f"Beispielkante: {start} -> {ziel}, {laenge:.2f} m")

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

    print("Dijkstra-Test erfolgreich!")


if __name__ == "__main__":
    test_load_graph()
    test_dijkstra()
