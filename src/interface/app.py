import os
from dotenv import load_dotenv # Lädt Umgebungsvariablen aus einer .env-Datei
import psycopg #Psycopg 3
import tkinter as tk
from tkinter import ttk # Importiert das ttk-Modul von tkinter, das erweiterte Widgets für die GUI bereitstellt

load_dotenv() # Lädt die Umgebungsvariablen aus der .env-Datei
host = os.getenv("POSTGRES_HOST") 
port = os.getenv("POSTGRES_PORT")
dbname = os.getenv("POSTGRES_DB")
user = os.getenv("POSTGRES_USER")
password = os.getenv("POSTGRES_PASSWORD")

# Verbindung zur PostgreSQL-Datenbank herstellen
conn = psycopg.connect(
    host=host,
    port=port,
    dbname=dbname,
    user=user,
    password=password
)

print("Verbindung erfolgreich!")

# Daten aus der Tabelle "ORT" abrufen
with conn.cursor() as cur:
    cur.execute("SELECT OrtsID, PLZ, Ortsname FROM ORT")
    orte = cur.fetchall()

print(orte)


# GUI erstellen

root = tk.Tk() # Erstellt das Hauptfenster der Anwendung

root.title("Apotheken-Botendienst")
root.geometry("800x500") # Setzt die Größe des Fensters auf 800x500 Pixel

ueberschrift = ttk.Label(  # Erstellt ein Label-Widget, das Text anzeigt
    root,
    text="Apotheken-Botendienst"
)


# PLZ 
plz_label = ttk.Label(
    root,
    text="PLZ:"
)
plz_entry = ttk.Entry(root)  # Erstellt ein Entry-Widget, in das der Benutzer Text eingeben kann
plz_entry.insert(0, "PLZ eingeben...")  # Fügt einen Platzhaltertext hinzu

def plz_geklickt(event):
    if plz_entry.get() == "PLZ eingeben...":
        plz_entry.delete(0, tk.END)

plz_entry.bind("<FocusIn>", plz_geklickt)


# Ort 
def ort_suchen():
    plz = plz_entry.get()  # Holt den eingegebenen PLZ-Wert aus dem Entry-Widget
    with conn.cursor() as cur:
        cur.execute("SELECT Ortsname FROM ORT WHERE PLZ = %s", (plz,))  # Führt eine SQL-Abfrage aus, um den Ortsnamen basierend auf der PLZ abzurufen
        ort = cur.fetchall()  # Holt alle Ergebnisse der Abfrage

    ort_dropdown["values"] = [row[0] for row in ort]  # Setzt die Werte der Dropdown-Liste auf die abgerufenen Ortsnamen
    ort_dropdown.place(relx=0.09, rely=0.1, anchor="nw")

button_suchen = ttk.Button(
    root,
    text="Ort suchen",
    command=ort_suchen
)

# zunächst wird die Combobox nicht angezeigt, da sie erst nach dem Klick auf den Button "Ort suchen" gepackt wird
ort_dropdown = ttk.Combobox(root)  # Erstellt ein Combobox-Widget, das eine Dropdown-Liste anzeigt
ort_dropdown['values'] = ('Musterstadt', 'Beispielstadt', 'Teststadt')  # Fügt Werte zur Dropdown-Liste hinzu
ort_dropdown.set('Ort auswählen')  # Setzt den Standardwert der Combobox

# Funktion zum Beenden der Anwendung
def quit_app():
    root.destroy()  # Zerstört das Hauptfenster und beendet die Anwendung

button_quit = ttk.Button(  # Erstellt einen Button zum Beenden der Anwendung
    root,
    text="Beenden",
    command=quit_app  # Verknüpft den Button mit der quit_app-Funktion
)

# Packt die Widgets in das Hauptfenster und fügt vertikale Abstände hinzu
ueberschrift.pack(pady=20) 
plz_label.place(relx=0.05, rely=0.053, anchor="nw")
plz_entry.place(relx=0.09, rely=0.05, anchor="nw")
button_suchen.place(relx=0.26, rely=0.05, anchor="nw")
button_quit.place(relx=0.95, rely=0.95, anchor="se")  # Packt den Beenden-Button in die untere rechte Ecke des Fensters

root.mainloop() # Startet die Hauptschleife der Anwendung, die auf Ereignisse wartet und die GUI aktualisiert