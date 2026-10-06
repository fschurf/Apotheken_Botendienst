-- Alle Tabellen leeren und Identitäten zurücksetzen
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
    ('40225', 'Düsseldorf'),
    ('50667', 'Köln');

-- TESTDATEN: ADRESSE
INSERT INTO ADRESSE (Strasse, Hausnummer, Koordinaten, PLZ, OrtsID)
VALUES
    ('Musterstraße', '1', ST_SetSRID(ST_MakePoint(6.5667, 51.3333), 4326), '47807', 1),
    ('Beispielweg', '2A', ST_SetSRID(ST_MakePoint(6.7833, 51.2167), 4326), '40225', 2),
    ('Testallee', '3B', ST_SetSRID(ST_MakePoint(6.9500, 50.9333), 4326), '50667', 3);
    -- evtl Trigger bauen damit man nur PLZ angeben muss?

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