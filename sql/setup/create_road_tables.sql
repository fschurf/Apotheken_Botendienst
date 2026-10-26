-- Vielleicht in create_tables.sql verschieben

-- Erstellen der Tabelle für Straßenknoten und deren Geometrien basierend auf den Endpunkten der Fahrradwege
DROP TABLE IF EXISTS road_nodes;

CREATE TABLE road_nodes AS
WITH endpoints AS (
    SELECT ST_StartPoint(geom) AS geom
    FROM bicycle_ways

    UNION

    SELECT ST_EndPoint(geom) AS geom
    FROM bicycle_ways
)
SELECT
    ROW_NUMBER() OVER () AS node_id,
    geom::geometry(Point, 3857) AS geom -- Konvertieren der Geometrie in den SRID 3857 (Web Mercator) für konsistente räumliche Abfragen
FROM endpoints;

ALTER TABLE road_nodes
    ADD PRIMARY KEY (node_id);

CREATE INDEX road_nodes_geom_idx
    ON road_nodes
    USING GIST (geom); -- Erstellen eines GIST-Index für die Geometriespalte, um räumliche Abfragen zu beschleunigen


-- Erstellen der Tabelle für Straßenkanten basierend auf den Fahrradwegen und deren Start- und Endpunkten
DROP TABLE IF EXISTS road_edges;

CREATE TABLE road_edges AS
SELECT
    w.way_id,
    start_node.node_id AS source,
    end_node.node_id AS target,
    ST_Length(ST_Transform(w.geom, 25832)) AS length_m, -- Berechnung der Länge in Metern unter Verwendung des SRID 25832 (UTM Zone 32N)
    w.tags ->> 'highway' AS highway,
    w.tags ->> 'oneway' AS oneway,
    w.tags ->> 'oneway:bicycle' AS oneway_bicycle,
    w.tags ->> 'bicycle' AS bicycle,
    w.tags ->> 'access' AS access,
    w.geom
FROM bicycle_ways w
JOIN road_nodes start_node
    ON ST_Equals(start_node.geom, ST_StartPoint(w.geom)) -- Verknüpfen der Startpunkte der Fahrradwege mit den Straßenknoten
JOIN road_nodes end_node
    ON ST_Equals(end_node.geom, ST_EndPoint(w.geom)); -- Verknüpfen der Endpunkte der Fahrradwege mit den Straßenknoten

CREATE INDEX road_edges_source_idx ON road_edges(source); -- Erstellen eines Indexes auf der Startknoten-Spalte, um Abfragen zu beschleunigen
CREATE INDEX road_edges_target_idx ON road_edges(target); -- Erstellen eines Indexes auf der Endknoten-Spalte, um Abfragen zu beschleunigen
CREATE INDEX road_edges_geom_idx ON road_edges USING GIST(geom); -- Erstellen eines GIST-Index für die Geometriespalte, um räumliche Abfragen zu beschleunigen