-- Vielleicht in create_tables.sql verschieben

-- Erstellen der Tabelle für Straßenknoten und deren Geometrien basierend auf den Endpunkten der Fahrradwege
DROP TABLE IF EXISTS road_nodes;

CREATE TABLE road_nodes AS
WITH way_nodes AS (
    SELECT
        (node.value)::BIGINT AS node_id,
        ST_PointN(
            l.geom,
            node.ordinality::INTEGER
        )::geometry(Point, 25832) AS geom
    FROM lines l
    CROSS JOIN LATERAL
        jsonb_array_elements_text(l.nodes)
        WITH ORDINALITY AS node(value, ordinality)
    WHERE l.tags ? 'highway'
)
SELECT DISTINCT ON (node_id)
    node_id,
    geom
FROM way_nodes
ORDER BY node_id;

-- Primärschlüssel und GIST-Index
ALTER TABLE road_nodes
    ADD PRIMARY KEY (node_id);

CREATE INDEX road_nodes_geom_idx
    ON road_nodes
    USING GIST (geom); -- Erstellen eines GIST-Index für die Geometriespalte, um räumliche Abfragen zu beschleunigen



-- Erstellen der Tabelle für Straßenkanten basierend auf den Fahrradwegen und deren Start- und Endpunkten
DROP TABLE IF EXISTS road_edges CASCADE;

CREATE TABLE road_edges AS
WITH way_nodes AS (
    SELECT
        l.way_id,
        l.tags,
        l.geom,
        (node.value)::BIGINT AS node_id,
        node.ordinality AS position
    FROM lines l
    CROSS JOIN LATERAL
        jsonb_array_elements_text(l.nodes)
        WITH ORDINALITY AS node(value, ordinality)
    WHERE l.tags ? 'highway'
),
segments AS (
    SELECT
        n1.way_id,
        n1.node_id AS source,
        n2.node_id AS target,
        n1.tags,
        ST_MakeLine(
            ST_PointN(n1.geom, n1.position::INTEGER),
            ST_PointN(n1.geom, (n1.position + 1)::INTEGER)
        ) AS geom
    FROM way_nodes n1
    JOIN way_nodes n2
        ON n1.way_id = n2.way_id
        AND n2.position = n1.position + 1
)
SELECT
    way_id,
    source,
    target,
    ST_Length(geom) AS length_m,
    tags ->> 'highway' AS highway,
    tags ->> 'name' AS name,
    tags ->> 'oneway' AS oneway,
    tags ->> 'oneway:bicycle' AS oneway_bicycle,
    tags ->> 'bicycle' AS bicycle,
    tags ->> 'access' AS access,
    geom
FROM segments;

CREATE INDEX road_edges_source_idx ON road_edges(source);
CREATE INDEX road_edges_target_idx ON road_edges(target);
CREATE INDEX road_edges_geom_idx ON road_edges USING GIST(geom);


-- Erstellen der Tabelle für mit dem Fahrrad befahrbare Wege entsprechend welcher Richtung sie befahrbar sind
-- Berücksichtigt noch nicht alle Zugangsregeln (z.B. access=private etc.)
-- Bem.: Zahl der gerichteten Kanten ist (möglicherweise) höher als die der ursprünglichen Straßenwege, da gerichtete in beide Richtungen befahrbare Straßen zwei Kanten erzeugen
DROP TABLE IF EXISTS bicycle_edges;

CREATE TABLE bicycle_edges AS
WITH directions AS (
    SELECT
        way_id,
        source,
        target,
        length_m,
        highway,
        name,
        geom,
        CASE
            WHEN oneway_bicycle = 'no' THEN 'both'
            WHEN oneway_bicycle = 'yes' THEN 'forward'
            WHEN oneway = '-1' THEN 'reverse'   -- Einbahnstraße entgegen der gespeicherten Geometrie
            WHEN oneway = 'yes' THEN 'forward'
            ELSE 'both'
        END AS direction
    FROM road_edges
)
SELECT
    way_id,
    source,
    target,
    length_m,
    highway,
    name,
    geom
FROM directions
WHERE direction IN ('forward', 'both')

UNION ALL       -- Fügt die erlaubten Fahrtrichtungen zusammen
                -- Bei Wegen in beide Richtungen werden zwei Kanten erzeugt.

SELECT
    way_id,
    target AS source,
    source AS target,
    length_m,
    highway,
    name,
    ST_Reverse(geom) AS geom
FROM directions
WHERE direction IN ('reverse', 'both');

CREATE INDEX bicycle_edges_source_idx   -- Erstellen eines Indexes auf der Startknoten-Spalte, um Abfragen zu beschleunigen
    ON bicycle_edges(source);

CREATE INDEX bicycle_edges_target_idx   -- Erstellen eines Indexes auf der Endknoten-Spalte, um Abfragen zu beschleunigen
    ON bicycle_edges(target);
