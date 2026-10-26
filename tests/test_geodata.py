from src.geodata import get_distanz_matrix

    # Teste die Funktion get_distanz_matrix mit einer Liste von Adressen
def test_get_distanz_matrix():
    # Arrange
    # Koordinaten für Botanischer Garten Düsseldorf, Oekonomikum Düsseldorf und O.A.S.E. Heinrich-Heine-Universität Düsseldorf
    locations = [
        {"name": "Botanischer Garten", "lat": 51.18665497748528, "lon": 6.801540172624334},
        {"name": "Oekonomikum", "lat": 51.188963624069935, "lon": 6.793286206772217},
        {"name": "O.A.S.E.", "lat": 51.193851640064445, "lon": 6.790721729319372}
    ]

    # Act
    matrix = get_distanz_matrix(locations)

    # Assert
    # Überprüfen, ob die Distanz- und Dauer-Matrizen in der Antwort enthalten sind und die erwartete Größe haben
    assert "distances" in matrix
    assert "durations" in matrix
    assert len(matrix["distances"]) == len(locations)
    assert len(matrix["durations"]) == len(locations)

    for row in matrix["distances"]:
        assert len(row) == len(locations)

    for row in matrix["durations"]:
        assert len(row) == len(locations)

    for i in range(len(locations)):
        assert matrix["distances"][i][i] == 0  # Die Distanz von einem Ort zu sich selbst sollte 0 sein
        assert matrix["durations"][i][i] == 0  # Die Dauer von einem Ort zu sich selbst sollte 0 sein

    # Ausgabe der Distanz- und Dauer-Matrizen
    print("\nStraßenentfernungen (in Metern):")
    for row in matrix["distances"]:
        print(row) 

    print("\nFahrzeiten (in Sekunden):")
    for row in matrix["durations"]:
        print(row)

## siehe Überlegungen.txt

