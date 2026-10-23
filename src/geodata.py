import requests

def get_distanz_matrix(locations):
    # Adresse des OSM-Routing-Servers, der die Distanzmatrix bereitstellt (Fahrradmodus)
    base_url = "http://router.project-osrm.org/table/v1/driving/"

    # OSRM erwartet die Koordinaten im Format "lon,lat;lon,lat;..."
    coordinates = ";".join(
        f"{location['lon']},{location['lat']}" for location in locations
    )

    # Erstellen der vollständigen URL für die Anfrage
    url = f"{base_url}{coordinates}"

    # Senden der GET-Anfrage an den OSRM-Routing-Server mit den erforderlichen Parametern
    response = requests.get(
        url, 
        params = {"annotations": "distance,duration"},
        timeout = 30
    )

    # Fehlerbehandlung für die Anfrage
    response.raise_for_status()  # Überprüft, ob die Anfrage erfolgreich war (Statuscode 200)
    result = response.json()  # Wandelt die Antwort in ein JSON-Objekt um
    if result.get("code") != "Ok":
        raise ValueError(f"Fehler bei der Anfrage: {result.get('message')}")

    # Rückgabe der Distanz- und Dauer-Matrizen
    return {
        "distances": result["distances"],  # Gibt die Distanzmatrix zurück
        "durations": result["durations"]     # Gibt die Dauer-Matrix zurück
    }
