-- CREATE FUNCTIONS --

-- Spalte PLZ existiert in Adresse nicht mehr, daher wird die Funktion und der Trigger nicht mehr benötigt
/*CREATE OR REPLACE FUNCTION set_OrtsID_from_PLZ()
RETURNS TRIGGER AS $$
BEGIN

    -- Überprüfen, ob die PLZ in der ORT-Tabelle existiert
    SELECT OrtsID INTO NEW.OrtsID
    FROM ORT
    WHERE PLZ = NEW.PLZ;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Die angegebene PLZ existiert nicht in der ORT-Tabelle.';
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;
*/

-- Adresse anlegen mit: SELECT adresse_anlegen('Strasse', 'Hausnummer', 'PLZ', 'Ortsname');
CREATE OR REPLACE FUNCTION adresse_anlegen(
    -- p_ für Parameter, um Konflikte mit Spaltennamen zu vermeiden
    p_strasse TEXT,
    p_hausnummer TEXT,
    p_plz VARCHAR(5),
    p_ortsname VARCHAR(150)
)
RETURNS INTEGER AS $$
DECLARE
    -- v_ für Variable, um Konflikte mit Spaltennamen zu vermeiden
    v_ortsid INTEGER;
    v_adressid INTEGER;
BEGIN
    -- OrtsID anhand von PLZ und Ortsname suchen
    SELECT OrtsID
        INTO v_ortsid
        FROM ORT
        WHERE PLZ = p_plz AND Ortsname = p_ortsname;

    -- Prüfen, ob der Ort existiert
    IF NOT FOUND THEN
        RAISE EXCEPTION
            'Ort mit PLZ % und Name % nicht gefunden',
            p_plz, p_ortsname;
    END IF;

    -- Adresse speichern und erzeugte ID übernehmen
    INSERT INTO ADRESSE (Strasse, Hausnummer, OrtsID)
    VALUES (p_strasse, p_hausnummer, v_ortsid)
    RETURNING AdresseID INTO v_adressid;

    -- Die ID der erstellten Adresse zurückgeben
    RETURN v_adressid;

END;
$$ LANGUAGE plpgsql;


CREATE OR REPLACE FUNCTION set_koordinaten_from_Adresse()
RETURNS TRIGGER AS $$
DECLARE
        x DOUBLE PRECISION;
        y DOUBLE PRECISION;
        v_ortsname VARCHAR(150);
BEGIN
    -- Überprüfen, ob die Adresse vollständig ist
    IF NEW.Strasse IS NULL OR NEW.Hausnummer IS NULL OR NEW.OrtsID IS NULL THEN
        RAISE EXCEPTION 'Die Adresse ist unvollständig. Bitte geben Sie Strasse, Hausnummer und OrtsID an.';
    END IF;

    -- Ortsname einmalig zur Weiterverwendung abrufen
    SELECT ortsname INTO v_ortsname FROM ort WHERE ortsid = NEW.ortsid;

    -- Koordinaten aus der OpenStreetMap-Datenbank abrufen (polygons)
    SELECT
        ST_X(ST_Transform(ST_PointOnSurface(geom), 4326)) AS x,
        ST_Y(ST_Transform(ST_PointOnSurface(geom), 4326)) AS y
        INTO x, y
        FROM polygons p 
        WHERE p.tags ->> 'addr:street' = NEW.Strasse 
            AND p.tags ->> 'addr:housenumber' = NEW.Hausnummer 
            AND p.tags ->> 'addr:city' = v_ortsname
        LIMIT 1;    -- Falls mehrere Gebäude-Polygone existieren

    -- Falls kein polygons gefunden wurde in points suchen
    IF NOT FOUND THEN
        SELECT
        ST_X(ST_Transform(ST_PointOnSurface(geom), 4326)) AS x,
        ST_Y(ST_Transform(ST_PointOnSurface(geom), 4326)) AS y
        INTO x, y
        FROM points p 
        WHERE p.tags ->> 'addr:street' = NEW.Strasse 
            AND p.tags ->> 'addr:housenumber' = NEW.Hausnummer 
            AND p.tags ->> 'addr:city' = v_ortsname
        LIMIT 1;    -- Falls mehrere Gebäude-Polygone existieren
    END IF;

    -- Prüfen, ob ein Polygon oder Point gefunden wurde
    IF x IS NULL OR y IS NULL THEN
        RAISE EXCEPTION
            'Keine passende Adresse in den OSM-Daten gefunden: %, %, OrtsID %',
            NEW.Strasse, NEW.Hausnummer, v_ortsname;
    END IF;

    -- Geometriepunkt mit SRID 4326 erstellen
    NEW.Koordinaten := ST_SetSRID(ST_MakePoint(x, y), 4326);
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;


/*

-- CREATE TRIGGERS --

CREATE OR REPLACE TRIGGER PLZ_zu_OrtsID
    BEFORE INSERT ON ADRESSE
    FOR EACH ROW
    EXECUTE FUNCTION set_OrtsID_from_PLZ();
    
*/

CREATE OR REPLACE TRIGGER koordinaten_zu_Adresse
    BEFORE INSERT OR UPDATE ON ADRESSE
    FOR EACH ROW
    EXECUTE FUNCTION set_koordinaten_from_Adresse();