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
    PLZ VARCHAR(5) NOT NULL,
    OrtsID integer references ORT NOT NULL,

    CONSTRAINT check_strasse
        CHECK (Strasse ~ '^[A-Za-zÄÖÜäöüßéèàáíóúÑñç''’ .-]+$'),

    CONSTRAINT check_hausnummer
        CHECK (Hausnummer ~ '^[0-9]+[A-Za-z]?([ /-][0-9A-Za-z]+)?$')

    CONSTRAINT check_PLZ
        CHECK (PLZ ~ '^[0-9]{5}$' AND PLZ !~ '^00'),
);

--Erzeugt Kundentabelle mit sinnvollen constraints
CREATE TABLE KUNDE (
    KundenID SERIAL PRIMARY KEY,
    Vorname TEXT,
    Nachname TEXT NOT NULL,
    Telefonnummer TEXT,
    AdresseID integer references ADRESSE,

    CONSTRAINT check_vorname
        CHECK (Vorname = TRIM(Vorname) AND Vorname ~ '^[A-Za-zÄÖÜäöüßéèàáíóúÑñç''’ -]+$'),

    CONSTRAINT check_nachname
        CHECK (Nachname = TRIM(Nachname) AND Nachname ~ '^[A-Za-zÄÖÜäöüßéèàáíóúÑñç''’ -]+$'),

    CONSTRAINT check_telefonnummer
        CHECK (Telefonnummer ~ '^[0-9+() /-]+$')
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
    BotenID integer references BOTE
);

--Erzeugt Lieferauftragstabelle
CREATE TABLE LIEFERAUFTRAG (
    AuftragsID SERIAL PRIMARY KEY,
    Zugestellt BOOLEAN NOT NULL DEFAULT FALSE,
    Auftragsdatum DATE NOT NULL DEFAULT CURRENT_DATE,
    Kuehlware BOOLEAN NOT NULL DEFAULT FALSE,
    KundenID integer references KUNDE NOT NULL,
    TourID integer references TOUR
);