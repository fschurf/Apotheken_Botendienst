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

-- CREATE TRIGGERS --

CREATE OR REPLACE TRIGGER PLZ_zu_OrtsID
    BEFORE INSERT ON ADRESSE
    FOR EACH ROW
    EXECUTE FUNCTION set_OrtsID_from_PLZ();
    
*/