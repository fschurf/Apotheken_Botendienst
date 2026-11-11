-- Neue Testdaten für die Datenbanktests basierrend auf echten Daten
-- Müssen beim Neuaufbau der Datenbank eventuell an den neuen Stand der Datenbank angepasst werden, da sich die Daten in der OSM-Datenbank ändern können
-- Reale Testadresse 1: Rathaus Düsseldorf
-- Reale Testadresse 2: Düsseldorf Hauptbahnhof

SELECT adresse_anlegen(
    'Marktplatz',
    '2',
    '40213',
    'Düsseldorf'
);

SELECT adresse_anlegen(
    'Konrad-Adenauer-Platz',
    '14',
    '40210',
    'Düsseldorf'
);

-- Auskommentiert, da man nun Adressen mit SELECT adresse_anlegen('Strasse', 'Hausnummer', 'PLZ', 'Ortsname'); anlegen kann, was die Testdaten flexibler macht und die Tests nicht von den Koordinaten abhängig macht
/*WITH test_addresses (strasse, hausnummer, plz, lon, lat) AS (
    VALUES
        ('Marktplatz', '2', '40213', 6.77158, 51.22598),
        ('Konrad-Adenauer-Platz', '14', '40210', 6.79283, 51.22013)
)
INSERT INTO adresse (strasse, hausnummer, koordinaten, ortsid)
SELECT
    t.strasse,
    t.hausnummer,
    ST_SetSRID(ST_MakePoint(t.lon, t.lat), 4326),       -- Setzt die Koordinaten in das SRID 4326 (WGS 84) (Längengrad, Breitengrad)
    o.ortsid
FROM test_addresses t
JOIN ort o
    ON o.plz = t.plz
WHERE NOT EXISTS (
    SELECT 1
    FROM adresse a
    WHERE a.strasse = t.strasse
      AND a.hausnummer = t.hausnummer
      AND a.ortsid = o.ortsid
);*/

-- Ursprüngliche Testdaten.
-- Werden weggelassen, um neuaufgebaute Datenbank nicht mit alten Testdaten zu füllen, die nicht mehr aktuell sind
/*
--Alle Tabellen leeren und Identitäten zurücksetzen
TRUNCATE TABLE
    KUNDE,
    ADRESSE,
    ORT,
    BOTE,
    TOUR,
    LIEFERAUFTRAG
RESTART IDENTITY CASCADE; -- Identitäten zurücksetzen und abhängige Tabellen ebenfalls leeren
                          -- Die Identitäten werden zurückgesetzt, damit die Testdaten immer die gleichen IDs haben und die Tests konsistent bleiben.

-- TESTDATEN: ORT
INSERT INTO ORT (PLZ, Ortsname)
VALUES
    ('47807', 'Krefeld'),
    ('47807', 'Teststadt'),
    ('40225', 'Düsseldorf'),
    ('50667', 'Köln');

-- TESTDATEN: ADRESSE
INSERT INTO ADRESSE (Strasse, Hausnummer, Koordinaten, OrtsID)
VALUES
    ('Musterstraße', '1', ST_SetSRID(ST_MakePoint(6.5667, 51.3333), 4326), 1),
    ('Beispielweg', '2A', ST_SetSRID(ST_MakePoint(6.7833, 51.2167), 4326), 2),
    ('Testallee', '3B', ST_SetSRID(ST_MakePoint(6.9500, 50.9333), 4326), 3);

-- TESTDATEN: KUNDE
INSERT INTO KUNDE (Vorname, Nachname, Telefonnummer, AdresseID)
VALUES
    ('Max', 'Mustermann', '+49 123 4567890', 1),
    ('Erika', 'Musterfrau', '+49 987 6543210', 2),
    ('Hans', 'Beispielmann', '+49 555 1234567', 3);

--- TESTDATEN: BOTE
INSERT INTO BOTE (Vorname, Nachname)
VALUES
    ('Peter', 'Müller'),
    ('Anna', 'Schmidt'),
    ('Klaus', 'Johnson');

-- TESTDATEN: TOUR
INSERT INTO TOUR (Lieferdatum, Beendet, BotenID)
VALUES
    ('2024-06-01', FALSE, 1),
    ('2024-06-02', TRUE, 2),
    ('2024-06-03', FALSE, 3);

--- TESTDATEN: LIEFERAUFTRAG
INSERT INTO LIEFERAUFTRAG (AuftragsID, Zugestellt, Kuehlware, TourID, KundenID)
VALUES
    (1, TRUE, FALSE, 1, 1),
    (2, FALSE, TRUE, 2, 2),
    (3, TRUE, FALSE, 3, 3);

*/
