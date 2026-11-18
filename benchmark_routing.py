#!/usr/bin/env python3

"""
Benchmark dataset:
Road network extracted from OpenStreetMap.

Source: OpenStreetMap contributors
License: ODbL
Region: Düsseldorf, Germany
"""

"""
Verglichen werden:
- Nearest Neighbor
- Nearest Neighbor + 2-Opt
- Cheapest Insertion
- Cheapest Insertion + 2-Opt

Die Tests verwenden den echten, aus PostgreSQL/PostGIS geladenen Fahrrad-Straßengraphen.

Aufruf aus dem Projekt-Hauptverzeichnis:
    python benchmark_routing.py
    python benchmark_routing.py --runs 5
    python benchmark_routing.py --sizes 5 10 15
    python benchmark_routing.py --seed 123
    python benchmark_routing.py --radius-km 5

Die Laufzeit der Algorithmen umfasst jeweils auch die von ihnen intern berechnete Distanz- und Pfadmatrix. Das Laden des Graphen wird separat gemessen.
"""

import argparse
import csv
import json
import heapq
import random
import statistics
import time
from pathlib import Path

from src.database import get_connection
from src.routing import (
    load_graph,
    get_pharmacy_node,
    nearest_neighbor,
    nearest_neighbor_2opt,
    cheapest_insertion,
    cheapest_insertion_2opt,
)


ALGORITHMS = (
    ("Nearest Neighbor", nearest_neighbor),
    ("Nearest Neighbor + 2-Opt", nearest_neighbor_2opt),
    ("Cheapest Insertion", cheapest_insertion),
    ("Cheapest Insertion + 2-Opt", cheapest_insertion_2opt),
)


# Ermittelt die Anzahl der gerichteten Kanten im In-Memory-Graphen
def count_edges(graph):
    
    return sum(len(neighbors) for neighbors in graph.values())


# Ermittelt alle vom Startknoten aus per Straßennetz erreichbaren Knoten innerhalb des angegebenen Dijkstra-Radius.
# Der Radius ist eine maximale kürzeste Wegstrecke in Metern und keine Luftlinienentfernung. 
# Da der Graph gerichtet ist, werden nur Knoten berücksichtigt, die vom Startknoten aus erreichbar sind.
def get_nodes_within_radius(graph, start_node, radius_km):
    
    max_distance_m = radius_km * 1000
    distances = {start_node: 0.0}
    queue = [(0.0, start_node)]

    while queue:
        current_distance, current_node = heapq.heappop(queue)

        if current_distance > distances[current_node]:
            continue

        if current_distance > max_distance_m:
            break

        for neighbor, length_m in graph.get(current_node, []):
            new_distance = current_distance + float(length_m)

            if new_distance <= max_distance_m and new_distance < distances.get(
                neighbor, float("inf")
            ):
                distances[neighbor] = new_distance
                heapq.heappush(queue, (new_distance, neighbor))

    return list(distances.keys())


# Führt einen Algorithmus aus und vereinheitlicht dessen Rückgabewerte.
# Die beiden Basisheuristiken liefern fünf Werte, die 2-Opt-Varianten liefern drei Werte.
def run_algorithm(algorithm, graph, start_node, stops):
    
    result = algorithm(graph, start_node, stops)

    if not isinstance(result, tuple):
        raise TypeError(
            f"{algorithm.__name__} lieferte kein Tupel zurück."
        )

    if len(result) == 5:
        tour, full_route, distance_m, _, _ = result
    elif len(result) == 3:
        tour, full_route, distance_m = result
    else:
        raise ValueError(
            f"Unerwartete Rückgabe von {algorithm.__name__}: "
            f"{len(result)} statt 3 oder 5 Werte."
        )

    if not tour or not full_route:
        raise ValueError(
            f"{algorithm.__name__} hat eine leere Tour oder Route geliefert."
        )

    if distance_m == float("inf"):
        raise ValueError(
            f"{algorithm.__name__} hat eine unendliche Tourdistanz geliefert."
        )

    return {
        "tour": tour,
        "full_route": full_route,
        "distance_m": float(distance_m),
    }


# Sucht eine reproduzierbare Stopp-Auswahl, die von allen vier Algorithmen verarbeitet werden kann.
# Das ist bei einem gerichteten Straßengraphen wichtig, weil nicht zwangsläufig jeder zufällig gewählte Knoten von jedem anderen erreichbar ist.
def find_valid_stop_set(graph, start_node, num_stops, rng, candidate_nodes, max_attempts=50):
    
    candidates = [node for node in candidate_nodes if node != start_node]

    if len(candidates) < num_stops:
        raise ValueError(
            f"Für {num_stops} Stopps sind nur {len(candidates)} geeignete "
            f"Graphknoten neben dem Startknoten vorhanden."
        )

    for _ in range(max_attempts):
        stops = rng.sample(candidates, num_stops)

        try:
            for _, algorithm in ALGORITHMS:
                run_algorithm(algorithm, graph, start_node, stops)
            return stops
        except (ValueError, KeyError):
            continue

    raise RuntimeError(
        f"Es konnte nach {max_attempts} Versuchen keine Stopp-Auswahl mit "
        f"{num_stops} Stopps gefunden werden, die alle Algorithmen bewältigen. "
        "Prüfe die Erreichbarkeit im gerichteten Straßengraphen."
    )


# Misst die Laufzeit eines Algorithmus über mehrere Durchläufe.
def benchmark_algorithm(algorithm, graph, start_node, stops, runs):

    durations_ms = []
    distances_m = []
    last_result = None

    for _ in range(runs):
        start_time = time.perf_counter()        # Laufzeitmessung in Sekunden
        result = run_algorithm(algorithm, graph, start_node, stops)
        elapsed_ms = (time.perf_counter() - start_time) * 1000  # Umwandlung in Millisekunden

        durations_ms.append(elapsed_ms)
        distances_m.append(result["distance_m"])
        last_result = result

    return {
        "mean_time_ms": statistics.mean(durations_ms),                          # Durchschnitt
        "median_time_ms": statistics.median(durations_ms),                      # Mittelwert
        "stdev_time_ms": (
            statistics.stdev(durations_ms) if len(durations_ms) > 1 else 0.0    # Stichproben-Standardabweichung
        ),
        "mean_distance_m": statistics.mean(distances_m),
        "tour": last_result["tour"],
        "full_route_node_count": len(last_result["full_route"]),
    }


# Führt alle vier Algorithmen für jede angegebene Stopp-Anzahl aus.
def run_benchmarks(graph, start_node, sizes, runs, seed, candidate_nodes):
    
    rng = random.Random(seed)       # Random Number Generator; Seed macht reproduzierbar
    all_results = []

    for num_stops in sizes:
        print(f"\nBenchmark für {num_stops} Stopps")
        stops = find_valid_stop_set(
            graph, start_node, num_stops, rng, candidate_nodes
        )

        print(f"  Verwendete Stopps: {stops}")              # OpenStreetMap-IDs der jeweiligen Stopps
        size_results = {}

        for algorithm_name, algorithm in ALGORITHMS:
            metrics = benchmark_algorithm(
                algorithm, graph, start_node, stops, runs
            )
            size_results[algorithm_name] = metrics

        # Einsparung durch 2-Opt gegenüber der jeweiligen Basisheuristik
        comparisons = (
            ("Nearest Neighbor", "Nearest Neighbor + 2-Opt"),
            ("Cheapest Insertion", "Cheapest Insertion + 2-Opt"),
        )

        # Verbesserung durch 2-Opt
        # Beispiel: 15% -> Die Route wurde um 15% kürzer durch 2-Opt
        gains = {}
        for baseline_name, optimized_name in comparisons:
            baseline_distance = size_results[baseline_name]["mean_distance_m"]
            optimized_distance = size_results[optimized_name]["mean_distance_m"]

            if baseline_distance > 0:
                gain_pct = (
                    (baseline_distance - optimized_distance)
                    / baseline_distance
                    * 100
                )
            else:
                gain_pct = 0.0

            gains[optimized_name] = gain_pct

        for algorithm_name, _ in ALGORITHMS:
            metrics = size_results[algorithm_name]
            opt_gain = gains.get(algorithm_name, 0.0)

            row = {
                "stops": num_stops,
                "algorithm": algorithm_name,
                "mean_time_ms": round(metrics["mean_time_ms"], 3),
                "median_time_ms": round(metrics["median_time_ms"], 3),
                "stdev_time_ms": round(metrics["stdev_time_ms"], 3),
                "distance_m": round(metrics["mean_distance_m"], 3),
                "distance_km": round(metrics["mean_distance_m"] / 1000, 3),
                "opt_gain_pct": round(opt_gain, 3),
                "full_route_node_count": metrics["full_route_node_count"],
                "tour": metrics["tour"],
                "start_node": start_node,
                "stop_nodes": stops,
                "runs": runs,
            }
            all_results.append(row)

             # Verbesserung durch 2-Opt
            gain_text = (
                f"{opt_gain:+.2f} %" if algorithm_name in gains else "-"
            )
            print(
                f"  {algorithm_name:<27} "
                f"{row['mean_time_ms']:>10.3f} ms | "
                f"{row['distance_km']:>9.3f} km | "
                f"2-Opt-Effekt: {gain_text}"                    
            )

    return all_results


# Speichert Benchmark-Ergebnisse als CSV und JSON.
def export_results(results, csv_path, json_path, metadata):

    if results:
        fieldnames = list(results[0].keys())
        with open(csv_path, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(results)

    output = {
        "metadata": metadata,
        "results": results,
    }
    with open(json_path, "w", encoding="utf-8") as file:
        json.dump(output, file, indent=2, ensure_ascii=False)


def parse_args():
    parser = argparse.ArgumentParser(
        description="Benchmark der Routing-Heuristiken des Apotheken-Botendienstes"
    )
    parser.add_argument(
        "--runs",
        type=int,
        default=5,
        help="Anzahl der Messdurchläufe je Algorithmus (Standard: 5)",
    )
    parser.add_argument(
        "--sizes",
        type=int,
        nargs="+",
        default=[5, 10, 15, 20],
        help="Zu testende Anzahl an Lieferstopps (Standard: 5 10 15 20)",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Zufalls-Seed für reproduzierbare Stopp-Auswahlen (Standard: 42)",
    )
    parser.add_argument(
        "--radius-km",
        type=float,
        default=5.0,
        help=(
            "Maximaler Straßennetzradius um die Apotheke in km "
            "(Standard: 5)"
        ),
    )
    parser.add_argument(
        "--output-csv",
        default="benchmark_results.csv",
        help="Pfad für den CSV-Export",
    )
    parser.add_argument(
        "--output-json",
        default="benchmark_results.json",
        help="Pfad für den JSON-Export",
    )
    return parser.parse_args()


def main():
    args = parse_args()

    # Überprüfung der Argumente
    if args.runs < 1:
        raise SystemExit("--runs muss mindestens 1 sein.")
    if not args.sizes or any(size < 1 for size in args.sizes):
        raise SystemExit("--sizes muss positive Stopp-Anzahlen enthalten.")
    if args.radius_km <= 0:
        raise SystemExit("--radius-km muss größer als 0 sein.")

    print("=" * 88)
    print("BENCHMARK – APOTHEKEN-BOTENDIENST-ROUTING")
    print("Benchmark dataset: Road network extracted from OpenStreetMap.")
    print("Source: OpenStreetMap contributors")
    print("License: ODbL")
    print("Region: Düsseldorf, Germany")
    print("=" * 88)
    print("Datenquelle: PostgreSQL/PostGIS (bicycle_edges)")
    print(f"Durchläufe je Algorithmus: {args.runs}")
    print(f"Stopp-Anzahlen: {args.sizes}")
    print(f"Zufalls-Seed: {args.seed}")
    print(f"Straßennetzradius: {args.radius_km:.2f} km")

    # Graph-Ladezeit separat messen und Cache bewusst umgehen.
    print("\nLade Straßengraph aus der Datenbank ...")
    graph_start = time.perf_counter()
    graph = load_graph(force_reload=True)
    graph_load_time_ms = (time.perf_counter() - graph_start) * 1000

    if not graph:
        raise SystemExit(
            "Der Graph ist leer. Prüfe die Tabelle bicycle_edges und die DB-Verbindung."
        )

    edge_count = count_edges(graph)

    # Startpunkt ist der nächstgelegene Straßennetzknoten der Apotheke (apothekenid = 1, siehe get_pharmacy_node in routing.py).
    with get_connection() as conn:            
        start_node = get_pharmacy_node(conn)

    if start_node not in graph:
        raise SystemExit(
            f"Der Apotheken-Startknoten {start_node} ist nicht als Startknoten "
            "im geladenen Graphen vorhanden."
        )

    candidate_nodes = get_nodes_within_radius(
        graph, start_node, args.radius_km
    )

    print(f"Graph geladen:             {graph_load_time_ms:.2f} ms")
    print(f"Knoten (Graph-Schlüssel):  {len(graph)}")
    print(f"Gerichtete Kanten:         {edge_count}")
    print(f"Apotheken-Startknoten:     {start_node}")
    print(
        f"Erreichbare Knoten im Radius: {len(candidate_nodes)} "
        f"(max. {args.radius_km:.2f} km)"
    )

    largest_stop_count = max(args.sizes)
    available_stops = len(candidate_nodes) - 1
    if available_stops < largest_stop_count:
        raise SystemExit(
            f"Im Radius von {args.radius_km:.2f} km sind nur "
            f"{available_stops} mögliche Stopps vorhanden; benötigt werden "
            f"mindestens {largest_stop_count}. Vergrößere --radius-km "
            "oder reduziere --sizes."
        )

    results = run_benchmarks(
        graph=graph,
        start_node=start_node,
        sizes=args.sizes,
        runs=args.runs,
        seed=args.seed,
        candidate_nodes=candidate_nodes,
    )

    metadata = {
        "project": "Apotheken-Botendienst-Routing",
        "data_source": "OpenStreetMap contributors",
        "License": "ODbL",
        "Region": "Düsseldorf, Germany",
        "start_node": start_node,
        "graph_nodes": len(graph),
        "graph_directed_edges": edge_count,
        "graph_load_time_ms": round(graph_load_time_ms, 3),
        "runs_per_algorithm": args.runs,
        "stop_counts": args.sizes,
        "random_seed": args.seed,
        "radius_km": args.radius_km,
        "radius_definition": "directed shortest-path distance from pharmacy node",
        "candidate_nodes_within_radius": len(candidate_nodes),
        "distance_unit": "meter",
        "time_unit": "millisecond",
    }

    export_results(
        results,
        Path(args.output_csv),
        Path(args.output_json),
        metadata,
    )

    print("\n" + "=" * 88)
    print("BENCHMARK ABGESCHLOSSEN")
    print(f"CSV:  {args.output_csv}")
    print(f"JSON: {args.output_json}")
    print("=" * 88)


if __name__ == "__main__":
    main()
