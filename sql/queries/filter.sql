--Funktion um Orte aus data rauszuziehen
CREATE OR REPLACE VIEW get_orte_from_data AS
SELECT
    tags ->> 'addr:postcode' AS plz,
    TRIM(tags ->> 'addr:city') AS ortsname
FROM polygons
WHERE tags ? 'addr:postcode'
  AND tags ? 'addr:city'
  AND tags ->> 'addr:postcode' ~ '^[0-9]{5}$'
  AND tags ->> 'addr:postcode' !~ '^00'
  AND TRIM(tags ->> 'addr:city') <> ''
  AND tags ->> 'addr:city' ~
      '^[A-Za-zÄÖÜäöüßéèàáíóúÑñç''’ .()/-]+$'

UNION

SELECT
    tags ->> 'addr:postcode' AS plz,
    TRIM(tags ->> 'addr:city') AS ortsname
FROM points
WHERE tags ? 'addr:postcode'
  AND tags ? 'addr:city'
  AND tags ->> 'addr:postcode' ~ '^[0-9]{5}$'
  AND tags ->> 'addr:postcode' !~ '^00'
  AND TRIM(tags ->> 'addr:city') <> ''
  AND tags ->> 'addr:city' ~
      '^[A-Za-zÄÖÜäöüßéèàáíóúÑñç''’ .()/-]+$';


-- Straßennetzknoten zu Adresse finden
-- suche nächstgelegenen Knoten aus road_nodes
CREATE OR REPLACE FUNCTION find_nearest_road_node(
address_id BIGINT
)
RETURNS BIGINT
LANGUAGE SQL
AS $$
    SELECT rn.node_id
    FROM ADRESSE a
    CROSS JOIN LATERAL (
        SELECT node_id
        FROM road_nodes
        ORDER BY geom <-> ST_Transform(a.koordinaten, 25832)
        LIMIT 1
    ) rn
    WHERE a.adresseID = address_id;
$$;