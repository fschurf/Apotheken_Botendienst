import os
import psycopg
from dotenv import load_dotenv

load_dotenv() # Lädt die Umgebungsvariablen aus der .env-Datei
host = os.getenv("POSTGRES_HOST") 
port = os.getenv("POSTGRES_PORT")
dbname = os.getenv("POSTGRES_DB")
user = os.getenv("POSTGRES_USER")
password = os.getenv("POSTGRES_PASSWORD")

# Verbindung zur PostgreSQL-Datenbank herstellen
def get_connection():
    conn = psycopg.connect(
        host=host,
        port=port,
        dbname=dbname,
        user=user,
        password=password
    )
    return conn