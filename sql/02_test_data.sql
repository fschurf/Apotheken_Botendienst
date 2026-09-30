-- TESTDATEN: ORT
INSERT INTO ORT (PLZ, Ortsname)
VALUES
    ('47807', 'Krefeld'),
    ('40225', 'Düsseldorf'),
    ('50667', 'Köln');

-- TESTDATEN: ADRESSE
INSERT INTO ADRESSE (Strasse, Hausnummer, Koordinaten, OrtsID)
VALUES
    ('Musterstraße', '1', ST_SetSRID(ST_MakePoint(6.5667, 51.3333), 4326), 1),
    ('Beispielweg', '2A', ST_SetSRID(ST_MakePoint(6.7833, 51.2167), 4326), 2),
    ('Testallee', '3B', ST_SetSRID(ST_MakePoint(6.9500, 50.9333), 4326), 3);
    -- evtl Trigger bauen damit man nur PLZ angeben muss?