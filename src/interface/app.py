import tkinter as tk
from tkinter import ttk # Importiert das ttk-Modul von tkinter, das erweiterte Widgets für die GUI bereitstellt


root = tk.Tk() # Erstellt das Hauptfenster der Anwendung

root.title("Apotheken-Botendienst")
root.geometry("800x500") # Setzt die Größe des Fensters auf 800x500 Pixel

label = ttk.Label(  # Erstellt ein Label-Widget, das Text anzeigt
    root,
    text="Apotheken-Botendienst"
)

button = ttk.Button(  # Erstellt ein Button-Widget, das eine Aktion ausführt, wenn es geklickt wird
    root,
    text="Klicken Sie hier",
    command=lambda: print("Button wurde geklickt!")  # Definiert die Aktion, die ausgeführt wird, wenn der Button geklickt wird
)

# Funktion zum Beenden der Anwendung
def quit_app():
    root.destroy()  # Zerstört das Hauptfenster und beendet die Anwendung

button_quit = ttk.Button(  # Erstellt einen Button zum Beenden der Anwendung
    root,
    text="Beenden",
    command=quit_app  # Verknüpft den Button mit der quit_app-Funktion
)

label.pack(pady=20) # Packt das Label-Widget in das Hauptfenster und fügt einen vertikalen Abstand von 20 Pixeln hinzu
button.pack(pady=10) # Packt das Button-Widget in das Hauptfenster und fügt einen vertikalen Abstand von 10 Pixeln hinzu
button_quit.pack(pady=10) # Packt den Beenden-Button in das Hauptfenster und fügt einen vertikalen Abstand von 10 Pixeln hinzu

root.mainloop() # Startet die Hauptschleife der Anwendung, die auf Ereignisse wartet und die GUI aktualisiert