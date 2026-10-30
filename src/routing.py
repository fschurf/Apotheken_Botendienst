import heapq                        # Python-Modul für Prioritätswarteschlangen (Eintrag mit kleinster Priorität (hier Entfernung) entnehmen)
from collections import defaultdict

from src.database import get_connection

# Lädt das Straßennetz aus PostgreSQL und erstellt einen gerichteten Graphen
def load_graph():

    graph = defaultdict(list)       # Erstellt ein Dictionary, das automatisch leere Listen in den Schlüsseln anlegt (Schlüssel = Startknoten, Liste = Nachbarn)

    with get_connection() as conn:  # Verbindung zur Datenbank
        with conn.cursor() as cur:
            cur.execute("""
                SELECT source, target, length_m
                FROM bicycle_edges
                WHERE length_m > 0
            """)

            for source, target, length_m in cur.fetchall():
                graph[source].append((target, float(length_m)))     # Beispiel: graph[5] = [(10,100.0),(20,250.0)], also hat Knoten 5 die Nachbarn 10 (mit Länge 100m) und 20 (mit 250m)

    return graph

# Berechnet den kürzesten Weg zwischen zwei Knoten.
# Rückgabe: (Weglänge in Metern, Liste der Knoten) oder (float('inf'), []) wenn kein Weg existiert.
def dijkstra(graph, start, ziel):

    if start == ziel:           # Weg besteht aus einem einzigen Knoten
        return 0.0, [start]

                                                                                                # EVTL PROBLEM: Knoten der nur als Ziel vorkommt muss nicht in graph existieren!!
    if start not in graph:
        raise ValueError(f"Startknoten {start} nicht im Graphen gefunden.")

    # Datenstruktur vorbereiten
    distanzen = {start: 0.0}
    vorgaenger = {}
    queue = [(0.0, start)]
    besucht = set()

    while queue:
        aktuelle_distanz, aktueller_knoten = heapq.heappop(queue)      # Entnimmt Eintrag mit kleinster Entfernung

        # Falls Knoten mehrfach "entdeckt" wird
        if aktueller_knoten in besucht:
            continue

        besucht.add(aktueller_knoten)

        # Ziel erreicht
        if aktueller_knoten == ziel:
            break

        for nachbar, kantenlaenge in graph.get(
            aktueller_knoten, []                    # Nachbarliste des aktuellen Knoten
        ):
            neue_distanz = aktuelle_distanz + kantenlaenge

            # Prüft, ob der neue Weg kürzer ist
            if neue_distanz < distanzen.get(nachbar, float("inf")):     # Falls Nachbar nicht in 'distanzen' vorkommt, wird die Entfernung auf unendlich gesetzt
                distanzen[nachbar] = neue_distanz
                vorgaenger[nachbar] = aktueller_knoten

                heapq.heappush(                     # Fügt den Nachbarn mit seiner neuen Entfernunf in die Prioritätswarteschlange ein
                    queue, (neue_distanz, nachbar)  
                )

    # Falls es keinen Weg zum Ziel gibt wird '(float("inf"), [])' zurückgegeben (Distanz unendlich, keine rekonstruierte Route)
    if ziel not in distanzen:  
        return float("inf"), []

    # Das Ziel ist erreichbar:
    # Weg rückwärts rekonstruieren
    weg = []
    knoten = ziel

    while knoten != start:
        weg.append(knoten)
        knoten = vorgaenger[knoten]

    weg.append(start)
    weg.reverse()       # Der Weg wird rückwärts konstruiert, dementsprechend muss er umgedreht werden

    return distanzen[ziel], weg     # Rückgabe: kürzeste Entfernung zum Ziel, Liste der Knoten auf der Route


# Erstellt eine Tour mit der Nearest-Neighbor-Heuristik
# graph: Straßennetz als Graph
# start: Startknoten, z. B. die Apotheke
# stops: Liste der Lieferstopp-Knoten
def nearest_neighbor(graph, start, stops):
    if start not in graph:
        raise ValueError(f"Startknoten {start} nicht im Graphen gefunden.")

    unvisited = set(stops) # Alle noch nicht besuchten Stopps (set ermöglicht einfaches entfernen)
    unvisited.discard(start)    # Start aus nicht besuchten Stopps entfernen, falls enthalten

    tour = [start]  # Beginnt die Tour am Startknoten; enthält nur die Reihnfolge der Stopps
    full_route = [start]    # Beginnt die Tour am Startknoten; enthält alle Knoten der Tour
    current = start # Aktueller Standort
    total_distance = 0.0

    # Für jeden offenen Stopp die kürzeste Distanz vom aktuellen Standort berechnen (Dijkstra)
    # Solange bis alle Stopps besucht
    while unvisited:
        nearest_stop = None
        shortest_distance = float("inf")
        shortest_path = []

        for stop in unvisited:
            distance, path = dijkstra(graph, current, stop) 

            # Stopp mit kürzester Entfernung auswählen
            if distance < shortest_distance:
                shortest_distance = distance
                nearest_stop = stop
                shortest_path = path

        # Kein weiterer Stopp erreichbar
        if nearest_stop is None or shortest_distance == float("inf"):
            raise ValueError("Mindestens ein Stopp ist vom aktuellen Standort nicht erreichbar.")

        # Entfernung und vollständigen Straßenverlauf
        total_distance += shortest_distance
        full_route.extend(shortest_path[1:])    # [1:] damit der knoten nicht doppelt in der Liste ist (Bsp.: [1,2,3] und [3,4,5] werde so zu [1,2,3,4,5])

        tour.append(nearest_stop)
        unvisited.remove(nearest_stop)
        current = nearest_stop

    # Rückfahrt zum Startknoten hinzufügen
    distance, return_path = dijkstra(graph, current, start)

    if distance == float("inf"):
        raise ValueError("Der Startknoten ist nicht mehr erreichbar.")

    total_distance += distance
    full_route.extend(return_path[1:])
    tour.append(start)

    return tour, full_route, total_distance
