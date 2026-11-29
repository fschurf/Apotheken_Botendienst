-- Update der ORT Tabelle basierend auf den Daten aus der Funktion get_orte_from_data()
INSERT INTO ORT (PLZ, Ortsname)
SELECT *
FROM get_orte_from_data
ON CONFLICT (PLZ, Ortsname)
DO NOTHING;

DELETE FROM ORT
WHERE NOT EXISTS (
    SELECT 1        -- Überprüfen, ob der Ort in der View get_orte_from_data() existiert
    FROM get_orte_from_data() AS quelle
    WHERE quelle.PLZ = ORT.PLZ
      AND quelle.Ortsname = ORT.Ortsname
);

