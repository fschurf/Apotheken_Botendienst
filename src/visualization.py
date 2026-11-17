import json
import html
import folium
from folium.plugins import PolyLineTextPath

# Straßengeometrien im Umkreis von 1000 Metern um die Routenpunkte aus der Datenbank abrufen und als GeoJSON zurückgeben
def get_road_geometries(conn, path):
    query = """
        WITH route_nodes AS (
            SELECT node_id
            FROM unnest(%s::bigint[]) AS r(node_id)
        ),
        route_area AS (
            SELECT ST_Expand(ST_Envelope(ST_Collect(n.geom)), 1000) AS geom
            FROM road_nodes n
            JOIN route_nodes r ON r.node_id = n.node_id
        )
        SELECT ST_AsGeoJSON(ST_Transform(e.geom, 4326))
        FROM bicycle_edges e, route_area a
        WHERE ST_Intersects(e.geom, a.geom);
    """

    with conn.cursor() as cursor:
        cursor.execute(query, (path,))
        results = cursor.fetchall()

    return [json.loads(row[0]) for row in results]

# Gebäudekonturen im Raum von 1000 Metern um die Routenpunkte aus der Datenbank abrufen und als GeoJSON zurückgeben
# Hausnummer im Raum von 30 Metern um die Route abrufen und als GeoJSON zurückgeben
def get_building_geometries(conn, path):
    query = """
        WITH route_nodes AS (
            SELECT node_id
            FROM unnest(%s::bigint[]) AS r(node_id)
        ),
        route_area AS (
            SELECT ST_Union(e.geom) AS geom
            FROM road_edges e
            JOIN route_nodes r ON
                e.source = r.node_id OR e.target = r.node_id
        )
        SELECT
            ST_AsGeoJSON(ST_Transform(p.geom, 4326)),
            p.tags->>'addr:housenumber',
            ST_Y(ST_Transform(ST_PointOnSurface(p.geom), 4326)),
            ST_X(ST_Transform(ST_PointOnSurface(p.geom), 4326))
        FROM polygons p, route_area a
        WHERE p.tags ? 'building'
          AND p.tags ? 'addr:housenumber'
          AND ST_DWithin(p.geom, a.geom, 30);
    """

    with conn.cursor() as cursor:
        cursor.execute(query, (path,))
        results = cursor.fetchall()

    return [
        (json.loads(row[0]), row[1], row[2], row[3])
        for row in results
    ]

# Adressen der Stopps anhand ihrer AdresseIDs aus der Datenbank abrufen (Für die Nummerierung der Stopps auf der Karte)
def get_stop_addresses(conn, address_ids):
    # Verwenden von adresseid damit die Adressen doppelt vorkommen können, falls mehrere Stopps dieselbe Adresse haben
    # Ansonsten würden bei identischen Roadnodes die Stopps verloren gehen, da die Adresse nur einmal in der Liste vorkommen würde
    query = """
        SELECT adresseid, strasse, hausnummer
        FROM adresse
        WHERE adresseid = ANY(%s);
    """

    with conn.cursor() as cursor:
        cursor.execute(query, (address_ids,))
        results = cursor.fetchall()

    return {
        adresseid: f"{strasse} {hausnummer}"
        for adresseid, strasse, hausnummer in results
    }

# Mehrere Stopps an der selben Adresse werden zusammengefasst (Übersichtlichkeit auf der Karte)
def group_stop_addresses(conn, stop_data):
    address_ids = [
        stop["adresseid"] for stop in stop_data
    ]

    addresses = get_stop_addresses(conn, address_ids)

    grouped_stops = {}

    for stop in stop_data:
        node_id = stop["node_id"]
        address_id = stop["adresseid"]

        grouped_stops.setdefault(node_id, []).append(
            addresses[address_id]
        )

    return grouped_stops

def visualize(conn, full_route, tour, output_file="route.html", stop_data=None, total_distance=None, algorithm_name="Nearest Neighbor"):
    if not full_route:
        raise ValueError("Der übergebene Routenpfad ist leer.")

    query = """
        WITH route_nodes AS (
            SELECT node_id, ordinality
            FROM unnest(%s::bigint[])
                 WITH ORDINALITY AS r(node_id, ordinality)
        )
        SELECT
            rn.node_id,
            ST_Y(ST_Transform(n.geom, 4326)) AS lat,
            ST_X(ST_Transform(n.geom, 4326)) AS lon
        FROM route_nodes rn
        JOIN road_nodes n ON n.node_id = rn.node_id
        ORDER BY rn.ordinality;
    """

    # Datenbankabfrage ausführen, um die Koordinaten der Routenpunkte zu erhalten
    with conn.cursor() as cursor:
        cursor.execute(query, (full_route,))
        results = cursor.fetchall()

    if len(results) != len(full_route):
        raise ValueError("Nicht alle Routenknoten wurden in road_nodes gefunden.")

    coordinates = [(lat, lon) for _, lat, lon in results]

    # Karte ohne externe Kartenkacheln erstellen (Keine Anfrage auf OSM Server)
    route_map = folium.Map(
        location=coordinates[0],
        zoom_start=14,
        tiles=None
    )

    # Karte auf die gesamte Route ausrichten
    route_map.fit_bounds(coordinates, padding=(30, 30))

    # Anzahl der Lieferadressen und unterschiedlichen Lieferpunkte
    stop_data = stop_data or []

    number_of_addresses = len(stop_data)

    # Informationsfeld
    info_html = f"""
    <div style="
        position: fixed;
        bottom: 30px;
        right: 30px;
        width: 220px;
        background-color: white;
        border: 2px solid grey;
        border-radius: 6px;
        padding: 12px;
        z-index: 9998;
        font-size: 13px;
        box-shadow: 2px 2px 6px rgba(0,0,0,0.3);
    ">

        <b style="font-size: 16px;">Routeninformationen</b>

        <hr style="margin: 8px 0;">

        <div style="margin-bottom: 8px;">
            <span style="color: gray;">Gesamtdistanz</span><br>
            <b style="font-size: 20px;">
                {total_distance / 1000:.2f} km
            </b>
        </div>

        <div style="margin-bottom: 8px;">
            <span style="color: gray;">Lieferadressen</span><br>
            <b>{number_of_addresses}</b>
        </div>

        <!-- Nur für die Übersichtlichkeit bei der Evaluation der Ergebnisse -->
        <!-- Kann ansonsten entfernt werden -->
        <div>
            <span style="color: gray;">Routingverfahren</span><br>
            <b>{algorithm_name}</b>
        </div>

    </div>
    """

    route_map.get_root().html.add_child(
        folium.Element(info_html)
    )

    # Eigenes Straßennetz darstellen    (Geladen aus der Datenbank, in der sich die OSM-Daten befinden)
    road_geometries = get_road_geometries(conn, full_route)

    folium.GeoJson(
        {
            "type": "FeatureCollection",
            "features": [
                {
                    "type": "Feature",
                    "geometry": geometry,
                    "properties": {}
                }
                for geometry in road_geometries
            ]
        },
        style_function=lambda _: {
            "color": "gray",
            "weight": 1,
            "opacity": 0.6
        }
    ).add_to(route_map)

    # Gebäude aus der Datenbank laden
    buildings = get_building_geometries(conn, full_route)

    # Gebäudegrundrisse darstellen
    folium.GeoJson(
        {
            "type": "FeatureCollection",
            "features": [
                {
                    "type": "Feature",
                    "geometry": geometry,
                    "properties": {}
                }
                for geometry, _, _, _ in buildings
            ]
        },
        style={
            "color": "dimgray",
            "weight": 1,
            "fillColor": "lightgray",
            "fillOpacity": 0.7
        }
    ).add_to(route_map)

    # Eigene Gruppe für Hausnummern erstellen
    house_number_layer = folium.FeatureGroup(
        name="Hausnummern",
        show=False  # Hausnummern standardmäßig ausblenden
    ).add_to(route_map)

    # Hausnummern direkt auf der Karte anzeigen
    for _, housenumber, lat, lon in buildings:
        if housenumber:
            folium.Marker(
                location=(lat, lon),
                icon=folium.DivIcon(
                    html=f"""
                        <div style="
                            font-size: 10px;
                            font-weight: bold;
                            color: black;
                            white-space: nowrap;
                        ">
                            {html.escape(housenumber)}
                        </div>
                    """,
                    icon_size=(30, 15),
                    icon_anchor=(15, 7)
                ),
                interactive=False
            ).add_to(house_number_layer)

    #print("Gebäude insgesamt:", len(buildings))
    #print("Gebäude mit Hausnummer:", sum(1 for b in buildings if b[1]))

    # Berechnete Route hervorheben
    route_line = folium.PolyLine(
        coordinates,
        color="blue",
        weight=4,
        opacity=1,
        tooltip="Berechnete Route"
    ).add_to(route_map)

    # Richtungspfeile entlang der Route anzeigen
    PolyLineTextPath(
        route_line,
         "       ➤       ",
        repeat=True,
        offset=7,
        attributes={
            "fill": "blue",
            "font-weight": "bold",
            "font-size": "15"
        }
    ).add_to(route_map)

    # Koordinaten der Road-Nodes zuordnen
    coordinates_by_node = {
        node_id: (lat, lon)
        for node_id, lat, lon in results
    }

    # Separater Marker für Start und Ende der Rundtour
    start_node = tour[0]

    if start_node in coordinates_by_node:
        start_lat, start_lon = coordinates_by_node[start_node]

        folium.Marker(
            location=(start_lat, start_lon),
            icon=folium.DivIcon(
                html="""
                <div style="
                    background-color: green;
                    color: white;
                    border: 2px solid white;
                    border-radius: 50%;
                    width: 28px;
                    height: 28px;
                    text-align: center;
                    line-height: 28px;
                    font-weight: bold;">
                    S
                </div>
                """
            ),
            popup=folium.Popup(
                "<b>Start / Ende der Rundtour</b>",
                max_width=250
            )
        ).add_to(route_map)

    # Adressen nach Road-Node gruppieren
    grouped_stops = group_stop_addresses(conn, stop_data)

    # Stopps in tatsächlicher Besuchsreihenfolge markieren
    stop_number = 1

    for node_id in tour[1:-1]:
        if node_id not in grouped_stops:
            continue

        lat, lon = coordinates_by_node[node_id]
        addresses = grouped_stops[node_id]

        # Popup mit allen Adressen dieses Road-Nodes
        popup_text = f"<b>Stopp {stop_number}</b><br>"

        for address in addresses:
            popup_text += f"{address}<br>"

        folium.Marker(
            location=(lat, lon),
            icon=folium.DivIcon(
                html=f"""
                <div style="
                    background-color: red;
                    color: white;
                    border-radius: 50%;
                    width: 25px;
                    height: 25px;
                    text-align: center;
                    line-height: 25px;
                    font-weight: bold;">
                    {stop_number}
                </div>
                """
            ),
            popup=folium.Popup(popup_text, max_width=250)
        ).add_to(route_map)

        stop_number += 1

    # Kartenlegende
    legend_html = """
    <div style="
        position: fixed;
        bottom: 30px;
        left: 30px;
        width: 190px;
        background-color: white;
        border: 2px solid grey;
        z-index: 9999;
        font-size: 13px;
        padding: 10px;
        border-radius: 6px;
        box-shadow: 2px 2px 6px rgba(0,0,0,0.3);
    ">

        <b>Kartenlegende</b>
        <hr style="margin: 6px 0;">

        <div style="margin-bottom: 6px;">
            <span style="
                display: inline-block;
                background-color: green;
                color: white;
                border-radius: 50%;
                width: 22px;
                height: 22px;
                text-align: center;
                line-height: 22px;
                font-weight: bold;
            ">S</span>
            Start / Ende
        </div>

        <div style="margin-bottom: 6px;">
            <span style="
                display: inline-block;
                background-color: red;
                color: white;
                border-radius: 50%;
                width: 22px;
                height: 22px;
                text-align: center;
                line-height: 22px;
                font-weight: bold;
            ">1</span>
            Lieferstopp
        </div>

        <div style="margin-bottom: 6px;">
            <span style="
                display: inline-block;
                width: 25px;
                border-top: 4px solid blue;
                vertical-align: middle;
                margin-right: 5px;
            "></span>
            Berechnete Route
        </div>

        <div style="margin-bottom: 6px;">
            <span style="
                display: inline-block;
                width: 25px;
                border-top: 2px solid gray;
                vertical-align: middle;
                margin-right: 5px;
            "></span>
            Straßen
        </div>

        <div>
            <span style="
                display: inline-block;
                width: 22px;
                height: 14px;
                background-color: lightgray;
                border: 1px solid dimgray;
                vertical-align: middle;
                margin-right: 5px;
            "></span>
            Gebäude
        </div>

    </div>
    """

    route_map.get_root().html.add_child(
        folium.Element(legend_html)
    )

    # Button zum Ein- und Ausblenden der Hausnummern
    toggle_html = f"""
    <div style="
        position: fixed;
        top: 20px;
        right: 20px;
        z-index: 9999;
    ">
        <button id="toggle-house-numbers"
            onclick="toggleHouseNumbers()"
            style="
                background-color: white;
                border: 2px solid gray;
                border-radius: 5px;
                padding: 8px 12px;
                cursor: pointer;
                font-size: 13px;
                box-shadow: 2px 2px 5px rgba(0,0,0,0.3);
            ">
            Hausnummern einblenden
        </button>
    </div>

    <script>
        var houseNumbersVisible = false;

        function toggleHouseNumbers() {{
            var layer = {house_number_layer.get_name()};
            var map = {route_map.get_name()};

            if (houseNumbersVisible) {{
                map.removeLayer(layer);
                document.getElementById("toggle-house-numbers").innerText =
                    "Hausnummern einblenden";
                houseNumbersVisible = false;
            }} else {{
                map.addLayer(layer);
                document.getElementById("toggle-house-numbers").innerText =
                    "Hausnummern ausblenden";
                houseNumbersVisible = true;
            }}
        }}
    </script>
    """

    route_map.get_root().html.add_child(
        folium.Element(toggle_html)
    )

    route_map.save(output_file)

    return output_file