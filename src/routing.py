import heapq                        # Python-Modul für Prioritätswarteschlangen (Eintrag mit kleinster Priorität (hier Entfernung) entnehmen)
from collections import defaultdict

from src.database import get_connection

# Modulglobaler Cache für den Straßennetz-Graphen
_GRAPH_CACHE = None

# Lädt das Straßennetz aus PostgreSQL und erstellt einen gerichteten Graphen
# Nutzt In-Memory-Caching, um wiederholte Datenbankabfragen zu vermeiden    (schneller ab der zweiten Anfrage)
# force_reload: Wenn True, wird der Cache verworfen und neu aus der DB geladen.
def load_graph(force_reload = False):

    global _GRAPH_CACHE

    if _GRAPH_CACHE is not None and not force_reload:
        return _GRAPH_CACHE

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

    # Graphen im Cache ablegen
    _GRAPH_CACHE = graph

    return _GRAPH_CACHE


# Leert den Cache manuell (z. B. nützlich nach dem Re-Import neuer OSM-Kartendaten)
def clear_graph_cache():
    global _GRAPH_CACHE
    _GRAPH_CACHE = None

# Berechnet den kürzesten Weg zwischen zwei Knoten
# Rückgabe: (Weglänge in Metern, Liste der Knoten) oder (float('inf'), []) wenn kein Weg existiert
def dijkstra(graph, start, ziel):

    if start == ziel:           # Weg besteht aus einem einzigen Knoten
        return 0.0, [start]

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

                heapq.heappush(                     # Fügt den Nachbarn mit seiner neuen Entfernung in die Prioritätswarteschlange ein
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

# Berechnet vorab alle paarweisen Distanzen und Pfade für eine Liste von Knoten
# Rückgabe:  dist_matrix[u][v] -> Distanz in Metern (float)
#            path_matrix[u][v] -> Liste der Straßennodes auf dem kürzesten Weg von u nach v
def compute_distance_matrix(graph, nodes):
    dist_matrix = {}
    path_matrix = {}

    for u in nodes:
        dist_matrix[u] = {}
        path_matrix[u] = {}
        for v in nodes:
            if u == v:
                dist_matrix[u][v] = 0.0
                path_matrix[u][v] = [u]
            else:
                dist, path = dijkstra(graph, u, v)
                dist_matrix[u][v] = dist
                path_matrix[u][v] = path

    return dist_matrix, path_matrix


# Hilfsfunktion zur Berechnung der gesamten Tourdistanz (in 2-Opt Funktionen (sicherstellen, dass es sich nicht nur um scheinbare Verbesserungen handelt))
def calculate_distance(route, dist_matrix):

    distance = 0.0

    for i in range(len(route) - 1):
        a = route[i]
        b = route[i + 1]

        segment_distance = dist_matrix[a][b]

        if segment_distance == float("inf"):
            return float("inf")

        distance += segment_distance

    return distance


#########################################################################    HEURISTIKEN    #########################################################################

# Optimierungs-Heuristik
def two_opt(tour, dist_matrix, path_matrix):

    # Ausgangsdistanz berechnen
    total_distance = calculate_distance(tour, dist_matrix)

    # 2-opt-Optimierung
    improved = True

    while improved:

        improved = False

        # Alle möglichen Teilstrecken überprüfen
        for i in range(1, len(tour) - 2):

            for j in range(i + 1, len(tour) - 1):

                # Neue Tour durch Umkehren einer Teilstrecke
                new_tour = (
                    tour[:i]
                    + tour[i:j + 1][::-1]
                    + tour[j + 1:]
                )

                # Gesamtdistanz der neuen Tour berechnen
                new_distance = calculate_distance(new_tour, dist_matrix)

                # Nur übernehmen, wenn die neue Tour kürzer ist
                if new_distance < total_distance:

                    tour = new_tour
                    total_distance = new_distance

                    improved = True
                    break

            if improved:
                break

    # Vollständigen Straßenverlauf neu zusammensetzen
    full_route = [tour[0]]
    total_distance = 0.0

    for i in range(len(tour) - 1):

        current = tour[i]
        next_node = tour[i + 1]

        distance = dist_matrix[current][next_node]
        path = path_matrix[current][next_node]

        if distance == float("inf"):
            raise ValueError(
                f"Kein Pfad von {current} nach {next_node} gefunden."
            )

        total_distance += distance
        full_route.extend(path[1:])

    return tour, full_route, total_distance


# Erstellt eine Tour mit der Nearest-Neighbor-Heuristik
# graph: Straßennetz als Graph
# start: Startknoten, z. B. die Apotheke
# stops: Liste der Lieferstopp-Knoten
def nearest_neighbor(graph, start, stops):
    if start not in graph:
        raise ValueError(f"Startknoten {start} nicht im Graphen gefunden.")

    all_nodes = list(set([start] + list(stops)))    # Alle relevanten Knoten (Start + Stopps)
    dist_matrix, path_matrix = compute_distance_matrix(graph, all_nodes)    # Distanzmatrix und Pfade einmalig vorberechnen

    unvisited = set(stops)      # Alle noch nicht besuchten Stopps (set ermöglicht einfaches entfernen)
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

        for stop in unvisited:
            distance = dist_matrix[current][stop]   # Distanz aus der vorberechneten Matrix lesen

            # Stopp mit kürzester Entfernung auswählen
            if distance < shortest_distance:
                shortest_distance = distance
                nearest_stop = stop

        # Kein weiterer Stopp erreichbar
        if nearest_stop is None or shortest_distance == float("inf"):
            raise ValueError("Mindestens ein Stopp ist vom aktuellen Standort nicht erreichbar.")

        # Entfernung und vollständigen Straßenverlauf
        total_distance += shortest_distance
        shortest_path = path_matrix[current][nearest_stop]  # Pfad aus der vorberechneten Matrix auslesen
        full_route.extend(shortest_path[1:])    # [1:] damit der knoten nicht doppelt in der Liste ist (Bsp.: [1,2,3] und [3,4,5] werde so zu [1,2,3,4,5])

        tour.append(nearest_stop)
        unvisited.remove(nearest_stop)
        current = nearest_stop

    # Rückfahrt zum Startknoten hinzufügen
    return_distance = dist_matrix[current][start]

    if return_distance == float("inf"):
        raise ValueError("Der Startknoten ist nicht mehr erreichbar.")

    total_distance += return_distance
    return_path = path_matrix[current][start]
    full_route.extend(return_path[1:])
    tour.append(start)

    return tour, full_route, total_distance, dist_matrix, path_matrix

# Optimierung mit 2-Opt
def nearest_neighbor_2opt(graph, start, stops):

    tour, full_route, total_distance, dist_matrix, path_matrix = nearest_neighbor(graph, start, stops)

    return two_opt(tour, dist_matrix, path_matrix)


# Erstellt eine Rundtour mit der Cheapest-Insertion-Heuristik
# graph: Straßennetz als gerichteter Graph
# start: Startknoten, z. B. die Apotheke
# stops: Liste der Lieferstopp-Knoten
def cheapest_insertion(graph, start, stops):

    if start not in graph:
        raise ValueError(f"Startknoten {start} nicht im Graphen gefunden.")

    # Doppelte Stopps entfernen und Reihenfolge deterministisch festlegen
    unvisited = sorted(set(stops) - {start})

    #Leere Stoppliste, Rundtour besteht nur aus Startknoten
    if not unvisited:
        all_nodes = [start]
        dist_matrix, path_matrix = compute_distance_matrix(graph, all_nodes)

        return [start, start], [start], 0.0, dist_matrix, path_matrix

    # Alle relevanten Knoten sammeln und Matrix vorberechnen
    all_nodes = list(set([start] + list(stops)))
    dist_matrix, path_matrix = compute_distance_matrix(graph, all_nodes)

    # Anfangs Stopp mit der günstigsten erreichbaren Rundtour suchen
    best_initial_stop = None
    best_initial_distance = float("inf")

    # Für jeden Stopp die Distanz vom Startpunkt und zurück berechnen
    # Alle noch nicht besuchten Stopps prüfen
    for stop in unvisited:
        distance_out = dist_matrix[start][stop]
        distance_back = dist_matrix[stop][start]

        # Falls der Stopp nicht erreichbar ist, überspringen
        if distance_out == float("inf") or distance_back == float("inf"):
            continue

        round_trip_distance = distance_out + distance_back

        # Falls die Rundtour über diesen Stopp günstiger ist, merken
        if round_trip_distance < best_initial_distance:
            best_initial_distance = round_trip_distance
            best_initial_stop = stop

    if best_initial_stop is None:
        raise ValueError(
            "Kein Stopp ist vom Startpunkt aus erreichbar "
            "und wieder zum Startpunkt zurückführbar."
        )

    # Rundtour mit dem günstigsten Stopp initialisieren
    tour = [start, best_initial_stop, start]
    unvisited.remove(best_initial_stop)

    # Übrige Stopps an der günstigsten Position einfügen
    while unvisited:
        cheapest_increase = float("inf")
        best_stop = None
        best_position = None

        # Für jeden noch nicht besuchten Stopp prüfen, an welcher Position in der Rundtour er eingefügt werden kann
        for stop in unvisited:
            for i in range(len(tour) - 1):
                current_node = tour[i]
                next_node = tour[i + 1]

                old_distance = dist_matrix[current_node][next_node]
                distance_to_stop = dist_matrix[current_node][stop]
                distance_from_stop = dist_matrix[stop][next_node]

                # Falls einer der Knoten nicht erreichbar ist, überspringen
                if (
                    old_distance == float("inf")
                    or distance_to_stop == float("inf")
                    or distance_from_stop == float("inf")
                ):
                    continue

                # Zusätzliche Kosten der Einfügung berechnen
                increase = (
                    distance_to_stop
                    + distance_from_stop
                    - old_distance
                )

                # Günstigste Einfügung merken
                if increase < cheapest_increase:
                    cheapest_increase = increase
                    best_stop = stop
                    best_position = i + 1

        # Falls kein Stopp eingefügt werden kann, Fehler auslösen
        if best_stop is None:
            raise ValueError(
                "Mindestens ein Stopp kann nicht "
                "in die Rundtour eingefügt werden."
            )

        # Stopp an der günstigsten Position einfügen
        tour.insert(best_position, best_stop)
        unvisited.remove(best_stop)

    # Vollständige Route aus der Pfadmatrix zusammensetzen
    full_route = [start]
    total_distance = 0.0

    # Für jedes Paar von aufeinanderfolgenden Knoten in der Rundtour den kürzesten Weg auslesen
    for i in range(len(tour) - 1):
        u = tour[i]
        v = tour[i + 1]
        distance = dist_matrix[u][v]
        path = path_matrix[u][v]

        if distance == float("inf"):
            raise ValueError(
                "Die vollständige Rundtour ist nicht erreichbar."
            )

        total_distance += distance
        full_route.extend(path[1:])

    return tour, full_route, total_distance, dist_matrix, path_matrix

# Optimierung mit 2-Opt
def cheapest_insertion_2opt(graph, start, stops):

    tour, full_route, total_distance, dist_matrix, path_matrix = cheapest_insertion(graph, start, stops)

    return two_opt(tour, dist_matrix, path_matrix)


# Findet den nächstgelegenen Straßennetz-Knoten zu einer Adresse
def get_nearest_road_node(conn, address_id):
    query = """SELECT find_nearest_road_node(%s);"""

    with conn.cursor() as cursor:
        cursor.execute(query, (address_id,))
        result = cursor.fetchone()

    if result is None or result[0] is None:
        raise ValueError(
            f"Kein Straßennetz-Knoten für Adresse {address_id} gefunden."
        )

    return result[0]


# Gibt die Namen der Straßen von der Strecke aus
def get_street_names(conn, path):
    # Prüfen, ob die Route mindestens zwei Knoten enthält
    # Eine Straßenverbindung besteht immer aus mindestens zwei Knoten
    if len(path) < 2:
        return []

    # SQL-Abfrage: Straßenabschnitte anhand ihrer Start- und Zielknoten suchen
    # Die Straßennamen werden aus der Tabelle bicycle_edges ausgelesen
    # Bem.: UNNEST(%s::bigint[], %s::bigint[]) nimmt zwei eindimensionale Arrays vom Typ bigint[] entgegen und expandiert sie nebeneinander in separate Spalten derselben Zeilen.
    query = """
        SELECT source, target, name
        FROM bicycle_edges
        WHERE (source, target) IN (
            SELECT * FROM UNNEST(%s::bigint[], %s::bigint[])
        );
    """

    sources = path[:-1]     # Alle Knoten außer dem letzten bilden die Startknoten der Straßenabschnitte
    targets = path[1:]      # Alle Knoten außer dem ersten bilden die Zielknoten der Straßenabschnitte

     # SQL-Abfrage mit den Start- und Zielknoten ausführen
    with conn.cursor() as cursor:
        cursor.execute(query, (sources, targets))
        results = cursor.fetchall()     # Ergebnisse aus der Datenbank abrufen
    
    # Dictionary erstellen, um Straßennamen anhand der Knoten zuzuordnen
    street_dict = {}

    for source, target, name in results:
        street_dict[(source, target)] = name

    # Straßennamen in der Reihenfolge der berechneten Route speichern
    street_names = []

    for source, target in zip(sources, targets):

        # Straßennamen für die aktuelle Knotenverbindung abrufen
        name = street_dict.get((source, target))

        # Falls kein Straßenname vorhanden ist, Ersatztext verwenden
        if name is None:
            name = "Unbenannte Straße"

        # Nur hinzufügen, wenn sich der Straßenname geändert hat
        # Verhindert doppelte Einträge für aufeinanderfolgende Knoten auf derselben Straße
        if not street_names or street_names[-1] != name:
            street_names.append(name)

    # Geordnete Liste der Straßennamen zurückgeben
    return street_names


# Route zwischen zwei Adressen mit Straßennamen
def get_route_between_addresses(conn, graph, start_address_id, ziel_address_id):
    # Start- und Zieladresse auf die nächstgelegenen Straßennetz-Knoten abbilden
    start_node = get_nearest_road_node(conn, start_address_id)
    ziel_node = get_nearest_road_node(conn, ziel_address_id)

    # Kürzesten Weg zwischen den beiden Knoten berechnen
    distance, path = dijkstra(graph, start_node, ziel_node)

    # Straßennamen entlang der berechneten Route ermitteln
    street_names = get_street_names(conn, path)

    # Entfernung, Knotenpfad und Straßennamen zurückgeben
    return distance, path, street_names


# Hilfsfunktion, damit adresseid der Apotheke nicht bekannt sein muss
def get_pharmacy_node(conn):
    with conn.cursor() as cur:
        cur.execute("""
            SELECT adresseid
            FROM apotheke
            WHERE apothekenid = 1;
        """)

        result = cur.fetchone()

    if result is None:
        raise ValueError("Keine Apotheke in der Datenbank gefunden.")

    adresseid = result[0]

    return get_nearest_road_node(conn, adresseid)