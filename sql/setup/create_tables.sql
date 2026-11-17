DROP TABLE IF EXISTS ORT CASCADE;
DROP TABLE IF EXISTS ADRESSE CASCADE;
DROP TABLE IF EXISTS KUNDE CASCADE;
DROP TABLE IF EXISTS BOTE CASCADE;
DROP TABLE IF EXISTS TOUR CASCADE;
DROP TABLE IF EXISTS LIEFERAUFTRAG CASCADE;
DROP TABLE IF EXISTS APOTHEKE CASCADE;

--Erzeugt Ortschaftstabelle mit sinnvollen constraints
CREATE TABLE ORT (
    OrtsID SERIAL PRIMARY KEY,
    PLZ VARCHAR(5) NOT NULL,
    Ortsname VARCHAR(150) NOT NULL,

    CONSTRAINT check_PLZ
        CHECK (PLZ ~ '^[0-9]{5}$' AND PLZ !~ '^00'),

    CONSTRAINT check_ortsname
        CHECK (Ortsname = TRIM(Ortsname) AND ortsname ~ '^[A-Za-zÄÖÜäöüßéèàáíóúÑñç''’ .()/-]+$'),

    CONSTRAINT unique_plz_ortsname    -- Kein Ort wird doppelt gespeichert
        UNIQUE (PLZ, Ortsname)
);

--Erzeugt Adresstabelle mit sinnvollen constraints
CREATE TABLE ADRESSE (
    AdresseID SERIAL PRIMARY KEY,
    Strasse TEXT NOT NULL,
    Hausnummer TEXT NOT NULL,
    Koordinaten geometry(Point,4326), -- EPSG:4326 entspricht WGS 84, dem Koordinatensystem, welches typischerweise für GPS-Koordinaten verwendet wird
    OrtsID INTEGER REFERENCES ORT NOT NULL,

    CONSTRAINT check_strasse
        CHECK (Strasse ~ '^[A-Za-zÄÖÜäöüßéèàáíóúÑñç''’ .-]+$'),

    CONSTRAINT check_hausnummer
        CHECK (Hausnummer ~ '^[0-9]+[A-Za-z]?([ /-][0-9A-Za-z]+)?$')

);

--Erzeugt Kundentabelle mit sinnvollen constraints
CREATE TABLE KUNDE (
    KundenID SERIAL PRIMARY KEY,
    Vorname TEXT NOT NULL,
    Nachname TEXT NOT NULL,
    Telefonnummer TEXT,
    AdresseID INTEGER REFERENCES ADRESSE,

    CONSTRAINT check_vorname
        CHECK (Vorname = TRIM(Vorname) AND Vorname ~ '^[A-Za-zÄÖÜäöüßéèàáíóúÑñç''’ -]+$'),

    CONSTRAINT check_nachname
        CHECK (Nachname = TRIM(Nachname) AND Nachname ~ '^[A-Za-zÄÖÜäöüßéèàáíóúÑñç''’ -]+$'),

    CONSTRAINT check_telefonnummer
        CHECK (Telefonnummer ~ '^[0-9+() /-]+$'),

    CONSTRAINT unique_kunde    -- Kein Kunde wird doppelt gespeichert
        UNIQUE (Vorname, Nachname, AdresseID)
);

--Erzeugt Botentabelle mit sinnvollen constraints
CREATE TABLE BOTE (
    BotenID SERIAL PRIMARY KEY,
    Vorname TEXT NOT NULL,
    Nachname TEXT NOT NULL,

    CONSTRAINT check_vorname
        CHECK (Vorname = TRIM(Vorname) AND Vorname ~ '^[A-Za-zÄÖÜäöüßéèàáíóúÑñç''’ -]+$'),

    CONSTRAINT check_nachname
        CHECK (Nachname = TRIM(Nachname) AND Nachname ~ '^[A-Za-zÄÖÜäöüßéèàáíóúÑñç''’ -]+$')
);

--Erzeugt Tourtabelle
CREATE TABLE TOUR (
    TourID SERIAL PRIMARY KEY,
    Lieferdatum DATE,
    Beendet BOOLEAN NOT NULL DEFAULT FALSE,
    BotenID INTEGER REFERENCES BOTE
);

--Erzeugt Lieferauftragstabelle
CREATE TABLE LIEFERAUFTRAG (
    AuftragsID SERIAL PRIMARY KEY,
    Zugestellt BOOLEAN NOT NULL DEFAULT FALSE,
    Auftragsdatum DATE NOT NULL DEFAULT CURRENT_DATE,
    Kuehlware BOOLEAN NOT NULL DEFAULT FALSE,
    KundenID INTEGER REFERENCES KUNDE NOT NULL,
    TourID INTEGER REFERENCES TOUR
);

--Erzeugt Apothekentablle
CREATE TABLE APOTHEKE (
    Apothekenid INTEGER PRIMARY KEY,
    Name VARCHAR(150) NOT NULL,
    Adresseid INTEGER NOT NULL REFERENCES adresse(adresseid)

    CONSTRAINT genau_eine_apotheke
        CHECK (apothekenid = 1)
);