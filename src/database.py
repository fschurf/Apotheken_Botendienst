import os
from psycopg_pool import ConnectionPool
from dotenv import load_dotenv

load_dotenv() # Lädt die Umgebungsvariablen aus der .env-Datei
host = os.getenv("POSTGRES_HOST") 
port = os.getenv("POSTGRES_PORT")
dbname = os.getenv("POSTGRES_DB")
user = os.getenv("POSTGRES_USER")
password = os.getenv("POSTGRES_PASSWORD")

# Verbindungs-String (DNS)
conninfo = f"host={host} port={port} dbname={dbname} user={user} password={password}"

# Globaler Connection Pool (hält dauerhaft 1 - 10 Verbindungen bereit)
pool = ConnectionPool (
    conninfo=conninfo,
    min_size=1,
    max_size=10,
    open=True
)

# Verbindung zur PostgreSQL-Datenbank herstellen
def get_connection():
    return pool.connection()    # Gibt eine Verbindung aus dem Pool als Context-Manager zurück