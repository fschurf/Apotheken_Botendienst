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


-- Funktion um Fahrradwege aus data rauszuziehen
-- Filter möglicherweise noch nicht vollständig, da es viele Möglichkeiten gibt, wie Fahrradwege / für Fahrräder nicht befahrbare Wege in OSM getaggt werden können.
CREATE OR REPLACE VIEW fahrradweg AS
SELECT
    way_id,
    tags,
    geom,
    tags ->> 'highway' AS highway,
    tags ->> 'oneway' AS oneway,
    tags ->> 'oneway:bicycle' AS oneway_bicycle,
    tags ->> 'bicycle' AS bicycle,
    tags ->> 'access' AS access
FROM lines
WHERE
    tags ? 'highway'

    -- Nicht für den normalen Fahrradverkehr geeignete Typen
    AND tags ->> 'highway' NOT IN (
        'motorway',
        'motorway_link',
        'construction',
        'proposed',
        'planned',
        'steps',
        'corridor',
        'platform',
        'bus_stop',
        'raceway'
    )

    -- Explizite allgemeine Zugangsbeschränkungen
    AND COALESCE(tags ->> 'access', '')
        NOT IN ('no', 'private')

    -- Explizite Fahrradbeschränkungen
    AND COALESCE(tags ->> 'bicycle', '')
        NOT IN ('no', 'use_sidepath', 'dismount')

    -- Fußwege und Fußgängerbereiche nur mit expliziter Fahrradfreigabe
    AND (
        tags ->> 'highway' NOT IN (
            'footway',
            'pedestrian',
            'bridleway'
        )
        OR tags ->> 'bicycle' IN (
            'yes',
            'designated',
            'permissive'
        )
    );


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
        ORDER BY geom <-> ST_Transform(a.koordinaten, 25832)  -- Später ändern zu <-> ST_Transform(a.koordinaten, 25832), sobald die Transformation schon in dem Datensatz passiert
        LIMIT 1
    ) rn
    WHERE a.adresseID = address_id;
$$;