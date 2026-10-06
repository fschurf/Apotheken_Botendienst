import tkinter as tk
from tkinter import ttk # Importiert das ttk-Modul von tkinter, das erweiterte Widgets für die GUI bereitstellt


root = tk.Tk() # Erstellt das Hauptfenster der Anwendung

root.title("Apotheken-Botendienst")
root.geometry("800x500") # Setzt die Größe des Fensters auf 800x500 Pixel

ueberschrift = ttk.Label(  # Erstellt ein Label-Widget, das Text anzeigt
    root,
    text="Apotheken-Botendienst"
)

plz_entry = ttk.Entry(root)  # Erstellt ein Entry-Widget, in das der Benutzer Text eingeben kann
plz_entry.insert(0, "PLZ eingeben...")  # Fügt einen Platzhaltertext hinzu

ort_dropdown = ttk.Combobox(root)  # Erstellt ein Combobox-Widget, das eine Dropdown-Liste anzeigt
ort_dropdown['values'] = ('Musterstadt', 'Beispielstadt', 'Teststadt')  # Fügt Werte zur Dropdown-Liste hinzu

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
plz_entry.pack(pady=10)
ort_dropdown.pack(pady=10)
button_quit.pack(pady=10)

root.mainloop() # Startet die Hauptschleife der Anwendung, die auf Ereignisse wartet und die GUI aktualisiert